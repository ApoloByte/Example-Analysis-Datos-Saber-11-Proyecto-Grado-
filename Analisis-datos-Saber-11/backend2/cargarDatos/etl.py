
import pandas as pd
import re

# Hojas necesarias del archivo Excel
HOJAS_REQUERIDAS = [
    "FICHA TECNICA", "RESULTADOS G. OFICIALES",
    "Lectura crítica", "Matemáticas", "Sociales y ciudadanas",
    "Ciencias naturales", "Inglés"
]

COMPONENTES = [
    "lectura_critica", "matematicas", "ciencias_sociales",
    "ciencias_naturales", "ingles"
]


# ================= EXTRACCIÓN =================

def extraer_datos(archivo, extension):
    if extension == "csv":
        return pd.read_csv(archivo, sep=None, engine="python", dtype=str)
    elif extension == "xlsx":
        return pd.read_excel(archivo, sheet_name=None, header=None, dtype=str)
    raise ValueError("Formato de archivo no permitido.")


def seleccionar_hojas(hojas):
    faltantes = []

    for hoja in HOJAS_REQUERIDAS:
        if hoja not in hojas:
            faltantes.append(hoja)

    if faltantes:
        raise ValueError(f"Faltan las hojas: {faltantes}")

    seleccionadas = {}

    for hoja in HOJAS_REQUERIDAS:
        seleccionadas[hoja] = hojas[hoja]

    return seleccionadas


def extraer_instituciones(datos):
    datos = datos.copy()
    datos[0] = datos[0].astype("string").str.strip()
    codigo_valido = datos[0].str.fullmatch(r"\d{12}", na=False)
    return datos[codigo_valido].copy()


def unir_hojas(hojas):
    # Ficha técnica como tabla principal
    datos = extraer_instituciones(hojas["FICHA TECNICA"])
    datos = datos[[0, 1, 2, 3]]

    datos.columns = [
        "codigo_dane", "ciudad",
        "naturaleza", "nombre_institucion"
    ]

    datos = limpiar_datos(datos)
    datos = filtrar_popayan(datos)
    datos = filtrar_oficiales(datos)

    resultados = {
        "RESULTADOS G. OFICIALES": "puntaje_global",
        "Lectura crítica": "lectura_critica",
        "Matemáticas": "matematicas",
        "Sociales y ciudadanas": "ciencias_sociales",
        "Ciencias naturales": "ciencias_naturales",
        "Inglés": "ingles"
    }

    for hoja, columna in resultados.items():

        tabla = extraer_instituciones(hojas[hoja])

        # Selecciona código, municipio, naturaleza y puntaje
        tabla = tabla[[0, 1, 2, 4]]
        tabla.columns = ["codigo_dane", "ciudad", "naturaleza", columna]

        tabla = limpiar_datos(tabla)
        tabla = filtrar_popayan(tabla)
        tabla = filtrar_oficiales(tabla)

        tabla = tabla[["codigo_dane", columna]].drop_duplicates()

        datos = datos.merge(
            tabla,
            on="codigo_dane",
            how="left",
            validate="one_to_one"
        )

    return datos


# ================= LIMPIEZA Y FILTRADO =================

def normalizar_columnas(datos):
    datos = datos.copy()
    datos.columns = datos.columns.astype(str).str.strip().str.upper()

    equivalencias = {
        "CODINST": "codigo_icfes",
        "NOMBREINSTITUCION": "nombre_institucion",
        "CODIGOMUNICIPIO": "codigo_municipio",
        "NOMBREMUNICIPIO": "ciudad",
        "DEPARTAMENTO": "departamento",
        "NATURALEZA": "naturaleza",
        "PROMLECTURACRITICA": "lectura_critica",
        "PROMMATEMATICA": "matematicas",
        "PROMSOCIALESYCIUDADANAS": "ciencias_sociales",
        "PROMCIENCIASNATURALES": "ciencias_naturales",
        "PROMINGLES": "ingles",
        "PERIODO": "periodo_icfes",
        "CODIGO_DANE": "codigo_dane",
        "PUNTAJE_GLOBAL": "puntaje_global"
    }

    return datos.rename(columns=equivalencias)


def limpiar_datos(datos):
    datos = datos.copy()
    datos.columns = datos.columns.astype(str).str.strip().str.lower()

    for columna in datos.columns:
        datos[columna] = datos[columna].astype("string").str.strip()

    datos = datos.replace(
        ["N.D.", "N.D", "N/A", "", "NULL", "null"],
        pd.NA
    )

    datos = datos.dropna(how="all").drop_duplicates()

    return datos.reset_index(drop=True)


def filtrar_popayan(datos):
    if "ciudad" not in datos.columns:
        raise ValueError("No existe la columna ciudad.")

    ciudad = datos["ciudad"].str.upper().str.strip()

    return datos[
        ciudad.isin(["POPAYÁN", "POPAYAN"])
    ].reset_index(drop=True)


def filtrar_oficiales(datos):
    if "naturaleza" not in datos.columns:
        raise ValueError("No existe la columna naturaleza.")

    naturaleza = datos["naturaleza"].str.upper().str.strip()

    return datos[
        naturaleza == "OFICIAL"
    ].reset_index(drop=True)


