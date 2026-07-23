"""Ejemplos ejecutables del RAG: retrieval híbrido -> RBAC -> LLM."""

from src.retrieval.rag import responder


def main() -> None:
    user_id = "carlos.rojas@novatel.com"
    question = "¿Qué descuento puedo ofrecer a un cliente grande?"
    resultado = responder(question, user_id)

    print(f"Usuario: {user_id}\nPregunta: {question}\n")
    print(f"Respuesta:\n{resultado['respuesta']}\n")

    print("Fuentes:")
    for fuente in resultado["fuentes"]:
        print(f"[{fuente['numero']}] {fuente['titulo']} ({fuente['document_id']}) | área: {fuente['area']}")


if __name__ == "__main__":
    main()
