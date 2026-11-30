# TRAFFIC SIMULATOR v1.0

Simulador de tráfico multi-hilo para SC-250 Paradigmas de Programación, Universidad Fidélitas. Representa una intersección de cuatro accesos: Norte, Sur, Este y Oeste. Cada vehículo y el semáforo funcionan en hilos independientes.

## Objetivos y alcance

Demostrar programación orientada a objetos y concurrente mediante un recurso compartido, colas FIFO, exclusión mutua, comunicación entre hilos, cierre ordenado y medición de resultados. El modelo permite varios vehículos del mismo acceso dentro del cruce, hasta la capacidad configurada. Nunca autoriza simultáneamente accesos diferentes.

Se implementó a partir del texto de requisitos proporcionado. Posteriormente se revisó el PDF original del avance 1, incluidos sus diagramas. El [contraste con el avance 1](evidencias/contraste_avance_1.md) documenta correspondencias y diferencias. Durante la gestión de Jira se revisaron también el calendario y el programa del curso; consulte evidencias/verificacion_academica.md.

## Instalación y ejecución en Windows

Requiere Python 3.10 o posterior; probado con Python 3.12.1. Solo utiliza la biblioteca estándar. No requiere pip, bases de datos, Docker ni servicios externos.

Abra PowerShell o la terminal de Visual Studio Code dentro de esta carpeta:

```powershell
python main.py
```

Si su instalación utiliza el lanzador de Windows, sustituya `python` por `py -3`.

```powershell
python main.py --sin-color
python main.py --escenario normal --exportar
python main.py --escenario elevado --silencioso --exportar
python main.py --duracion 8 --verde 1 --amarillo 0.2 --tasa-llegada 5 --tiempo-cruce 0.3 --capacidad 2 --semilla 42
python main.py --help
```

El menú permite iniciar, configurar, consultar el último resultado de la sesión, exportarlo, consultar los integrantes y salir. Enter conserva el valor predeterminado durante la configuración. Todas las duraciones se expresan en segundos; la tasa es el total esperado de vehículos por segundo para la intersección. La semilla admite cero; la capacidad exige un entero positivo. Las duraciones y la tasa deben ser números finitos positivos.

## Modos

| Modo | Duración | Verde por acceso | Amarillo | Llegadas/s | Cruce | Capacidad | Semilla |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rápido / normal | 12 s | 1.5 s | 0.3 s | 3 | 0.4 s | 2 | 250 |
| Reducido | 12 s | 2 s | 0.3 s | 1 | 0.4 s | 2 | 250 |
| Elevado | 12 s | 1 s | 0.3 s | 20 | 0.4 s | 2 | 250 |

Son escenarios educativos de demanda diferente. Las llegadas siguen intervalos exponenciales (proceso de Poisson) y el acceso se selecciona uniformemente. El rojo de despeje no tiene una duración fija: espera a que salgan todos los ocupantes. Durante el amarillo nadie nuevo ingresa.

## Arquitectura y paradigmas

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Menú y argumentos de consola |
| `config.py` | Configuración validada, escenarios y patrón de llegadas |
| `simulacion.py` | Clase Simulacion: ciclo de vida, generador, cierre y join |
| `cruce.py` | Clase Cruce: monitor, colas, luces y ocupantes |
| `semaforo.py` | Clase Semaforo: hilo de rotación y despeje |
| `vehiculo.py` | Clase Vehiculo: hilo de espera y cruce |
| `registro.py` | Registro cronológico protegido y exportación CSV/JSON |
| `estadisticas.py` | Estadísticas y auditoría de transiciones |
| `interfaz.py` | Dashboard ANSI y alternativa de texto sin colores |
| `tests/` | Pruebas unitarias y de integración |
| `ejecutar_pruebas.py` | Ejecución de pruebas con límite global de 45 segundos |
| `generar_evidencias.py` | Pruebas y escenarios reales con evidencia regenerable |

La orientación a objetos encapsula el estado y las responsabilidades. Vehiculo y Semaforo heredan de Thread. El paradigma concurrente permite que los vehículos esperen y crucen simultáneamente; el control imperativo organiza las fases y las opciones del menú. No se afirma paralelismo de CPU: el interés está en la coordinación y las esperas entre hilos.

## Sincronización y garantías

Cruce contiene un `threading.Lock` y una `threading.Condition` asociada a ese mismo lock. Las operaciones de llegada, cambio de fase, entrada, salida y cierre se ejecutan dentro del monitor. Para entrar se comprueban, conjuntamente, el plazo vigente, el verde del acceso, la primera posición de la cola y la capacidad. La extracción de la cola y la ocupación se actualizan sin liberar el lock entre ambas acciones.

Los vehículos esperan en un bucle con `Condition.wait()`: libera el lock durante la espera y vuelve a comprobar la condición al despertar. `notify_all()` informa sobre entradas, salidas, fases y cierre. No hay sondeo activo de las colas. Un Event interrumpe oportunamente las esperas temporizadas del semáforo y del generador. El único `sleep()` de producción representa el tiempo físico de cruce y se realiza fuera del lock.

