from src.analytics.logger import registrar_consulta


def generar_datos():

    registrar_consulta(
        usuario="carlos.rojas@novatel.com",
        rol="Comercial",
        area_usuario="Comercial",
        pregunta="¿Qué descuentos puedo ofrecer?",
        documento_consultado="Política de descuentos",
        area_documento="Comercial",
        score=8.4,
        acceso_permitido=True,
        respuesta_exitosa=True,
        tiempo_respuesta=1.3,
        modelo_llm="OpenAI"
    )

    registrar_consulta(
        usuario="carlos.rojas@novatel.com",
        rol="Comercial",
        area_usuario="Comercial",
        pregunta="Contrato marco cloud",
        documento_consultado="",
        area_documento="Jurídica",
        score=9.1,
        acceso_permitido=False,
        motivo_bloqueo="Nivel insuficiente",
        respuesta_exitosa=False,
        tiempo_respuesta=1.7,
        modelo_llm="OpenAI"
    )

    registrar_consulta(
        usuario="valeria.mendez@novatel.com",
        rol="Dirección",
        area_usuario="Dirección",
        pregunta="Contrato marco cloud",
        documento_consultado="Contrato Marco Cloud",
        area_documento="Jurídica",
        score=9.3,
        acceso_permitido=True,
        respuesta_exitosa=True,
        tiempo_respuesta=1.2,
        modelo_llm="OpenAI"
    )

    registrar_consulta(
        usuario="ana.torres@novatel.com",
        rol="RRHH",
        area_usuario="RRHH",
        pregunta="Vacaciones",
        documento_consultado="Política de Vacaciones",
        area_documento="RRHH",
        score=8.1,
        acceso_permitido=True,
        respuesta_exitosa=True,
        tiempo_respuesta=0.9,
        modelo_llm="OpenAI"
    )

    print("Datos simulados creados correctamente.")


if __name__ == "__main__":
    generar_datos()