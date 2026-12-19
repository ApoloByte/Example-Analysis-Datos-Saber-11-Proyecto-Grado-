from .graficas import AREAS, obtener_promedios_instituciones


# ================= CLASIFICACIÓN =================

def clasificar_desempeno(puntaje):
    if puntaje >= 65:
        return "alto"
    elif puntaje >= 50:
        return "intermedio"
    return "bajo"


# ================= ANÁLISIS INSTITUCIONAL =================

def analizar_desempeno(datos, area):

    if area not in AREAS:
        raise ValueError("Debes seleccionar un componente válido.")

    promedios = obtener_promedios_instituciones(datos, area)

    total = len(promedios)
    promedio_general = round(float(promedios.mean()), 2)

    categorias = {
        "alto": [],
        "intermedio": [],
        "bajo": []
    }

    # Clasificar cada institución según su puntaje
    for institucion, puntaje in promedios.items():

        desempeno = clasificar_desempeno(puntaje)

        categorias[desempeno].append({
            "institucion": institucion,
            "puntaje": round(float(puntaje), 2)
        })

    # Calcular cantidades y porcentajes
    resumen = {}

    for categoria, instituciones in categorias.items():

        cantidad = len(instituciones)

        resumen[categoria] = {
            "cantidad": cantidad,
            "porcentaje": round(cantidad / total * 100, 2),
            "instituciones": instituciones
        }

    # Generar el análisis descriptivo
    descripcion = generar_descripcion(
        AREAS[area],
        total,
        promedio_general,
        resumen
    )

    return {
        "area": area,
        "nombre_area": AREAS[area],
        "total_instituciones": total,
        "promedio_general": promedio_general,
        "desempeno": resumen,
        "descripcion": descripcion
    }


# ================= REDACCIÓN AUTOMÁTICA =================

def generar_descripcion(area, total, promedio, resumen):

    alto = resumen["alto"]["cantidad"]
    intermedio = resumen["intermedio"]["cantidad"]
    bajo = resumen["bajo"]["cantidad"]

    introduccion = (
        f"De acuerdo con los resultados del componente de {area}, "
        f"se analizaron {total} instituciones educativas oficiales, "
        f"obteniendo una media institucional de {promedio:.2f} puntos."
    )

    destacados = (
        f"Se identificaron {alto} instituciones educativas "
        f"con puntajes iguales o superiores a 65, "
        f"representadas en color verde en la gráfica comparativa."
        if alto > 0 else
        "No se identificaron instituciones en el rango de desempeño alto."
    )

    nivel_intermedio = (
        f"Por otra parte, {intermedio} instituciones se encuentran "
        f"en el rango de desempeño intermedio, con puntajes "
        f"desde 50 hasta menos de 65."
    )

    oportunidades = (
        f"Asimismo, se identificaron {bajo} instituciones educativas "
        f"con puntajes inferiores a 50, representadas en color rojo. "
        f"Estos resultados permiten identificar oportunidades "
        f"de fortalecimiento académico en el componente evaluado."
        if bajo > 0 else
        "No se identificaron instituciones con puntajes inferiores a 50."
    )

    return {
        "introduccion": introduccion,
        "destacados": destacados,
        "intermedio": nivel_intermedio,
        "oportunidades": oportunidades
    }