# Diseño
La salida de Safari usa elementos de audio nativos reutilizados y activados desde el gesto de reproducción. El reloj monotónico coordina los clips. El audio de vídeo se prepara por intervalo. El medidor se indica como no disponible cuando no hay análisis de la salida nativa.
## Patrones de diseño
Separar la salida nativa del transporte visual y conservar la interfaz común del mezclador. Probar activación, sincronización y errores con medios simulados.
