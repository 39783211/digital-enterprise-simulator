"""API HTTP para consultar el RAG (retrieval híbrido + RBAC + LLM) desde un frontend."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.retrieval.rag import responder

app = FastAPI(title="Novatel RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: restringir al dominio del frontend.
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    pregunta: str
    usuario: str  # correo/identificador del empleado, usado para aplicar RBAC


class Fuente(BaseModel):
    numero: int
    titulo: str | None
    document_id: str | None
    area: str | None


class QueryResponse(BaseModel):
    pregunta: str
    respuesta: str
    fuentes: list[Fuente]


@app.post("/preguntar", response_model=QueryResponse)
async def endpoint_rag(request: QueryRequest) -> QueryResponse:
    try:
        resultado = responder(request.pregunta, request.usuario)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al procesar la consulta: {e}")

    return QueryResponse(
        pregunta=request.pregunta,
        respuesta=resultado["respuesta"],
        fuentes=resultado["fuentes"],
    )
