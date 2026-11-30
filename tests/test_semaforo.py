import unittest
from semaforo import Semaforo
from tests.apoyo import crear_cruce, esperar, unir
from config import ACCESOS


class PruebasSemaforo(unittest.TestCase):
    def test_rotacion_y_fases(self):
        cruce = crear_cruce(duracion=2)
        semaforo = Semaforo(cruce)
        semaforo.start()
        try:
            esperar(lambda: len([e for e in cruce.registro.eventos() if e.get('fase') == 'VERDE']) >= 5)
        finally:
            cruce.cerrar('Fin de prueba')
            unir(semaforo)
        fases = [e for e in cruce.registro.eventos() if e['tipo'] == 'FASE']
        verdes = [e['acceso'] for e in fases if e['fase'] == 'VERDE']
        self.assertEqual(verdes[:5], list(ACCESOS) + ['Norte'])
        self.assertEqual([e['fase'] for e in fases[:12]], ['VERDE', 'AMARILLO', 'ROJO'] * 4)
        self.assertIsNone(semaforo.error)

    def test_interrupcion_despierta_semaforo(self):
        cruce = crear_cruce(verde=100)
        semaforo = Semaforo(cruce)
        semaforo.start()
        cruce.cerrar('Interrupción')
        unir(semaforo, .5)
