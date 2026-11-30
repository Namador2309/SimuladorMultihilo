"""Punto de entrada: menú interactivo o ejecución reproducible por argumentos."""
import argparse
from pathlib import Path
from config import Configuracion, escenario
from interfaz import Interfaz, INFORMACION
from simulacion import Simulacion

BASE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description='Simulador concurrente de tráfico SC-250')
    parser.add_argument('--escenario', choices=['reducido', 'normal', 'elevado'])
    parser.add_argument('--sin-color', action='store_true')
    parser.add_argument('--silencioso', action='store_true', help='Oculta el dashboard, conserva el resumen')
    parser.add_argument('--exportar', action='store_true')
    for nombre in ('verde', 'amarillo', 'tasa-llegada', 'duracion', 'tiempo-cruce'):
        parser.add_argument('--' + nombre, type=float)
    parser.add_argument('--capacidad', type=int)
    parser.add_argument('--semilla', type=int)
    args = parser.parse_args()
    ui = Interfaz(args.sin_color)

    def ejecutar(config):
        sim = Simulacion(config)
        ui.resumen(sim.ejecutar(None if args.silencioso else ui.dashboard))
        if args.exportar:
            print('Archivos:', *sim.exportar(BASE / 'resultados'), sep='\n')
        return sim

    parametros = {n: getattr(args, n) for n in Configuracion().diccionario() if getattr(args, n) is not None}
    if args.escenario or parametros:
        try:
            ejecutar(Configuracion(**{**escenario(args.escenario or 'normal').diccionario(), **parametros}))
        except ValueError as error:
            parser.error(str(error))
        return
    ultimo = None
    while True:
        try:
            opcion = ui.menu()
            if opcion == '0':
                return
            if opcion in ('1', '2', '3', '4'):
                config = ui.configurar() if opcion == '2' else escenario({'1': 'normal', '3': 'elevado', '4': 'reducido'}[opcion])
                ultimo = ejecutar(config)
            elif opcion == '5':
                ui.resumen(ultimo.resumen) if ultimo else print('Todavía no hay resultados en esta sesión.')
            elif opcion == '6':
                print(*ultimo.exportar(BASE / 'resultados'), sep='\n') if ultimo else print('Primero ejecute una simulación.')
            elif opcion == '7':
                print(INFORMACION)
            else:
                print('Opción inválida.')
        except KeyboardInterrupt:
            print('\nOperación cancelada; regreso al menú.')
        except EOFError:
            return


if __name__ == '__main__':
    main()
