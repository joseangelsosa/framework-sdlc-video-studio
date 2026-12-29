# Diseño

El instalador crea un entorno virtual del proyecto e instala sus extras de voz. Descarga el modelo y las voces en una caché de usuario y ejecuta una síntesis de comprobación. Los gestores del sistema se invocan únicamente al ejecutar el instalador con la opción correspondiente. El proceso de narración reutiliza la caché sin conexión. Las preferencias explícitas anteriores siguen siendo válidas.

## Patrones de diseño
El instalador coordina la preparación; un módulo de entorno compartido define rutas y variables. El adaptador de subtítulos conserva CoreText en macOS y usa Pillow en Windows. Las pruebas aíslan rutas y selección de adaptadores.
