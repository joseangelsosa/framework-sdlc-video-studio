## ADDED Requirements

### Requirement: Conexión corporativa

El asistente SHALL usar la conexión corporativa guardada y el modelo seleccionado para las peticiones de creación corporativa.

#### Scenario: Usar middleware
- **WHEN** la persona configura una conexión corporativa válida y confirma el envío
- **THEN** el chat usa la base, la ruta de Responses, la autenticación y el identificador de modelo elegidos

#### Scenario: Configuración inválida
- **WHEN** la URL, ruta o credencial no son válidas
- **THEN** la aplicación informa de la etapa y conserva la preparación sin exponer la credencial

#### Scenario: Acceso directo
- **WHEN** la persona elige acceso directo
- **THEN** se usa la conexión habitual a OpenAI y se conservan las acciones de generación existentes

#### Scenario: Cambio de conexión
- **WHEN** cambia el proveedor, la URL, la ruta o la autenticación de la conversación
- **THEN** se inicia un hilo nuevo y se invalida el ZIP anterior

### Requirement: Paquete corporativo con ilustraciones

El asistente SHALL ofrecer un modo explícito de ilustraciones rasterizadas localmente y crear un paquete de importación versión 2 con el guion y todas las imágenes referenciadas.

#### Scenario: Generación con la conexión existente
- **WHEN** se aprueba el diálogo y se elige Generar ZIP con ilustraciones con un modelo corporativo que devuelve la función esperada
- **THEN** la app muestra que produce ilustraciones, rasteriza los datos, valida el ZIP completo y habilita su descarga y carga sin usar rutas de contenedores

#### Scenario: Reutilizar una imagen
- **WHEN** dos bloques válidos referencian el mismo nombre de imagen
- **THEN** el ZIP incluye un único PNG con ese nombre y el importador resuelve las dos referencias

#### Scenario: Respuesta sin datos válidos
- **WHEN** el modelo devuelve solo texto, una función inesperada, argumentos inválidos o una imagen referenciada ausente
- **THEN** la app informa de la causa y la etapa, conserva el historial, permite reintentar y no ofrece un ZIP incompleto ni uno anterior

#### Scenario: Error HTTP al generar
- **WHEN** el endpoint devuelve un error HTTP al intentar generar el paquete
- **THEN** el mensaje identifica etapa, método, ruta sin consulta y código de estado sin exponer credenciales ni contenido enviado

#### Scenario: Cambiar modelo o conversación después de generar
- **WHEN** la persona cambia de modelo o continúa la conversación después de obtener un ZIP
- **THEN** la app conserva el historial al cambiar de modelo, deja de ofrecer ese ZIP y permite generar de nuevo con la selección y los mensajes actuales

#### Scenario: Elegir generación remota
- **WHEN** se elige la generación remota existente en una conexión compatible
- **THEN** se usa el recorrido remoto y un fallo no cambia automáticamente el resultado a ilustraciones locales

#### Scenario: Importación manual
- **WHEN** la persona carga un ZIP versión 2 preparado fuera de Video Studio
- **THEN** se importa por el recorrido existente sin requerir una conexión de IA
