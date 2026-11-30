# Registro de desarrollo

Este registro corresponde al trabajo técnico realizado en la sesión del 26 de noviembre de 2026. No documenta reuniones del equipo, Jira ni retroalimentación docente.

1. Se inspeccionó el directorio de trabajo y se leyó el texto adjunto. No se encontraron los tres PDF indicados. Se verificó Python 3.12.1 y se mantuvo el desarrollo dentro de outputs/TrafficSimulator, sin modificar archivos originales ni instalar programas.
2. Se implementaron Configuracion, los patrones de llegadas y el monitor Cruce. Se eligió una sola pareja acceso/fase para representar el semáforo y se centralizaron todas las transiciones bajo una Condition asociada al Lock.
3. Se implementaron los hilos Vehiculo, Semaforo y Generador. La cola se registra antes de iniciar cada vehículo para conservar FIFO independientemente de la planificación del sistema operativo.
4. Durante la revisión del cierre se detectó una posible carrera: construir la lista de hilos a unir antes del join del generador podía omitir un vehículo recién creado. Se corrigió separando el join del generador del recorrido posterior de la lista de vehículos. La suite verifica que no queden hilos trabajadores vivos.
5. Se añadió una comprobación del plazo dentro del propio monitor, además del temporizador del controlador. Esto impide depender exclusivamente de la puntualidad del hilo principal para rechazar nuevas entradas.
6. Se implementaron bitácora, auditoría independiente y exportación CSV/JSON. Una prueba altera la ocupación registrada para verificar que el detector produce una infracción real y no devuelve siempre cero.
7. Se implementó el menú y la vista textual con ANSI opcional. La activación de ANSI en Windows se limita a la consola del proceso y el modo texto puede seleccionarse explícitamente.
8. La primera suite ejecutada tuvo 20 pruebas aprobadas. Después se agregaron tres pruebas de consola y se diferenciaron los tiempos de verde de los escenarios. El informe resultados_pruebas.md contiene la salida real de la suite posterior.
9. Se ejecutaron los tres escenarios con los presets documentados. Sus datos y parámetros están en escenarios.json, comparacion_escenarios.md y los archivos CSV/JSON enlazados. No se sustituyeron las mediciones por cifras ilustrativas.

10. Después de la entrega inicial, el usuario proporcionó el avance 1 original. Se revisaron sus nueve páginas y los diagramas de clases, semáforo y vehículo. Se agregó contraste_avance_1.md, se actualizaron README y matriz, y se regeneró el ZIP. Se documentó explícitamente la diferencia entre el único lock del diseño y el lock adicional de Registro en el código. No hubo cambios de código ni nuevas mediciones en esta revisión documental.

Limitaciones de verificación: siguen pendientes los otros dos PDF; la apariencia ANSI y la pulsación física de Ctrl+C requieren un ensayo en la terminal utilizada para exponer. La ruta de cierre por KeyboardInterrupt sí se probó automáticamente.


Actualización documental de la gestión Jira: los tres PDF originales ya fueron revisados. Las menciones anteriores a documentos ausentes corresponden al estado de esa revisión inicial. Véase verificacion_academica.md para el contraste completo, las fechas relativas confirmadas por Erick y los pendientes reales.
