# Diseño
El navegador compone visuales y subtítulos y reproduce audio independiente. Las imágenes se presentan directamente. Los medios incompatibles se convierten bajo demanda a una copia ligera temporal identificada por recurso y versión. El transporte conserva recursos válidos entre revisiones de la misma sesión y prepara los próximos tramos con un límite de recursos inactivos. Un proyecto nuevo libera los anteriores. La exportación sigue usando FFmpeg y originales.

## Patrones de diseño
Separar el plan temporal de la preparación de medios y del transporte. Verificar identidad y vigencia de recursos con pruebas de cambios y respuestas tardías. Se evita renderizar segmentos de efectos simples que el navegador ya compone; reservar render de segmentos para efectos cuyo coste medido lo justifique.
