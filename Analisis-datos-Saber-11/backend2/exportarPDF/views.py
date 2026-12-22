import json
import logging

from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_GET, require_POST

from inicioSesion.permisos import ROLES_CONSULTA, roles_requeridos

from .crear_pdf import generar_pdf
from .informe_word import generar_docx
from .informes import construir_informe


logger = logging.getLogger(__name__)


# ================= INFORME BÁSICO =================

@roles_requeridos(*ROLES_CONSULTA)
@require_GET
def exportar_pdf_view(request):

    anio = request.GET.get("anio")
    institucion = request.GET.get("institucion")

    filtros = {}

    if anio:
        filtros["Año"] = anio

    if institucion:
        filtros["Institución"] = institucion

    try:
        pdf = generar_pdf(filtros=filtros)

        respuesta = HttpResponse(
            pdf.getvalue(),
            content_type="application/pdf"
        )

        respuesta["Content-Disposition"] = (
            'attachment; filename="Informe_Saber11.pdf"'
        )

        return respuesta

    except Exception:
        logger.exception("Error al generar el PDF básico.")

        return JsonResponse(
            {"error": "No fue posible generar el informe PDF."},
            status=500
        )


# ================= GENERACIÓN DE INFORMES =================

def construir_respuesta_informe(request, formato):

    # Recibir los datos enviados desde React
    try:
        datos = json.loads(request.body)

    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"error": "La solicitud no contiene JSON válido."},
            status=400
        )

    if not isinstance(datos, dict):
        return JsonResponse(
            {"error": "La solicitud debe contener un objeto JSON."},
            status=400
        )

    registros = datos.get("registros", [])
    filtros = datos.get("filtros", {})

    # Validar los registros
    if not isinstance(registros, list) or not registros:
        return JsonResponse(
            {"error": "No hay registros para generar el informe."},
            status=400
        )

    for registro in registros:
        if not isinstance(registro, dict):
            return JsonResponse(
                {"error": "La estructura de los registros no es válida."},
                status=400
            )

    # Validar los filtros
    if not isinstance(filtros, dict):
        return JsonResponse(
            {"error": "Los filtros enviados no son válidos."},
            status=400
        )

    # Construir el informe de los cinco componentes
    try:
        informe = construir_informe(
            registros,
            "matematicas",
            "completo",
            filtros
        )

    except ValueError as error:
        return JsonResponse(
            {"error": str(error)},
            status=400
        )

    except Exception:
        logger.exception("Error al construir el informe.")

        return JsonResponse(
            {"error": "No fue posible construir el informe."},
            status=500
        )

    # Preparar el contenido del documento
    opciones = {
        "titulo": informe["titulo"],
        "subtitulo": informe["subtitulo"],
        "aplicacion": informe["aplicacion"],
        "filtros": informe["filtros"],
        "graficos": informe["graficos"],
        "introduccion": informe["introduccion"],
        "indicadores": informe["indicadores"],
        "periodo": informe["periodo"],
        "fuentes": informe["fuentes"],
    }

    try:

        # Generar informe Word
        if formato == "word":

            archivo = generar_docx(**opciones)

            tipo_contenido = (
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            )

            extension = "docx"

        # Generar informe PDF
        else:

            archivo = generar_pdf(**opciones)
            tipo_contenido = "application/pdf"
            extension = "pdf"

        # Preparar el archivo descargable
        respuesta = HttpResponse(
            archivo.getvalue(),
            content_type=tipo_contenido
        )

        respuesta["Content-Disposition"] = (
            f'attachment; filename="Informe_Resultados_Saber11.{extension}"'
        )

        return respuesta

    except Exception:
        logger.exception("Error al generar el documento.")

        return JsonResponse(
            {"error": "No fue posible generar el informe solicitado."},
            status=500
        )


# ================= VISTAS DE EXPORTACIÓN =================

@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def exportar_pdf_completo_view(request):
    return construir_respuesta_informe(request, "pdf")


@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def exportar_informe_pdf_view(request):
    return construir_respuesta_informe(request, "pdf")


@roles_requeridos(*ROLES_CONSULTA)
@require_POST
def exportar_informe_word_view(request):
    return construir_respuesta_informe(request, "word")