# Ubicación de Exportar y enlaces
## Alcance
Exportar se sitúa a la derecha del transporte del visor. Las conexiones azul y amarilla identifican visual y voz, y voz y subtítulos. Mantienen los controles y datos existentes. Se propone un parche compatible.

## Verificación visual
Se abrió un editor local con tres escenas sintéticas. La vista del navegador mostró Exportar a la derecha del transporte y los conectores entre las filas correspondientes. Se cerraron la pestaña y el servidor de prueba. En pantallas estrechas Exportar conserva su posición y puede mostrar solo el icono.

## Verificación técnica
Las pruebas comparan la geometría inicial con el cálculo durante el arrastre, incluyen extremos separados y visuales divididos, y comprueban estados y catálogo. Se regeneró docs/HISTORIAL-OPERACIONES.md y se actualizaron los temas links, magnetic-connections, export y subtitles. Se reservó un ciclo por la redirección omitida al generar el catálogo.

## Candidata
Huella 869b4a56c0d6def179f238a2ffdde2164f40157f33ac92a6c0c46e69bf3c39c1. Suite completa y OpenSpec estricto correctos. Revisión visual local realizada con datos sintéticos. Pendiente aceptación humana.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-posicion-exportar-enlaces`.
