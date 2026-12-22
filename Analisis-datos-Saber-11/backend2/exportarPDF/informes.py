from datetime import datetime
from io import BytesIO
from statistics import mean
from math import isfinite

from resultados.graficas import grafica_comparacion_instituciones


AREAS = {
    "matematicas": "Matemáticas",
    "lectura_critica": "Lectura crítica",
    "ingles": "Inglés",
    "ciencias_sociales": "Sociales y ciudadanas",
    "ciencias_naturales": "Ciencias naturales",
}

# Se conservan por compatibilidad con views.py.
SECCIONES = {
    "completo": list(AREAS),
    "resumen": list(AREAS),
    "instituciones": list(AREAS),
    "historico": list(AREAS),
}


# ================= FUNCIONES AUXILIARES =================

def _numero(valor):
    if valor is None or isinstance(valor, bool):
        return None

    try:
        numero = float(valor)
        return numero if isfinite(numero) else None
    except (TypeError, ValueError):
        return None


def _entero(valor):
    numero = _numero(valor)

    if numero is not None and numero.is_integer():
        return int(numero)

    return None


def _puntaje(valor):
    numero = _numero(valor)

    if numero is not None and 0 <= numero <= 100:
        return numero

    return None


def _filtro_activo(valor):
    return valor is not None and str(valor).strip().lower() not in (
        "", "todos", "todas"
    )


# ================= FILTRADO DE REGISTROS =================

def filtrar_registros(registros, filtros):
    filtros = filtros or {}

    anio = filtros.get("anio")
    institucion = filtros.get("institucion")

    resultado = []

    for registro in registros:

        if _filtro_activo(anio):
            if _entero(registro.get("anio")) != _entero(anio):
                continue

        if _filtro_activo(institucion):
            if registro.get("nombre_institucion") != institucion:
                continue

        resultado.append(registro)

    return resultado


# ================= CÁLCULOS ESTADÍSTICOS =================

def promedios_por_institucion(registros, area):
    grupos = {}

    for registro in registros:
        nombre = str(
            registro.get("nombre_institucion") or ""
        ).strip()

        puntaje = _puntaje(registro.get(area))

        if nombre and puntaje is not None:
            grupos.setdefault(nombre, []).append(puntaje)

    promedios = {}

    for nombre, valores in grupos.items():
        promedios[nombre] = mean(valores)

    return promedios


def calcular_indicadores(registros):
    instituciones = set()
    anios = set()

    for registro in registros:
        nombre = str(
            registro.get("nombre_institucion") or ""
        ).strip()

        anio = _entero(registro.get("anio"))

        if nombre:
            instituciones.add(nombre)

        if anio is not None:
            anios.add(anio)

    return {
        "total_registros": len(registros),
        "total_instituciones": len(instituciones),
        "anios": sorted(anios),
    }


# ================= CLASIFICACIÓN DEL DESEMPEÑO =================

def clasificar_desempeno(registros, area):
    instituciones = promedios_por_institucion(registros, area)

    alto = []
    intermedio = []
    bajo = []

    for nombre, puntaje in instituciones.items():

        if puntaje >= 65:
            alto.append((nombre, puntaje))

        elif puntaje >= 50:
            intermedio.append((nombre, puntaje))

        else:
            bajo.append((nombre, puntaje))

    return {
        "alto": sorted(
            alto, key=lambda item: item[1], reverse=True
        ),
        "intermedio": intermedio,
        "bajo": sorted(
            bajo, key=lambda item: item[1]
        ),
    }


# ================= INFORMACIÓN GENERAL =================

def periodo_texto(indicadores):
    anios = indicadores["anios"]

    if not anios:
        return "Sin datos"

    return ", ".join(str(anio) for anio in anios)


