"""
API REST del Digital Enterprise Simulator (NovaTel Enterprise).

Expone sobre HTTP los módulos ya existentes del proyecto:

- ``src/retrieval``: retrieval híbrido (BM25 + vectorial + RRF) y flujo RAG.
- ``src/security``: RBAC sobre usuarios, roles y permisos, más auditoría.
- ``src/analytics``: métricas ejecutivas para Knowb2 Insights.

Ejecución desde la raíz del proyecto:

    python -m uvicorn src.app:app --reload

Documentación interactiva:

    http://127.0.0.1:8000/docs
"""

from csv import DictReader
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from src.analytics.dashboard_service import obtener_dashboard
from src.analytics.audit_service import obtener_auditoria
from src.retrieval.rag import responder
from src.retrieval.retriever import hybrid_search
from src.security.audit import AUDIT_PATH, registrar_acceso
from src.security.data_loader import (
    cargar_permisos,
    cargar_roles,
    cargar_usuarios,
)
from src.security.rbac import (
    buscar_usuario,
    obtener_permisos_rol,
    obtener_rol,
    validar_acceso_documento,
)


app = FastAPI(
    title="Digital Enterprise Simulator API",
    description=(
        "API del asistente interno de NovaTel Enterprise: RAG empresarial "
        "con control de acceso por rol (RBAC) y trazabilidad."
    ),
    version="1.0.0",
)

# Permite que el frontend Vite (localhost:5173 en desarrollo) consuma la API
# desde el navegador; sin esto el navegador bloquea las peticiones por CORS
# aunque el servidor responda correctamente.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Modelos de entrada y salida
# ---------------------------------------------------------------------------


class PreguntaRequest(BaseModel):
    """Pregunta de un empleado al asistente."""

    pregunta: str = Field(
        min_length=1,
        description="Pregunta en lenguaje natural.",
        examples=["¿Qué descuento puedo ofrecer a un cliente grande?"],
    )
    user_id: str = Field(
        min_length=1,
        description="Correo corporativo del usuario que consulta.",
        examples=["carlos.rojas@novatel.com"],
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Cantidad máxima de fuentes autorizadas a utilizar.",
    )


class Fuente(BaseModel):
    """Fuente citada en la respuesta."""

    numero: int
    titulo: str = ""
    document_id: str = ""
    area: str = ""
    tipo: str = ""
    archivo: str = ""
    chunk_id: str = ""


class RespuestaResponse(BaseModel):
    """Respuesta generada por el asistente."""

    respuesta: str
    fuentes: list[Fuente]
    error: str | None = None


class BusquedaRequest(BaseModel):
    """Consulta de retrieval sin generación de respuesta."""

    pregunta: str = Field(min_length=1)
    user_id: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)
    candidates: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Candidatos recuperados por cada motor antes de la fusión.",
    )


class ChunkResponse(BaseModel):
    """Chunk autorizado devuelto por el retrieval."""

    chunk_id: str = ""
    content: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)
    score: float | None = None


class BusquedaResponse(BaseModel):
    """Resultado del retrieval híbrido tras aplicar RBAC."""

    user_id: str
    rol: str | None
    total: int
    resultados: list[ChunkResponse]


class UsuarioResponse(BaseModel):
    """Usuario del directorio simulado."""

    employee_id: str = ""
    usuario: str = ""
    rol: str = ""
    nivel_acceso: str = ""
    estado: str = ""


class PermisosResponse(BaseModel):
    """Permisos efectivos de un usuario."""

    usuario: str
    rol: str
    nivel_acceso: str
    estado: str
    permisos: list[dict[str, str]]


class AccesoRequest(BaseModel):
    """Validación de acceso a un documento concreto."""

    user_id: str = Field(min_length=1)
    documento: dict[str, Any] = Field(
        description=(
            "Metadata del documento. Debe incluir al menos 'area', "
            "'nivel_acceso' y 'titulo'."
        ),
        examples=[
            {
                "titulo": "Política de descuentos comerciales",
                "area": "comercial",
                "nivel_acceso": 3,
            }
        ],
    )
    accion: Literal["leer", "descargar"] = "leer"


class AccesoResponse(BaseModel):
    """Resultado de la validación RBAC."""

    autorizado: bool
    motivo: str
    usuario: str
    accion: str
    registrado_en_auditoria: bool


class RegistroAuditoria(BaseModel):
    """Entrada del log de auditoría."""

    fecha_hora: str = ""
    usuario: str = ""
    documento: str = ""
    area: str = ""
    accion: str = ""
    resultado: str = ""
    motivo: str = ""


class EstadoResponse(BaseModel):
    """Estado de salud de la API y sus dependencias."""

    estado: str
    elasticsearch: str
    indice: str
    documentos_indexados: int | None = None
    usuarios_cargados: int | None = None
    detalle: str | None = None


# ---------------------------------------------------------------------------
# Utilidades internas
# ---------------------------------------------------------------------------


