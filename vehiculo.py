import threading
import time


class Vehiculo(threading.Thread):
    def __init__(self, identificador, acceso, cruce):
        super().__init__(name=f'Vehiculo-{identificador}')
        self.identificador = identificador
        self.acceso = acceso
        self.cruce = cruce
        self.llegada = None
        self.error = None

    def run(self):
        try:
            if self.cruce.entrar(self):
                try:
                    # El cierre no interrumpe a quienes ya ingresaron.
                    time.sleep(self.cruce.config.tiempo_cruce)
                finally:
                    self.cruce.salir(self)
        except Exception as error:
            self.error = repr(error)
            self.cruce.cerrar('Error en un vehículo')
