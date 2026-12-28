## ADDED Requirements
### Requirement: Omisión de compresión
La aplicación SHALL permitir elegir antes de subir el vídeo si ya está comprimido. Al omitir la compresión SHALL inspeccionar y conservar el archivo para editarlo y usarlo como entrada de la IA.
#### Scenario: Vídeo ya comprimido
- **WHEN** la persona elige omitir la compresión y sube un vídeo válido
- **THEN** se valida su duración sin ejecutar la compresión y se habilita el perfil
#### Scenario: Compresión predeterminada
- **WHEN** la persona sube un vídeo sin omitir la compresión
- **THEN** se genera la copia ligera y se muestra el progreso habitual
