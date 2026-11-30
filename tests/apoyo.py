import threading
import time
from config import Configuracion
from cruce import Cruce
from registro import Registro


def configuracion(**cambios):
    return Configuracion(**{**dict(verde=.08, amarillo=.02, tasa_llegada=80,
        duracion=.65, tiempo_cruce=.025, capacidad=2, semilla=250), **cambios})


def crear_cruce(**cambios):
    inicio = time.monotonic()
    config = configuracion(**cambios)
    registro = Registro(inicio)
    return Cruce(config, registro, inicio)


def esperar(predicado, limite=1):
    fin = time.monotonic() + limite
    while time.monotonic() < fin:
        if predicado():
            return
        time.sleep(.002)
    raise AssertionError('Se agotó el límite de espera')


def unir(hilo, limite=2):
    hilo.join(limite)
    if hilo.is_alive():
        raise AssertionError(f'Hilo no finalizado: {hilo.name}')
