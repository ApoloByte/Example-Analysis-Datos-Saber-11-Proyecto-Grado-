from io import BytesIO
from datetime import datetime
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    KeepTogether,
    Table,
    TableStyle,
)

ESCUDO = Path(__file__).resolve().parent / "recursos" / "escudo_popayan.png"

FUENTE = "Helvetica"
FUENTE_NEGRILLA = "Helvetica-Bold"
NEGRO = colors.black
GRIS = colors.HexColor("#888888")
MARGEN = 2.54 * cm


# ================= NUMERACIÓN DE PÁGINAS =================

class CanvasNumerado(canvas.Canvas):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.paginas = []

    def showPage(self):
        self.paginas.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self.paginas)

        for estado in self.paginas:
            self.__dict__.update(estado)
            self.dibujar_encabezado(total)
            super().showPage()

        super().save()

    def dibujar_encabezado(self, total):
        self.saveState()

        ancho, alto = self._pagesize
        izquierda = MARGEN
        derecha = ancho - MARGEN
        superior = alto - 1.3 * cm
        altura = 2.3 * cm
        inferior = superior - altura

        ancho_encabezado = derecha - izquierda
        columna_escudo = izquierda + 2.6 * cm
        columna_pagina = derecha - 3.2 * cm

        # Bordes del encabezado
        self.setStrokeColor(GRIS)
        self.setLineWidth(0.6)

        self.rect(
            izquierda, inferior,
            ancho_encabezado, altura
        )

        self.line(
            columna_escudo, inferior,
            columna_escudo, superior
        )

        self.line(
            columna_pagina, inferior,
            columna_pagina, superior
        )

        # Escudo institucional
        if ESCUDO.is_file():
            self.drawImage(
                ImageReader(str(ESCUDO)),
                izquierda + 0.3 * cm,
                inferior + 0.2 * cm,
                width=2 * cm,
                height=1.9 * cm,
                preserveAspectRatio=True,
                anchor="c",
                mask="auto"
            )

        centro = (columna_escudo + columna_pagina) / 2

        self.setFillColor(NEGRO)
        self.setFont(FUENTE_NEGRILLA, 12)

        self.drawCentredString(
            centro,
            superior - 0.85 * cm,
            "ALCALDÍA DE POPAYÁN"
        )

        self.drawCentredString(
            centro,
            superior - 1.45 * cm,
            "INFORMACIÓN DE RESULTADOS"
        )

        # Página actual y total
        self.setFont(FUENTE, 10)

        self.drawCentredString(
            (columna_pagina + derecha) / 2,
            inferior + altura / 2 - 3,
            f"Página {self._pageNumber} de {total}"
        )

        self.restoreState()


# ================= ESTILOS DEL INFORME =================

