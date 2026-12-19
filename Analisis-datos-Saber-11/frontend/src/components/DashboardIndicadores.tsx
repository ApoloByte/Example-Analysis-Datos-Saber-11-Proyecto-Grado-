// Tarjetas de indicadores generales del dashboard integral.
// Todos los valores provienen de los registros ya filtrados.

import {
  etiquetaArea,
  formatearNumero,
  formatearRangoAnios,
} from "../utils/dashboard";
import type { IndicadoresDashboard } from "../utils/dashboard";

interface DashboardIndicadoresProps {
  indicadores: IndicadoresDashboard;
}

export default function DashboardIndicadores({
  indicadores,
}: DashboardIndicadoresProps) {
  // Definición de las tarjetas; se renderizan en una grilla adaptable.
  const tarjetas = [
    {
      etiqueta: "Registros analizados",
      valor: indicadores.totalRegistros.toLocaleString("es-CO"),
      detalle: "Registros incluidos según los filtros aplicados",
      acento: "border-[#3366CC]",
    },
    {
      etiqueta: "Instituciones educativas",
      valor: indicadores.totalInstituciones.toLocaleString("es-CO"),
      detalle: "Instituciones con registros en el análisis",
      acento: "border-[#27AE60]",
    },
    {
      etiqueta: "Años analizados",
      valor: formatearRangoAnios(indicadores.anios),
      detalle:
        indicadores.periodos.length > 0
          ? `Periodos disponibles: ${indicadores.periodos.join(", ")}`
          : "Sin periodos registrados",
      acento: "border-[#8E44AD]",
    },
    {
      etiqueta: "Promedio general",
      valor: formatearNumero(indicadores.promedioGeneral),
      detalle: "Promedio de las cinco áreas evaluadas",
      acento: "border-[#E67E22]",
    },
    {
      etiqueta: "Área con mayor promedio",
      valor: indicadores.mejorArea
        ? formatearNumero(indicadores.mejorArea.valor)
        : "—",
      detalle: indicadores.mejorArea
        ? indicadores.mejorArea.etiqueta
        : "Sin datos disponibles",
      acento: "border-[#2F80ED]",
    },
    {
      etiqueta: `Promedio en ${etiquetaArea(
        indicadores.areaSeleccionada
      )}`,
      valor: formatearNumero(
        indicadores.promedioAreaSeleccionada
      ),
      detalle: "Área seleccionada en los filtros",
      acento: "border-[#E74C3C]",
    },
  ];

  return (
    <section aria-label="Indicadores generales">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {tarjetas.map((tarjeta) => (
          <article
            key={tarjeta.etiqueta}
            className={`rounded-xl border border-gray-200 border-l-4 bg-white p-5 shadow-sm ${tarjeta.acento}`}
          >
            <p className="text-sm font-medium text-gray-500">
              {tarjeta.etiqueta}
            </p>

            <p className="mt-2 text-3xl font-bold text-[#172B4D]">
              {tarjeta.valor}
            </p>

            <p className="mt-2 text-xs text-gray-500">
              {tarjeta.detalle}
            </p>
          </article>
        ))}
      </div>

      {indicadores.variacion && (
        <div className="mt-4 rounded-xl border border-blue-200 bg-blue-50 p-5">
          <p className="text-sm font-semibold text-[#172B4D]">
            Variación histórica en{" "}
            {etiquetaArea(indicadores.areaSeleccionada)}
          </p>

          <p className="mt-1 text-sm text-gray-600">
            Entre {indicadores.variacion.anioInicial} y{" "}
            {indicadores.variacion.anioFinal}, el promedio pasó de{" "}
            <strong>
              {formatearNumero(indicadores.variacion.inicial)}
            </strong>{" "}
            a{" "}
            <strong>
              {formatearNumero(indicadores.variacion.final)}
            </strong>{" "}
            puntos (
            {indicadores.variacion.diferencia >= 0 ? "+" : ""}
            {indicadores.variacion.diferencia.toFixed(1)} puntos).
          </p>
        </div>
      )}
    </section>
  );
}
