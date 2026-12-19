# Generador del informe en Word (.docx) para el dashboard integral.
# Usa los datos y gráficas que entrega informes.py y aplica el formato
# institucional (portada, encabezado, pie y numeración de páginas).

from datetime import datetime
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


AZUL = RGBColor(0x17, 0x36, 0x5D)
GRIS = RGBColor(0x55, 0x55, 0x55)


# Inserta un campo PAGE de Word para que la numeración se actualice sola.
def _agregar_numero_pagina(parrafo):
    run = parrafo.add_run()

    inicio = OxmlElement("w:fldChar")
    inicio.set(qn("w:fldCharType"), "begin")

    instruccion = OxmlElement("w:instrText")
    instruccion.set(qn("xml:space"), "preserve")
    instruccion.text = "PAGE"

    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")

    run._r.append(inicio)
    run._r.append(instruccion)
    run._r.append(fin)


# Configura márgenes, estilos, encabezado y pie del documento.
def _configurar_documento(documento):
    seccion = documento.sections[0]
    seccion.top_margin = Cm(2.1)
    seccion.bottom_margin = Cm(1.8)
    seccion.left_margin = Cm(2.0)
    seccion.right_margin = Cm(2.0)

    estilos = documento.styles

    normal = estilos["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = GRIS
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    titulo = estilos["Title"]
    titulo.font.name = "Calibri"
    titulo.font.size = Pt(26)
    titulo.font.bold = True
    titulo.font.color.rgb = AZUL
    titulo.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for nombre in ("Heading 1", "Heading 2", "Heading 3"):
        estilo = estilos[nombre]
        estilo.font.name = "Calibri"
        estilo.font.color.rgb = AZUL
        estilo.font.bold = True

    estilos["Heading 1"].font.size = Pt(15)
    estilos["Heading 2"].font.size = Pt(12.5)
    estilos["Heading 3"].font.size = Pt(11)

    encabezado = seccion.header.paragraphs[0]
    encabezado.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = encabezado.add_run("INFORME DE RESULTADOS SABER 11")
    run.font.name = "Calibri"
    run.font.size = Pt(8)
    run.font.bold = True
    run.font.color.rgb = AZUL

    pie = seccion.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = pie.add_run("Secretaría de Educación Municipal de Popayán    |    Página ")
    run.font.name = "Calibri"
    run.font.size = Pt(8)
    run.font.color.rgb = GRIS
    _agregar_numero_pagina(pie)


# Construye la portada con título, aplicación, sección y periodo.
def _agregar_portada(
    documento,
    aplicacion,
    titulo,
    subtitulo,
    periodo,
    filtros,
):
    for _ in range(6):
        documento.add_paragraph()

    parrafo = documento.add_paragraph()
    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = parrafo.add_run(aplicacion)
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = AZUL

    parrafo = documento.add_paragraph(style="Title")
    parrafo.add_run(titulo)

    parrafo = documento.add_paragraph()
    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = parrafo.add_run(subtitulo)
    run.font.size = Pt(12)
    run.font.color.rgb = GRIS

    documento.add_paragraph()
    documento.add_paragraph("INFORME DE ANÁLISIS DE RESULTADOS EDUCATIVOS")

    parrafo = documento.add_paragraph()
    run = parrafo.add_run("Fecha de generación: ")
    run.font.bold = True
    parrafo.add_run(datetime.now().strftime("%d/%m/%Y %H:%M"))

    if periodo:
        parrafo = documento.add_paragraph()
        run = parrafo.add_run("Periodo analizado: ")
        run.font.bold = True
        parrafo.add_run(str(periodo))

    for nombre, valor in (filtros or {}).items():
        parrafo = documento.add_paragraph()
        run = parrafo.add_run(f"{nombre}: ")
        run.font.bold = True
        parrafo.add_run(str(valor))

    documento.add_page_break()


# Agrega la tabla resumen con los indicadores calculados.
def _agregar_tabla_indicadores(documento, indicadores):
    tabla = documento.add_table(rows=1, cols=2)
    tabla.style = "Table Grid"

    encabezado = tabla.rows[0].cells
    encabezado[0].text = "Indicador"
    encabezado[1].text = "Valor"

    for celda in encabezado:
        for parrafo in celda.paragraphs:
            for run in parrafo.runs:
                run.font.bold = True
                run.font.color.rgb = AZUL

    for indicador in indicadores:
        if isinstance(indicador, dict):
            nombre = indicador.get("nombre", "")
            valor = indicador.get("valor", "")
        else:
            nombre, valor = indicador

        celdas = tabla.add_row().cells
        celdas[0].text = str(nombre)
        celdas[1].text = str(valor)

    for fila in tabla.rows:
        fila.cells[0].width = Cm(9.2)
        fila.cells[1].width = Cm(6.8)

    documento.add_paragraph()


# Genera el archivo Word completo; cada gráfica se coloca en una página
# independiente para evitar que se corten al exportar o imprimir.
def generar_docx(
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
    documento = Document()
    _configurar_documento(documento)

    documento.core_properties.title = titulo
    documento.core_properties.author = (
        "Secretaría de Educación Municipal de Popayán"
    )
    documento.core_properties.subject = (
        "Informe de analítica de resultados Saber 11"
    )

    _agregar_portada(
        documento,
        aplicacion,
        titulo,
        subtitulo,
        periodo,
        filtros,
    )

    documento.add_heading("1. Introducción", level=1)
    documento.add_paragraph(
        introduccion
        or "Este informe presenta los resultados educativos disponibles "
        "en la plataforma, de acuerdo con los criterios de consulta "
        "seleccionados."
    )

    documento.add_heading("2. Resumen general", level=1)

    if indicadores:
        _agregar_tabla_indicadores(documento, indicadores)
    else:
        documento.add_paragraph(
            "Los indicadores se calculan a partir de los registros y "
            "filtros seleccionados en el dashboard."
        )

    if graficos:
        for indice, grafico in enumerate(graficos, start=1):
            documento.add_page_break()

            if indice == 1:
                documento.add_heading(
                    "3. Desarrollo del análisis",
                    level=1,
                )

            titulo_grafico = documento.add_heading(
                str(grafico.get("titulo", f"Gráfico {indice}")),
                level=2,
            )
            titulo_grafico.paragraph_format.keep_with_next = True

            descripcion = grafico.get("descripcion", "")

            if descripcion:
                parrafo = documento.add_paragraph(str(descripcion))
                parrafo.italic = True
                parrafo.paragraph_format.keep_with_next = True

            imagen = grafico.get("imagen")

            if imagen:
                try:
                    documento.add_picture(imagen, width=Cm(16.0))
                except Exception:
                    documento.add_paragraph(
                        "No fue posible incorporar la imagen de este gráfico."
                    )

            for dato in grafico.get("datos") or []:
                documento.add_paragraph(str(dato), style="List Bullet")

    else:
        documento.add_heading("3. Desarrollo del análisis", level=1)
        documento.add_paragraph(
            "Los gráficos se muestran a partir de los registros "
            "seleccionados en el dashboard."
        )

    documento.add_page_break()
    documento.add_heading("4. Conclusiones", level=1)

    if conclusiones:
        for conclusion in conclusiones:
            documento.add_paragraph(str(conclusion), style="List Bullet")
    else:
        documento.add_paragraph(
            "Las conclusiones se generan a partir de los indicadores y "
            "gráficas incluidas en este informe."
        )

    if hallazgos:
        documento.add_heading("Hallazgos adicionales", level=2)

        for hallazgo in hallazgos:
            documento.add_paragraph(str(hallazgo), style="List Bullet")

    if fuentes:
        documento.add_heading("Fuentes de información", level=1)

        for fuente in fuentes:
            documento.add_paragraph(str(fuente), style="List Bullet")

    documento.add_paragraph()
    parrafo = documento.add_paragraph()
    run = parrafo.add_run("Fecha de generación del documento: ")
    run.font.bold = True
    parrafo.add_run(datetime.now().strftime("%d/%m/%Y %H:%M"))

    buffer = BytesIO()
    documento.save(buffer)
    buffer.seek(0)

    return buffer
