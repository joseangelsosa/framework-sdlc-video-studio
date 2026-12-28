# preview-cache Specification

## Purpose
Mantener accesibles las pistas y facilitar la reproducción mediante una caché temporal de imágenes.

## Requirements

### Requirement: Montaje visible
La aplicación SHALL adaptar el editor al espacio de la ventana y permitir acceder a todas las pistas.

#### Scenario: Pantalla pequeña
- **WHEN** la ventana no tiene altura suficiente
- **THEN** el editor permite desplazarse hasta las pistas y sus controles

### Requirement: Controles de reproducción
La vista previa SHALL ofrecer inicio, reproducir, pausa y fin.

#### Scenario: Navegación
- **WHEN** la persona pulsa un control
- **THEN** el visor y el cursor se sitúan en la posición o estado solicitado

### Requirement: Preparación de imágenes
La aplicación SHALL mostrar imágenes directamente sin convertirlas a vídeo para la vista previa.

#### Scenario: Imagen nueva
- **WHEN** se incorpora una imagen válida
- **THEN** el visor puede mostrarla sin esperar una conversión de vídeo
