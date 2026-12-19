
import io
import pandas as pd
import matplotlib

# Permite generar gráficas sin abrir ventanas
matplotlib.use("Agg")

import matplotlib.pyplot as plt


# Componentes evaluados en Saber 11
AREAS = {
    "lectura_critica": "Lectura Crítica",
    "matematicas": "Matemáticas",
    "ciencias_sociales": "Sociales y Ciudadanas",
    "ciencias_naturales": "Ciencias Naturales",
    "ingles": "Inglés"
}

# Indicadores disponibles para el análisis
INDICADORES = {
    "puntaje_global": "Puntaje global",
    **AREAS
}

COLORES = [
    "#3366CC",
    "#E67E22",
    "#27AE60",
    "#8E44AD",
    "#E74C3C"
]


# FUNCIONES AUXILIARES

# Determina la escala del indicador
def obtener_escala(area):
    if area not in INDICADORES:
        raise ValueError("El indicador seleccionado no es válido.")

    return 500 if area == "puntaje_global" else 100


# Convierte los registros en un DataFrame
def preparar_datos(datos, columnas):

    df = pd.DataFrame(datos)
    if df.empty:
        raise ValueError("No existen registros para analizar.")

    for columna in columnas:

        # Si no existe el indicador, se considera un dato faltante
        if columna not in df.columns:
            df[columna] = float("nan")

        # Convierte los puntajes a números
        df[columna] = pd.to_numeric(
            df[columna], errors="coerce"
        )

        escala = obtener_escala(columna)

        # Descarta puntajes fuera del rango permitido
        df[columna] = df[columna].where(
            df[columna].between(0, escala)
        )

    return df


# Guarda una gráfica PNG en memoria
def guardar_imagen(fig):

    imagen = io.BytesIO()

    try:
        fig.tight_layout()

        fig.savefig(
            imagen,
            format="png",
            dpi=150,
            bbox_inches="tight"
        )

        return imagen.getvalue()

    finally:
        plt.close(fig)
        imagen.close()


# 1. GRÁFICA DE PROMEDIOS POR COMPONENTE

