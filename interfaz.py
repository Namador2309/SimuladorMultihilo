"""Presentación centralizada; los trabajadores nunca imprimen."""
import os
import sys
import json
from dataclasses import fields
from config import Configuracion, ACCESOS


def habilitar_ansi():
    if not sys.stdout.isatty() or os.environ.get('NO_COLOR') is not None:
        return False
    if os.name == 'nt':
        try:
            import ctypes
            modo = ctypes.c_ulong()
            kernel = ctypes.windll.kernel32
            handle = kernel.GetStdHandle(-11)
            return bool(kernel.GetConsoleMode(handle, ctypes.byref(modo)) and
                        kernel.SetConsoleMode(handle, modo.value | 4))
        except (AttributeError, OSError):
            return False
    return True


class Interfaz:
    def __init__(self, sin_color=False):
        self.ansi = not sin_color and habilitar_ansi()

    def color(self, texto, codigo):
        return f'\033[{codigo}m{texto}\033[0m' if self.ansi else texto

    def encabezado(self):
        print(self.color('=' * 70, '36'))
        print(self.color('                    TRAFFIC SIMULATOR v1.0', '1;36'))
        print('             Concurrent Traffic Simulation | SC-250')
        print(self.color('=' * 70, '36'))

    def dashboard(self, estado):
        if self.ansi:
            print('\033[2J\033[H', end='')
        self.encabezado()
        colas = estado['colas']
        def luz(acceso):
            fase = estado['fase'] if estado['acceso'] == acceso else 'ROJO'
            return self.color(f'{acceso}: {fase} | cola {colas[acceso]}',
                              {'VERDE': '32', 'AMARILLO': '33', 'ROJO': '31'}[fase])
        print(f"Tiempo: {estado['transcurrido']:6.1f}s   Generados: {estado['generados']:4}   Atendidos: {estado['atendidos']:4}")
        print('\n                     ' + luz('Norte'))
        print('                           |  v  |')
        print(luz('Oeste') + ' --> [ CRUCE ] <-- ' + luz('Este'))
        print('                           |  ^  |')
        print('                     ' + luz('Sur'))
        ocupacion = len(estado['dentro'])
        print(f'\nOcupación: {ocupacion}  ' + '#' * ocupacion)
        print('Dentro: ' + (', '.join(f'{v}:{a}' for v, a in estado['dentro'].items()) or 'vacío'))
        print('-' * 70 + '\nEVENTOS RECIENTES')
        for e in estado['eventos']:
            print(f"{e['tiempo']:7.2f}s | {e['tipo']:12} | {str(e['vehiculo'] or '-'):4} | {e['acceso']:5} | {e['descripcion']}")
        print('-' * 70)

    def resumen(self, resultado):
        print('\nESTADÍSTICAS FINALES')
        print(json.dumps(resultado, ensure_ascii=False, indent=2))

    def configurar(self):
        valores = Configuracion().diccionario()
        etiquetas = dict(verde='Verde (segundos)', amarillo='Amarillo (segundos)',
            tasa_llegada='Llegadas (vehículos/segundo)', duracion='Duración (segundos)',
            tiempo_cruce='Tiempo de cruce (segundos)', capacidad='Capacidad simultánea', semilla='Semilla')
        for campo in fields(Configuracion):
            while True:
                texto = input(f'{etiquetas[campo.name]} [{valores[campo.name]}]: ').strip()
                if not texto:
                    break
                try:
                    valor = (int if campo.name in ('capacidad', 'semilla') else float)(texto)
                    candidato = {**valores, campo.name: valor}
                    Configuracion(**candidato)
                    valores = candidato
                    break
                except (ValueError, OverflowError) as error:
                    print(f'Entrada inválida: {error}')
        return Configuracion(**valores)

    def menu(self):
        self.encabezado()
        print('\n[1] Iniciar simulación rápida\n[2] Configurar simulación personalizada')
        print('[3] Simular tráfico elevado\n[4] Simular tráfico reducido')
        print('[5] Consultar últimos resultados\n[6] Exportar resultados')
        print('[7] Información del proyecto\n[0] Salir\n')
        return input('Seleccione una opción: ').strip()


INFORMACION = '''Universidad Fidélitas | SC-250 Paradigmas de Programación
Profesor: Marco Ugarte Ulate
Integrantes: Josué Mora Salas; Walter Rojas Gonzalez;
Erick Marin Monge; Nathalie Amador Fernández.
Modelo educativo de cuatro accesos con programación orientada a objetos y concurrente.'''
