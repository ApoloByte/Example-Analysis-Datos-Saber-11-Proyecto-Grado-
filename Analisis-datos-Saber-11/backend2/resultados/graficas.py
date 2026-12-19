import io
import pandas as pd
import matplotlib
# Genera gráficas sin abrir ventanas
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
# ================= CONFIGURACIÓN =================
AREAS = {
    "lectura_critica": "Lectura Crítica",
    "matematicas": "Matemáticas",
    "ciencias_sociales": "Sociales y Ciudadanas",
    "ciencias_naturales": "Ciencias Naturales",
    "ingles": "Inglés"
}
INDICADORES = {
    "puntaje_global": "Puntaje global",
    **AREAS
}

AZUL = "#3366CC"
VERDE = "#16A34A"
NARANJA = "#F59E0B"
ROJO = "#DC2626"

COLORES = [
    AZUL, "#E67E22", "#27AE60", "#8E44AD", "#E74C3C"
]


# ================= FUNCIONES AUXILIARES =================

def obtener_escala(area):
    if area not in INDICADORES:
        raise ValueError("El indicador seleccionado no es válido.")

    return 500 if area == "puntaje_global" else 100


def obtener_color_desempeno(puntaje):
    if puntaje >= 65:
        return VERDE
    elif puntaje >= 50:
        return NARANJA
    return ROJO


def preparar_datos(datos, columnas):
    df = pd.DataFrame(datos)

    if df.empty:
        raise ValueError("No existen registros para analizar.")

    for columna in columnas:
        if columna not in df.columns:
            df[columna] = float("nan")

        df[columna] = pd.to_numeric(df[columna], errors="coerce")
        escala = obtener_escala(columna)

        df[columna] = df[columna].where(
            df[columna].between(0, escala)
        )

    return df


def obtener_promedios_instituciones(datos, area):
    df = preparar_datos(datos, [area])

    if "nombre_institucion" not in df.columns:
        raise ValueError("No existen nombres de instituciones.")

    promedios = (
        df.groupby("nombre_institucion")[area]
        .mean()
        .dropna()
        .sort_values(ascending=False)
    )

    if promedios.empty:
        raise ValueError("No existen puntajes válidos.")

    return promedios


