# Diseño

Las marcas se guardan en fotogramas. El render recorta el montaje al intervalo y calcula el fade sobre el final de salida. Sin marcas se conserva la duración automática.

Las ondas se obtienen mediante FFmpeg y se almacenan en caché por identidad y fecha del archivo. La vista usa los tiempos del clip y su desplazamiento de origen para dibujar la onda y la guía de duración.

El catálogo JSON contiene páginas de Pixabay. El servidor obtiene la URL de audio publicada en la página, limita dominios y redirecciones a Pixabay y valida el archivo antes de sustituir la música. La disponibilidad depende de la página y de la red.