El semáforo sigue Norte → Sur → Este → Oeste, con verde → amarillo → rojo/despeje. Su estado se representa mediante un solo acceso y una sola fase, por lo que no existen dos luces verdes independientes. El próximo verde comienza únicamente con el cruce vacío.

Los eventos de transición se agregan bajo el lock del cruce y el registro tiene su propio lock. El orden de adquisición siempre es Cruce → Registro; el registro nunca solicita el lock del cruce. Esto evita inversión de locks y adquisiciones recursivas del lock no reentrante.

Al finalizar la ventana temporal o pulsar Ctrl+C, se cierra el cruce, se detienen las llegadas, se despiertan las colas y se marcan sus vehículos como no atendidos. Quienes ya entraron completan su cruce. Se une primero el generador y después el semáforo y la lista estable de vehículos. No se utilizan hilos daemon para esconder un cierre incompleto. La duración efectiva incluye este despeje final.

La rotación proporciona oportunidades periódicas a todos los accesos y FIFO evita adelantamientos dentro de cada cola. Una ventana finita puede terminar antes de atender a todos, incluso con poco tráfico. Con demanda superior al servicio, la cola puede crecer: eso no equivale a un deadlock. Los errores de sincronización se investigan con la secuencia de verdes, la auditoría, los errores de hilos y las pruebas de finalización.

## Estadísticas, exportación y reproducibilidad

Las métricas se calculan al reconstruir la bitácora: generados, salidas, pendientes, atendidos por acceso, espera media/máxima, ocupación máxima, infracciones, duración y hilos terminados. La espera se mide desde la llegada registrada hasta la entrada, solamente para vehículos atendidos. El valor `violaciones_seguridad` es el número de infracciones detectadas en el modelo, no una medición de accidentes físicos. Se revisan FIFO, capacidad, incompatibilidad, verde, plazo, rotación y balance; una prueba altera deliberadamente un registro para comprobar que la auditoría detecta anomalías.

Los CSV usan UTF-8 con BOM para facilitar su apertura en Excel. JSON incluye los parámetros usados. Se exporta a `resultados/`, junto al código, usando fecha, microsegundos e identificador aleatorio con apertura exclusiva. Cada exportación crea archivos nuevos. La opción 5 consulta el último resultado de la sesión actual; los archivos exportados permanecen disponibles entre sesiones.

La semilla reproduce el patrón planificado de intervalos y orígenes. El reloj monotónico evita saltos del reloj civil en las duraciones. El sistema operativo puede variar la planificación de los hilos, las marcas de tiempo y qué vehículo alcanza a entrar antes del cierre. No se promete igualdad exacta de los eventos concurrentes entre ejecuciones.

## Pruebas y evidencias

```powershell
python ejecutar_pruebas.py
python -m unittest discover -s tests -v
python generar_evidencias.py
```

Se recomienda el primer comando: ejecuta unittest en un proceso separado y lo termina si excede 45 segundos. Las pruebas directas de hilos también tienen esperas acotadas. El último comando tarda aproximadamente 42 segundos, vuelve a ejecutar la suite, realiza los tres escenarios y guarda nuevos CSV/JSON. Actualiza los informes de evidencias conservando los resultados exportados anteriores.

Consulte [resultados de pruebas](evidencias/resultados_pruebas.md), [comparación de escenarios](evidencias/comparacion_escenarios.md), [matriz de requisitos](evidencias/matriz_requerimientos.md), [resumen técnico](evidencias/resumen_tecnico.md), [registro de desarrollo](evidencias/registro_desarrollo.md) y [guía de demostración](evidencias/guia_demostracion.md).

## Limitaciones

- Modelo educativo de una sola intersección, sin geometría, giros, distancias de frenado, peatones ni vehículos especiales.
- Un hilo por vehículo y una bitácora en memoria: tasas o duraciones extremas pueden agotar recursos del sistema. Los escenarios incluidos son moderados.
- Los tiempos dependen de la planificación del sistema operativo; no es un sistema de tiempo real.
- El dashboard funciona mejor en una terminal de al menos 100 columnas. `--sin-color` o la variable `NO_COLOR` habilitan texto sin ANSI; al redirigir salida se desactiva ANSI automáticamente. El modo texto imprime instantáneas sucesivas.
- Los resultados automatizados no sustituyen comprobar visualmente ANSI y la pulsación física de Ctrl+C en la terminal de la exposición.
- Una detención forzada del proceso desde el sistema operativo no permite garantizar exportación ni cierre ordenado.
- Se revisaron los tres PDF; las ambigüedades académicas y validaciones pendientes se documentan en evidencias/verificacion_academica.md. No se elaboraron el artículo científico ni las diapositivas en este alcance.

## Créditos académicos

**Profesor:** Marco Ugarte Ulate.

**Integrantes:** Josué Mora Salas, Walter Rojas Gonzalez, Erick Marin Monge y Nathalie Amador Fernández.

Los créditos se transcriben del enunciado. Las evidencias documentan implementación y ejecuciones reales; no atribuyen tareas individuales, reuniones ni retroalimentación no suministradas.
