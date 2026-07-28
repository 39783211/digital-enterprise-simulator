"""Cliente de conexión con Elasticsearch para el módulo de retrieval."""

import os

from dotenv import load_dotenv
from elasticsearch import Elasticsearch

load_dotenv()

# "127.0.0.1" en vez de "localhost": en Windows, resolver "localhost" intenta
# primero IPv6 (::1) y, si no hay nada escuchando ahí, tarda ~16s en hacer
# fallback a IPv4 antes de fallar. Usar la IP evita ese retraso.
ELASTICSEARCH_URL = os.getenv("ELASTICSEARCH_URL", "http://127.0.0.1:9200")

_client: Elasticsearch | None = None


def obtener_cliente() -> Elasticsearch:
    """Devuelve un cliente Elasticsearch reutilizable, verificando la conexión."""
    global _client
    if _client is not None:
        return _client

    cliente = Elasticsearch(ELASTICSEARCH_URL, request_timeout=30)
    if not cliente.ping():
        raise ConnectionError(f"No fue posible conectar con Elasticsearch en {ELASTICSEARCH_URL}.")

    _client = cliente
    return _client


if __name__ == "__main__":
    cliente = obtener_cliente()
    informacion = cliente.info()
    print(f"Nodo: {informacion['name']} | Clúster: {informacion['cluster_name']} | Versión: {informacion['version']['number']}")
