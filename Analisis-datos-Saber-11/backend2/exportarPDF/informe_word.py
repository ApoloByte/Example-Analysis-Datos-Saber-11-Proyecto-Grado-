from datetime import datetime
from io import BytesIO
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.image.image import Image as ImagenWord

ESCUDO = Path(__file__).resolve().parent / "recursos" / "escudo_popayan.png"
FUENTE = "Arial"
NEGRO = RGBColor(0, 0, 0)
MARGEN = 2.54
ANCHO = 21 - MARGEN * 2


# ================= NUMERACIÓN DE PÁGINAS =================

def agregar_campo(parrafo, campo):
    run = parrafo.add_run()

    inicio = OxmlElement("w:fldChar")
    inicio.set(qn("w:fldCharType"), "begin")

    instruccion = OxmlElement("w:instrText")
    instruccion.set(qn("xml:space"), "preserve")
    instruccion.text = f" {campo} "

    separador = OxmlElement("w:fldChar")
    separador.set(qn("w:fldCharType"), "separate")

    valor = OxmlElement("w:t")
    valor.text = "1"

    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")

    for elemento in (inicio, instruccion, separador, valor, fin):
        run._r.append(elemento)

    run.font.size = Pt(10)


# ================= FORMATO DE TABLAS =================

def configurar_tabla(tabla, anchos):
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabla.autofit = False

    for columna, ancho in zip(tabla.columns, anchos):
        columna.width = Cm(ancho)

    for fila in tabla.rows:
        for celda, ancho in zip(fila.cells, anchos):
            celda.width = Cm(ancho)
            celda.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    propiedades = tabla._tbl.tblPr
    bordes = OxmlElement("w:tblBorders")

    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borde = OxmlElement(f"w:{lado}")
        borde.set(qn("w:val"), "single")
        borde.set(qn("w:sz"), "4")
        borde.set(qn("w:color"), "888888")
        bordes.append(borde)

    propiedades.append(bordes)


# ================= ENCABEZADO INSTITUCIONAL =================

def agregar_encabezado(seccion):
    encabezado = seccion.header
    parrafo_inicial = encabezado.paragraphs[0]
    parrafo_inicial.paragraph_format.space_after = Pt(0)

    tabla = encabezado.add_table(rows=1, cols=3, width=Cm(ANCHO))
    configurar_tabla(tabla, [2.6, ANCHO - 5.8, 3.2])

    fila = tabla.rows[0]
    fila.height = Cm(2.3)

    izquierda, centro, derecha = fila.cells

    for celda in fila.cells:
        parrafo = celda.paragraphs[0]
        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        parrafo.paragraph_format.space_after = Pt(0)
        parrafo.paragraph_format.line_spacing = 1.0

    # Escudo oficial
    if ESCUDO.is_file():
        run = izquierda.paragraphs[0].add_run()
        imagen = ImagenWord.from_file(str(ESCUDO))
        escala = min(Cm(2) / imagen.width, Cm(1.9) / imagen.height)
        run.add_picture(
            str(ESCUDO),
            width=int(imagen.width * escala)
        )

    # Título institucional
    parrafo = centro.paragraphs[0]
    run = parrafo.add_run("ALCALDÍA DE POPAYÁN")
    run.bold = True
    run.add_break()

    run = parrafo.add_run("INFORMACIÓN DE RESULTADOS")
    run.bold = True

    # Página actual y total de páginas
    parrafo = derecha.paragraphs[0]
    parrafo.add_run("Página ").font.size = Pt(10)
    agregar_campo(parrafo, "PAGE")
    parrafo.add_run(" de ").font.size = Pt(10)
    agregar_campo(parrafo, "NUMPAGES")

    # Eliminar el espacio anterior a la tabla
    elemento = parrafo_inicial._element
    elemento.getparent().remove(elemento)


# ================= ESTILOS DEL DOCUMENTO =================

def configurar_documento(documento):
    seccion = documento.sections[0]

    seccion.page_width = Cm(21)
    seccion.page_height = Cm(29.7)
    seccion.top_margin = Cm(4.3)
    seccion.bottom_margin = Cm(MARGEN)
    seccion.left_margin = Cm(MARGEN)
    seccion.right_margin = Cm(MARGEN)
    seccion.header_distance = Cm(1.3)

    estilos = documento.styles

    for nombre in ("Normal", "Title", "Heading 1",
                   "Heading 2", "Heading 3", "List Bullet", "Header"):
        estilo = estilos[nombre]
        estilo.font.name = FUENTE
        estilo.font.size = Pt(12)
        estilo.font.color.rgb = NEGRO
        estilo.font.italic = False

        formato = estilo.paragraph_format
        formato.line_spacing = 1.5
        formato.space_after = Pt(6)
        formato.widow_control = True

    estilos["Normal"].paragraph_format.alignment = (
        WD_ALIGN_PARAGRAPH.JUSTIFY
    )

    for nombre in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        estilo = estilos[nombre]
        estilo.font.bold = True
        estilo.paragraph_format.keep_with_next = True
        estilo.paragraph_format.space_before = Pt(12)

    estilos["Title"].paragraph_format.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    agregar_encabezado(seccion)

    # Solicitar a Word la actualización de los campos
    actualizar = OxmlElement("w:updateFields")
    actualizar.set(qn("w:val"), "true")
    documento.settings.element.append(actualizar)


