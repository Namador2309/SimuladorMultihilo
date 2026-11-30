# Comparación de escenarios reales

Fecha del equipo: 2026-11-26T17:46:54-06:00

| Escenario | Generados | Atendidos | No atendidos | Espera media (s) | Espera máxima (s) | Ocupación máxima | Violaciones | Duración efectiva (s) | Ciclos completos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reducido | 7 | 4 | 3 | 0.449 | 1.796 | 2 | 0 | 12.015 | 1 |
| normal | 29 | 21 | 8 | 2.163 | 5.187 | 2 | 0 | 12.078 | 1 |
| elevado | 232 | 51 | 181 | 4.753 | 9.844 | 2 | 0 | 12.250 | 2 |

Parámetros y rutas de las ejecuciones:

- **reducido**: `{"verde": 2.0, "amarillo": 0.3, "tasa_llegada": 1.0, "duracion": 12.0, "tiempo_cruce": 0.4, "capacidad": 2, "semilla": 250}`. [20261126_174711_024358_886e4731.csv](../resultados/20261126_174711_024358_886e4731.csv), [20261126_174711_024358_886e4731.json](../resultados/20261126_174711_024358_886e4731.json).
- **normal**: `{"verde": 1.5, "amarillo": 0.3, "tasa_llegada": 3.0, "duracion": 12.0, "tiempo_cruce": 0.4, "capacidad": 2, "semilla": 250}`. [20261126_174723_107063_9c21f2a5.csv](../resultados/20261126_174723_107063_9c21f2a5.csv), [20261126_174723_107063_9c21f2a5.json](../resultados/20261126_174723_107063_9c21f2a5.json).
- **elevado**: `{"verde": 1.0, "amarillo": 0.3, "tasa_llegada": 20.0, "duracion": 12.0, "tiempo_cruce": 0.4, "capacidad": 2, "semilla": 250}`. [20261126_174735_356787_daf29898.csv](../resultados/20261126_174735_356787_daf29898.csv), [20261126_174735_356787_daf29898.json](../resultados/20261126_174735_356787_daf29898.json).

En las tres ejecuciones se comprobó el balance generado = atendido + no atendido, la finalización de los hilos y la ausencia de infracciones en la auditoría. Los pendientes al cierre reflejan una ventana de servicio finita; por sí solos no prueban inanición. La rotación y la finalización se verifican por separado. Un ciclo completo significa cuatro verdes iniciados en orden; el último verde puede terminar por el cierre. Estas mediciones son una muestra, no una demostración estadística de rendimiento.
