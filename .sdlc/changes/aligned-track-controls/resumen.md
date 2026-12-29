# Alinear controles de proyecto y pistas

Música y Volúmenes aparecen al principio de la cuadrícula del proyecto. Los tres niveles se ajustan en un diálogo con Guardar y Cancelar. Las tarjetas conservan proporciones cuadradas. Los nombres de pistas se alinean a la izquierda y las acciones ocupan tres posiciones fijas a la derecha.

La cabecera de 180 px se comparte entre el dibujo y los cálculos de cursor, gestos y reproducción. Los controles individuales siguen disponibles.

## Verificación

Candidata d18cdf8e55b97777c5bc4d6e90379858b4f65845ce5cf2a1a385f3932e0f2fc6. OpenSpec y 268 pruebas superados sin omisiones. La ayuda de proyectos y montaje se comprobó con la referencia previa.

Chrome confirmó las posiciones de tarjetas y cabeceras desde 320 hasta 1920 px y la apertura del diálogo. Las pruebas automatizadas cubren guardar, cancelar, niveles sin cambios, límites y desplazamiento horizontal simulado.

La revisión detectó un fallo preexistente al guardar el volumen individual de vídeo. El validador compartido admite ahora ese nivel. Las etiquetas accesibles coinciden con el texto visible.

## Prueba visual

Inicia Video Studio, abre un proyecto y revisa las tarjetas de Proyecto y los controles a la derecha de cada pista. Prueba Volúmenes y desplaza horizontalmente el montaje.

## Aceptación y cierre 1.4.0

La persona aceptó la candidata consolidada con «te ha quedado genial, y es muy útil. Guarda specs, commit, push y subida de versión para abordar el siguiente cambio,». Huella 0f5f2a18b32d1573d305f3c9df7f18541b139e60934ff12112db3b7675453946. Suite completa y OpenSpec vigentes para esta candidata.

Archivo OpenSpec `openspec/changes/archive/2026-12-29-aligned-track-controls/`.
