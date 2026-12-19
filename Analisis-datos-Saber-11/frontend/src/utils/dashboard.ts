// Utilidades del dashboard integral: filtros, indicadores y cálculos
// auxiliares que se usan tanto en la vista como en la exportación de informes.

import type { AreaSaber11 } from "../components/FiltrosGraficas";
import type { ResultadoSaber11 } from "../types/resultado";

export type SeccionDashboard =
  | "resumen"
  | "instituciones"
  | "historico"
  | "datos"
  | "ia";

export type SeccionInforme =
  | "completo"
  | "resumen"
  | "instituciones"
  | "historico";

export interface FiltrosDashboard {
  anio: string;
  periodo: string;
  institucion: string;
  municipio: string;
  departamento: string;
  naturaleza: string;
  area: AreaSaber11;
}

export interface VariacionHistorica {
  anioInicial: number;
  anioFinal: number;
  inicial: number;
  final: number;
  diferencia: number;
}

export interface IndicadoresDashboard {
  totalRegistros: number;
  totalInstituciones: number;
  anios: number[];
  periodos: number[];
  promediosPorArea: Record<AreaSaber11, number | null>;
  promedioGeneral: number | null;
  mejorArea: {
    area: AreaSaber11;
    etiqueta: string;
    valor: number;
  } | null;
  areaSeleccionada: AreaSaber11;
  promedioAreaSeleccionada: number | null;
  variacion: VariacionHistorica | null;
}

export const AREAS: { valor: AreaSaber11; etiqueta: string }[] = [
  { valor: "lectura_critica", etiqueta: "Lectura crítica" },
  { valor: "matematicas", etiqueta: "Matemáticas" },
  { valor: "ciencias_sociales", etiqueta: "Ciencias sociales" },
  { valor: "ciencias_naturales", etiqueta: "Ciencias naturales" },
  { valor: "ingles", etiqueta: "Inglés" },
];

export const SECCIONES_INFORME: {
  valor: SeccionInforme;
  etiqueta: string;
}[] = [
  { valor: "completo", etiqueta: "Dashboard completo" },
  { valor: "resumen", etiqueta: "Resumen y áreas" },
  { valor: "instituciones", etiqueta: "Instituciones educativas" },
  { valor: "historico", etiqueta: "Análisis histórico" },
];

function aNumero(valor: unknown): number | null {
  if (valor === null || valor === undefined || valor === "") {
    return null;
  }

  const numero = typeof valor === "number" ? valor : Number(valor);

  return Number.isFinite(numero) ? numero : null;
}

function promedio(valores: (number | null)[]): number | null {
  const validos = valores.filter(
    (valor): valor is number => valor !== null
  );

  if (validos.length === 0) {
    return null;
  }

  const suma = validos.reduce((total, valor) => total + valor, 0);

  return suma / validos.length;
}

function mediana(valores: number[]): number | null {
  if (valores.length === 0) {
    return null;
  }

  const ordenados = [...valores].sort((a, b) => a - b);
  const mitad = Math.floor(ordenados.length / 2);

  if (ordenados.length % 2 === 0) {
    return (ordenados[mitad - 1] + ordenados[mitad]) / 2;
  }

  return ordenados[mitad];
}

function normalizarFiltro(valor: string): string | null {
  const texto = valor.trim();

  if (texto === "" || texto.toLowerCase() === "todos" || texto.toLowerCase() === "todas") {
    return null;
  }

  return texto;
}

export function etiquetaArea(area: AreaSaber11): string {
  return AREAS.find((item) => item.valor === area)?.etiqueta ?? area;
}

export function formatearNumero(
  valor: number | null,
  decimales = 1
): string {
  return valor === null || Number.isNaN(valor)
    ? "—"
    : valor.toFixed(decimales);
}

export function formatearRangoAnios(anios: number[]): string {
  if (anios.length === 0) {
    return "Sin datos";
  }

  if (anios.length === 1) {
    return String(anios[0]);
  }

  return `${anios[0]} - ${anios[anios.length - 1]}`;
}

// Obtiene los valores distintos y ordenados de un campo para llenar los selectores.
export function valoresUnicos(
  registros: ResultadoSaber11[],
  obtener: (registro: ResultadoSaber11) => string | number | null | undefined
): string[] {
  const valores = new Set<string>();

  for (const registro of registros) {
    const valor = obtener(registro);

    if (valor === null || valor === undefined) {
      continue;
    }

    const texto = String(valor).trim();

    if (texto !== "") {
      valores.add(texto);
    }
  }

  return [...valores].sort((a, b) => a.localeCompare(b, "es"));
}

export function aniosDisponibles(registros: ResultadoSaber11[]): number[] {
  const anios = new Set<number>();

  for (const registro of registros) {
    const anio = aNumero(registro.anio);

    if (anio !== null) {
      anios.add(anio);
    }
  }

  return [...anios].sort((a, b) => a - b);
}