# ================= TABLA DE INDICADORES =================

def agregar_indicadores(documento, indicadores):
    tabla = documento.add_table(rows=1, cols=2)

    encabezado = tabla.rows[0].cells
    encabezado[0].text = "Indicador"
    encabezado[1].text = "Valor"

    for celda in encabezado:
        for run in celda.paragraphs[0].runs:
            run.bold = True

        fondo = OxmlElement("w:shd")
        fondo.set(qn("w:fill"), "F2F2F2")
        celda._tc.get_or_add_tcPr().append(fondo)

    repetir = OxmlElement("w:tblHeader")
    tabla.rows[0]._tr.get_or_add_trPr().append(repetir)

    for indicador in indicadores:
        if isinstance(indicador, dict):
            nombre = indicador.get("nombre", "")
            valor = indicador.get("valor", "")
        else:
            nombre, valor = indicador

        celdas = tabla.add_row().cells
        celdas[0].text = str(nombre)
        celdas[1].text = str(valor)

    configurar_tabla(tabla, [ANCHO * 0.65, ANCHO * 0.35])


# ================= GRÁFICAS Y DESEMPEÑO =================

def agregar_graficos(documento, graficos):
    titulos_desempeno = {
        "Desempeño alto",
        "Desempeño intermedio",
        "Desempeño bajo",
    }

    for indice, grafico in enumerate(graficos, 1):
        titulo = str(grafico.get("titulo", f"Gráfica {indice}"))
        documento.add_heading(titulo, level=2)

        descripcion = grafico.get("descripcion")
        if descripcion:
            documento.add_paragraph(str(descripcion))

        imagen = grafico.get("imagen")

        if imagen:
            try:
                if hasattr(imagen, "seek"):
                    imagen.seek(0)

                datos_imagen = ImagenWord.from_file(imagen)
                escala = min(
                    Cm(ANCHO) / datos_imagen.width,
                    Cm(10) / datos_imagen.height
                )

                if hasattr(imagen, "seek"):
                    imagen.seek(0)

                documento.add_picture(
                    imagen,
                    width=int(datos_imagen.width * escala)
                )

                parrafo = documento.paragraphs[-1]
                parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
                parrafo.paragraph_format.keep_with_next = True

                parrafo = documento.add_paragraph(
                    f"Figura {indice}. {titulo}."
                )
                parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER

            except Exception:
                documento.add_paragraph(
                    "No fue posible incorporar la gráfica."
                )

        for dato in grafico.get("datos") or []:
            dato = str(dato).strip()

            if dato in titulos_desempeno:
                documento.add_heading(dato, level=3)
            else:
                parrafo = documento.add_paragraph(dato)

                if dato.split(".", 1)[0].isdigit():
                    parrafo.paragraph_format.left_indent = Cm(0.4)
                    parrafo.alignment = WD_ALIGN_PARAGRAPH.LEFT


# ================= GENERACIÓN DEL INFORME =================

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
    configurar_documento(documento)

    documento.core_properties.title = titulo
    documento.core_properties.author = subtitulo

    documento.add_paragraph(titulo.upper(), style="Title")

    def agregar_dato(nombre, valor):
        parrafo = documento.add_paragraph()
        parrafo.add_run(f"{nombre}: ").bold = True
        parrafo.add_run(str(valor))

    if periodo:
        agregar_dato("Año(s) analizado(s)", periodo)

    agregar_dato("Fecha de generación", datetime.now().strftime("%d/%m/%Y"))

    for nombre, valor in (filtros or {}).items():
        agregar_dato(nombre, valor)

    documento.add_heading("1. Introducción", level=1)
    documento.add_paragraph(
        introduccion or
        "El presente informe analiza los resultados de las pruebas "
        "Saber 11 de las instituciones educativas oficiales de Popayán."
    )

    if indicadores:
        documento.add_heading("2. Resumen general", level=1)
        agregar_indicadores(documento, indicadores)

    if graficos:
        documento.add_heading("3. Análisis de resultados", level=1)
        agregar_graficos(documento, graficos)

    if conclusiones:
        documento.add_heading("4. Conclusiones", level=1)
        for conclusion in conclusiones:
            documento.add_paragraph(str(conclusion))

    if hallazgos:
        documento.add_heading("Hallazgos adicionales", level=1)
        for hallazgo in hallazgos:
            documento.add_paragraph(str(hallazgo))

    if fuentes:
        documento.add_heading("Fuentes de información", level=1)
        for fuente in fuentes:
            documento.add_paragraph(str(fuente))

    buffer = BytesIO()
    documento.save(buffer)
    buffer.seek(0)
    return buffer