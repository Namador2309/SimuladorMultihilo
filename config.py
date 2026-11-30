"""Parámetros y patrones reproducibles de entrada."""
from dataclasses import dataclass, asdict
import math
import random

ACCESOS = ('Norte', 'Sur', 'Este', 'Oeste')


@dataclass(frozen=True)
class Configuracion:
    verde: float = 1.5
    amarillo: float = 0.3
    tasa_llegada: float = 3.0  # Vehículos por segundo, total de la intersección.
    duracion: float = 12.0
    tiempo_cruce: float = 0.4
    capacidad: int = 2
    semilla: int = 250

    def __post_init__(self):
        for nombre in ('verde', 'amarillo', 'tasa_llegada', 'duracion', 'tiempo_cruce'):
            valor = getattr(self, nombre)
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor) or valor <= 0:
                raise ValueError(f'{nombre}: se requiere un número finito mayor que cero')
        if type(self.capacidad) is not int or self.capacidad <= 0:
            raise ValueError('capacidad: se requiere un entero positivo')
        if type(self.semilla) is not int or self.semilla < 0:
            raise ValueError('semilla: se requiere un entero no negativo')

    def diccionario(self):
        return asdict(self)


def llegadas(config):
    """Proceso de Poisson: intervalos exponenciales y origen uniforme."""
    azar = random.Random(config.semilla)
    instante = azar.expovariate(config.tasa_llegada)
    while instante < config.duracion:
        yield instante, azar.choice(ACCESOS)
        instante += azar.expovariate(config.tasa_llegada)


def escenario(nombre):
    tasa, verde = {'reducido': (1.0, 2.0), 'normal': (3.0, 1.5), 'elevado': (20.0, 1.0)}[nombre]
    return Configuracion(tasa_llegada=tasa, verde=verde)