// Aplica todos los filtros del dashboard sobre los registros del ETL.
// El filtro de área no se aplica aquí: cada gráfica decide si lo usa.
export function filtrarRegistros(
  registros: ResultadoSaber11[],
  filtros: FiltrosDashboard
): ResultadoSaber11[] {
  const anio = normalizarFiltro(filtros.anio);
  const periodo = normalizarFiltro(filtros.periodo);
  const institucion = normalizarFiltro(filtros.institucion);
  const municipio = normalizarFiltro(filtros.municipio);
  const departamento = normalizarFiltro(filtros.departamento);
  const naturaleza = normalizarFiltro(filtros.naturaleza);

  const anioNumero = anio !== null ? aNumero(anio) : null;
  const periodoNumero = periodo !== null ? aNumero(periodo) : null;

  return registros.filter((registro) => {
    if (
      anioNumero !== null &&
      aNumero(registro.anio) !== anioNumero
    ) {
      return false;
    }

    if (
      periodoNumero !== null &&
      aNumero(registro.periodo) !== periodoNumero
    ) {
      return false;
    }

    if (
      institucion !== null &&
      String(registro.nombre_institucion ?? "") !== institucion
    ) {
      return false;
    }

    if (municipio !== null && String(registro.ciudad ?? "") !== municipio) {
      return false;
    }

    if (
      departamento !== null &&
      String(registro.departamento ?? "") !== departamento
    ) {
      return false;
    }

    if (
      naturaleza !== null &&
      String(registro.naturaleza ?? "") !== naturaleza
    ) {
      return false;
    }

    return true;
  });
}

// Calcula los indicadores mostrados en las tarjetas del dashboard,
// incluyendo la variación entre el primer y el último año disponible.
export function calcularIndicadores(
  registros: ResultadoSaber11[],
  area: AreaSaber11
): IndicadoresDashboard {
  const promediosPorArea = {} as Record<AreaSaber11, number | null>;

  for (const item of AREAS) {
    promediosPorArea[item.valor] = promedio(
      registros.map((registro) => aNumero(registro[item.valor]))
    );
  }

  const areasValidas = AREAS
    .map((item) => ({
      area: item.valor,
      etiqueta: item.etiqueta,
      valor: promediosPorArea[item.valor],
    }))
    .filter(
      (
        item
      ): item is {
        area: AreaSaber11;
        etiqueta: string;
        valor: number;
      } => item.valor !== null
    );

  const mejorArea =
    areasValidas.length > 0
      ? areasValidas.reduce((mejor, actual) =>
          actual.valor > mejor.valor ? actual : mejor
        )
      : null;

  const promedioGeneral = promedio(
    areasValidas.map((item) => item.valor)
  );

  const instituciones = new Set(
    registros
      .map((registro) => String(registro.nombre_institucion ?? "").trim())
      .filter(Boolean)
  );

  const anios = aniosDisponibles(registros);

  const periodos = [
    ...new Set(
      registros
        .map((registro) => aNumero(registro.periodo))
        .filter((valor): valor is number => valor !== null)
    ),
  ].sort((a, b) => a - b);

  const evolucion = new Map<number, number[]>();

  for (const registro of registros) {
    const anio = aNumero(registro.anio);
    const valor = aNumero(registro[area]);

    if (anio === null || valor === null) {
      continue;
    }

    const valores = evolucion.get(anio) ?? [];
    valores.push(valor);
    evolucion.set(anio, valores);
  }

  const promediosAnuales = [...evolucion.entries()]
    .map(([anio, valores]) => ({
      anio,
      valor: promedio(valores),
    }))
    .filter(
      (item): item is { anio: number; valor: number } =>
        item.valor !== null
    )
    .sort((a, b) => a.anio - b.anio);

  let variacion: VariacionHistorica | null = null;

  if (promediosAnuales.length >= 2) {
    const inicial = promediosAnuales[0];
    const final = promediosAnuales[promediosAnuales.length - 1];

    variacion = {
      anioInicial: inicial.anio,
      anioFinal: final.anio,
      inicial: inicial.valor,
      final: final.valor,
      diferencia: final.valor - inicial.valor,
    };
  }

  return {
    totalRegistros: registros.length,
    totalInstituciones: instituciones.size,
    anios,
    periodos,
    promediosPorArea,
    promedioGeneral,
    mejorArea,
    areaSeleccionada: area,
    promedioAreaSeleccionada: promediosPorArea[area],
    variacion,
  };
}

// Resume los valores en mínimo, mediana y máximo para la gráfica de caja y bigotes.
export function minimoMedianaMaximo(
  registros: ResultadoSaber11[],
  area: AreaSaber11
): {
  minimo: number | null;
  mediana: number | null;
  maximo: number | null;
} {
  const valores = registros
    .map((registro) => aNumero(registro[area]))
    .filter((valor): valor is number => valor !== null);

  if (valores.length === 0) {
    return { minimo: null, mediana: null, maximo: null };
  }

  return {
    minimo: Math.min(...valores),
    mediana: mediana(valores),
    maximo: Math.max(...valores),
  };
}
