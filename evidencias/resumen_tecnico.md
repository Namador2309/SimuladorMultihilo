# Resumen técnico

Un generador calcula las llegadas con una semilla configurable. Cada llegada recibe un identificador, se agrega a la cola de su acceso y activa un hilo Vehiculo. La inscripción en la cola ocurre antes de iniciar el hilo: así el orden de llegada no depende del orden en que el sistema operativo ejecute los hilos.

Cruce funciona como un monitor: una región de código protegida por un Lock y una Condition. El vehículo pide permiso dentro de esa región y revisa si su acceso está en verde, si es el primero de su cola, si queda espacio y si aún está abierto el servicio. Si no puede entrar, espera liberando el bloqueo. Al recibir una notificación, vuelve a comprobar todo; una notificación no equivale a permiso.

Cuando puede entrar, se retira de la cola y ocupa un lugar dentro de la misma operación protegida. Después libera el lock, espera el tiempo de cruce y registra la salida. Otros vehículos del mismo acceso pueden cruzar simultáneamente si hay capacidad.

Semaforo es otro hilo. Habilita Norte, Sur, Este y Oeste, en ese orden. Cada acceso pasa de verde a amarillo y luego a rojo. El amarillo permite terminar a quienes ya entraron; no admite nuevos ingresos. El rojo se prolonga hasta que el cruce está vacío. Esta separación permite usar tiempos de cruce mayores que el amarillo sin introducir accesos incompatibles.

Simulacion mantiene el reloj, el generador y los hilos. Al acabar el plazo o recibir una interrupción, cierra el servicio y notifica a todos. Los pendientes salen de sus colas y quedan registrados como no atendidos; quienes están dentro completan su cruce. Se espera primero al generador para estabilizar la lista de vehículos antes de unirla con join.

El registro ordena los eventos con una secuencia y tiempos monotónicos relativos al inicio. La interfaz toma instantáneas protegidas y las presenta desde el hilo principal. Ningún hilo de vehículo imprime directamente.

Al final, una auditoría reconstruye colas y ocupantes desde los eventos. Revisa las reglas y obtiene las estadísticas. El balance esperado es generados = atendidos + no atendidos; también se comprueba que ningún hilo permanezca vivo. La espera media corresponde únicamente a quienes ingresaron.

La equidad significa oportunidades cíclicas de servicio, no que todos los vehículos crucen en una ventana finita. Una cola pendiente al cierre puede ser normal por congestión o por haber llegado después del verde de su acceso. Los errores se distinguen mediante auditoría de rotación, registros inconsistentes, excepciones de hilos y tiempos límite de las pruebas.
