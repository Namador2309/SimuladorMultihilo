import unittest
import time
from vehiculo import Vehiculo
from tests.apoyo import crear_cruce, esperar, unir


class PruebasCruce(unittest.TestCase):
    def setUp(self):
        self.cruce = crear_cruce(duracion=3, tiempo_cruce=.07)
        self.hilos = []

    def tearDown(self):
        self.cruce.cerrar('Fin de prueba')
        for h in self.hilos:
            unir(h)

    def vehiculo(self, ident, acceso='Norte', iniciar=True):
        v = Vehiculo(ident, acceso, self.cruce)
        self.assertTrue(self.cruce.registrar(v))
        if iniciar:
            v.start()
            self.hilos.append(v)
        return v

    def entradas(self):
        return [e for e in self.cruce.registro.eventos() if e['tipo'] == 'ENTRADA']

    def test_rojo_y_amarillo_prohiben_entrada(self):
        self.vehiculo(1)
        esperar(lambda: any(e['tipo'] == 'ESPERA' for e in self.cruce.registro.eventos()))
        self.assertEqual(self.entradas(), [])
        self.cruce.cambiar('Norte', 'AMARILLO')
        time.sleep(.03)
        self.assertEqual(self.entradas(), [])
        self.cruce.cambiar('Norte', 'VERDE')
        esperar(lambda: len(self.entradas()) == 1)

    def test_fifo_aunque_los_hilos_inicien_al_reves(self):
        vehiculos = [self.vehiculo(i, iniciar=False) for i in range(8)]
        self.cruce.cambiar('Norte', 'VERDE')
        for v in reversed(vehiculos):
            v.start()
            self.hilos.append(v)
        for v in vehiculos:
            unir(v)
        self.assertEqual([e['vehiculo'] for e in self.entradas()], list(range(8)))
        self.assertLessEqual(max(e['ocupacion'] for e in self.entradas()), 2)

    def test_acceso_incompatible_espera(self):
        self.cruce.cambiar('Norte', 'VERDE')
        self.vehiculo(1, 'Sur')
        self.vehiculo(2, 'Norte')
        esperar(lambda: len(self.entradas()) == 1)
        self.assertEqual(self.entradas()[0]['acceso'], 'Norte')

    def test_no_cambia_verde_hasta_despejar(self):
        self.cruce.cambiar('Norte', 'VERDE')
        self.vehiculo(1)
        esperar(lambda: bool(self.cruce.estado()['dentro']))
        self.cruce.cambiar('Norte', 'ROJO')
        with self.assertRaises(RuntimeError):
            self.cruce.cambiar('Sur', 'VERDE')
        self.assertTrue(self.cruce.despejar())
        self.assertTrue(self.cruce.cambiar('Sur', 'VERDE'))

    def test_cierre_permite_salir_y_cancela_pendiente(self):
        self.cruce.cambiar('Norte', 'VERDE')
        v = self.vehiculo(1)
        self.vehiculo(2, 'Sur')
        esperar(lambda: bool(self.cruce.estado()['dentro']))
        self.cruce.cerrar('Prueba')
        unir(v)
        for h in self.hilos:
            unir(h)
        tipos = [(e['tipo'], e['vehiculo']) for e in self.cruce.registro.eventos()]
        self.assertIn(('SALIDA', 1), tipos)
        self.assertIn(('NO_ATENDIDO', 2), tipos)
        self.assertFalse(self.cruce.registrar(Vehiculo(3, 'Norte', self.cruce)))

    def test_plazo_impide_entrada_sin_cierre_explicito(self):
        self.cruce.limite = time.monotonic() + .025
        v = self.vehiculo(1)
        unir(v)
        self.assertFalse(self.entradas())
        self.assertTrue(any(e['tipo'] == 'NO_ATENDIDO' for e in self.cruce.registro.eventos()))
