"""Interfaz web del simulador. Solo biblioteca estándar.

Uso:  python web.py            -> abre http://localhost:8000
      python web.py --puerto 9000 --sin-navegador
"""
import argparse
import json
import threading
import webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

from config import Configuracion, escenario
from simulacion import Simulacion

CARPETA = Path(__file__).resolve().parent
PAGINA = CARPETA / 'web' / 'index.html'


class Control:
    """Mantiene la simulación activa; el servidor web solo la observa."""

    def __init__(self):
        self._lock = threading.Lock()
        self.sim = None
        self.hilo = None

    def corriendo(self):
        return self.hilo is not None and self.hilo.is_alive()

    def iniciar(self, datos):
        with self._lock:
            if self.corriendo():
                raise ValueError('Ya hay una simulación en curso')
            base = escenario(datos['escenario']) if datos.get('escenario') else Configuracion()
            valores = base.diccionario()
            for campo in valores:
                if campo in datos and datos[campo] not in (None, ''):
                    tipo = int if campo in ('capacidad', 'semilla') else float
                    valores[campo] = tipo(datos[campo])
            config = Configuracion(**valores)  # Valida igual que la consola.
            self.sim = Simulacion(config)
            self.hilo = threading.Thread(target=self.sim.ejecutar, name='SimulacionWeb')
            self.hilo.start()
            return config.diccionario()

    def detener(self):
        if self.corriendo():
            self.sim.detener()

    def estado(self):
        if self.sim is None:
            return {'activo': False, 'config': Configuracion().diccionario()}
        datos = self.sim.cruce.estado()  # Instantánea protegida por el monitor.
        datos['dentro'] = list(datos['dentro'].values())
        datos['activo'] = self.corriendo()
        datos['config'] = self.sim.config.diccionario()
        datos['resumen'] = None if self.corriendo() else self.sim.resumen
        return datos

    def exportar(self):
        if self.sim is None or self.corriendo() or self.sim.resumen is None:
            raise ValueError('Primero termine una simulación')
        csv, js = self.sim.exportar(CARPETA / 'resultados')
        return {'csv': csv.name, 'json': js.name}


CONTROL = Control()


class Manejador(BaseHTTPRequestHandler):
    def _responder(self, codigo, cuerpo, tipo='application/json; charset=utf-8'):
        datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo, ensure_ascii=False, default=str).encode('utf-8')
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(datos)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path in ('/', '/index.html'):
            self._responder(200, PAGINA.read_bytes(), 'text/html; charset=utf-8')
        elif self.path == '/api/estado':
            self._responder(200, CONTROL.estado())
        else:
            self._responder(404, {'error': 'No encontrado'})

    def do_POST(self):
        largo = int(self.headers.get('Content-Length') or 0)
        try:
            datos = json.loads(self.rfile.read(largo) or b'{}')
            if self.path == '/api/iniciar':
                self._responder(200, {'config': CONTROL.iniciar(datos)})
            elif self.path == '/api/detener':
                CONTROL.detener()
                self._responder(200, {'ok': True})
            elif self.path == '/api/exportar':
                self._responder(200, CONTROL.exportar())
            else:
                self._responder(404, {'error': 'No encontrado'})
        except (ValueError, KeyError, TypeError) as error:
            self._responder(400, {'error': str(error)})

    def log_message(self, *args):
        pass  # Silencia el registro de cada petición en la terminal.


def main():
    parser = argparse.ArgumentParser(description='Interfaz web del simulador de tráfico')
    parser.add_argument('--puerto', type=int, default=8000)
    parser.add_argument('--sin-navegador', action='store_true')
    args = parser.parse_args()
    servidor = ThreadingHTTPServer(('127.0.0.1', args.puerto), Manejador)
    url = f'http://localhost:{args.puerto}'
    print(f'Simulador web en {url}  (Ctrl+C para salir)')
    if not args.sin_navegador:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print('\nCerrando...')
        CONTROL.detener()
        if CONTROL.hilo:
            CONTROL.hilo.join()
    finally:
        servidor.server_close()


if __name__ == '__main__':
    main()
