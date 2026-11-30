"""Auditoría independiente de las transiciones observadas en la bitácora."""
from collections import deque
from config import ACCESOS


def calcular(eventos, config, duracion, hilos, errores):
    colas = {a: deque() for a in ACCESOS}
    dentro = {}
    por_acceso = dict.fromkeys(ACCESOS, 0)
    generados, salidas, pendientes = set(), set(), set()
    esperas, verdes, violaciones = [], [], []
    fase, acceso, maximo, cerrado = 'ROJO', None, 0, False
    for i, e in enumerate(eventos):
        tipo, ident, origen = e['tipo'], e['vehiculo'], e['acceso']
        if e['secuencia'] != i + 1 or (i and e['tiempo'] < eventos[i-1]['tiempo']):
            violaciones.append('Registro fuera de orden')
        if tipo == 'FASE':
            fase, acceso = e['fase'], origen
            if fase == 'VERDE':
                if dentro:
                    violaciones.append('Verde antes de despeje')
                if origen != ACCESOS[len(verdes) % 4]:
                    violaciones.append('Rotación incorrecta')
                verdes.append(origen)
        elif tipo == 'CIERRE':
            cerrado = True
        elif tipo == 'LLEGADA':
            if ident in generados:
                violaciones.append('Identificador duplicado')
            generados.add(ident)
            colas[origen].append(ident)
        elif tipo == 'ENTRADA':
            if cerrado or e['tiempo'] >= config.duracion or fase != 'VERDE' or acceso != origen:
                violaciones.append('Entrada fuera de verde o plazo')
            if not colas[origen] or colas[origen].popleft() != ident:
                violaciones.append('Violación FIFO')
            if any(a != origen for a in dentro.values()):
                violaciones.append('Accesos incompatibles simultáneos')
            dentro[ident] = origen
            maximo = max(maximo, len(dentro))
            if len(dentro) > config.capacidad:
                violaciones.append('Capacidad excedida')
            if e['ocupacion'] != len(dentro):
                violaciones.append('Ocupación inconsistente')
            esperas.append(e['espera'])
        elif tipo == 'SALIDA':
            if ident not in dentro or ident in salidas:
                violaciones.append('Salida inconsistente')
            dentro.pop(ident, None)
            salidas.add(ident)
            por_acceso[origen] += 1
        elif tipo == 'NO_ATENDIDO':
            if ident in pendientes or ident not in colas[origen]:
                violaciones.append('Pendiente inconsistente')
            else:
                colas[origen].remove(ident)
            pendientes.add(ident)
    if dentro or any(colas.values()) or salidas & pendientes or generados != salidas | pendientes:
        violaciones.append('Balance final inconsistente')
    return dict(configuracion=config.diccionario(), generados=len(generados), atendidos=len(salidas),
        no_atendidos=len(pendientes), atendidos_por_acceso=por_acceso,
        espera_promedio=sum(esperas)/len(esperas) if esperas else 0,
        espera_maxima=max(esperas, default=0), ocupacion_maxima=maximo,
        violaciones_seguridad=len(violaciones), detalle_violaciones=violaciones,
        ciclos_completos=len(verdes)//4, secuencia_verdes=verdes,
        duracion_efectiva=duracion, hilos_finalizados=all(not h.is_alive() for h in hilos),
        hilos_creados=len(hilos), errores_hilos=errores)
