# OpenAI directo en Video Studio

La primera entrega se limita al asistente Crear vídeo desde imágenes y guion. La persona aporta el contexto manualmente en Video Studio. La aplicación envía el prompt vigente, muestra las preguntas de la IA y permite responderlas. La IA produce el ZIP y Video Studio lo descarga y lo ofrece para cargar con el importador existente. Todo el recorrido se realiza dentro de Video Studio.

El primer hito es verificar ese recorrido con una clave autorizada, contenido de muestra y un ZIP de la IA que importe correctamente con guion e imágenes de referencia o generadas según el contexto. El flujo de grabaciones se decidirá después.

La persona indicó solo planificación en la sesión actual e implementación reservada para Luna. Se canceló el registro de inicio de implementación antes de modificar código. Solo se actualizaron artefactos de planificación.

## Candidata de implementación

Se añadió el asistente de conversación para imágenes y guion, con contexto de texto y archivos, confirmación de envío, recuperación del ZIP del contenedor y carga explícita mediante el importador existente. La clave se obtiene de OPENAI_API_KEY y el modelo puede configurarse con VIDEO_STUDIO_OPENAI_MODEL. Se actualizó el catálogo de operaciones y la ayuda ES/EN.

Las comprobaciones de unidades y OpenSpec pasaron con el entorno virtual del proyecto. La última ejecución superó 289 pruebas sin omisiones. Se comprobó la actualización del tema guided-project. La revisión detectó problemas de credenciales, caducidad del contenedor, reintentos y resultados anteriores, corregidos en el segundo ciclo.

Queda pendiente el piloto con una clave autorizada y la comprobación completa de la interfaz. Las pruebas nuevas simulan la API. El cierre y la aceptación de la candidata quedan pendientes.
