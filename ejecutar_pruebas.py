"""Ejecuta unittest en un proceso con un límite global contra bloqueos."""
import subprocess
import sys
from pathlib import Path

if __name__ == '__main__':
    try:
        resultado = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
            cwd=Path(__file__).resolve().parent, timeout=45)
        raise SystemExit(resultado.returncode)
    except subprocess.TimeoutExpired:
        print('ERROR: las pruebas excedieron el límite de 45 segundos.', file=sys.stderr)
        raise SystemExit(1)