def _obtener_usuario_o_404(user_id: str) -> dict[str, str]:
    """Devuelve el usuario o corta la petición con 404."""

    usuario = buscar_usuario(user_id.strip())

    if usuario is None:
        raise HTTPException(
            status_code=404,
            detail=f"Usuario no encontrado: {user_id}",
        )

    return usuario


def _score_del_chunk(chunk: dict[str, Any]) -> float | None:
    """Obtiene la puntuación disponible en el chunk: RRF, vectorial o BM25."""

    for campo in ("rrf_score", "score", "vector_score", "bm25_score"):
        valor = chunk.get(campo)

        if isinstance(valor, (int, float)):
            return float(valor)

    return None


# ---------------------------------------------------------------------------
# Endpoints: salud
# ---------------------------------------------------------------------------


@app.get("/health", response_model=EstadoResponse, tags=["Sistema"])
def health() -> EstadoResponse:
    """Comprueba la conexión con Elasticsearch y la carga del directorio."""

    from src.search.index_manager import INDEX_NAME

    estado_es = "desconectado"
    estado_indice = "desconocido"
    documentos = None
    detalle = None

    try:
        from src.search.index_manager import contar_documentos, indice_existe

        if indice_existe():
            estado_es = "conectado"
            estado_indice = "disponible"
            documentos = contar_documentos()
        else:
            estado_es = "conectado"
            estado_indice = "no creado"
    except Exception as error:
        detalle = str(error)

    try:
        usuarios = len(cargar_usuarios())
    except Exception as error:
        usuarios = None
        detalle = detalle or str(error)

    operativo = estado_es == "conectado" and estado_indice == "disponible"

    return EstadoResponse(
        estado="ok" if operativo else "degradado",
        elasticsearch=estado_es,
        indice=INDEX_NAME,
        documentos_indexados=documentos,
        usuarios_cargados=usuarios,
        detalle=detalle,
    )


# ---------------------------------------------------------------------------
# Endpoints: RAG
# ---------------------------------------------------------------------------


