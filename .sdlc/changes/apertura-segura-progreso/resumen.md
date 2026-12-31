# Apertura segura y progreso

Al sustituir un proyecto modificado, el editor ofrece guardar, descartar o cancelar. El servidor valida el token de sesión. La apertura fallida conserva el proyecto anterior. Una apertura correcta libera la raíz temporal, las ondas y los recursos de preparación. El navegador detiene la reproducción y limpia sus recursos.

La barra inferior muestra actividad durante apertura, guardado, importación, generación y exportación. La exportación comunica la fase y el porcentaje mediante una consulta independiente.

Pasaron 310 pruebas unitarias y la validación OpenSpec. Se verificaron los contratos de reemplazo, apertura fallida y progreso. La interacción visual queda para aceptación humana. Se restauró el proyecto abierto desde una copia local en workspace/recovery antes de reiniciar el servidor.

Se reservó un ciclo para conservar el escenario de espera indeterminada exigido por OpenSpec. SemVer propuesto parche. Sin commit ni publicación.
