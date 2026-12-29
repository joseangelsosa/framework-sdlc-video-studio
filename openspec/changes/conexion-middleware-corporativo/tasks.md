## 1. Adaptador y datos
- [ ] 1.1 Capturar la referencia de ayuda con `tools/check_help_updates.py` antes de editar. Revisar la línea base de conexión, selector de modelos e importación.
- [ ] 1.2 Añadir al adaptador el turno con función, modelo seleccionado e historial aprobado. Validar la llamada y los límites. Probar texto sin función, argumentos inválidos y errores HTTP sin filtración de datos.
- [ ] 1.3 Preparar PNG 16:9 a partir de datos validados y construir el ZIP versión 2 local. Probar imágenes compartidas, ausentes, duplicadas y límites. Validar el paquete final con el importador existente.

## 2. Interfaz
- [ ] 2.1 Añadir la acción explícita de ilustraciones al chat corporativo. Integrar selección de modelo, estado por etapa, reintentos, invalidación del ZIP y acciones de descarga y carga.
- [ ] 2.2 Preservar el acceso directo, el recorrido corporativo remoto, la importación manual y el archivo de preferencias. Actualizar ayuda ES/EN y verificar los temas afectados. Actualizar el catálogo y su documentación si se modifican acciones registradas.

## 3. Verificación y entrega
- [ ] 3.1 Ejecutar pruebas de interfaz y transporte simulado de los escenarios OpenSpec. Comprobar que la ruta de contenedores resulta innecesaria en modo ilustrado.
- [ ] 3.2 Realizar un piloto con datos sintéticos y el gateway corporativo desde la interfaz, usando un modelo de la lista. Usar al menos un bloque de contenido y dos cortinillas que compartan PNG. Descargar y cargar el ZIP y comprobar guion, ilustraciones y reutilización. Verificar los errores accionables con transporte simulado. Si la conexión real queda inaccesible, registrar el bloqueo y las pruebas efectivamente realizadas.
- [ ] 3.3 Ejecutar `ensure-checks`, completar la matriz QA y la revisión técnica SDLC, ejecutar el gate y presentar la candidata para aceptación.
