# Digital Enterprise Simulator

Plataforma de Inteligencia Empresarial basada en IA que simula el conocimiento corporativo de una empresa, aplicando RAG, control de acceso por roles (RBAC), trazabilidad y analítica de uso.

## Objetivo

Digital Enterprise Simulator recrea el entorno documental de una empresa para demostrar cómo un asistente empresarial puede responder preguntas utilizando documentación autorizada, respetando permisos de acceso y registrando toda la actividad para auditoría y gobierno del conocimiento.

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

## Arquitectura

                React
                  │
                  ▼
             FastAPI API
                  │
      ┌───────────┼───────────┐
      ▼           ▼           ▼
   RBAC      Elasticsearch   OpenAI
      │           │           │
      └─────── RAG ───────────┘
                  │
                  ▼
        Dashboard + Auditoría

 ## Funcionalidades   

- Autenticación de usuarios
- Control de acceso por roles (RBAC)
- Recuperación documental con Elasticsearch
- Generación de respuestas mediante OpenAI
- Dashboard Ejecutivo
- Auditoría y trazabilidad
- Registro de consultas
- Simulación de SharePoint
- Simulación de Intranet
- CRM empresarial

- ## Estructura

frontend/
src/
data/
docs/
logs/

## Flujo
Usuario

↓

Autenticación

↓

RBAC

↓

## Módulos implementados

### Chat Empresarial

Consulta documentos autorizados mediante IA.

### Dashboard Ejecutivo

Visualiza:

- consultas
- usuarios
- documentos
- modelos
- tiempos

### Auditoría

Registra:

- usuario
- pregunta
- documento
- permisos
- tiempo
- modelo utilizado
Elasticsearch

↓

RAG

↓

OpenAI

↓

Respuesta

↓

Registro en Auditoría

↓

Dashboard Ejecutivo

## Roadmap

- Agentes de IA
- Memoria conversacional
- Exportación de auditorías
- Filtros avanzados
- Administración de usuarios
- Despliegue en Azure
