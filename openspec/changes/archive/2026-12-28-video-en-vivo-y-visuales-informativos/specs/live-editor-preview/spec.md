## ADDED Requirements
### Requirement: Reproducción de vídeo en el visor
El visor SHALL servir vídeos y audio mediante transporte compatible con rangos y mostrar el vídeo directamente en el área de vista previa. SHALL intentar una copia compatible cuando falle un medio y comunicar la espera o el fallo.

#### Scenario: Vídeo recortado
- **WHEN** se inspecciona o reproduce un vídeo desde un desplazamiento de fuente
- **THEN** el visor muestra el fotograma correspondiente y permite continuar la reproducción

#### Scenario: Vídeo incompatible
- **WHEN** el navegador no puede cargar o reproducir el vídeo original
- **THEN** el visor solicita una copia compatible una sola vez y muestra la espera o el fallo
