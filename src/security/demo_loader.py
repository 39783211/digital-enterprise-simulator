"""
Demostración de carga de usuarios, roles, permisos
y pruebas del módulo RBAC.
"""

from src.security.data_loader import (
    cargar_usuarios,
    cargar_roles,
    cargar_permisos,
)

from src.security.rbac import (
    buscar_usuario,
    obtener_rol,
    obtener_permisos_rol,
    puede_leer_area,
    puede_descargar_area,
    validar_acceso_documento,
)

from src.security.audit import registrar_acceso

def mostrar_datos() -> None:
    """Carga los datos y ejecuta pruebas del módulo RBAC."""

    usuarios = cargar_usuarios()
    roles = cargar_roles()
    permisos = cargar_permisos()

    print("=" * 60)
    print("DIGITAL ENTERPRISE SIMULATOR")
    print("MÓDULO DE SEGURIDAD")
    print("=" * 60)

    print(f"\nUsuarios cargados: {len(usuarios)}")
    print(f"Roles cargados: {len(roles)}")
    print(f"Permisos cargados: {len(permisos)}")

    print("\nPrimer usuario:")
    print(usuarios[0])

    print("\nPrimer rol:")
    print(roles[0])

    print("\nPrimer permiso:")
    print(permisos[0])

    correo = "carlos.rojas@novatel.com"

    print("\n" + "=" * 60)
    print("BÚSQUEDA DE USUARIO")
    print("=" * 60)

    usuario = buscar_usuario(correo)

    if usuario is not None:
        print("Usuario encontrado:")
        print(usuario)
    else:
        print("Usuario no encontrado.")

    print("\n" + "=" * 60)
    print("ROL DEL USUARIO")
    print("=" * 60)

    rol = obtener_rol(correo)

    if rol is not None:
        print(f"Rol: {rol}")
    else:
        print("No fue posible obtener el rol.")

    print("\n" + "=" * 60)
    print("PERMISOS DEL ROL")
    print("=" * 60)

    if rol is not None:
        permisos_rol = obtener_permisos_rol(rol)

        print(f"Rol: {rol}")
        print(f"Cantidad de permisos: {len(permisos_rol)}")

        for permiso in permisos_rol:
            print(permiso)
    else:
        print("No fue posible obtener los permisos.")

    print("\n" + "=" * 60)
    print("PRUEBAS DE ACCESO")
    print("=" * 60)

    print("¿Carlos puede leer Comercial?")
    print(puede_leer_area(correo, "comercial"))

    print("\n¿Carlos puede leer Jurídica?")
    print(puede_leer_area(correo, "juridica"))

    print("\n¿Carlos puede leer RRHH?")
    print(puede_leer_area(correo, "rrhh"))

    print("\n" + "=" * 60)
    print("PRUEBAS DE DESCARGA")
    print("=" * 60)

    print("¿Carlos puede descargar documentos de Comercial?")
    print(puede_descargar_area(correo, "comercial"))

    print("\n¿Carlos puede descargar documentos del CRM?")
    print(puede_descargar_area(correo, "crm"))

    print("\n¿Carlos puede descargar documentos de Jurídica?")
    print(puede_descargar_area(correo, "juridica"))

    print("\nDemostración completada correctamente.")

    print("\n" + "=" * 60)
    print("PRUEBAS DE ACCESO A DOCUMENTOS")
    print("=" * 60)

    documento_comercial = {
        "titulo": "Política de descuentos comerciales",
        "area": "comercial",
        "nivel_acceso": 3,
    }

    documento_juridico = {
        "titulo": "Contrato marco de servicios cloud",
        "area": "juridica",
        "nivel_acceso": 5,
    }

    permitido, motivo = validar_acceso_documento(
        correo,
        documento_comercial,
        accion="leer",
    )

    print(f"\nDocumento: {documento_comercial['titulo']}")
    print(f"Resultado: {permitido}")
    print(f"Motivo: {motivo}")

    permitido, motivo = validar_acceso_documento(
        correo,
        documento_juridico,
        accion="leer",
    )

    print(f"\nDocumento: {documento_juridico['titulo']}")
    print(f"Resultado: {permitido}")
    print(f"Motivo: {motivo}")

    permitido, motivo = validar_acceso_documento(
    correo,
    documento_comercial,
    accion="leer",
)

    print(f"\nDocumento: {documento_comercial['titulo']}")
    print(f"Resultado: {permitido}")
    print(f"Motivo: {motivo}")

    registrar_acceso(
    usuario=correo,
    documento=documento_comercial,
    accion="leer",
    permitido=permitido,
    motivo=motivo,
)

    permitido, motivo = validar_acceso_documento(
    correo,
    documento_juridico,
    accion="leer",
)

    print(f"\nDocumento: {documento_juridico['titulo']}")
    print(f"Resultado: {permitido}")
    print(f"Motivo: {motivo}")

    registrar_acceso(
    usuario=correo,
    documento=documento_juridico,
    accion="leer",
    permitido=permitido,
    motivo=motivo,
)    


if __name__ == "__main__":
    mostrar_datos()

   
