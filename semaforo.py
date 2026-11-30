import threading
from config import ACCESOS


class Semaforo(threading.Thread):
    def __init__(self, cruce):
        super().__init__(name='Semaforo')
        self.cruce = cruce
        self.error = None

    def run(self):
        try:
            while not self.cruce.detener.is_set():
                for acceso in ACCESOS:
                    if not self.cruce.cambiar(acceso, 'VERDE'):
                        return
                    if self.cruce.detener.wait(self.cruce.config.verde):
                        return
                    if not self.cruce.cambiar(acceso, 'AMARILLO'):
                        return
                    if self.cruce.detener.wait(self.cruce.config.amarillo):
                        return
                    if not self.cruce.cambiar(acceso, 'ROJO') or not self.cruce.despejar():
                        return
        except Exception as error:
            self.error = repr(error)
            self.cruce.cerrar('Error en el semáforo')
