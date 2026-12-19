# Definir las rutas del módulo.

from django.urls import path

from .views import (
    exportar_informe_pdf_view,
    exportar_informe_word_view,
    exportar_pdf_view,
    exportar_pdf_completo_view,
)

urlpatterns = [
    # PDF original de tu compañera
    path(
        "pdf/",
        exportar_pdf_view,
        name="exportar_pdf"
    ),

    # PDF completo con las tres gráficas
    path(
        "pdf-completo/",
        exportar_pdf_completo_view,
        name="exportar_pdf_completo"
    ),

    # Informe del dashboard integral en PDF
    path(
        "informe-pdf/",
        exportar_informe_pdf_view,
        name="exportar_informe_pdf"
    ),

    # Informe del dashboard integral en Word
    path(
        "informe-word/",
        exportar_informe_word_view,
        name="exportar_informe_word"
    ),
]
