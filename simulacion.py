import threading
import time
from config import Configuracion, llegadas
from cruce import Cruce
from registro import Registro, exportar
from semaforo import Semaforo
from vehiculo import Vehiculo
from estadisticas import calcular


class Simulacion:
    def __init__(self, config=None):
        self.config = config or Configuracion()
        self.inicio = time.monotonic()
        self.registro = Registro(self.inicio)
        self.cruce = Cruce(self.config, self.registro, self.inicio)
        self.semaforo = Semaforo(self.cruce)
        self.vehiculos = []
        self.errores = []
        self.resumen = None
        self.generador = threading.Thread(target=self._generar, name='Generador')
        self._ejecutada = False

    def _generar(self):
        try:
            for identificador, (instante, acceso) in enumerate(llegadas(self.config), 1):
                if self.cruce.detener.wait(max(0, self.inicio + instante - time.monotonic())):
                    return
                vehiculo = Vehiculo(identificador, acceso, self.cruce)
                if not self.cruce.registrar(vehiculo):
                    return
                self.vehiculos.append(vehiculo)
                try:
                    vehiculo.start()
                except RuntimeError:
                    self.cruce.cerrar('No fue posible crear otro hilo')
                    self.cruce.entrar(vehiculo)  # Retira y contabiliza el pendiente.
                    raise
        except Exception as error:
            self.errores.append(repr(error))
            self.cruce.cerrar('Error de generación')

    def detener(self):
        self.cruce.cerrar('Interrupción solicitada')

    def ejecutar(self, mostrar=None):
        if self._ejecutada:
            raise RuntimeError('Cree una nueva Simulacion para cada ejecución')
        self._ejecutada = True
        self.inicio = time.monotonic()
        self.registro.inicio = self.cruce.inicio = self.inicio
        self.cruce.limite = self.inicio + self.config.duracion
        try:
            self.semaforo.start()
            self.generador.start()
            while not self.cruce.detener.is_set():
                restante = self.cruce.limite - time.monotonic()
                if restante <= 0:
                    break
                if mostrar:
                    mostrar(self.cruce.estado())
                self.cruce.detener.wait(min(0.2, restante))
        except KeyboardInterrupt:
            self.detener()
        finally:
            self.cruce.cerrar('Duración configurada cumplida')
            # Primero el generador: después de su join la lista ya no cambia.
            for hilo in [self.generador]:
                if hilo.ident is not None:
                    while hilo.is_alive():
                        try:
                            hilo.join(timeout=0.2)
                        except KeyboardInterrupt:
                            self.detener()
            for hilo in [self.semaforo] + self.vehiculos:
                if hilo.ident is not None:
                    while hilo.is_alive():
                        try:
                            hilo.join(timeout=0.2)
                        except KeyboardInterrupt:
                            self.detener()
            self.registro.agregar('FIN', descripcion='Todos los hilos han finalizado')
        hilos = [self.generador, self.semaforo] + self.vehiculos
        errores = self.errores + [h.error for h in [self.semaforo] + self.vehiculos if h.error]
        self.resumen = calcular(self.registro.eventos(), self.config, time.monotonic()-self.inicio, hilos, errores)
        if mostrar:
            mostrar(self.cruce.estado())
        return self.resumen

    def exportar(self, carpeta):
        if self.resumen is None:
            raise RuntimeError('Primero ejecute la simulación')
        return exportar(self.registro.eventos(), self.resumen, carpeta)
