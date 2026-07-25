"""
Servicio de búsqueda empresarial con control RBAC.

Busca documentos en Elasticsearch y devuelve:
- documentos autorizados para el usuario;
- documentos bloqueados por RBAC para fines de auditoría y demostración.
"""

from src.search.elastic_client import obtener_cliente
from src.search.index_manager import INDEX_NAME
from src.security.rbac import validar_acceso_documento


def buscar_documentos(
    consulta: str,
    usuario: str,
    limite: int = 5,
    candidatos: int = 20,
) -> tuple[list[dict], list[dict]]:
    """
    Busca documentos en Elasticsearch y aplica RBAC.

    Args:
        consulta:
            Texto que desea buscar el usuario.

        usuario:
            Correo o identificador del usuario.

        limite:
            Cantidad máxima de documentos autorizados
            que se devolverán.

        candidatos:
            Cantidad de resultados que Elasticsearch
            evaluará antes de aplicar RBAC.

    Returns:
        Una tupla con:
        - lista de documentos autorizados;
        - lista de documentos bloqueados.
    """

    consulta = consulta.strip()
    usuario = usuario.strip()

    if not consulta or not usuario:
        return [], []

    cliente = obtener_cliente()

    respuesta = cliente.search(
        index=INDEX_NAME,
        query={
            "bool": {
                "should": [
                    {
                        "match_phrase": {
                            "titulo": {
                                "query": consulta,
                                "boost": 10,
                            }
                        }
                    },
                    {
                        "match": {
                            "titulo": {
                                "query": consulta,
                                "boost": 5,
                            }
                        }
                    },
                    {
                        "match": {
                            "contenido": {
                                "query": consulta,
                                "boost": 1,
                            }
                        }
                    },
                ],
                "minimum_should_match": 1,
                "filter": [
                    {
                        "term": {
                            "estado": "vigente",
                        }
                    }
                ],
            }
        },
        size=candidatos,
    )

    autorizados: list[dict] = []
    bloqueados: list[dict] = []

    for hit in respuesta["hits"]["hits"]:
        documento = hit["_source"].copy()
        documento["score"] = hit["_score"]

        permitido, motivo = validar_acceso_documento(
            usuario_buscado=usuario,
            documento=documento,
            accion="leer",
        )

        if permitido:
            documento["autorizacion"] = motivo
            autorizados.append(documento)

            if len(autorizados) >= limite:
                break

        else:
            documento["motivo_bloqueo"] = motivo
            bloqueados.append(documento)

    return autorizados, bloqueados