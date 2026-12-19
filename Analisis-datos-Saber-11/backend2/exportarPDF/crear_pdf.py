
from io import BytesIO
from datetime import datetime
from html import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    PageBreak,
    Image,
    KeepTogether,
    Table,
    TableStyle,
)


# Colores provisionales de la plantilla institucional
AZUL = colors.HexColor("#17365D")
AZUL_CLARO = colors.HexColor("#EAF0F7")
AMARILLO = colors.HexColor("#F2C94C")
GRIS = colors.HexColor("#555555")
GRIS_CLARO = colors.HexColor("#D9E0E8")
BLANCO = colors.white


def generar_pdf(
    titulo="Informe de resultados Saber 11",
    subtitulo="Secretaría de Educación Municipal de Popayán",
    aplicacion="Analítica Saber 11",
    filtros=None,
    graficos=None,
    hallazgos=None,
    fuentes=None,
    introduccion=None,
    indicadores=None,
    conclusiones=None,
    periodo=None,
):
    buffer = BytesIO()

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2.1 * cm,
        bottomMargin=1.8 * cm,
        title=titulo,
        author="Secretaría de Educación Municipal de Popayán",
    )

    estilos = getSampleStyleSheet()

    estilos.add(ParagraphStyle(
        name="PortadaTitulo",
        parent=estilos["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=30,
        alignment=TA_CENTER,
        textColor=AZUL,
        spaceAfter=18,
    ))

    estilos.add(ParagraphStyle(
        name="PortadaSubtitulo",
        parent=estilos["Normal"],
        fontSize=12,
        leading=18,
        alignment=TA_CENTER,
        textColor=GRIS,
        spaceAfter=14,
    ))

    estilos.add(ParagraphStyle(
        name="Seccion",
        parent=estilos["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=AZUL,
        spaceBefore=12,
        spaceAfter=9,
        keepWithNext=True,
    ))

    estilos.add(ParagraphStyle(
        name="TextoInforme",
        parent=estilos["Normal"],
        fontSize=9.5,
        leading=14,
        textColor=GRIS,
        spaceAfter=6,
    ))

    estilos.add(ParagraphStyle(
        name="TituloGrafico",
        parent=estilos["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=AZUL,
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True,
    ))

    contenido = []

    # -------------------------------------------------
    # 1. PORTADA
    # -------------------------------------------------

    contenido.append(Spacer(1, 2.2 * cm))

    contenido.append(HRFlowable(
        width="35%",
        thickness=5,
        color=AMARILLO,
        hAlign="CENTER",
        spaceAfter=25,
    ))

    contenido.append(Paragraph(
        escape(aplicacion),
        estilos["PortadaSubtitulo"],
    ))

    contenido.append(Paragraph(
        escape(titulo),
        estilos["PortadaTitulo"],
    ))

    contenido.append(Paragraph(
        escape(subtitulo),
        estilos["PortadaSubtitulo"],
    ))

    contenido.append(Spacer(1, 0.7 * cm))

    contenido.append(HRFlowable(
        width="100%",
        thickness=1.5,
        color=AZUL,
        spaceBefore=8,
        spaceAfter=20,
    ))

    contenido.append(Paragraph(
        "INFORME DE ANÁLISIS DE RESULTADOS EDUCATIVOS",
        estilos["TextoInforme"],
    ))

    contenido.append(Spacer(1, 0.3 * cm))

    # Datos nuevos del informe integral: fecha, periodo y filtros aplicados.
    contenido.append(Paragraph(
        f"<b>Fecha de generación:</b> "
        f"{datetime.now().strftime('%d/%m/%Y %H:%M')}",
        estilos["TextoInforme"],
    ))

    if periodo:
        contenido.append(Paragraph(
            f"<b>Periodo analizado:</b> {escape(str(periodo))}",
            estilos["TextoInforme"],
        ))

    if filtros:
        for nombre, valor in filtros.items():
            contenido.append(Paragraph(
                f"<b>{escape(str(nombre))}:</b> "
                f"{escape(str(valor))}",
                estilos["TextoInforme"],
            ))

    contenido.append(Spacer(1, 1.2 * cm))

    contenido.append(HRFlowable(
        width="100%",
        thickness=4,
        color=AMARILLO,
        spaceBefore=10,
    ))

    # Las páginas de contenido empiezan después de la portada.
    contenido.append(PageBreak())

    # -------------------------------------------------
    # 2. INTRODUCCIÓN
    # -------------------------------------------------

    contenido.append(Paragraph(
        "1. Introducción",
        estilos["Seccion"],
    ))

    contenido.append(Paragraph(
        escape(
            introduccion
            or "Este informe presenta los resultados educativos disponibles "
            "en la plataforma, de acuerdo con los criterios de consulta "
            "seleccionados."
        ),
        estilos["TextoInforme"],
    ))

    # -------------------------------------------------
    # 3. RESUMEN GENERAL
    # -------------------------------------------------

    contenido.append(Paragraph(
        "2. Resumen general",
        estilos["Seccion"],
    ))

    # Tabla opcional con los indicadores calculados en el dashboard.
    if indicadores:
        filas = [[
            Paragraph("<b>Indicador</b>", estilos["TextoInforme"]),
            Paragraph("<b>Valor</b>", estilos["TextoInforme"]),
        ]]

        for indicador in indicadores:
            if isinstance(indicador, dict):
                nombre = indicador.get("nombre", "")
                valor = indicador.get("valor", "")
            else:
                nombre, valor = indicador

            filas.append([
                Paragraph(escape(str(nombre)), estilos["TextoInforme"]),
                Paragraph(escape(str(valor)), estilos["TextoInforme"]),
            ])

        tabla = Table(filas, colWidths=[9.2 * cm, 6.8 * cm])
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), AZUL_CLARO),
            ("TEXTCOLOR", (0, 0), (-1, 0), AZUL),
            ("GRID", (0, 0), (-1, -1), 0.4, GRIS_CLARO),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        contenido.append(tabla)
        contenido.append(Spacer(1, 0.5 * cm))
    else:
        contenido.append(Paragraph(
            "Los indicadores se calculan a partir de los registros y "
            "filtros seleccionados en el dashboard.",
            estilos["TextoInforme"],
        ))

    # -------------------------------------------------
    # 4. DESARROLLO DEL ANÁLISIS
    # -------------------------------------------------

    contenido.append(Paragraph(
        "3. Desarrollo del análisis",
        estilos["Seccion"],
    ))

    if graficos:
        for indice, grafico in enumerate(graficos, start=1):
            titulo_grafico = escape(
                str(grafico.get("titulo", f"Gráfico {indice}"))
            )

            elementos_grafico = [
                Paragraph(
                    titulo_grafico,
                    estilos["TituloGrafico"],
                )
            ]

            descripcion = grafico.get("descripcion", "")

            if descripcion:
                elementos_grafico.append(Paragraph(
                    escape(str(descripcion)),
                    estilos["TextoInforme"],
                ))

            # La imagen puede recibirse como ruta o archivo binario.
            imagen = grafico.get("imagen")

            if imagen:
                try:
                    imagen_pdf = Image(
                        imagen,
                        width=16.5 * cm,
                        height=9.5 * cm,
                        kind="proportional",
                    )

                    imagen_pdf.hAlign = "CENTER"
                    elementos_grafico.append(imagen_pdf)

                except Exception:
                    elementos_grafico.append(Paragraph(
                        "No fue posible incorporar la imagen de este "
                        "gráfico. Verifique el archivo proporcionado.",
                        estilos["TextoInforme"],
                    ))

            contenido.append(KeepTogether(elementos_grafico))

            datos_grafico = grafico.get("datos") or []

            for dato in datos_grafico:
                contenido.append(Paragraph(
                    f"• {escape(str(dato))}",
                    estilos["TextoInforme"],
                ))

            contenido.append(Spacer(1, 0.5 * cm))

    else:
        contenido.append(Paragraph(
            "Los gráficos se muestran a partir de los registros "
            "seleccionados en el dashboard.",
            estilos["TextoInforme"],
        ))

    # -------------------------------------------------
    # 5. CONCLUSIONES
    # -------------------------------------------------

    contenido.append(Paragraph(
        "4. Conclusiones",
        estilos["Seccion"],
    ))

    # Conclusiones calculadas a partir de los datos filtrados.
    if conclusiones:
        for conclusion in conclusiones:
            contenido.append(Paragraph(
                f"• {escape(str(conclusion))}",
                estilos["TextoInforme"],
            ))
    else:
        contenido.append(Paragraph(
            "Las conclusiones se generan a partir de los indicadores y "
            "gráficas incluidas en este informe.",
            estilos["TextoInforme"],
        ))

    if hallazgos:
        contenido.append(Paragraph(
            "Hallazgos adicionales",
            estilos["Seccion"],
        ))

        for hallazgo in hallazgos:
            contenido.append(Paragraph(
                f"• {escape(str(hallazgo))}",
                estilos["TextoInforme"],
            ))

    # -------------------------------------------------
    # 6. FUENTES
    # -------------------------------------------------

    if fuentes:
        contenido.append(Paragraph(
            "Fuentes de información",
            estilos["Seccion"],
        ))

        for fuente in fuentes:
            contenido.append(Paragraph(
                f"• {escape(str(fuente))}",
                estilos["TextoInforme"],
            ))

    contenido.append(Spacer(1, 0.8 * cm))

    contenido.append(Paragraph(
        f"<b>Fecha de generación del documento:</b> "
        f"{datetime.now().strftime('%d/%m/%Y %H:%M')}",
        estilos["TextoInforme"],
    ))

    # -------------------------------------------------
    # ENCABEZADO Y PIE DE PÁGINA
    # -------------------------------------------------

    def dibujar_pagina(canvas, doc):
        canvas.saveState()

        ancho, alto = A4

        # Encabezado azul.
        canvas.setFillColor(AZUL)
        canvas.rect(
            0,
            alto - 1.15 * cm,
            ancho,
            1.15 * cm,
            fill=1,
            stroke=0,
        )

        # Línea amarilla de identidad visual.
        canvas.setFillColor(AMARILLO)
        canvas.rect(
            0,
            alto - 1.23 * cm,
            ancho,
            0.08 * cm,
            fill=1,
            stroke=0,
        )

        canvas.setFillColor(BLANCO)
        canvas.setFont("Helvetica-Bold", 9)

        canvas.drawString(
            2 * cm,
            alto - 0.72 * cm,
            "INFORME DE RESULTADOS SABER 11",
        )

        # Pie de página.
        canvas.setStrokeColor(GRIS_CLARO)
        canvas.setLineWidth(0.6)
        canvas.line(
            2 * cm,
            1.45 * cm,
            ancho - 2 * cm,
            1.45 * cm,
        )

        canvas.setFillColor(GRIS)
        canvas.setFont("Helvetica", 8)

        canvas.drawString(
            2 * cm,
            1.05 * cm,
            "Secretaría de Educación Municipal de Popayán",
        )

        canvas.drawRightString(
            ancho - 2 * cm,
            1.05 * cm,
            f"Página {doc.page}",
        )

        canvas.restoreState()

    documento.build(
        contenido,
        onFirstPage=dibujar_pagina,
        onLaterPages=dibujar_pagina,
    )

    buffer.seek(0)
    return buffer
