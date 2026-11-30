# Guía de demostración

Duración sugerida: 5 a 8 minutos. Abrir PowerShell o la terminal de VS Code en TrafficSimulator. Usar una terminal de al menos 100 columnas y ampliar la fuente para que el público lea los eventos.

1. Ejecutar `python main.py`. Mostrar el nombre, las opciones y la información del proyecto con la opción 7.
2. Elegir 1. Durante los 12 segundos señalar el verde único, las colas y la ocupación. Explicar que cada vehículo es un hilo y que el semáforo tiene otro hilo.
3. Al terminar, comprobar en las estadísticas que generados = atendidos + no atendidos, las infracciones son cero y hilos_finalizados es true. No prometer cifras exactas: dependen de la ejecución concurrente.
4. Elegir 6 para exportar. Mostrar el CSV cronológico y el JSON con parámetros en resultados. La opción 5 vuelve a mostrar el resumen de esta sesión.
5. Ejecutar la opción 3 para observar congestión. Explicar que los pendientes al cierre no implican un deadlock: el programa debe finalizar y volver al menú.
6. En la opción 2, probar una entrada inválida, por ejemplo `nan` para verde, y luego un número válido. Mostrar que Enter conserva el valor predeterminado.
7. Iniciar otra simulación y pulsar Ctrl+C una vez. Esperar el despeje de quienes ya entraron y verificar el regreso al menú. Esta es también la comprobación manual de la tecla física en la terminal de exposición.
8. Salir con 0. Ejecutar `python ejecutar_pruebas.py` y mostrar el resultado de unittest. Abrir evidencias/comparacion_escenarios.md y relacionarlo con las exportaciones reales.

Si no se ven correctamente los colores, ejecutar `python main.py --sin-color`. Para una ejecución breve sin menú: `python main.py --escenario normal --duracion 6 --exportar`.

Preguntas que conviene poder responder:

- ¿Por qué wait está dentro de un while? Al despertar, las condiciones pueden haber cambiado o puede haber más de un vehículo compitiendo.
- ¿Por qué Lock y Condition? El Lock protege la operación atómica y la Condition permite esperar sin retenerlo.
- ¿Por qué el amarillo no admite vehículos? Se usa como fase de transición; el despeje completo se verifica antes del siguiente verde.
- ¿Qué reproduce la semilla? Los intervalos y accesos planificados, no la planificación exacta de los hilos.
- ¿Qué ocurre al cerrar? Se cancelan pendientes, terminan ocupantes y se aplica join a todos los hilos.
- ¿Por qué hay no atendidos? El plazo es finito y la demanda puede exceder el servicio; revisar rotación, auditoría y finalización permite investigar posibles fallos.

Antes de entregar, contrastar estos materiales con los PDF originales y practicar la explicación del código entre los integrantes. Los documentos de evidencias no atribuyen aportes individuales ni sustituyen la rúbrica del curso.


Actualización documental de la gestión Jira: los tres PDF originales ya fueron revisados. Las menciones anteriores a documentos ausentes corresponden al estado de esa revisión inicial. Véase verificacion_academica.md para el contraste completo, las fechas relativas confirmadas por Erick y los pendientes reales.
