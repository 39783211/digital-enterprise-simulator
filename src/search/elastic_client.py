"""
Cliente de conexión con Elasticsearch.
"""

from elasticsearch import Elasticsearch


# "127.0.0.1" en vez de "localhost": en Windows, resolver "localhost" intenta
# primero IPv6 (::1) y, si no hay nada escuchando ahí, tarda ~16s en hacer
# fallback a IPv4 antes de fallar. Usar la IP evita ese retraso.
ELASTICSEARCH_URL = "http://127.0.0.1:9200"


def obtener_cliente() -> Elasticsearch:
    """
    Crea un cliente y verifica la conexión con Elasticsearch.
    """

    cliente = Elasticsearch(
        ELASTICSEARCH_URL,
        request_timeout=30,
    )

    if not cliente.ping():
        raise ConnectionError(
            "No fue posible conectar con Elasticsearch "
            f"en {ELASTICSEARCH_URL}."
        )

    return cliente


if __name__ == "__main__":
    cliente = obtener_cliente()
    informacion = cliente.info()

    print("=" * 60)
    print("CONEXIÓN CON ELASTICSEARCH")
    print("=" * 60)
    print(f"Nodo: {informacion['name']}")
    print(f"Clúster: {informacion['cluster_name']}")
    print(f"Versión: {informacion['version']['number']}")
    print("Conexión correcta.")
    