@app.post("/ask", response_model=RespuestaResponse, tags=["RAG"])
def preguntar(peticion: PreguntaRequest) -> RespuestaResponse:
    """
    Responde una pregunta usando únicamente los chunks autorizados por RBAC.

    Si el usuario no tiene acceso a ninguna fuente relevante, no se llama
    al LLM y se devuelve un mensaje explicativo con la lista de fuentes vacía.
    """

    _obtener_usuario_o_404(peticion.user_id)

    try:
        resultado = responder(
            peticion.pregunta,
            peticion.user_id,
            top_k=peticion.top_k,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return RespuestaResponse(
        respuesta=resultado["respuesta"],
        fuentes=[Fuente(**fuente) for fuente in resultado["fuentes"]],
        error=resultado.get("error"),
    )


@app.post("/search", response_model=BusquedaResponse, tags=["RAG"])
def buscar(peticion: BusquedaRequest) -> BusquedaResponse:
    """
    Ejecuta el retrieval híbrido y devuelve los chunks autorizados.

    No genera respuesta con el LLM: sirve para inspeccionar qué contexto
    vería el asistente para un usuario concreto.
    """

    usuario = _obtener_usuario_o_404(peticion.user_id)

    try:
        chunks = hybrid_search(
            peticion.pregunta,
            peticion.user_id,
            top_k=peticion.top_k,
            candidates=peticion.candidates,
        )
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    resultados = [
        ChunkResponse(
            chunk_id=str(chunk.get("chunk_id", "")),
            content=str(chunk.get("content", "")),
            metadata=chunk.get("metadata") or {},
            score=_score_del_chunk(chunk),
        )
        for chunk in chunks
    ]

    return BusquedaResponse(
        user_id=peticion.user_id,
        rol=usuario.get("rol"),
        total=len(resultados),
        resultados=resultados,
    )


# ---------------------------------------------------------------------------
# Endpoints: identidad y RBAC
# ---------------------------------------------------------------------------


@app.get("/users", response_model=list[UsuarioResponse], tags=["Identidad"])
def listar_usuarios(
    rol: str | None = Query(
        default=None,
        description="Filtra los usuarios por rol.",
    ),
    estado: str | None = Query(
        default=None,
        description="Filtra por estado, por ejemplo 'Activo'.",
    ),
) -> list[UsuarioResponse]:
    """Lista los usuarios del directorio simulado."""

    usuarios = cargar_usuarios()

    if rol:
        usuarios = [
            usuario
            for usuario in usuarios
            if usuario.get("rol", "").lower() == rol.lower()
        ]

    if estado:
        usuarios = [
            usuario
            for usuario in usuarios
            if usuario.get("estado", "").lower() == estado.lower()
        ]

    return [
        UsuarioResponse(
            employee_id=usuario.get("employee_id", ""),
            usuario=usuario.get("usuario", ""),
            rol=usuario.get("rol", ""),
            nivel_acceso=usuario.get("nivel_acceso", ""),
            estado=usuario.get("estado", ""),
        )
        for usuario in usuarios
    ]


@app.get("/roles", response_model=list[dict[str, str]], tags=["Identidad"])
def listar_roles() -> list[dict[str, str]]:
    """Lista los roles definidos y su nivel de acceso."""

    return cargar_roles()


@app.get("/permissions", response_model=list[dict[str, str]], tags=["Identidad"])
def listar_permisos(
    rol: str | None = Query(
        default=None,
        description="Filtra la matriz de permisos por rol.",
    ),
) -> list[dict[str, str]]:
    """Devuelve la matriz de permisos por rol y área documental."""

    if rol:
        return obtener_permisos_rol(rol)

    return cargar_permisos()


@app.get(
    "/users/{user_id}/permissions",
    response_model=PermisosResponse,
    tags=["Identidad"],
)
def permisos_de_usuario(user_id: str) -> PermisosResponse:
    """Devuelve el rol y los permisos efectivos de un usuario."""

    usuario = _obtener_usuario_o_404(user_id)
    rol = obtener_rol(user_id) or ""

    return PermisosResponse(
        usuario=usuario.get("usuario", user_id),
        rol=rol,
        nivel_acceso=usuario.get("nivel_acceso", ""),
        estado=usuario.get("estado", ""),
        permisos=obtener_permisos_rol(rol) if rol else [],
    )


@app.post("/access/validate", response_model=AccesoResponse, tags=["Seguridad"])
def validar_acceso(peticion: AccesoRequest) -> AccesoResponse:
    """
    Valida si un usuario puede leer o descargar un documento y lo audita.

    El intento queda registrado en ``data/logs/accesos_rbac.csv``,
    tanto si se autoriza como si se deniega.
    """

    autorizado, motivo = validar_acceso_documento(
        peticion.user_id,
        peticion.documento,
        peticion.accion,
    )

    registrado = True

    try:
        registrar_acceso(
            peticion.user_id,
            peticion.documento,
            peticion.accion,
            autorizado,
            motivo,
        )
    except OSError:
        registrado = False

    return AccesoResponse(
        autorizado=autorizado,
        motivo=motivo,
        usuario=peticion.user_id,
        accion=peticion.accion,
        registrado_en_auditoria=registrado,
    )


@app.get(
    "/audit/logs",
    response_model=list[RegistroAuditoria],
    tags=["Seguridad"],
)
def listar_auditoria(
    usuario: str | None = Query(
        default=None,
        description="Filtra los registros por usuario.",
    ),
    resultado: Literal["PERMITIDO", "DENEGADO"] | None = Query(
        default=None,
        description="Filtra por resultado del intento de acceso.",
    ),
    limite: int = Query(
        default=50,
        ge=1,
        le=1000,
        description="Cantidad de registros más recientes a devolver.",
    ),
) -> list[RegistroAuditoria]:
    """Devuelve los últimos registros del log de auditoría RBAC."""

    if not AUDIT_PATH.exists():
        return []

    with AUDIT_PATH.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as archivo:
        registros = list(DictReader(archivo))

    if usuario:
        registros = [
            registro
            for registro in registros
            if registro.get("usuario", "").lower() == usuario.lower()
        ]

    if resultado:
        registros = [
            registro
            for registro in registros
            if registro.get("resultado", "") == resultado
        ]

    recientes = registros[-limite:]
    recientes.reverse()

    return [
        RegistroAuditoria(
            **{
                columna: registro.get(columna, "") or ""
                for columna in RegistroAuditoria.model_fields
            }
        )
        for registro in recientes
    ]



# ---------------------------------------------------------------------------
# Endpoints: analítica
# ---------------------------------------------------------------------------


@app.get("/analytics/dashboard", tags=["Analytics"])
def dashboard_analytics() -> dict[str, Any]:
    """Devuelve las métricas ejecutivas de Knowb2 Insights."""

    try:
        return obtener_dashboard()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"No fue posible obtener las métricas: {error}",
        ) from error

@app.get("/analytics/audit", tags=["Analytics"])
def audit_analytics() -> dict[str, Any]:
    """Devuelve el historial completo de auditoría."""

    try:
        return obtener_auditoria()

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"No fue posible obtener la auditoría: {error}",
        ) from error

# ---------------------------------------------------------------------------
# Endpoints: índice
# ---------------------------------------------------------------------------


@app.get("/index/stats", tags=["Índice"])
def estadisticas_indice() -> dict[str, Any]:
    """Informa el estado del índice consultado por el retrieval."""

    from src.search.index_manager import (
        INDEX_NAME,
        contar_documentos,
        indice_existe,
    )

    try:
        existe = indice_existe()

        return {
            "indice": INDEX_NAME,
            "existe": existe,
            "documentos": contar_documentos() if existe else 0,
        }
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.app:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