# ================= VALIDACIÓN DE ESTRUCTURA =================

def validar_estructura(datos, extension):
    requeridas = ["nombre_institucion", "ciudad"] + COMPONENTES

    if extension == "xlsx":
        requeridas.extend(["codigo_dane", "puntaje_global"])

    elif extension == "csv":
        requeridas.extend(["periodo_icfes", "naturaleza"])

    faltantes = []

    for columna in requeridas:
        if columna not in datos.columns:
            faltantes.append(columna)

    if faltantes:
        raise ValueError(f"Faltan las columnas: {faltantes}")

    return True


# ================= TRANSFORMACIÓN =================

def procesar_referencia(referencia):
    referencia = str(referencia).strip()

    # Permite recibir únicamente el año o el año con período
    if not re.fullmatch(r"\d{4}(?:-?[12])?", referencia):
        raise ValueError(
            "La referencia debe tener el formato AAAA, AAAA-1 o AAAA-2."
        )

    anio = int(referencia[:4])

    # El período es opcional
    periodo = None

    if len(referencia) > 4:
        periodo = int(referencia[-1])

    if not 1900 <= anio <= 2100:
        raise ValueError("El año de la referencia es inválido.")

    return anio, periodo


def extraer_anio_excel(hojas):
    informacion = hojas.get("INFORMACIÒN GENERAL")

    if informacion is None:
        return None

    for indice, fila in informacion.iterrows():

        campo = str(fila[0]).strip().lower()

        if campo == "fecha de presentación del examen":

            fecha = str(fila[1])
            anio = re.search(r"\b\d{4}\b", fecha)

            if anio:
                return int(anio.group())

    return None


def transformar_datos(datos):
    datos = datos.copy()

    for columna in COMPONENTES + ["puntaje_global"]:

        if columna in datos.columns:

            numericos = pd.to_numeric(
                datos[columna], errors="coerce"
            )

            incorrectos = datos[columna].notna() & numericos.isna()

            if incorrectos.any():
                raise ValueError(
                    f"Existen valores no numéricos en {columna}."
                )

            datos[columna] = numericos

    # Conserva el puntaje global como faltante si no existe
    if "puntaje_global" not in datos.columns:
        datos["puntaje_global"] = pd.NA

    # Extrae el año y el período cuando está disponible
    if "periodo_icfes" in datos.columns:

        referencias = datos["periodo_icfes"].map(procesar_referencia)

        datos["anio"] = referencias.map(
            lambda valor: valor[0]
        ).astype("Int64")

        datos["periodo"] = referencias.map(
            lambda valor: valor[1]
        ).astype("Int64")

    return datos


def identificar_codigos_dane(datos):
    datos = datos.copy()

    if "codigo_dane" not in datos.columns:
        datos["codigo_dane"] = pd.NA

    datos["codigo_dane"] = datos["codigo_dane"].astype("string").str.strip()

    validos = datos["codigo_dane"].str.fullmatch(r"\d{12}", na=False)

    datos["estado_dane"] = "Código DANE inválido"
    datos.loc[validos, "estado_dane"] = "Formato válido"
    datos.loc[datos["codigo_dane"].isna(), "estado_dane"] = "Falta código DANE"

    return datos


def calcular_puntaje_global(lc, mat, soc, cn, ing):
    if any(pd.isna(valor) for valor in [lc, mat, soc, cn, ing]):
        return None

    return round(
        ((lc * 3 + mat * 3 + soc * 3 + cn * 3 + ing) / 13) * 5
    )


# ================= VALIDACIÓN Y DIAGNÓSTICO =================

def validar_datos(datos):
    errores = []

    for indice, fila in datos.iterrows():

        registro = indice + 1

        if pd.isna(fila["nombre_institucion"]):
            errores.append(
                f"Registro {registro}: falta nombre institucional."
            )

        for columna in COMPONENTES + ["puntaje_global"]:

            valor = fila.get(columna)
            limite = 500 if columna == "puntaje_global" else 100

            if pd.notna(valor) and not 0 <= valor <= limite:
                errores.append(
                    f"Registro {registro}: {columna} fuera de rango."
                )

        anio = fila.get("anio")
        periodo = fila.get("periodo")

        # El año sigue siendo obligatorio
        if pd.isna(anio) or not 1900 <= anio <= 2100:
            errores.append(
                f"Registro {registro}: año inválido o faltante."
            )

        # El período solo se valida cuando existe
        if pd.notna(periodo) and periodo not in [1, 2]:
            errores.append(
                f"Registro {registro}: período inválido."
            )

    return errores


def diagnosticar_datos(datos):
    valores_nulos, tipos_datos = {}, {}

    for columna in datos.columns:
        valores_nulos[columna] = int(datos[columna].isna().sum())
        tipos_datos[columna] = str(datos[columna].dtype)

    return {
        "total_registros": len(datos),
        "total_columnas": len(datos.columns),
        "columnas": datos.columns.tolist(),
        "valores_nulos": valores_nulos,
        "tipos_datos": tipos_datos,
        "filas_duplicadas": int(datos.duplicated().sum())
    }
