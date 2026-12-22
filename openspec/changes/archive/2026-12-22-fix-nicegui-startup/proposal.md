# Corregir el inicio de NiceGUI

## Motivo

El comando documentado inicia el servidor, pero la primera petición falla cuando NiceGUI reejecuta el módulo y pierde el contexto de paquete.

## Cambios

- Corregir las importaciones del punto de entrada para permitir su reejecución.
- Añadir una regresión para la carga del módulo como archivo y comprobar el inicio real.

## Capacidades

### Nuevas

- application-startup: inicio local de la interfaz de Video Studio.

### Modificadas

Ninguna.

## Impacto

Punto de entrada de la interfaz y pruebas de inicio. Se conserva el comando documentado.
