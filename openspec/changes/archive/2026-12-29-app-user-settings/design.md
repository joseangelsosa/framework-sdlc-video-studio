# Diseño
Un almacén local por usuario inicializa cada archivo ausente desde los valores incluidos. La interfaz guarda tema e idioma al seleccionarlos y permite editar preferencias de nuevos proyectos, herramientas y prompts. Los proyectos existentes conservan sus ajustes. Los catálogos de etiquetas se cargan por idioma; los datos del usuario y contratos mantienen sus valores.

## Patrones de diseño
Separar almacenamiento, traducción e interfaz. Validar preferencias antes de escribir de forma atómica. Comprobar inicialización, conservación y selección mediante pruebas de cada componente.
