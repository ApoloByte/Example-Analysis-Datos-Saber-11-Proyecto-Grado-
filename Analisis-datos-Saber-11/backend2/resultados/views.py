import json

from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_GET, require_POST

from inicioSesion.permisos import ROLES_CONSULTA, roles_requeridos

from .models import ResultadoRealSaber11
from .analisis import analizar_desempeno
from .graficas import (
    AREAS,
    INDICADORES,
    grafica_promedio_areas,
    grafica_comparacion_instituciones,
    grafica_ranking_instituciones,
    grafica_mapa_calor_instituciones,
    grafica_circular_areas,
    grafica_evolucion_anual,
    grafica_caja_bigotes,
)


# ================= CONSULTA DE RESULTADOS =================

@roles_requeridos(*ROLES_CONSULTA)
@require_GET
def mostrar_resultados_view(request):

    resultados = ResultadoRealSaber11.objects.select_related(
        "id_institucion"
    ).all()

    datos = []

    for resultado in resultados:
        institucion = resultado.id_institucion

        datos.append({
            "id_resultado_real": resultado.id_resultado_real,
            "codigo_icfes": institucion.codigo_dane,
            "codigo_dane": institucion.codigo_dane,
            "nombre_institucion": institucion.nombre,
            "ciudad": institucion.municipio,
            "estado_dane": (
                "Falta código DANE"
                if not institucion.codigo_dane
                else "Pendiente de verificar"
            ),
            "anio": resultado.anio,
            "periodo": resultado.periodo,
            "puntaje_global": resultado.puntaje_global,
            "lectura_critica": resultado.lectura_critica,
            "matematicas": resultado.matematicas,
            "ciencias_sociales": resultado.sociales_ciudadanas,
            "ciencias_naturales": resultado.ciencias_naturales,
            "ingles": resultado.ingles,
        })

    return JsonResponse({"resultados": datos})


# ================= FUNCIONES AUXILIARES =================

# Ejecuta la función gráfica y devuelve una imagen PNG
def responder_grafica(funcion, datos, area=None):

    try:
        imagen = (
            funcion(datos, area)
            if area is not None
            else funcion(datos)
        )

        return HttpResponse(imagen, content_type="image/png")

    except (ValueError, TypeError, KeyError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except Exception:
        return JsonResponse(
            {"error": "Ocurrió un error al generar la gráfica."},
            status=500
        )


# Lee y valida los registros enviados desde React
def obtener_registros(request):

    try:
        cuerpo = json.loads(request.body)

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError(
            "El cuerpo de la solicitud no contiene JSON válido."
        )

    if not isinstance(cuerpo, dict):
        raise ValueError(
            "La solicitud debe contener un objeto JSON."
        )

    registros = cuerpo.get("registros")

    if not isinstance(registros, list) or not registros:
        raise ValueError(
            "Debes enviar una lista de registros no vacía."
        )

    for registro in registros:
        if not isinstance(registro, dict):
            raise ValueError(
                "Cada registro debe ser un objeto JSON."
            )

    return registros, cuerpo.get("area")


# Centraliza la validación y generación de gráficas
def procesar_grafica(request, funcion, necesita_area=False):

    try:
        registros, area = obtener_registros(request)

        if necesita_area:
            if not isinstance(area, str) or area not in INDICADORES:
                raise ValueError(
                    "Debes seleccionar un indicador válido."
                )

        return responder_grafica(
            funcion, registros,
            area if necesita_area else None
        )

    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)


# ================= GENERACIÓN DE GRÁFICAS =================

# 1. Promedios por componente
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_grafica_areas(request):

    return procesar_grafica(request, grafica_promedio_areas)


# 2. Comparación entre instituciones
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_grafica_comparacion(request):

    return procesar_grafica(
        request, grafica_comparacion_instituciones,
        necesita_area=True
    )


# 3. Ranking institucional (compatibilidad)
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_grafica_ranking(request):

    return procesar_grafica(
        request, grafica_ranking_instituciones,
        necesita_area=True
    )


# 4. Mapa de calor
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_grafica_mapa_calor(request):

    return procesar_grafica(
        request, grafica_mapa_calor_instituciones
    )


# 5. Gráfica circular (compatibilidad)
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_grafica_circular(request):

    return procesar_grafica(request, grafica_circular_areas)


# 6. Evolución anual
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_grafica_evolucion(request):

    return procesar_grafica(
        request, grafica_evolucion_anual,
        necesita_area=True
    )


# 7. Caja y bigotes
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_grafica_caja_bigotes(request):

    return procesar_grafica(
        request, grafica_caja_bigotes,
        necesita_area=True
    )


# ================= ANÁLISIS DESCRIPTIVO =================

@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def generar_analisis_desempeno(request):

    try:
        registros, area = obtener_registros(request)

        # Solo admite los cinco componentes evaluados
        if not isinstance(area, str) or area not in AREAS:
            raise ValueError(
                "Debes seleccionar un componente válido."
            )

        # Genera el análisis descriptivo institucional
        resultado = analizar_desempeno(registros, area)

        return JsonResponse(resultado)

    except (ValueError, TypeError, KeyError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except Exception:
        return JsonResponse(
            {"error": "Ocurrió un error al generar el análisis."},
            status=500
        )