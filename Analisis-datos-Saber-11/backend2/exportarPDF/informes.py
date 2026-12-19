# Módulo creado para construir los datos del informe del dashboard integral.
# Reutiliza las gráficas existentes y calcula los indicadores con los
# registros filtrados que envía el frontend.

from datetime import datetime
from io import BytesIO
from statistics import mean, median

from resultados.graficas import (
    grafica_caja_bigotes,
    grafica_circular_areas,
    grafica_comparacion_instituciones,
    grafica_evolucion_anual,
    grafica_mapa_calor_instituciones,
    grafica_promedio_areas,
    grafica_ranking_instituciones,
)


# Catálogo de áreas evaluadas en Saber 11; se usa para calcular promedios
# y para etiquetar las gráficas y los informes.
AREAS = {
    "lectura_critica": "Lectura crítica",
    "matematicas": "Matemáticas",
    "ciencias_sociales": "Sociales y ciudadanas",
    "ciencias_naturales": "Ciencias naturales",
    "ingles": "Inglés",
}

# Define qué gráficas se incluyen en cada alcance de exportación.
# "completo" exporta todas; las demás secciones agrupan gráficas afines.
SECCIONES = {
    "completo": [
        "promedio_areas",
        "circular",
        "comparacion",
        "ranking",
        "mapa_calor",
        "evolucion",
        "caja_bigotes",
    ],
    "resumen": [
        "promedio_areas",
        "circular",
    ],
    "instituciones": [
        "comparacion",
        "ranking",
        "mapa_calor",
        "caja_bigotes",
    ],
    "historico": [
        "evolucion",
    ],
}

ETIQUETAS_SECCIONES = {
    "completo": "Dashboard completo",
    "resumen": "Resumen y áreas",
    "instituciones": "Instituciones educativas",
    "historico": "Análisis histórico",
}

ETIQUETAS_FILTROS = {
    "anio": "Año",
    "periodo": "Periodo",
    "institucion": "Institución educativa",
    "municipio": "Municipio",
    "departamento": "Departamento",
    "naturaleza": "Naturaleza",
}


def _numero(valor):
    """Convierte un valor en número y descarta nulos o textos no numéricos."""
    if valor is None or isinstance(valor, bool):
        return None

    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None

    if numero != numero:
        return None

    return numero


def _entero(valor):
    numero = _numero(valor)

    if numero is None:
        return None

    return int(numero)


def _promedio(valores):
    validos = [valor for valor in valores if valor is not None]
    return mean(validos) if validos else None


def _formatear(valor, decimales=1):
    if valor is None:
        return "Sin datos"

    return f"{valor:.{decimales}f}"


# Aplica en el backend los mismos filtros del dashboard para que el informe
# no pueda incluir registros distintos a los que el usuario está viendo.
def filtrar_registros(registros, filtros):
    """Aplica los filtros del dashboard antes de construir el informe."""
    filtros = filtros or {}
    resultado = list(registros)

    comparaciones = {
        "anio": lambda registro, valor: (
            _entero(registro.get("anio")) == _entero(valor)
        ),
        "periodo": lambda registro, valor: (
            _entero(registro.get("periodo")) == _entero(valor)
        ),
        "institucion": lambda registro, valor: (
            str(registro.get("nombre_institucion") or "") == str(valor)
        ),
        "municipio": lambda registro, valor: (
            str(registro.get("ciudad") or "") == str(valor)
        ),
        "departamento": lambda registro, valor: (
            str(registro.get("departamento") or "") == str(valor)
        ),
        "naturaleza": lambda registro, valor: (
            str(registro.get("naturaleza") or "") == str(valor)
        ),
    }

    for clave, comparar in comparaciones.items():
        valor = filtros.get(clave)

        if valor is None:
            continue

        texto = str(valor).strip()

        if texto == "" or texto.lower() in ("todos", "todas"):
            continue

        resultado = [
            registro
            for registro in resultado
            if comparar(registro, texto)
        ]

    return resultado


def promedios_por_area(registros):
    """Calcula el promedio de cada área con los puntajes disponibles."""
    promedios = {}

    for clave in AREAS:
        valores = [
            _numero(registro.get(clave))
            for registro in registros
        ]
        promedios[clave] = _promedio(valores)

    return promedios


