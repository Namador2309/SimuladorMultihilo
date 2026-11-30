"""Bitácora ordenada y exportación sin sobrescrituras."""
import csv
import json
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path


class Registro:
    def __init__(self, inicio):
        self.inicio = inicio
        self._lock = threading.Lock()
        self._eventos = []

    def agregar(self, tipo, acceso='', vehiculo=None, descripcion='', **datos):
        with self._lock:
            self._eventos.append(dict(secuencia=len(self._eventos) + 1,
                tiempo=time.monotonic() - self.inicio, vehiculo=vehiculo,
                acceso=acceso, tipo=tipo, descripcion=descripcion, **datos))

    def eventos(self):
        with self._lock:
            return [dict(e) for e in self._eventos]


def exportar(eventos, resumen, carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '_' + uuid.uuid4().hex[:8]
    ruta_csv = carpeta / (nombre + '.csv')
    ruta_json = carpeta / (nombre + '.json')
    campos = ['secuencia', 'tiempo', 'vehiculo', 'acceso', 'tipo', 'descripcion', 'fase', 'ocupacion', 'espera']
    with ruta_csv.open('x', newline='', encoding='utf-8-sig') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(eventos)
    with ruta_json.open('x', encoding='utf-8') as archivo:
        json.dump(resumen, archivo, ensure_ascii=False, indent=2)
    return ruta_csv, ruta_json
