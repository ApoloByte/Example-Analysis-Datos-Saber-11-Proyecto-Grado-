
import pandas as pd
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import ensure_csrf_cookie
from inicioSesion.permisos import ROLES_CARGA, roles_requeridos
from .servicios import ejecutar_etl

@roles_requeridos(*ROLES_CARGA)
@require_POST
def subir_archivo_view(request):

    # Recibir el archivo y la referencia
    archivo = request.FILES.get("archivo")
    referencia = request.POST.get("referencia")

    if not archivo:
        return JsonResponse({
            "error": "Debes seleccionar un archivo."
        }, status=400)

    # Validar el formato
    extension = archivo.name.rsplit(".", 1)[-1].lower()

    if extension not in ("csv", "xlsx"):
        return JsonResponse({
            "error": "Solo se permiten archivos CSV o XLSX."
        }, status=400)

    # Ejecutar el ETL
    try:
        resultado = ejecutar_etl(archivo, extension, referencia)

        datos = resultado["datos"]
        diagnostico = resultado["diagnostico"]
        errores = resultado["errores"]

        # Preparar los datos para enviarlos al frontend
        datos_json = datos.astype(object).where(
            pd.notna(datos), None
        ).to_dict(orient="records")

        # Devolver los resultados
        return JsonResponse({
            "mensaje": "Archivo procesado correctamente." if not errores
                       else "Archivo procesado con errores de validación.",
            "diagnostico": diagnostico,
            "errores": errores,
            "total_errores": len(errores),
            "registros": datos_json,
            "guardado": False
        }, status=200)

    except (ValueError, pd.errors.ParserError) as error:
        return JsonResponse({
            "error": str(error)
        }, status=400)


@ensure_csrf_cookie
@require_GET
def obtener_csrf(request):
    return JsonResponse({
        "mensaje": "Cookie CSRF configurada correctamente."
    })