def crear_estilos():
    texto = ParagraphStyle(
        name="Texto",
        fontName=FUENTE,
        fontSize=12,
        leading=18,
        textColor=NEGRO,
        alignment=TA_JUSTIFY,
        spaceAfter=6,
    )

    return {
        "texto": texto,
        "titulo": ParagraphStyle(
            name="Titulo",
            parent=texto,
            fontName=FUENTE_NEGRILLA,
            alignment=TA_CENTER,
            spaceAfter=12,
            keepWithNext=True,
        ),
        "seccion": ParagraphStyle(
            name="Seccion",
            parent=texto,
            fontName=FUENTE_NEGRILLA,
            spaceBefore=12,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "lista": ParagraphStyle(
            name="Lista",
            parent=texto,
            leftIndent=12,
            spaceAfter=4,
        ),
        "centrado": ParagraphStyle(
            name="Centrado",
            parent=texto,
            alignment=TA_CENTER,
        ),
    }


# ================= TABLA DE INDICADORES =================

def crear_tabla(indicadores, estilos, ancho):
    filas = [[
        Paragraph("<b>Indicador</b>", estilos["texto"]),
        Paragraph("<b>Valor</b>", estilos["texto"]),
    ]]

    for indicador in indicadores:
        if isinstance(indicador, dict):
            nombre = indicador.get("nombre", "")
            valor = indicador.get("valor", "")
        else:
            nombre, valor = indicador

        filas.append([
            Paragraph(escape(str(nombre)), estilos["texto"]),
            Paragraph(escape(str(valor)), estilos["texto"]),
        ])

    tabla = Table(
        filas,
        colWidths=[ancho * 0.65, ancho * 0.35],
        repeatRows=1
    )

    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F2F2F2")),
        ("GRID", (0, 0), (-1, -1), 0.4, GRIS),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    return tabla


# ================= GRÁFICAS Y DESEMPEÑO =================

def agregar_graficos(contenido, graficos, estilos, ancho):
    titulos_desempeno = {
        "Desempeño alto",
        "Desempeño intermedio",
        "Desempeño bajo",
    }

    for indice, grafico in enumerate(graficos, 1):
        titulo = grafico.get("titulo", f"Gráfica {indice}")

        elementos = [
            Paragraph(escape(str(titulo)), estilos["seccion"])
        ]

        descripcion = grafico.get("descripcion")
        if descripcion:
            elementos.append(
                Paragraph(escape(str(descripcion)), estilos["texto"])
            )

        imagen = grafico.get("imagen")

        if imagen:
            try:
                if hasattr(imagen, "seek"):
                    imagen.seek(0)

                figura = Image(
                    imagen,
                    width=ancho,
                    height=10 * cm,
                    kind="proportional"
                )

                figura.hAlign = "CENTER"
                elementos.append(figura)

                elementos.append(Paragraph(
                    f"Figura {indice}. {escape(str(titulo))}.",
                    estilos["centrado"]
                ))

            except Exception:
                elementos.append(Paragraph(
                    "No fue posible incorporar la gráfica.",
                    estilos["texto"]
                ))

        contenido.append(KeepTogether(elementos))

        for dato in grafico.get("datos") or []:
            dato = str(dato).strip()

            if dato in titulos_desempeno:
                estilo = estilos["seccion"]
            elif dato.split(".", 1)[0].isdigit():
                estilo = estilos["lista"]
            else:
                estilo = estilos["texto"]

            contenido.append(
                Paragraph(escape(dato), estilo)
            )

        contenido.append(Spacer(1, 0.4 * cm))


# ================= GENERACIÓN DEL PDF =================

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
        rightMargin=MARGEN,
        leftMargin=MARGEN,
        topMargin=4.3 * cm,
        bottomMargin=MARGEN,
        title=titulo,
        author=subtitulo,
    )

    estilos = crear_estilos()
    contenido = []

    def agregar(texto, estilo="texto"):
        contenido.append(Paragraph(texto, estilos[estilo]))

    agregar(escape(titulo.upper()), "titulo")

    if periodo:
        agregar(f"<b>Año(s) analizado(s):</b> {escape(str(periodo))}")

    agregar(
        f"<b>Fecha de generación:</b> "
        f"{datetime.now().strftime('%d/%m/%Y')}"
    )

    for nombre, valor in (filtros or {}).items():
        agregar(f"<b>{escape(str(nombre))}:</b> {escape(str(valor))}")

    agregar("1. Introducción", "seccion")

    agregar(escape(
        introduccion or
        "El presente informe analiza los resultados de las pruebas "
        "Saber 11 de las instituciones educativas oficiales de Popayán."
    ))

    ancho = documento.width - 12

    if indicadores:
        agregar("2. Resumen general", "seccion")
        contenido.append(crear_tabla(indicadores, estilos, ancho))

    if graficos:
        agregar("3. Análisis de resultados", "seccion")
        agregar_graficos(contenido, graficos, estilos, ancho)

    if conclusiones:
        agregar("4. Conclusiones", "seccion")
        for conclusion in conclusiones:
            agregar(escape(str(conclusion)))

    if hallazgos:
        agregar("Hallazgos adicionales", "seccion")
        for hallazgo in hallazgos:
            agregar(escape(str(hallazgo)))

    if fuentes:
        agregar("Fuentes de información", "seccion")
        for fuente in fuentes:
            agregar(escape(str(fuente)))

    documento.build(contenido, canvasmaker=CanvasNumerado)

    buffer.seek(0)
    return buffer