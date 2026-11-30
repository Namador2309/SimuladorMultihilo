import csv
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from estadisticas import calcular
from simulacion import Simulacion
from tests.apoyo import configuracion


class PruebasSimulacion(unittest.TestCase):
    def comprobar(self, sim, resumen):
        self.assertEqual(resumen['generados'], resumen['atendidos'] + resumen['no_atendidos'])
        self.assertTrue(resumen['hilos_finalizados'])
        self.assertFalse(resumen['errores_hilos'])
        self.assertEqual(resumen['detalle_violaciones'], [])
        self.assertEqual(sum(resumen['atendidos_por_acceso'].values()), resumen['atendidos'])
        self.assertLessEqual(resumen['ocupacion_maxima'], sim.config.capacidad)
        eventos = sim.registro.eventos()
        self.assertEqual(eventos[-1]['tipo'], 'FIN')
        entradas = [e for e in eventos if e['tipo'] == 'ENTRADA']
        self.assertEqual(len(entradas), resumen['atendidos'])
        if entradas:
            self.assertAlmostEqual(sum(e['espera'] for e in entradas)/len(entradas), resumen['espera_promedio'])
        ids = [e['vehiculo'] for e in eventos if e['tipo'] == 'LLEGADA']
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(any(h.name.startswith(('Vehiculo-', 'Semaforo', 'Generador')) for h in threading.enumerate()))

    def test_simulacion_completa(self):
        sim = Simulacion(configuracion())
        resumen = sim.ejecutar()
        self.comprobar(sim, resumen)
        self.assertGreater(resumen['generados'], 10)
        self.assertGreaterEqual(resumen['ciclos_completos'], 1)

    def test_trafico_elevado(self):
        sim = Simulacion(configuracion(tasa_llegada=250, capacidad=1))
        resumen = sim.ejecutar()
        self.comprobar(sim, resumen)
        self.assertGreater(resumen['no_atendidos'], 0)

    def test_interrupcion_externa(self):
        sim = Simulacion(configuracion(duracion=10))
        temporizador = threading.Timer(.15, sim.detener)
        temporizador.start()
        try:
            resumen = sim.ejecutar()
        finally:
            temporizador.join(1)
        self.comprobar(sim, resumen)
        self.assertLess(resumen['duracion_efectiva'], 1)

    def test_ctrl_c(self):
        sim = Simulacion(configuracion(duracion=10))
        def mostrar(estado):
            if estado['transcurrido'] > .05 and not sim.cruce.finalizado:
                raise KeyboardInterrupt
        resumen = sim.ejecutar(mostrar)
        self.comprobar(sim, resumen)
        self.assertLess(resumen['duracion_efectiva'], 1)

    def test_exportacion_sin_sobrescritura(self):
        sim = Simulacion(configuracion(duracion=.15))
        resumen = sim.ejecutar()
        with tempfile.TemporaryDirectory() as carpeta:
            csv1, json1 = sim.exportar(carpeta)
            csv2, json2 = sim.exportar(carpeta)
            self.assertNotEqual(csv1, csv2)
            with csv1.open(encoding='utf-8-sig', newline='') as archivo:
                filas = list(csv.DictReader(archivo))
            self.assertEqual(len(filas), len(sim.registro.eventos()))
            self.assertEqual(json.loads(json1.read_text(encoding='utf-8')), resumen)
            self.assertEqual(len(list(Path(carpeta).iterdir())), 4)

    def test_auditoria_detecta_infraccion_inyectada(self):
        sim = Simulacion(configuracion(duracion=.2, tasa_llegada=200))
        sim.ejecutar()
        eventos = sim.registro.eventos()
        entrada = next(e for e in eventos if e['tipo'] == 'ENTRADA')
        entrada['ocupacion'] = 999
        resultado = calcular(eventos, sim.config, .2, [], [])
        self.assertIn('Ocupación inconsistente', resultado['detalle_violaciones'])

    def test_instancia_no_reutilizable(self):
        sim = Simulacion(configuracion(duracion=.03))
        sim.ejecutar()
        with self.assertRaises(RuntimeError):
            sim.ejecutar()

    def test_repeticiones_semillas_y_capacidad(self):
        for semilla in range(3):
            with self.subTest(semilla=semilla):
                sim = Simulacion(configuracion(duracion=.25, semilla=semilla, capacidad=semilla+1))
                self.comprobar(sim, sim.ejecutar())
