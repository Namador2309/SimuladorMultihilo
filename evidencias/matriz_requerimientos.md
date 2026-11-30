# Matriz de requerimientos

Fuentes: texto adjunto del proyecto y revisión posterior de avance 1 paradigmas.pdf. Véase contraste_avance_1.md para las diferencias con el diseño original, incluido el lock adicional de Registro. Los otros dos PDF siguen pendientes. Estado «verificado» se refiere a código y pruebas locales, no a aprobación docente.

| Requisito | Archivo | Implementación | Prueba o evidencia | Estado |
|---|---|---|---|---|
| RF-01 | config.py, interfaz.py, main.py | Siete parámetros, defaults, validación de tipos, finitud y dominio | test_config; test_cli_rechaza_no_finitos | Verificado |
| RF-02 | semaforo.py | Hilo con verde, amarillo, rojo y rotación fija | test_rotacion_y_fases | Verificado |
| RF-03 | cruce.py | Un solo acceso habilitado; despeje previo al verde | test_no_cambia_verde_hasta_despejar; auditoría de escenarios | Verificado |
| RF-04 | config.py, simulacion.py, vehiculo.py | Intervalos aleatorios, ID secuencial, origen, hora e hilo propio | test_patrones_reproducibles; test_simulacion_completa | Verificado |
| RF-05 | cruce.py | deque por acceso y cabeza de cola bajo lock | test_fifo_aunque_los_hilos_inicien_al_reves | Verificado |
| RF-06 | cruce.py | Verde, FIFO, capacidad y plazo atómicos | test_rojo_y_amarillo_prohiben_entrada; test_acceso_incompatible_espera; test_plazo_impide_entrada_sin_cierre_explicito | Verificado |
| RF-07 | cruce.py | Lock compartido con Condition; wait/notify_all | Pruebas de Cruce; tráfico elevado y repeticiones | Verificado |
| RF-08 | registro.py, cruce.py | Secuencia monotónica, eventos protegidos y consistentes | Auditoría en test_simulacion_completa y escenarios | Verificado |
| RF-09 | estadisticas.py | Métricas derivadas de eventos y estado real de hilos | test_simulacion_completa; test_auditoria_detecta_infraccion_inyectada | Verificado |
| RF-10 | semaforo.py, estadisticas.py | Orden cíclico; auditoría de verdes y balance | test_rotacion_y_fases; ciclos en comparacion_escenarios.md | Verificado dentro de ventana finita |
| RF-11 | simulacion.py, cruce.py | Cierre, cancelación de pendientes, despeje, join y regreso al menú | test_ctrl_c; test_interrupcion_externa; test_cierre_permite_salir_y_cancela_pendiente | Verificado; tecla física pendiente de ensayo local |
| RF-12 | interfaz.py | Dashboard con cruce, luces, colas, ocupación, eventos y métricas | test_dashboard_y_resumen; test_menu_info_y_salida_sin_color | Texto verificado; apariencia ANSI pendiente de ensayo local |
| RF-13 | registro.py | CSV y JSON en resultados con nombres únicos | test_exportacion_sin_sobrescritura; seis archivos de escenarios | Verificado |
| RNF-01 | Todos los módulos Python | Biblioteca estándar, terminal Windows | Python 3.12.1 en Windows; suite y CLI ejecutados | Verificado |
| RNF-02 | config.py | Random local con semilla y patrón de llegadas | test_patrones_reproducibles | Verificado para entradas planificadas |
| RNF-03 | simulacion.py, cruce.py, semaforo.py, vehiculo.py | Cuatro clases principales y responsabilidades encapsuladas | Suite integrada; inspección del código | Implementado y verificado |

La ausencia de infracciones en las ejecuciones se presenta como observación comprobable, no como prueba formal de todas las posibles planificaciones de hilos. Los pendientes por fin del plazo no se clasifican automáticamente como fallos de sincronización.


Actualización documental de la gestión Jira: los tres PDF originales ya fueron revisados. Las menciones anteriores a documentos ausentes corresponden al estado de esa revisión inicial. Véase verificacion_academica.md para el contraste completo, las fechas relativas confirmadas por Erick y los pendientes reales.
