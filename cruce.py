"""Monitor: todas las transiciones de estado usan la misma Condition."""
from collections import deque
import threading
import time
from config import ACCESOS


class Cruce:
    def __init__(self, config, registro, inicio):
        self.config = config
        self.registro = registro
        self.inicio = inicio
        self.limite = inicio + config.duracion
        self.lock = threading.Lock()
        self.condicion = threading.Condition(self.lock)
        self.colas = {a: deque() for a in ACCESOS}
        self.dentro = {}
        self.acceso = None
        self.fase = 'ROJO'
        self.finalizado = False
        self.detener = threading.Event()
        self.generados = 0
        self.atendidos = 0

    def _vigente(self):
        return not self.finalizado and time.monotonic() < self.limite

    def registrar(self, vehiculo):
        with self.condicion:
            if not self._vigente():
                return False
            self.generados += 1
            vehiculo.llegada = time.monotonic()
            self.colas[vehiculo.acceso].append(vehiculo.identificador)
            self.registro.agregar('LLEGADA', vehiculo.acceso, vehiculo.identificador, 'Vehículo en cola')
            self.condicion.notify_all()
            return True

    def entrar(self, vehiculo):
        with self.condicion:
            cola = self.colas[vehiculo.acceso]
            registrado_espera = False
            while self._vigente():
                if (self.fase == 'VERDE' and self.acceso == vehiculo.acceso
                        and cola and cola[0] == vehiculo.identificador
                        and len(self.dentro) < self.config.capacidad):
                    cola.popleft()
                    self.dentro[vehiculo.identificador] = vehiculo.acceso
                    self.registro.agregar('ENTRADA', vehiculo.acceso, vehiculo.identificador,
                        'Ingreso autorizado', ocupacion=len(self.dentro),
                        espera=time.monotonic() - vehiculo.llegada)
                    self.condicion.notify_all()
                    return True
                if not registrado_espera:
                    self.registro.agregar('ESPERA', vehiculo.acceso, vehiculo.identificador, 'Espera de turno, verde o capacidad')
                    registrado_espera = True
                self.condicion.wait(timeout=max(0, self.limite - time.monotonic()))
            cola.remove(vehiculo.identificador)
            self.registro.agregar('NO_ATENDIDO', vehiculo.acceso, vehiculo.identificador,
                'Fin de ventana de servicio o interrupción; pendiente en cola')
            return False

    def salir(self, vehiculo):
        with self.condicion:
            del self.dentro[vehiculo.identificador]
            self.atendidos += 1
            self.registro.agregar('SALIDA', vehiculo.acceso, vehiculo.identificador,
                'Cruce completado', ocupacion=len(self.dentro))
            self.condicion.notify_all()

    def cambiar(self, acceso, fase):
        with self.condicion:
            if not self._vigente():
                return False
            if fase == 'VERDE' and self.dentro:
                raise RuntimeError('No se puede habilitar un acceso sin despejar el cruce')
            self.acceso, self.fase = acceso, fase
            self.registro.agregar('FASE', acceso, descripcion='Cambio de semáforo', fase=fase)
            self.condicion.notify_all()
            return True

    def despejar(self):
        with self.condicion:
            while self.dentro and self._vigente():
                self.condicion.wait(timeout=max(0, self.limite - time.monotonic()))
            return self._vigente()

    def cerrar(self, motivo):
        with self.condicion:
            if not self.finalizado:
                self.finalizado = True
                self.fase, self.acceso = 'ROJO', None
                self.registro.agregar('FASE', descripcion='Todos los accesos en rojo', fase='ROJO')
                self.registro.agregar('CIERRE', descripcion=motivo)
                self.detener.set()
                self.condicion.notify_all()

    def estado(self):
        with self.condicion:
            return dict(fase=self.fase, acceso=self.acceso, colas={a: len(c) for a, c in self.colas.items()},
                dentro=dict(self.dentro), atendidos=self.atendidos, generados=self.generados,
                transcurrido=time.monotonic() - self.inicio, eventos=self.registro.eventos()[-6:])
