"""Repite las pruebas y tres escenarios; guarda exclusivamente resultados reales."""
from datetime import datetime
from pathlib import Path
import json
import platform
import subprocess
import sys
from config import escenario
from simulacion import Simulacion

BASE = Path(__file__).resolve().parent


def main():
    carpeta = BASE / 'evidencias'
    carpeta.mkdir(exist_ok=True)
    fecha = datetime.now().astimezone().isoformat(timespec='seconds')
    prueba = subprocess.run([sys.executable, 'ejecutar_pruebas.py'], cwd=BASE,
        capture_output=True, text=True, timeout=50)
    salida = prueba.stdout + prueba.stderr
    (carpeta / 'resultados_pruebas.md').write_text(
        f'# Resultados reales de las pruebas\n\nFecha del equipo: {fecha}\n\n'
        f'Python: {platform.python_version()} | Sistema: {platform.system()}\n\n'
        f'Comando: `python ejecutar_pruebas.py`\n\nCódigo de salida: {prueba.returncode}\n\n'
        f'```text\n{salida}\n```\n\n'
        'Las pruebas incluyen Ctrl+C mediante KeyboardInterrupt y cierre externo con Event. '
        'La pulsación física de Ctrl+C y el color ANSI deben comprobarse en la terminal de la exposición.\n', encoding='utf-8')
    if prueba.returncode:
        print(salida)
        raise SystemExit(prueba.returncode)
    filas = []
    res = {}
    for nombre in ('reducido', 'normal', 'elevado'):
        sim = Simulacion(escenario(nombre))
        r = sim.ejecutar()
        rutas = sim.exportar(BASE / 'resultados')
        res[nombre] = dict(resumen=r, archivos=[p.name for p in rutas])
        assert r['generados'] == r['atendidos'] + r['no_atendidos'], r
        assert r['hilos_finalizados'] and not r['errores_hilos'], r
        assert not r['violaciones_seguridad'], r
        filas.append(f"| {nombre} | {r['generados']} | {r['atendidos']} | {r['no_atendidos']} | "
                     f"{r['espera_promedio']:.3f} | {r['espera_maxima']:.3f} | {r['ocupacion_maxima']} | "
                     f"{r['violaciones_seguridad']} | {r['duracion_efectiva']:.3f} | {r['ciclos_completos']} |")
        print(nombre, json.dumps(r, ensure_ascii=False), flush=True)
    (carpeta / 'escenarios.json').write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding='utf-8')
    contenido = '# Comparación de escenarios reales\n\n' + f'Fecha del equipo: {fecha}\n\n'
    contenido += '| Escenario | Generados | Atendidos | No atendidos | Espera media (s) | Espera máxima (s) | Ocupación máxima | Violaciones | Duración efectiva (s) | Ciclos completos |\n'
    contenido += '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n' + '\n'.join(filas)
    contenido += '\n\nParámetros y rutas de las ejecuciones:\n\n'
    for nombre, datos in res.items():
        contenido += f"- **{nombre}**: `{json.dumps(datos['resumen']['configuracion'], ensure_ascii=False)}`. "
        contenido += ', '.join(f'[{n}](../resultados/{n})' for n in datos['archivos']) + '.\n'
    contenido += ('\nEn las tres ejecuciones se comprobó el balance generado = atendido + no atendido, '
                  'la finalización de los hilos y la ausencia de infracciones en la auditoría. '
                  'Los pendientes al cierre reflejan una ventana de servicio finita; por sí solos no prueban inanición. '
                  'La rotación y la finalización se verifican por separado. Un ciclo completo significa cuatro verdes '
                  'iniciados en orden; el último verde puede terminar por el cierre. '
                  'Estas mediciones son una muestra, no una demostración estadística de rendimiento.\n')
    (carpeta / 'comparacion_escenarios.md').write_text(contenido, encoding='utf-8')


if __name__ == '__main__':
    main()
