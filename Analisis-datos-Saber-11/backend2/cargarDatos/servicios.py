
from .etl import (
    extraer_datos,
    seleccionar_hojas,
    unir_hojas,
    normalizar_columnas,
    limpiar_datos,
    validar_estructura,
    diagnosticar_datos,
    filtrar_popayan,
    filtrar_oficiales,
    transformar_datos,
    validar_datos,
    identificar_codigos_dane,
    procesar_referencia,
    extraer_anio_excel
)


def ejecutar_etl(archivo, extension, referencia=None):

    # Extraer los datos
    datos = extraer_datos(archivo, extension)

    # Procesar según el tipo de archivo
    if extension == "xlsx":

        # Extraer el año registrado en el Excel
        anio_excel = extraer_anio_excel(datos)

        # Validar que el funcionario indique el año
        if not referencia:
            raise ValueError(
                "Debes indicar el año de presentación de las pruebas."
            )

        # Obtener el año y el período opcional
        anio, periodo = procesar_referencia(referencia)

        # Verificar que el año coincida con el archivo
        if anio_excel is not None and anio != anio_excel:
            raise ValueError(
                f"El año del examen es {anio_excel}, no {anio}."
            )

        # Seleccionar y unir las hojas necesarias
        hojas = seleccionar_hojas(datos)
        datos = unir_hojas(hojas)

        # Construir la referencia según la información disponible
        if periodo is not None:
            datos["periodo_icfes"] = f"{anio}-{periodo}"
        else:
            datos["periodo_icfes"] = str(anio)

    elif extension == "csv":

        # Normalizar las columnas del CSV
        datos = normalizar_columnas(datos)

    # Limpiar los registros
    datos = limpiar_datos(datos)

    # Validar la estructura
    validar_estructura(datos, extension)

    # Obtener diagnóstico general
    diagnostico = diagnosticar_datos(datos)

    # Filtrar instituciones de Popayán
    datos = filtrar_popayan(datos)

    # Filtrar instituciones oficiales
    datos = filtrar_oficiales(datos)

    if datos.empty:
        raise ValueError(
            "No se encontraron instituciones oficiales de Popayán."
        )

    # Transformar los datos
    datos = transformar_datos(datos)

    # Identificar códigos DANE
    datos = identificar_codigos_dane(datos)

    # Validar los resultados
    errores = validar_datos(datos)

    return {
        "datos": datos,
        "diagnostico": diagnostico,
        "errores": errores
    }