def promedios_por_institucion(registros, area):
    """Calcula el promedio de una institución en el área seleccionada."""
    grupos = {}

    for registro in registros:
        nombre = str(registro.get("nombre_institucion") or "").strip()
        valor = _numero(registro.get(area))

        if not nombre or valor is None:
            continue

        grupos.setdefault(nombre, []).append(valor)

    return {
        nombre: mean(valores)
        for nombre, valores in grupos.items()
        if valores
    }


def evolucion_anual(registros, area):
    """Calcula el promedio anual del área seleccionada."""
    grupos = {}

    for registro in registros:
        anio = _entero(registro.get("anio"))
        valor = _numero(registro.get(area))

        if anio is None or valor is None:
            continue

        grupos.setdefault(anio, []).append(valor)

    return {
        anio: mean(valores)
        for anio, valores in sorted(grupos.items())
    }


# Calcula los indicadores numéricos del informe a partir de los registros
# ya filtrados: promedios, instituciones, años y variación histórica.
def calcular_indicadores(registros, area):
    """Reúne los indicadores que se muestran en el dashboard y el informe."""
    promedios = promedios_por_area(registros)
    areas_validas = [
        (clave, valor)
        for clave, valor in promedios.items()
        if valor is not None
    ]

    promedio_general = (
        mean([valor for _, valor in areas_validas])
        if areas_validas
        else None
    )

    mejor_area = max(areas_validas, key=lambda item: item[1]) if areas_validas else None
    menor_area = min(areas_validas, key=lambda item: item[1]) if areas_validas else None

    nombres = {
        str(registro.get("nombre_institucion")).strip()
        for registro in registros
        if registro.get("nombre_institucion")
    }

    anios = sorted({
        anio
        for anio in (
            _entero(registro.get("anio"))
            for registro in registros
        )
        if anio is not None
    })

    periodos = sorted({
        periodo
        for periodo in (
            _entero(registro.get("periodo"))
            for registro in registros
        )
        if periodo is not None
    })

    instituciones_area = promedios_por_institucion(registros, area)
    instituciones_ordenadas = sorted(
        instituciones_area.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    mejores_instituciones = instituciones_ordenadas[:5]
    restantes = instituciones_ordenadas[5:]
    menores_instituciones = list(reversed(restantes[-5:]))

    valores_area = [
        valor
        for valor in (
            _numero(registro.get(area))
            for registro in registros
        )
        if valor is not None
    ]

    evolucion = evolucion_anual(registros, area)
    variacion = None

    if len(evolucion) >= 2:
        anios_evolucion = sorted(evolucion)
        anio_inicial = anios_evolucion[0]
        anio_final = anios_evolucion[-1]
        valor_inicial = evolucion[anio_inicial]
        valor_final = evolucion[anio_final]

        variacion = {
            "anio_inicial": anio_inicial,
            "anio_final": anio_final,
            "inicial": valor_inicial,
            "final": valor_final,
            "diferencia": valor_final - valor_inicial,
        }

    return {
        "total_registros": len(registros),
        "total_instituciones": len(nombres),
        "anios": anios,
        "periodos": periodos,
        "promedios": promedios,
        "promedio_general": promedio_general,
        "mejor_area": mejor_area,
        "menor_area": menor_area,
        "area": area,
        "area_label": AREAS[area],
        "promedio_area": promedios.get(area),
        "mejores_instituciones": mejores_instituciones,
        "menores_instituciones": menores_instituciones,
        "mejor_institucion": (
            instituciones_ordenadas[0]
            if instituciones_ordenadas
            else None
        ),
        "menor_institucion": (
            instituciones_ordenadas[-1]
            if instituciones_ordenadas
            else None
        ),
        "valores_area": valores_area,
        "minimo_area": min(valores_area) if valores_area else None,
        "mediana_area": median(valores_area) if valores_area else None,
        "maximo_area": max(valores_area) if valores_area else None,
        "evolucion": evolucion,
        "variacion": variacion,
    }


# Texto legible del periodo analizado para portada y encabezados.
def periodo_texto(indicadores):
    anios = indicadores["anios"]

    if not anios:
        return "Sin datos"

    if len(anios) == 1:
        return str(anios[0])

    return f"{anios[0]} - {anios[-1]}"


# Resume los filtros aplicados y la sección exportada para mostrarlos en el informe.
def filtros_texto(filtros, area, seccion):
    resultado = {
        "Área de análisis": AREAS[area],
        "Sección del informe": ETIQUETAS_SECCIONES[seccion],
    }

    for clave, etiqueta in ETIQUETAS_FILTROS.items():
        valor = (filtros or {}).get(clave)

        if valor is None:
            continue

        texto = str(valor).strip()

        if texto == "" or texto.lower() in ("todos", "todas"):
            continue

        resultado[etiqueta] = texto

    return resultado


def indicadores_reporte(indicadores):
    mejor_area = indicadores["mejor_area"]
    menor_area = indicadores["menor_area"]
    mejor_institucion = indicadores["mejor_institucion"]
    menor_institucion = indicadores["menor_institucion"]
    variacion = indicadores["variacion"]

    datos = [
        {
            "nombre": "Registros analizados",
            "valor": str(indicadores["total_registros"]),
        },
        {
            "nombre": "Instituciones educativas",
            "valor": str(indicadores["total_instituciones"]),
        },
        {
            "nombre": "Años analizados",
            "valor": periodo_texto(indicadores),
        },
        {
            "nombre": "Periodos",
            "valor": (
                ", ".join(str(periodo) for periodo in indicadores["periodos"])
                if indicadores["periodos"]
                else "Sin datos"
            ),
        },
        {
            "nombre": "Promedio general de las áreas",
            "valor": _formatear(indicadores["promedio_general"]),
        },
        {
            "nombre": "Área con mayor promedio",
            "valor": (
                f"{AREAS[mejor_area[0]]}: {_formatear(mejor_area[1])}"
                if mejor_area
                else "Sin datos"
            ),
        },
        {
            "nombre": "Área con menor promedio",
            "valor": (
                f"{AREAS[menor_area[0]]}: {_formatear(menor_area[1])}"
                if menor_area
                else "Sin datos"
            ),
        },
        {
            "nombre": f"Promedio de {indicadores['area_label']}",
            "valor": _formatear(indicadores["promedio_area"]),
        },
        {
            "nombre": f"Institución con mayor promedio en {indicadores['area_label']}",
            "valor": (
                f"{mejor_institucion[0]}: {_formatear(mejor_institucion[1])}"
                if mejor_institucion
                else "Sin datos"
            ),
        },
        {
            "nombre": f"Institución con menor promedio en {indicadores['area_label']}",
            "valor": (
                f"{menor_institucion[0]}: {_formatear(menor_institucion[1])}"
                if menor_institucion
                else "Sin datos"
            ),
        },
    ]

    if variacion:
        datos.append({
            "nombre": (
                f"Variación de {indicadores['area_label']} "
                f"({variacion['anio_inicial']} - {variacion['anio_final']})"
            ),
            "valor": (
                f"{_formatear(variacion['inicial'])} → "
                f"{_formatear(variacion['final'])} "
                f"({variacion['diferencia']:+.1f} puntos)"
            ),
        })

    return datos


# Redacta conclusiones basadas únicamente en los indicadores calculados,
# evitando inventar categorías o resultados cuando faltan datos.
def generar_conclusiones(indicadores):
    conclusiones = []

    conclusiones.append(
        f"El conjunto analizado está compuesto por "
        f"{indicadores['total_registros']} registros correspondientes a "
        f"{indicadores['total_instituciones']} instituciones educativas."
    )

    if indicadores["promedio_general"] is not None:
        conclusiones.append(
            f"El promedio general de las áreas evaluadas es "
            f"{_formatear(indicadores['promedio_general'])} puntos."
        )

    if indicadores["mejor_area"] and indicadores["menor_area"]:
        mejor_area, mejor_valor = indicadores["mejor_area"]
        menor_area, menor_valor = indicadores["menor_area"]

        conclusiones.append(
            f"El área con el mayor promedio es {AREAS[mejor_area]} "
            f"con {_formatear(mejor_valor)} puntos, mientras que "
            f"{AREAS[menor_area]} presenta el menor promedio con "
            f"{_formatear(menor_valor)} puntos."
        )

    if indicadores["promedio_area"] is not None:
        conclusiones.append(
            f"En {indicadores['area_label']}, el promedio de los registros "
            f"filtrados es {_formatear(indicadores['promedio_area'])} puntos."
        )

    if indicadores["mejor_institucion"]:
        nombre, valor = indicadores["mejor_institucion"]
        conclusiones.append(
            f"La institución con el mayor promedio en "
            f"{indicadores['area_label']} es {nombre}, con "
            f"{_formatear(valor)} puntos."
        )

    if indicadores["menor_institucion"]:
        nombre, valor = indicadores["menor_institucion"]
        conclusiones.append(
            f"La institución con el menor promedio en "
            f"{indicadores['area_label']} es {nombre}, con "
            f"{_formatear(valor)} puntos."
        )

    variacion = indicadores["variacion"]

    if variacion:
        conclusiones.append(
            f"Entre {variacion['anio_inicial']} y "
            f"{variacion['anio_final']}, el promedio de "
            f"{indicadores['area_label']} pasó de "
            f"{_formatear(variacion['inicial'])} a "
            f"{_formatear(variacion['final'])} puntos, lo que representa "
            f"una variación de {variacion['diferencia']:+.1f} puntos."
        )

    conclusiones.append(
        "Las conclusiones anteriores describen exclusivamente los "
        "registros incluidos en el informe y los filtros aplicados."
    )

    return conclusiones


def _imagen_bytes(funcion, *args):
    return BytesIO(funcion(*args))


def _datos_promedios(indicadores):
    return [
        f"{AREAS[clave]}: {_formatear(valor)}"
        for clave, valor in indicadores["promedios"].items()
        if valor is not None
    ]


def _datos_instituciones(indicadores):
    datos = []

    if indicadores["mejores_instituciones"]:
        datos.append("Mejores promedios:")
        datos.extend(
            f"{nombre}: {_formatear(valor)}"
            for nombre, valor in indicadores["mejores_instituciones"]
        )

    if indicadores["menores_instituciones"]:
        datos.append("Menores promedios:")
        datos.extend(
            f"{nombre}: {_formatear(valor)}"
            for nombre, valor in indicadores["menores_instituciones"]
        )

    return datos


# Reutiliza las siete funciones de graficación existentes y devuelve, por
# cada gráfica, su imagen PNG junto con los datos usados para construirla.
def construir_graficos(registros, area, seccion, indicadores):
    if seccion not in SECCIONES:
        raise ValueError("La sección seleccionada no es válida.")

    graficos = []

    for clave in SECCIONES[seccion]:
        try:
            if clave == "promedio_areas":
                graficos.append({
                    "titulo": "Promedios por área",
                    "descripcion": (
                        "Comparación de los promedios obtenidos en las "
                        "cinco áreas evaluadas de las pruebas Saber 11."
                    ),
                    "imagen": _imagen_bytes(grafica_promedio_areas, registros),
                    "datos": _datos_promedios(indicadores),
                })

            elif clave == "circular":
                graficos.append({
                    "titulo": "Distribución de los promedios por área",
                    "descripcion": (
                        "Participación relativa de cada área en el "
                        "promedio general de los registros analizados."
                    ),
                    "imagen": _imagen_bytes(grafica_circular_areas, registros),
                    "datos": _datos_promedios(indicadores),
                })

            elif clave == "comparacion":
                graficos.append({
                    "titulo": f"Comparación entre instituciones - {AREAS[area]}",
                    "descripcion": (
                        f"Promedio obtenido por cada institución educativa "
                        f"en el área de {AREAS[area]}."
                    ),
                    "imagen": _imagen_bytes(
                        grafica_comparacion_instituciones,
                        registros,
                        area,
                    ),
                    "datos": _datos_instituciones(indicadores),
                })

            elif clave == "ranking":
                graficos.append({
                    "titulo": f"Ranking de instituciones - {AREAS[area]}",
                    "descripcion": (
                        "Instituciones con los promedios más altos y más "
                        f"bajos en el área de {AREAS[area]}."
                    ),
                    "imagen": _imagen_bytes(
                        grafica_ranking_instituciones,
                        registros,
                        area,
                    ),
                    "datos": _datos_instituciones(indicadores),
                })

            elif clave == "mapa_calor":
                datos = [
                    f"Instituciones incluidas: {indicadores['total_instituciones']}",
                ]
                datos.extend(_datos_promedios(indicadores))

                graficos.append({
                    "titulo": "Mapa de calor de resultados por institución",
                    "descripcion": (
                        "Promedios por institución educativa y área de "
                        "conocimiento. Los tonos más intensos representan "
                        "los puntajes más altos."
                    ),
                    "imagen": _imagen_bytes(
                        grafica_mapa_calor_instituciones,
                        registros,
                    ),
                    "datos": datos,
                })

            elif clave == "evolucion":
                graficos.append({
                    "titulo": f"Evolución anual - {AREAS[area]}",
                    "descripcion": (
                        f"Comportamiento del promedio anual del área de "
                        f"{AREAS[area]} en los años disponibles."
                    ),
                    "imagen": _imagen_bytes(
                        grafica_evolucion_anual,
                        registros,
                        area,
                    ),
                    "datos": [
                        f"{anio}: {_formatear(valor)}"
                        for anio, valor in indicadores["evolucion"].items()
                    ],
                })

            elif clave == "caja_bigotes":
                graficos.append({
                    "titulo": f"Distribución de los puntajes - {AREAS[area]}",
                    "descripcion": (
                        "Distribución de los puntajes por institución en "
                        f"el área de {AREAS[area]}, incluyendo la mediana "
                        "y los valores extremos."
                    ),
                    "imagen": _imagen_bytes(
                        grafica_caja_bigotes,
                        registros,
                        area,
                    ),
                    "datos": [
                        f"Mínimo: {_formatear(indicadores['minimo_area'])}",
                        f"Mediana: {_formatear(indicadores['mediana_area'])}",
                        f"Máximo: {_formatear(indicadores['maximo_area'])}",
                        f"Instituciones incluidas: {indicadores['total_instituciones']}",
                    ],
                })

        except (ValueError, TypeError, KeyError) as error:
            graficos.append({
                "titulo": "Gráfica no disponible",
                "descripcion": (
                    "No fue posible generar esta visualización con los "
                    "filtros seleccionados."
                ),
                "imagen": None,
                "datos": [str(error)],
            })

    return graficos


# Punto de entrada del módulo: filtra, calcula indicadores, arma gráficas,
# fechas y conclusiones que consumen tanto el PDF como el documento Word.
def construir_informe(registros, area, seccion, filtros):
    if area not in AREAS:
        raise ValueError("El área seleccionada no es válida.")

    if seccion not in SECCIONES:
        raise ValueError("La sección seleccionada no es válida.")

    registros_filtrados = filtrar_registros(registros, filtros)

    if not registros_filtrados:
        raise ValueError(
            "No hay registros que coincidan con los filtros seleccionados."
        )

    indicadores = calcular_indicadores(registros_filtrados, area)
    graficos = construir_graficos(
        registros_filtrados,
        area,
        seccion,
        indicadores,
    )
    conclusiones = generar_conclusiones(indicadores)
    periodo = periodo_texto(indicadores)

    introduccion = (
        "El presente informe reúne las visualizaciones y estadísticas "
        "generadas por la plataforma de analítica de resultados Saber 11 "
        f"para el conjunto de datos seleccionado. La información comprende "
        f"{indicadores['total_registros']} registros de "
        f"{indicadores['total_instituciones']} instituciones educativas y "
        "se presenta organizada por áreas de conocimiento, instituciones "
        "y evolución histórica. Los resultados corresponden exclusivamente "
        "a los filtros aplicados en el dashboard."
    )

    return {
        "titulo": "Informe de analítica de resultados Saber 11",
        "subtitulo": "Secretaría de Educación Municipal de Popayán",
        "aplicacion": "Analítica Saber 11 - Dashboard integral",
        "periodo": periodo,
        "filtros": filtros_texto(filtros, area, seccion),
        "introduccion": introduccion,
        "indicadores": indicadores_reporte(indicadores),
        "graficos": graficos,
        "conclusiones": conclusiones,
        "fuentes": [
            "Resultados Saber 11 - ICFES",
            "Registros procesados por la plataforma de analítica",
        ],
        "fecha_generacion": datetime.now(),
    }
