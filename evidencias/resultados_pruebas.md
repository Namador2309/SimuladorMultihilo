# Resultados reales de las pruebas

Fecha del equipo: 2026-11-26T17:46:54-06:00

Python: 3.12.1 | Sistema: Windows

Comando: `python ejecutar_pruebas.py`

Código de salida: 0

```text
test_enteros (test_config.PruebasConfiguracion.test_enteros) ... ok
test_numeros_invalidos (test_config.PruebasConfiguracion.test_numeros_invalidos) ... ok
test_patrones_reproducibles (test_config.PruebasConfiguracion.test_patrones_reproducibles) ... ok
test_predeterminados (test_config.PruebasConfiguracion.test_predeterminados) ... ok
test_acceso_incompatible_espera (test_cruce.PruebasCruce.test_acceso_incompatible_espera) ... ok
test_cierre_permite_salir_y_cancela_pendiente (test_cruce.PruebasCruce.test_cierre_permite_salir_y_cancela_pendiente) ... ok
test_fifo_aunque_los_hilos_inicien_al_reves (test_cruce.PruebasCruce.test_fifo_aunque_los_hilos_inicien_al_reves) ... ok
test_no_cambia_verde_hasta_despejar (test_cruce.PruebasCruce.test_no_cambia_verde_hasta_despejar) ... ok
test_plazo_impide_entrada_sin_cierre_explicito (test_cruce.PruebasCruce.test_plazo_impide_entrada_sin_cierre_explicito) ... ok
test_rojo_y_amarillo_prohiben_entrada (test_cruce.PruebasCruce.test_rojo_y_amarillo_prohiben_entrada) ... ok
test_cli_rechaza_no_finitos (test_interfaz.PruebasInterfaz.test_cli_rechaza_no_finitos) ... ok
test_dashboard_y_resumen (test_interfaz.PruebasInterfaz.test_dashboard_y_resumen) ... ok
test_menu_info_y_salida_sin_color (test_interfaz.PruebasInterfaz.test_menu_info_y_salida_sin_color) ... ok
test_interrupcion_despierta_semaforo (test_semaforo.PruebasSemaforo.test_interrupcion_despierta_semaforo) ... ok
test_rotacion_y_fases (test_semaforo.PruebasSemaforo.test_rotacion_y_fases) ... ok
test_auditoria_detecta_infraccion_inyectada (test_simulacion.PruebasSimulacion.test_auditoria_detecta_infraccion_inyectada) ... ok
test_ctrl_c (test_simulacion.PruebasSimulacion.test_ctrl_c) ... ok
test_exportacion_sin_sobrescritura (test_simulacion.PruebasSimulacion.test_exportacion_sin_sobrescritura) ... ok
test_instancia_no_reutilizable (test_simulacion.PruebasSimulacion.test_instancia_no_reutilizable) ... ok
test_interrupcion_externa (test_simulacion.PruebasSimulacion.test_interrupcion_externa) ... ok
test_repeticiones_semillas_y_capacidad (test_simulacion.PruebasSimulacion.test_repeticiones_semillas_y_capacidad) ... ok
test_simulacion_completa (test_simulacion.PruebasSimulacion.test_simulacion_completa) ... ok
test_trafico_elevado (test_simulacion.PruebasSimulacion.test_trafico_elevado) ... ok

----------------------------------------------------------------------
Ran 23 tests in 4.526s

OK

```

Las pruebas incluyen Ctrl+C mediante KeyboardInterrupt y cierre externo con Event. La pulsación física de Ctrl+C y el color ANSI deben comprobarse en la terminal de la exposición.
