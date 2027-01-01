# Instalación desde Git

Responsable principal. Cambio de documentación compatible.

La aclaración del usuario sustituye la distribución ZIP por instrucciones para clonar e instalar desde GitHub. Se retiraron el empaquetador y el ZIP preparados en la revisión anterior. Se actualizaron README y la ayuda en español e inglés.

## Revisión
Candidata 2720316da5dc83a11793bf0379d93356cd6560e7fb7909e1ca217f4fd9f906c0

- 335 pruebas superadas sin omisiones.
- OpenSpec estricto y comprobación del tema installation correctos.
- Se comprobaron los comandos documentados y la selección de rama predeterminada mediante git clone. La actualización usa git pull --ff-only.
- No se ejecutó una instalación limpia en macOS o Windows.
- No se realizó commit, publicación ni despliegue. Gate listo para aceptación humana.
