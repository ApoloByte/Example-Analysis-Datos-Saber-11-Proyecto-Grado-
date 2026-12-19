
import json
from io import BytesIO

from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_GET, require_POST

from inicioSesion.permisos import ROLES_CONSULTA, roles_requeridos

# Función creada por tu compañera para generar PDF
from .crear_pdf import generar_pdf
from .informe_word import generar_docx
from .informes import (
    AREAS,
    SECCIONES,
    construir_informe,
)

# Reutilizamos las gráficas de nuestro módulo resultados
from resultados.graficas import (
    grafica_promedio_areas,
    grafica_comparacion_instituciones,
    grafica_ranking_instituciones,
)



@roles_requeridos(*ROLES_CONSULTA)
@require_GET
def exportar_pdf_view(request):
    # Obtener filtros opcionales desde la URL
    anio = request.GET.get("anio")
    periodo = request.GET.get("periodo")
    institucion = request.GET.get("institucion")

    filtros = {}

    if anio:
        filtros["Año"] = anio

    if periodo:
        filtros["Periodo"] = periodo

    if institucion:
        filtros["Institución"] = institucion

    try:
        # Generar el documento PDF
        pdf = generar_pdf(filtros=filtros)

        respuesta = HttpResponse(
            pdf.getvalue(),
            content_type="application/pdf",
        )

        respuesta["Content-Disposition"] = (
            'attachment; filename="informe_saber11.pdf"'
        )

        return respuesta

    except Exception as error:
        return JsonResponse(
            {
                "error": "No fue posible generar el informe PDF.",
                "detalle": str(error),
            },
            status=500,
        )

    
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def exportar_pdf_completo_view(request):
    try:
        # Recibimos los registros enviados desde React
        datos = json.loads(request.body)

        registros = datos.get("registros", [])
        area = datos.get("area", "matematicas")

        if not isinstance(registros, list) or not registros:
            return JsonResponse(
                {"error": "No hay registros para generar el informe."},
                status=400
            )

        # Reutilizamos las gráficas de Matplotlib
        imagen_areas = BytesIO(
            grafica_promedio_areas(registros)
        )

        imagen_comparacion = BytesIO(
            grafica_comparacion_instituciones(registros, area)
        )

        imagen_ranking = BytesIO(
            grafica_ranking_instituciones(registros, area)
        )

        # Construimos el PDF con la plantilla existente
        pdf = generar_pdf(
            filtros={
                "Registros analizados": len(registros),
                "Área de comparación": area,
            },
            graficos=[
                {
                    "titulo": "Promedios por área",
                    "imagen": imagen_areas,
                },
                {
                    "titulo": "Comparación entre instituciones",
                    "imagen": imagen_comparacion,
                },
                {
                    "titulo": "Ranking de instituciones",
                    "imagen": imagen_ranking,
                },
            ],
            fuentes=[
                "Resultados Saber 11 - ICFES"
            ],
        )

        respuesta = HttpResponse(
            pdf.getvalue(),
            content_type="application/pdf"
        )

        respuesta["Content-Disposition"] = (
            'attachment; filename="Informe_Completo_Saber11.pdf"'
        )

        return respuesta

    except (ValueError, KeyError, TypeError) as error:
        return JsonResponse(
            {"error": str(error)},
            status=400
        )


# Valida la solicitud, reconstruye el informe con los filtros recibidos
# y devuelve el archivo PDF o Word como respuesta descargable.
def _construir_respuesta_informe(request, formato):
    """Genera el informe solicitado respetando filtros y sección."""
    try:
        datos = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"error": "El cuerpo de la solicitud no contiene JSON válido."},
            status=400,
        )

    registros = datos.get("registros", [])
    area = datos.get("area", "matematicas")
    seccion = datos.get("seccion", "completo")
    filtros = datos.get("filtros", {})

    if not isinstance(registros, list) or not registros:
        return JsonResponse(
            {"error": "No hay registros para generar el informe."},
            status=400,
        )

    if area not in AREAS:
        return JsonResponse(
            {"error": "El área seleccionada no es válida."},
            status=400,
        )

    if seccion not in SECCIONES:
        return JsonResponse(
            {"error": "La sección seleccionada no es válida."},
            status=400,
        )

    try:
        informe = construir_informe(registros, area, seccion, filtros)

        opciones = {
            "titulo": informe["titulo"],
            "subtitulo": informe["subtitulo"],
            "aplicacion": informe["aplicacion"],
            "filtros": informe["filtros"],
            "graficos": informe["graficos"],
            "introduccion": informe["introduccion"],
            "indicadores": informe["indicadores"],
            "conclusiones": informe["conclusiones"],
            "periodo": informe["periodo"],
            "fuentes": informe["fuentes"],
        }

        if formato == "word":
            archivo = generar_docx(**opciones)
            tipo_contenido = (
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            )
            extension = "docx"
        else:
            archivo = generar_pdf(**opciones)
            tipo_contenido = "application/pdf"
            extension = "pdf"

        respuesta = HttpResponse(
            archivo.getvalue(),
            content_type=tipo_contenido,
        )

        respuesta["Content-Disposition"] = (
            f'attachment; filename="Informe_Saber11_{seccion}.{extension}"'
        )

        return respuesta

    except (ValueError, KeyError, TypeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except Exception:
        return JsonResponse(
            {"error": "No fue posible generar el informe solicitado."},
            status=500,
        )


# Endpoints nuevos del dashboard integral: solo usuarios con rol de consulta
# y método POST, uno para PDF y otro para Word.
@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def exportar_informe_pdf_view(request):
    return _construir_respuesta_informe(request, "pdf")


@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def exportar_informe_word_view(request):
    return _construir_respuesta_informe(request, "word")

