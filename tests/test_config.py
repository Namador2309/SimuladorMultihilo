import unittest
from config import Configuracion, llegadas


class PruebasConfiguracion(unittest.TestCase):
    def test_predeterminados(self):
        self.assertEqual(Configuracion().capacidad, 2)

    def test_numeros_invalidos(self):
        for campo in ('verde', 'amarillo', 'tasa_llegada', 'duracion', 'tiempo_cruce'):
            for valor in (0, -1, float('nan'), float('inf'), -float('inf'), 'abc', None, True):
                with self.subTest(campo=campo, valor=valor), self.assertRaises(ValueError):
                    Configuracion(**{campo: valor})

    def test_enteros(self):
        for campo in ('capacidad', 'semilla'):
            for valor in (-1, 1.2, True, '4', None):
                with self.subTest(campo=campo, valor=valor), self.assertRaises(ValueError):
                    Configuracion(**{campo: valor})
        with self.assertRaises(ValueError):
            Configuracion(capacidad=0)
        self.assertEqual(Configuracion(semilla=0).semilla, 0)

    def test_patrones_reproducibles(self):
        a = list(llegadas(Configuracion()))
        self.assertEqual(a, list(llegadas(Configuracion())))
        self.assertNotEqual(a, list(llegadas(Configuracion(semilla=1))))
        self.assertTrue(all(0 < t < 12 for t, _ in a))
