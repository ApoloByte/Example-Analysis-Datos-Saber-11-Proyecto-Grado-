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

// Filtros del dashboard
export interface FiltrosDashboard {
  anio: string;
  institucion: string;
  area: AreaSaber11;

  // Compatibilidad temporal con otros componentes
  periodo: string;
  municipio: string;
  departamento: string;
  naturaleza: string;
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

// Componentes evaluados en Saber 11
export const AREAS: { valor: AreaSaber11; etiqueta: string }[] = [
  { valor: "lectura_critica", etiqueta: "Lectura crítica" },
  { valor: "matematicas", etiqueta: "Matemáticas" },
  { valor: "ciencias_sociales", etiqueta: "Sociales y ciudadanas" },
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

// ================= CLASIFICACIÓN DE DESEMPEÑO =================

export type NivelDesempeno =
  | "alto"
  | "intermedio"
  | "bajo"
  | "sin_datos";

export const COLORES_DESEMPENO: Record<NivelDesempeno, string> = {
  alto: "#16A34A",
  intermedio: "#F59E0B",
  bajo: "#DC2626",
  sin_datos: "#9CA3AF",
};

export function clasificarDesempeno(
  puntaje: number | null | undefined
): NivelDesempeno {
  if (
    puntaje === null ||
    puntaje === undefined ||
    !Number.isFinite(puntaje) ||
    puntaje < 0 ||
    puntaje > 100
  ) {
    return "sin_datos";
  }

  if (puntaje >= 65) return "alto";
  if (puntaje >= 50) return "intermedio";

  return "bajo";
}

// ================= FUNCIONES AUXILIARES =================

function aNumero(valor: unknown): number | null {
  if (typeof valor !== "number" && typeof valor !== "string") {
    return null;
  }

  if (typeof valor === "string" && valor.trim() === "") {
    return null;
  }

  const numero = Number(valor);
  return Number.isFinite(numero) ? numero : null;
}

function promedio(valores: (number | null)[]): number | null {
  let suma = 0;
  let cantidad = 0;

  for (const valor of valores) {
    if (valor !== null) {
      suma += valor;
      cantidad++;
    }
  }

  return cantidad > 0 ? suma / cantidad : null;
}

function mediana(valores: number[]): number | null {
  if (valores.length === 0) return null;

  const ordenados = [...valores].sort((a, b) => a - b);
  const mitad = Math.floor(ordenados.length / 2);

  return ordenados.length % 2 === 0
    ? (ordenados[mitad - 1] + ordenados[mitad]) / 2
    : ordenados[mitad];
}

function normalizarFiltro(valor: string): string | null {
  const texto = valor.trim();

  if (!texto || ["todos", "todas"].includes(texto.toLowerCase())) {
    return null;
  }

  return texto;
}

export function etiquetaArea(area: AreaSaber11): string {
  if (area === "puntaje_global") return "Puntaje global";

  return AREAS.find((item) => item.valor === area)?.etiqueta ?? area;
}

export function formatearNumero(
  valor: number | null,
  decimales = 1
): string {
  return valor === null || !Number.isFinite(valor)
    ? "N.D."
    : valor.toFixed(decimales);
}

export function formatearRangoAnios(anios: number[]): string {
  if (anios.length === 0) return "Sin datos";
  if (anios.length === 1) return String(anios[0]);

  return `${anios[0]} - ${anios[anios.length - 1]}`;
}

// ================= FILTROS =================

export function valoresUnicos(
  registros: ResultadoSaber11[],
  obtener: (registro: ResultadoSaber11) => string | number | null | undefined
): string[] {
  const valores = new Set<string>();

  for (const registro of registros) {
    const valor = obtener(registro);

    if (valor !== null && valor !== undefined) {
      const texto = String(valor).trim();
      if (texto) valores.add(texto);
    }
  }

  return [...valores].sort((a, b) => a.localeCompare(b, "es"));
}

export function aniosDisponibles(
  registros: ResultadoSaber11[]
): number[] {
  const anios = new Set<number>();

  for (const registro of registros) {
    const anio = aNumero(registro.anio);
    if (anio !== null) anios.add(anio);
  }

  return [...anios].sort((a, b) => a - b);
}

// Filtra únicamente por año e institución.
// El área se utiliza directamente en las gráficas.
export function filtrarRegistros(
  registros: ResultadoSaber11[],
  filtros: FiltrosDashboard
): ResultadoSaber11[] {
  const anio = normalizarFiltro(filtros.anio);
  const institucion = normalizarFiltro(filtros.institucion);

  return registros.filter((registro) => {
    if (anio !== null && String(registro.anio) !== anio) {
      return false;
    }

    if (
      institucion !== null &&
      registro.nombre_institucion !== institucion
    ) {
      return false;
    }

    return true;
  });
}

// ================= INDICADORES ESTADÍSTICOS =================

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

  // El puntaje global se calcula por separado
  promediosPorArea.puntaje_global = promedio(
    registros.map((registro) => aNumero(registro.puntaje_global))
  );

  let mejorArea: IndicadoresDashboard["mejorArea"] = null;

  for (const item of AREAS) {
    const valor = promediosPorArea[item.valor];

    if (valor !== null && (!mejorArea || valor > mejorArea.valor)) {
      mejorArea = { area: item.valor, etiqueta: item.etiqueta, valor };
    }
  }

  const promedioGeneral = promedio(
    AREAS.map((item) => promediosPorArea[item.valor])
  );

  const instituciones = valoresUnicos(
    registros, (registro) => registro.nombre_institucion
  );

  const anios = aniosDisponibles(registros);

  const periodos = valoresUnicos(registros, (registro) => registro.periodo)
    .map(Number)
    .filter((valor) => valor === 1 || valor === 2)
    .sort((a, b) => a - b);

  const evolucion = new Map<number, number[]>();

  for (const registro of registros) {
    const anio = aNumero(registro.anio);
    const valor = aNumero(registro[area]);

    if (anio === null || valor === null) continue;

    const valores = evolucion.get(anio) ?? [];
    valores.push(valor);
    evolucion.set(anio, valores);
  }

  const aniosEvolucion = [...evolucion.keys()].sort((a, b) => a - b);
  let variacion: VariacionHistorica | null = null;

  if (aniosEvolucion.length >= 2) {
    const anioInicial = aniosEvolucion[0];
    const anioFinal = aniosEvolucion[aniosEvolucion.length - 1];
    const inicial = promedio(evolucion.get(anioInicial) ?? []);
    const final = promedio(evolucion.get(anioFinal) ?? []);

    if (inicial !== null && final !== null) {
      variacion = {
        anioInicial, anioFinal, inicial, final,
        diferencia: final - inicial,
      };
    }
  }

  return {
    totalRegistros: registros.length,
    totalInstituciones: instituciones.length,
    anios, periodos, promediosPorArea, promedioGeneral, mejorArea,
    areaSeleccionada: area,
    promedioAreaSeleccionada: promediosPorArea[area],
    variacion,
  };
}

// Estadísticas para la gráfica de caja y bigotes
export function minimoMedianaMaximo(
  registros: ResultadoSaber11[],
  area: AreaSaber11
) {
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