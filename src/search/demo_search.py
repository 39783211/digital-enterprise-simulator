"""
Demostración del buscador empresarial con RBAC.
"""

from src.search.search_service import buscar_documentos


def mostrar_resultados(
    consulta: str,
    usuario: str,
) -> None:
    """Ejecuta una búsqueda y muestra resultados autorizados."""

    resultados, bloqueados = buscar_documentos(
        consulta=consulta,
        usuario=usuario,
        limite=5,
    )

    if bloqueados:
        print("\nDocumentos bloqueados por RBAC:")

        for documento in bloqueados:
            print(
                f"- {documento['titulo']} "
                f"({documento['area']}) → "
                f"{documento['motivo_bloqueo']}"
            )


    print("=" * 70)
    print(f"USUARIO:  {usuario}")
    print(f"CONSULTA: {consulta}")
    print("=" * 70)

    if not resultados:
        print(
            "\nNo se encontraron documentos autorizados "
            "para este usuario."
        )
        return

    for posicion, documento in enumerate(
        resultados,
        start=1,
    ):
        print(f"\nResultado {posicion}")
        print(f"Título: {documento['titulo']}")
        print(f"Área: {documento['area']}")
        print(
            f"Nivel de acceso: "
            f"{documento['nivel_acceso']}"
        )
        print(f"Tipo: {documento['tipo']}")
        print(f"Score: {documento['score']}")
        print(
            f"Autorización: "
            f"{documento['autorizacion']}"
        )


if __name__ == "__main__":
    usuario_comercial = "carlos.rojas@novatel.com"

    print("\nPRUEBA 1: DOCUMENTO COMERCIAL\n")

    mostrar_resultados(
        consulta="descuentos para clientes",
        usuario=usuario_comercial,
    )

    print("\n\nPRUEBA 2: DOCUMENTO JURÍDICO\n")

    mostrar_resultados(
        consulta="contrato marco de servicios cloud",
        usuario=usuario_comercial,
    )

    print("\n\nPRUEBA 3: USUARIO DIRECCION\n")

    usuario_admin = "valeria.mendez@novatel.com"

    mostrar_resultados(
        consulta="contrato marco de servicios cloud",
        usuario=usuario_admin,
)