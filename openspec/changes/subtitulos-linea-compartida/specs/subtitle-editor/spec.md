## ADDED Requirements
### Requirement: Muestra proporcional
La muestra SHALL representar el tamaño de letra respecto a la altura del cuadro de vídeo y usar el fondo opuesto al texto con opacidad ajustable.
#### Scenario: Contraste
- **WHEN** se cambia el color o tamaño del texto
- **THEN** la muestra refleja el tamaño relativo y el fondo opuesto

### Requirement: Posición en montaje
La pista SHALL mostrar cada frase en su posición de montaje y permitir moverla y ajustar sus bordes mediante arrastre.
#### Scenario: Audio largo
- **WHEN** el montaje dura varios minutos
- **THEN** se puede desplazar el montaje hasta cualquier frase y ajustar sus límites
#### Scenario: Varios clips
- **WHEN** hay frases en varios clips o recortes
- **THEN** se muestran en su posición de montaje y se guardan en el origen correcto
#### Scenario: Límites de frase
- **WHEN** se arrastra una frase hacia una vecina
- **THEN** se conservan el orden y la duración mínima sin solapamientos

### Requirement: Texto de frases
El modal SHALL permitir consultar y editar todos los textos de las frases.
#### Scenario: Lista completa
- **WHEN** se abre la configuración de subtítulos
- **THEN** se pueden recorrer y editar todas las frases sin cambiar sus tiempos
