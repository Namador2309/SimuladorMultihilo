import subprocess
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


class PruebasInterfaz(unittest.TestCase):
    def ejecutar(self, *args, entrada=''):
        return subprocess.run([sys.executable, 'main.py', *args], cwd=BASE,
            input=entrada, capture_output=True, text=True, timeout=5)

    def test_menu_info_y_salida_sin_color(self):
        resultado = self.ejecutar('--sin-color', entrada='7\n0\n')
        self.assertEqual(resultado.returncode, 0)
        self.assertIn('TRAFFIC SIMULATOR', resultado.stdout)
        self.assertIn('SC-250', resultado.stdout)
        self.assertNotIn('\x1b', resultado.stdout)

    def test_cli_rechaza_no_finitos(self):
        resultado = self.ejecutar('--duracion', 'nan')
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn('finito', resultado.stderr)

    def test_dashboard_y_resumen(self):
        resultado = self.ejecutar('--duracion', '.1', '--sin-color')
        self.assertEqual(resultado.returncode, 0)
        self.assertIn('EVENTOS RECIENTES', resultado.stdout)
        self.assertIn('hilos_finalizados', resultado.stdout)