def grafica_promedio_areas(datos):

    columnas = list(AREAS.keys())

    df = preparar_datos(datos, columnas)

    promedios = df[columnas].mean()

    if promedios.dropna().empty:
        raise ValueError("No existen puntajes válidos.")

    fig, ax = plt.subplots(figsize=(11, 5))

    barras = ax.bar(
        list(AREAS.values()),
        promedios.values,
        color=COLORES,
        width=0.65
    )

    ax.set_title(
        "Promedio por componente - Saber 11",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_ylabel("Puntaje promedio")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    for barra, valor in zip(barras, promedios.values):

        posicion = barra.get_x() + barra.get_width() / 2

        if pd.notna(valor):
            ax.text(
                posicion,
                min(valor + 1, 97),
                f"{valor:.1f}",
                ha="center",
                fontsize=10,
                fontweight="bold"
            )
        else:
            ax.text(
                posicion,
                2,
                "N.D.",
                ha="center",
                color="gray"
            )

    ax.tick_params(axis="x", rotation=15)

    return guardar_imagen(fig)


# 2. GRÁFICA COMPARATIVA ENTRE INSTITUCIONES

def grafica_comparacion_instituciones(datos, area):

    escala = obtener_escala(area)

    df = preparar_datos(datos, [area])

    promedios = (
        df.groupby("nombre_institucion")[area]
        .mean()
        .dropna()
        .sort_values(ascending=False)
    )

    if promedios.empty:
        raise ValueError(
            "No existen puntajes válidos para este indicador."
        )

    fig, ax = plt.subplots(
        figsize=(11, max(5, len(promedios) * 0.5))
    )

    colores = plt.cm.viridis(
        [
            i / max(1, len(promedios) - 1)
            for i in range(len(promedios))
        ]
    )

    barras = ax.barh(
        promedios.index,
        promedios.values,
        color=colores
    )

    ax.invert_yaxis()

    ax.bar_label(
        barras,
        fmt="%.1f",
        padding=4
    )

    ax.set_xlim(0, escala)
    ax.set_xlabel("Puntaje promedio")

    ax.set_title(
        f"Comparación de instituciones - {INDICADORES[area]}",
        fontsize=14,
        fontweight="bold"
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return guardar_imagen(fig)


# 3. MAPA DE CALOR POR INSTITUCIÓN

def grafica_mapa_calor_instituciones(datos):

    columnas = list(AREAS.keys())

    df = preparar_datos(datos, columnas)

    promedios = (
        df.groupby("nombre_institucion")[columnas]
        .mean()
        .dropna(how="all")
    )

    if promedios.empty:
        raise ValueError(
            "No existen puntajes válidos para el mapa de calor."
        )

    fig, ax = plt.subplots(
        figsize=(11, max(5, len(promedios) * 0.5))
    )

    # Configura el color de los datos faltantes
    colores = plt.get_cmap("YlOrRd").copy()
    colores.set_bad("#D1D5DB")

    mapa = ax.imshow(
        promedios.values,
        aspect="auto",
        cmap=colores,
        vmin=0,
        vmax=100
    )

    ax.set_xticks(range(len(columnas)))

    ax.set_xticklabels(
        list(AREAS.values()),
        rotation=20,
        ha="right"
    )

    ax.set_yticks(range(len(promedios)))
    ax.set_yticklabels(promedios.index)

    # Escribe el puntaje dentro de cada celda
    for fila in range(len(promedios)):
        for columna in range(len(columnas)):

            valor = promedios.values[fila, columna]

            if pd.notna(valor):
                texto = f"{valor:.1f}"
                color_texto = "white" if valor > 70 else "black"
            else:
                texto = "N.D."
                color_texto = "#374151"

            ax.text(
                columna,
                fila,
                texto,
                ha="center",
                va="center",
                color=color_texto,
                fontsize=9,
                fontweight="bold"
            )

    ax.set_title(
        "Mapa de calor - Promedios por institución",
        fontsize=14,
        fontweight="bold"
    )

    fig.colorbar(
        mapa,
        ax=ax,
        label="Puntaje promedio"
    )

    return guardar_imagen(fig)


# 4. GRÁFICA CIRCULAR POR COMPONENTE

def grafica_circular_areas(datos):

    columnas = list(AREAS.keys())

    df = preparar_datos(datos, columnas)

    promedios = df[columnas].mean()

    validos = promedios.dropna()

    if validos.empty or validos.sum() <= 0:
        raise ValueError(
            "No existen puntajes suficientes para la gráfica circular."
        )

    etiquetas = [
        AREAS[area] for area in validos.index
    ]

    colores_validos = [
        COLORES[columnas.index(area)]
        for area in validos.index
    ]

    fig, ax = plt.subplots(figsize=(8, 8))

    ax.pie(
        validos.values,
        labels=etiquetas,
        colors=colores_validos,
        autopct="%1.1f%%",
        startangle=90,
        counterclock=False
    )

    ax.set_title(
        "Proporción de la suma de promedios por componente",
        fontsize=13,
        fontweight="bold"
    )

    ax.axis("equal")

    return guardar_imagen(fig)


# 5. GRÁFICA DE EVOLUCIÓN ANUAL

def grafica_evolucion_anual(datos, area):

    escala = obtener_escala(area)

    df = preparar_datos(datos, [area])

    if "anio" not in df.columns:
        raise ValueError("No existen años disponibles.")

    df["anio"] = pd.to_numeric(
        df["anio"], errors="coerce"
    )

    df = df[
        df["anio"].between(1900, 2100)
        & (df["anio"] % 1 == 0)
    ].copy()

    df["anio"] = df["anio"].astype(int)

    evolucion = (
        df.groupby("anio")[area]
        .mean()
        .dropna()
        .sort_index()
    )

    if evolucion.empty:
        raise ValueError(
            "No existen puntajes válidos para este indicador."
        )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        evolucion.index,
        evolucion.values,
        color="#3366CC",
        marker="o",
        linewidth=2
    )

    for anio, valor in zip(
        evolucion.index, evolucion.values
    ):

        ax.annotate(
            f"{valor:.1f}",
            (anio, valor),
            textcoords="offset points",
            xytext=(0, 8 if valor < escala * 0.95 else -15),
            ha="center",
            fontsize=10,
            fontweight="bold"
        )

    ax.set_title(
        f"Evolución anual - {INDICADORES[area]}",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Año")
    ax.set_ylabel("Puntaje promedio")
    ax.set_ylim(0, escala)

    # Evita mostrar años con decimales
    ax.set_xticks(evolucion.index)

    ax.grid(linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    if len(evolucion) == 1:
        ax.text(
            0.5,
            0.05,
            "Solo hay un año disponible. No se puede determinar una tendencia.",
            transform=ax.transAxes,
            ha="center",
            fontsize=9,
            color="gray"
        )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return guardar_imagen(fig)


# 6. GRÁFICA DE CAJA Y BIGOTES

def grafica_caja_bigotes(datos, area):

    escala = obtener_escala(area)

    df = preparar_datos(datos, [area])

    df = df.dropna(subset=[area])

    if len(df) < 2:
        raise ValueError(
            "Se necesitan al menos dos puntajes válidos."
        )

    fig, ax = plt.subplots(figsize=(8, 6))

    cajas = ax.boxplot(
        [df[area].values],
        patch_artist=True,
        showmeans=True
    )

    ax.set_xticks([1])
    ax.set_xticklabels(["Registros seleccionados"])

    for caja in cajas["boxes"]:
        caja.set_facecolor("#3366CC")
        caja.set_alpha(0.65)

    ax.set_title(
        f"Distribución de puntajes - {INDICADORES[area]}",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_ylabel("Puntaje")
    ax.set_ylim(0, escala)

    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return guardar_imagen(fig)


# 7. RANKING DE INSTITUCIONES

def grafica_ranking_instituciones(datos, area):

    escala = obtener_escala(area)

    df = preparar_datos(datos, [area])

    ranking = (
        df.groupby("nombre_institucion")[area]
        .mean()
        .dropna()
        .sort_values(ascending=False)
    )

    if ranking.empty:
        raise ValueError(
            "No existen puntajes válidos para este indicador."
        )

    # Seleccionamos hasta las cinco mejores instituciones
    mejores = ranking.head(5)

    # Seleccionamos las cinco menores sin repetir instituciones
    restantes = ranking.drop(mejores.index)
    menores = restantes.tail(5)

    seleccionadas = pd.concat([mejores, menores])

    colores = (
        ["#3366CC"] * len(mejores)
        + ["#E67E22"] * len(menores)
    )

    fig, ax = plt.subplots(
        figsize=(11, max(5, len(seleccionadas) * 0.6))
    )

    barras = ax.barh(
        seleccionadas.index,
        seleccionadas.values,
        color=colores
    )

    ax.invert_yaxis()

    ax.bar_label(
        barras,
        fmt="%.1f",
        padding=4
    )

    ax.set_xlim(0, escala)
    ax.set_xlabel("Puntaje promedio")

    ax.set_title(
        f"Ranking de instituciones - {INDICADORES[area]}",
        fontsize=14,
        fontweight="bold"
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return guardar_imagen(fig)
