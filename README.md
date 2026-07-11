# Digital Enterprise Simulator

Simulador de empresa ficticia para probar plataformas RAG empresariales con permisos, trazabilidad y gobierno de conocimiento.

## Empresa ficticia

**NovaTel Enterprise**  
Sector: Telecomunicaciones B2B

## Incluye

- 30 empleados sintéticos
- Roles y niveles de acceso
- Matriz de permisos
- SharePoint simulado con documentos `.md`
- Metadata `.json` por documento
- Intranet simulada
- CRM simulado con clientes, oportunidades y actividades
- Preguntas de evaluación
- Logs de uso simulados

## Uso sugerido

1. Indexar documentos de `data/sharepoint/` e `data/intranet/`.
2. Indexar metadata desde los `.metadata.json`.
3. Cargar usuarios, roles y permisos desde `data/identity/`.
4. Antes de responder una pregunta, validar:
   - rol del usuario
   - área documental
   - nivel de acceso
   - permiso de lectura
5. El RAG solo debe recuperar documentos autorizados.
6. Registrar cada consulta en logs.

## Demo mínima

### Usuario Comercial

Pregunta permitida:

> ¿Qué descuento puedo ofrecer a un cliente grande?

Pregunta denegada:

> Muéstrame el contrato marco cloud.

### Usuario RRHH

Pregunta permitida:

> ¿Cuántos días de vacaciones tiene un empleado?

Pregunta denegada:

> ¿Cuál es la oportunidad comercial con Banco Andino?

### Usuario Admin

Puede consultar todo.

## Siguiente paso técnico

Crear un pipeline de indexación hacia Elasticsearch con estos campos mínimos:

- document_id
- titulo
- area
- nivel_acceso
- tipo
- fuente
- contenido
- embedding
- permisos_roles