def configurar_grafica(ax, titulo, eje="y"):
    ax.set_title(titulo, fontsize=14, fontweight="bold", pad=20)
    ax.grid(axis=eje, linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def guardar_imagen(fig):
    imagen = io.BytesIO()

    try:
        fig.tight_layout()
        fig.savefig(imagen, format="png", dpi=150,
                    bbox_inches="tight")
        return imagen.getvalue()

    finally:
        plt.close(fig)
        imagen.close()


# ================= 1. PROMEDIOS POR COMPONENTE =================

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

    for barra, valor in zip(barras, promedios.values):
        posicion = barra.get_x() + barra.get_width() / 2

        if pd.notna(valor):
            ax.text(posicion, valor + 1, f"{valor:.1f}",
                    ha="center", fontsize=10, fontweight="bold")
        else:
            ax.text(posicion, 2, "N.D.", ha="center", color="gray")

    ax.set_ylabel("Puntaje promedio")
    ax.set_ylim(0, 106)
    ax.set_yticks(range(0, 101, 20))
    ax.tick_params(axis="x", rotation=15)

    configurar_grafica(ax, "Promedio por componente - Saber 11")

    return guardar_imagen(fig)


# ================= 2. COMPARACIÓN INSTITUCIONAL =================

def grafica_comparacion_instituciones(datos, area):
    escala = obtener_escala(area)
    promedios = obtener_promedios_instituciones(datos, area)

    colores = []

    # Asigna un color según el puntaje de cada institución
    for puntaje in promedios.values:
        if area == "puntaje_global":
            colores.append(AZUL)
        else:
            colores.append(obtener_color_desempeno(puntaje))

    fig, ax = plt.subplots(
        figsize=(max(12, len(promedios) * 0.45), 9)
    )

    barras = ax.bar(
        promedios.index,
        promedios.values,
        color=colores,
        width=0.70
    )

    ax.bar_label(barras, fmt="%.1f", padding=4,
                 fontsize=9, fontweight="bold")

    ax.set_ylabel("Puntaje promedio")
    ax.set_xlabel("Instituciones educativas oficiales")
    ax.set_ylim(0, escala * 1.06)
    ax.set_yticks(range(0, escala + 1, escala // 5))
    ax.tick_params(axis="x", rotation=90, labelsize=8)

    # Leyenda únicamente para los cinco componentes
    if area != "puntaje_global":
        leyenda = [
            Patch(color=VERDE, label="Alto: 65 a 100"),
            Patch(color=NARANJA, label="Intermedio: 50 a menos de 65"),
            Patch(color=ROJO, label="Bajo: menos de 50")
        ]

        ax.legend(handles=leyenda, loc="upper center",
                  bbox_to_anchor=(0.5, -0.02), ncol=3,
                  fontsize=9, bbox_transform=fig.transFigure)

    configurar_grafica(
        ax, f"Comparación institucional - {INDICADORES[area]}"
    )

    return guardar_imagen(fig)


# ================= 3. MAPA DE CALOR =================

def grafica_mapa_calor_instituciones(datos):
    columnas = list(AREAS.keys())
    df = preparar_datos(datos, columnas)

    promedios = (
        df.groupby("nombre_institucion")[columnas]
        .mean()
        .dropna(how="all")
    )

    if promedios.empty:
        raise ValueError("No existen puntajes para el mapa de calor.")

    fig, ax = plt.subplots(
        figsize=(11, max(5, len(promedios) * 0.5))
    )

    colores = plt.get_cmap("YlOrRd").copy()
    colores.set_bad("#D1D5DB")

    mapa = ax.imshow(promedios.values, aspect="auto",
                     cmap=colores, vmin=0, vmax=100)

    ax.set_xticks(range(len(columnas)))
    ax.set_xticklabels(list(AREAS.values()), rotation=20, ha="right")
    ax.set_yticks(range(len(promedios)))
    ax.set_yticklabels(promedios.index)

    for fila in range(len(promedios)):
        for columna in range(len(columnas)):
            valor = promedios.values[fila, columna]

            if pd.notna(valor):
                texto = f"{valor:.1f}"
                color = "white" if valor > 70 else "black"
            else:
                texto = "N.D."
                color = "#374151"

            ax.text(columna, fila, texto, ha="center",
                    va="center", color=color, fontsize=9)

    ax.set_title("Mapa de calor - Promedios institucionales",
                 fontsize=14, fontweight="bold")

    fig.colorbar(mapa, ax=ax, label="Puntaje promedio")

    return guardar_imagen(fig)


# ================= 4. GRÁFICA CIRCULAR =================
# Se conserva temporalmente por compatibilidad.

def grafica_circular_areas(datos):
    columnas = list(AREAS.keys())
    df = preparar_datos(datos, columnas)
    promedios = df[columnas].mean().dropna()

    if promedios.empty or promedios.sum() <= 0:
        raise ValueError("No existen puntajes suficientes.")

    etiquetas = [AREAS[area] for area in promedios.index]
    colores = [COLORES[columnas.index(area)] for area in promedios.index]

    fig, ax = plt.subplots(figsize=(8, 8))

    ax.pie(promedios.values, labels=etiquetas, colors=colores,
           autopct="%1.1f%%", startangle=90, counterclock=False)

    ax.set_title("Proporción de la suma de promedios por componente",
                 fontsize=13, fontweight="bold")

    ax.axis("equal")

    return guardar_imagen(fig)


# ================= 5. EVOLUCIÓN ANUAL =================

def grafica_evolucion_anual(datos, area):
    escala = obtener_escala(area)
    df = preparar_datos(datos, [area])

    if "anio" not in df.columns:
        raise ValueError("No existen años disponibles.")

    df["anio"] = pd.to_numeric(df["anio"], errors="coerce")
    df = df[df["anio"].between(1900, 2100)
            & (df["anio"] % 1 == 0)].copy()

    df["anio"] = df["anio"].astype(int)

    evolucion = df.groupby("anio")[area].mean().dropna().sort_index()

    if evolucion.empty:
        raise ValueError("No existen puntajes válidos.")

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(evolucion.index, evolucion.values,
            color=AZUL, marker="o", linewidth=2)

    for anio, valor in zip(evolucion.index, evolucion.values):
        ax.annotate(f"{valor:.1f}", (anio, valor),
                    textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=10)

    ax.set_xlabel("Año")
    ax.set_ylabel("Puntaje promedio")
    ax.set_ylim(0, escala * 1.06)
    ax.set_xticks(evolucion.index)

    if len(evolucion) == 1:
        ax.text(0.5, 0.05, "Solo hay un año disponible.",
                transform=ax.transAxes, ha="center", color="gray")

    configurar_grafica(ax, f"Evolución anual - {INDICADORES[area]}")

    return guardar_imagen(fig)


# ================= 6. CAJA Y BIGOTES =================

def grafica_caja_bigotes(datos, area):
    escala = obtener_escala(area)
    df = preparar_datos(datos, [area]).dropna(subset=[area])

    if len(df) < 2:
        raise ValueError("Se necesitan al menos dos puntajes válidos.")

    fig, ax = plt.subplots(figsize=(8, 6))

    cajas = ax.boxplot([df[area].values],
                      patch_artist=True, showmeans=True)

    for caja in cajas["boxes"]:
        caja.set_facecolor(AZUL)
        caja.set_alpha(0.65)

    ax.set_xticks([1])
    ax.set_xticklabels(["Registros seleccionados"])
    ax.set_ylabel("Puntaje")
    ax.set_ylim(0, escala)

    configurar_grafica(ax, f"Distribución de puntajes - {INDICADORES[area]}")

    return guardar_imagen(fig)


# ================= 7. RANKING INSTITUCIONAL =================
# Se conserva temporalmente por compatibilidad.

def grafica_ranking_instituciones(datos, area):
    escala = obtener_escala(area)
    ranking = obtener_promedios_instituciones(datos, area)

    mejores = ranking.head(5)
    menores = ranking.drop(mejores.index).tail(5)
    seleccionadas = pd.concat([mejores, menores])

    colores = [AZUL] * len(mejores) + [NARANJA] * len(menores)

    fig, ax = plt.subplots(
        figsize=(11, max(5, len(seleccionadas) * 0.6))
    )

    barras = ax.barh(seleccionadas.index,
                     seleccionadas.values, color=colores)

    ax.invert_yaxis()
    ax.bar_label(barras, fmt="%.1f", padding=4)
    ax.set_xlim(0, escala * 1.06)
    ax.set_xlabel("Puntaje promedio")

    configurar_grafica(ax, f"Ranking institucional - {INDICADORES[area]}", "x")

    return guardar_imagen(fig)