def filtros_texto(filtros):
    resultado = {
        "Área de análisis": "Todos los componentes",
    }

    etiquetas = {
        "anio": "Año",
        "institucion": "Institución educativa",
    }

    for clave, etiqueta in etiquetas.items():
        valor = (filtros or {}).get(clave)

        if _filtro_activo(valor):
            resultado[etiqueta] = str(valor)

    return resultado


def indicadores_reporte(indicadores):
    return [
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
    ]


# ================= ANÁLISIS REDACTADO =================

def datos_instituciones(registros, area, total_instituciones):
    desempeno = clasificar_desempeno(registros, area)

    altos = desempeno["alto"]
    intermedios = desempeno["intermedio"]
    bajos = desempeno["bajo"]

    datos = ["Desempeño alto"]

    datos.append(
        f"Se identifican {len(altos)} instituciones educativas "
        "con puntajes iguales o superiores a 65 puntos."
    )

    for indice, (nombre, puntaje) in enumerate(altos, 1):
        datos.append(
            f"{indice}. {nombre}: {puntaje:.2f} puntos."
        )

    datos.append("Desempeño intermedio")

    datos.append(
        f"Se identifican {len(intermedios)} instituciones educativas "
        "con puntajes iguales o superiores a 50 e inferiores a 65 puntos."
    )

    datos.append("Desempeño bajo")

    datos.append(
        f"Se identifican {len(bajos)} instituciones educativas "
        "con puntajes inferiores a 50 puntos."
    )

    for indice, (nombre, puntaje) in enumerate(bajos, 1):
        datos.append(
            f"{indice}. {nombre}: {puntaje:.2f} puntos."
        )

    sin_datos = total_instituciones - (
        len(altos) + len(intermedios) + len(bajos)
    )

    if sin_datos > 0:
        datos.append(
            f"Instituciones sin puntaje válido: {sin_datos}."
        )

    return datos


# ================= GENERACIÓN DE GRÁFICAS =================

def construir_graficos(registros, indicadores):
    graficos = []

    for indice, (area, nombre) in enumerate(AREAS.items(), 1):

        titulo = f"3.{indice}. {nombre}"

        datos = datos_instituciones(
            registros,
            area,
            indicadores["total_instituciones"]
        )

        try:
            imagen = grafica_comparacion_instituciones(
                registros, area
            )

            graficos.append({
                "titulo": titulo,
                "descripcion": "",
                "imagen": BytesIO(imagen),
                "datos": datos,
            })

        except (ValueError, TypeError, KeyError) as error:
            graficos.append({
                "titulo": titulo,
                "descripcion": str(error),
                "imagen": None,
                "datos": datos,
            })

    return graficos


# ================= CONSTRUCCIÓN DEL INFORME =================

def construir_informe(registros, area, seccion, filtros):

    registros = filtrar_registros(registros, filtros)

    if not registros:
        raise ValueError(
            "No hay registros para generar el informe."
        )

    indicadores = calcular_indicadores(registros)

    return {
        "titulo": "Informe de resultados Saber 11",

        "subtitulo": (
            "Secretaría de Educación Municipal de Popayán"
        ),

        "aplicacion": "Analítica de datos Saber 11",

        "periodo": periodo_texto(indicadores),

        "filtros": filtros_texto(filtros),

        "introduccion": (
            "El presente informe presenta los resultados de las "
            "pruebas Saber 11 de las instituciones educativas "
            "oficiales del municipio de Popayán, correspondientes "
            "a los componentes de Matemáticas, Lectura crítica, "
            "Inglés, Sociales y ciudadanas y Ciencias naturales. "
            "Para cada componente se presenta una comparación "
            "institucional y una clasificación descriptiva del "
            "desempeño según los criterios definidos en la aplicación."
        ),

        "indicadores": indicadores_reporte(indicadores),

        "graficos": construir_graficos(
            registros, indicadores
        ),

        "conclusiones": [],

        "fuentes": [
            "Resultados Saber 11 - ICFES",
            "Registros procesados por la plataforma de analítica",
        ],

        "fecha_generacion": datetime.now(),
    }