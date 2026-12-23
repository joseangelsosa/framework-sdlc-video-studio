# Diseño

## Contexto

El contrato recibido contiene `AIDT_Video.json` y cuatro imágenes PNG con nombres coincidentes. El contenido cumple el contrato de bloques existente.

## Decisiones

- Conservar el contrato versión 1. El ZIP admite un JSON y las imágenes referenciadas en su misma carpeta, incluso dentro de una carpeta superior.
- Leer las entradas sin extraer rutas del archivo. Rechazar rutas inseguras, enlaces, duplicados, archivos cifrados y tamaños excesivos. Limitar el ZIP a 100 MiB, el contenido descomprimido a 250 MiB y el número de entradas a 500.
- Reutilizar la validación del contrato y copiar las imágenes a los recursos del proyecto. Validar todas las imágenes antes de crear la carpeta de destino.
- Crear una carpeta nueva bajo `workspace/` con un nombre derivado del título y un identificador único. Abrir el proyecto creado y presentar la acción para generar voces.
- Mantener la importación manual y actualizar el prompt para solicitar el ZIP con el JSON y las imágenes.

## Riesgos

Una IA puede entregar un ZIP sin imágenes o con nombres distintos. Mostrar el archivo que falta y permitir repetir la carga. Los límites evitan consumir memoria sin control.
