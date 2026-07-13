"""
Lógica inicial del modelo RBAC.
"""

from src.security.data_loader import (
    cargar_usuarios, cargar_permisos,
)


def buscar_usuario(
    usuario_buscado: str,
) -> dict[str, str] | None:
    """
    Busca un usuario por su correo o identificador de usuario.
    """

    usuarios = cargar_usuarios()

    for usuario in usuarios:
        correo = usuario.get("usuario", "")

        if correo.lower() == usuario_buscado.lower():
            return usuario

    return None

def obtener_rol(usuario_buscado):

    usuario = buscar_usuario(usuario_buscado)

    if usuario is None:
        return None

    return usuario["rol"]

def obtener_permisos_rol(rol_buscado: str) -> list[dict[str, str]]:
    """
    Devuelve todos los permisos asociados a un rol.
    """

    permisos = cargar_permisos()
    permisos_del_rol = []

    for permiso in permisos:
        rol_permiso = permiso.get("rol", "")

        if rol_permiso.lower() == rol_buscado.lower():
            permisos_del_rol.append(permiso)

    return permisos_del_rol

def puede_leer_area(usuario_buscado: str, area: str) -> bool:
    """
    Determina si un usuario puede leer un área documental.
    """

    rol = obtener_rol(usuario_buscado)

    if rol is None:
        return False

    permisos = obtener_permisos_rol(rol)

    for permiso in permisos:

        if (
            permiso["area_documental"].lower() == area.lower()
            and permiso["puede_leer"] == "SI"
        ):
            return True

    return False

def puede_descargar_area(usuario_buscado: str, area: str) -> bool:

    rol = obtener_rol(usuario_buscado)

    if rol is None:
        return False

    permisos = obtener_permisos_rol(rol)

    for permiso in permisos:

        if (
            permiso["area_documental"].lower() == area.lower()
            and permiso["puede_descargar"] == "SI"
        ):
            return True

    return False

def validar_acceso_documento(
    usuario_buscado: str,
    documento: dict[str, object],
    accion: str = "leer",
) -> tuple[bool, str]:
    """
    Valida si un usuario puede leer o descargar un documento.

    El documento debe contener:
    - area
    - nivel_acceso
    - titulo
    """

    usuario = buscar_usuario(usuario_buscado)

    if usuario is None:
        return False, "Usuario no encontrado."

    if usuario.get("estado", "").lower() != "activo":
        return False, "Usuario inactivo."

    try:
        nivel_usuario = int(usuario.get("nivel_acceso", 0))
        nivel_documento = int(documento.get("nivel_acceso", 0))
    except (TypeError, ValueError):
        return False, "Nivel de acceso inválido."

    if nivel_usuario < nivel_documento:
        return False, "Nivel de acceso insuficiente."

    area = str(documento.get("area", "")).lower()

    if accion == "leer":
        permitido = puede_leer_area(usuario_buscado, area)
    elif accion == "descargar":
        permitido = puede_descargar_area(usuario_buscado, area)
    else:
        return False, f"Acción no reconocida: {accion}"

    if permitido:
        return True, "Acceso autorizado."

    return False, f"El rol no tiene permiso para {accion} en el área {area}."
