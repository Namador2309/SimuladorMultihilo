# Contraste con el avance 1 original

Documento revisado: avance 1 paradigmas.pdf, nueve páginas, proporcionado después de la implementación inicial. Se leyó el contenido completo y se inspeccionaron visualmente los diagramas de las páginas 5 y 6. El PDF original no se modificó.

## Correspondencia con el proyecto

| Elemento del avance | Páginas | Correspondencia |
|---|---|---|
| Alcance: cuatro accesos, consola, sin base de datos ni interfaz gráfica | 1 | Se conserva |
| RF-01 a RF-13 | 1–3 | Cubiertos por los módulos y pruebas de la matriz de requerimientos |
| RNF-01: Python 3 y consola | 4 | Biblioteca estándar, ejecución comprobada en Windows |
| RNF-02: semilla configurable | 4 | Se reproduce el patrón planificado de llegadas; los tiempos reales de los hilos pueden variar |
| RNF-03: Vehiculo, Semaforo, Cruce y Simulacion | 4–5 | Se conservan las cuatro clases y sus responsabilidades principales |
| Verde → amarillo → rojo/despeje; Norte → Sur → Este → Oeste | 5, 7 | Implementado; nadie nuevo entra en amarillo y se espera el despeje antes del siguiente verde |
| FIFO, verde y capacidad como condiciones de ingreso | 6–7 | Comprobadas conjuntamente bajo la Condition del cruce |
| Generador en su propio hilo | 8 | Implementado con un Thread coordinado por Simulacion |
| Bandera de cierre, notify_all y join | 7–8 | finalizado y Event, notificación a las colas y join de todos los trabajadores |

## Diferencias de implementación que deben explicarse en el siguiente avance

1. **Locks.** La página 4 propone «Un solo lock y ningún lock dentro de otro». El código conserva un único lock para el estado del cruce, pero añade otro para Registro. Las transiciones adquieren Cruce → Registro; Registro nunca adquiere Cruce. Esta es una desviación del diseño literal, con un orden fijo para evitar espera circular entre ambos. Conviene actualizar la explicación del diseño en el siguiente avance; no afirmar que el programa utiliza literalmente un solo lock en total.
2. **Nombres del diagrama.** Simulacion.iniciar() corresponde a ejecutar(); dar_verde() y cerrar_paso() se agrupan en Cruce.cambiar(); esperar_despeje() corresponde a despejar(); esperar_turno() a entrar(). La bandera se_acabo corresponde a finalizado, complementada por un Event. La ocupación se obtiene del tamaño del diccionario dentro. Son cambios de representación y nombres, no eliminación de responsabilidades.
3. **Registro y presentación.** El diagrama ubica registrar_evento() y mostrar_estadisticas() en Simulacion. La implementación delega esas tareas a Registro, estadisticas.py e Interfaz para separar responsabilidades. Simulacion mantiene la coordinación.
4. **Inscripción en las colas.** El pseudocódigo agrega el vehículo a la cola antes de su bloque CON lock. La implementación protege también esa operación y la realiza antes de iniciar el hilo del vehículo, preservando el orden de llegada ante distintas planificaciones.
5. **Reproducibilidad.** La frase «resultados reproducibles» de RNF-02 se concreta como entradas aleatorias reproducibles. No se garantiza identidad de las marcas de tiempo, esperas o cantidad atendida al límite del plazo.
6. **Equidad.** El objetivo dice que ningún acceso quede sin atender; RF-10 precisa que todos reciben verde en cada ciclo. El programa garantiza la rotación, no que todo vehículo alcance a cruzar antes de un cierre finito. En el escenario reducido se atendieron cero vehículos de Oeste, aunque recibió verde: ese total por sí solo no demuestra inanición. El resumen debe interpretarse junto con llegadas y fases del CSV.
7. **Despeje.** RF-03 dice que la fase siguiente inicia con el cruce vacío; el diagrama y el pseudocódigo aclaran que se refiere al siguiente acceso habilitado. Los ocupantes sí pueden terminar durante amarillo y rojo. Esta es la interpretación aplicada.
8. **Ampliaciones solicitadas posteriormente.** Menú, colores, JSON, conteo de no atendidos, auditoría, pruebas automatizadas y evidencias amplían el diseño inicial dentro del alcance de consola. La semilla cero es válida según el enunciado de implementación; la restricción de valores positivos se aplica a tiempos, tasa y capacidad.

## Información académica

Las páginas 8 y 9 contienen referencias a Jira, roles y una retrospectiva del Sprint 1. Se consideran antecedentes documentados por el equipo. No se verificó el tablero ni se ejecutaron acciones en Jira; las propuestas de seguimiento del documento no constituyen instrucciones para realizarlas ahora. Tampoco se deducen reuniones, aportes individuales ni actividades posteriores.

## Resultado de la revisión

La implementación mantiene el alcance funcional y la arquitectura principal del avance 1. Deben explicarse las diferencias anteriores al actualizar diagramas y redactar el siguiente avance, especialmente el segundo lock y el significado de reproducibilidad. No se modificó el código ni se volvieron a ejecutar pruebas por esta revisión documental; los informes existentes conservan sus mediciones originales.

Siguen sin revisarse Proyecto_Final_Calendario_SC250 (1).pdf y SC-250 Paradigmas de programación_IIC_2024.pdf. La comparación con el avance 1 no sustituye comprobar esos documentos de evaluación.


Actualización documental de la gestión Jira: los tres PDF originales ya fueron revisados. Las menciones anteriores a documentos ausentes corresponden al estado de esa revisión inicial. Véase verificacion_academica.md para el contraste completo, las fechas relativas confirmadas por Erick y los pendientes reales.
