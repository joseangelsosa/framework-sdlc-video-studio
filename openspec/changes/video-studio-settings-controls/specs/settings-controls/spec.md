## ADDED Requirements
### Requirement: Controles visuales de configuración
El prototipo SHALL permitir ajustar los valores de Proyectos nuevos con controles visuales y entrada precisa, revisar una muestra antes de guardar y restaurar valores por sección.

#### Scenario: Ajustar valores
- **WHEN** la persona cambia escala, volumen, tamaño, opacidad o velocidad
- **THEN** el deslizador y el valor numérico permanecen sincronizados y respetan sus límites

#### Scenario: Previsualizar y restaurar
- **WHEN** cambia resolución, colores o estilo de subtítulos
- **THEN** la muestra refleja el borrador y restaurar recupera los valores iniciales de la sección

#### Scenario: Cancelar configuración
- **WHEN** la persona cancela el modal
- **THEN** el proyecto abierto y las preferencias guardadas permanecen intactos

#### Scenario: Validar todas las secciones
- **WHEN** un valor está vacío o fuera de rango y se cambia de sección
- **THEN** guardar señala la sección y el campo inválidos sin guardar cambios
