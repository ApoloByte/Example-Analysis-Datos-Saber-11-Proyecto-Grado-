import { useMemo } from "react";
import type { ResultadoSaber11 } from "../types/resultado";

import {
  AREAS,
  aniosDisponibles,
  valoresUnicos,
} from "../utils/dashboard";

import type { FiltrosDashboard } from "../utils/dashboard";

interface DashboardFiltrosProps {
  registros: ResultadoSaber11[];
  filtros: FiltrosDashboard;
  onCambiar: (filtros: FiltrosDashboard) => void;
  onRestablecer: () => void;
}

export default function DashboardFiltros({
  registros,
  filtros,
  onCambiar,
  onRestablecer,
}: DashboardFiltrosProps) {

  // Obtiene los años disponibles
  const anios = useMemo(
    () => aniosDisponibles(registros),
    [registros]
  );

  // Obtiene las instituciones sin nombres repetidos
  const instituciones = useMemo(
    () => valoresUnicos(
      registros,
      (registro) => registro.nombre_institucion
    ),
    [registros]
  );

  // Actualiza un filtro conservando los demás
  const actualizar = <K extends keyof FiltrosDashboard>(
    campo: K,
    valor: FiltrosDashboard[K]
  ) => {
    onCambiar({ ...filtros, [campo]: valor });
  };

  return (
    <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">

      {/* Encabezado */}
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-lg font-semibold text-[#172B4D]">
            Filtros del dashboard
          </h2>

          <p className="mt-1 text-sm text-gray-500">
            Consulta los resultados de las instituciones
            educativas oficiales de Popayán.
          </p>
        </div>

        <button
          type="button"
          onClick={onRestablecer}
          className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-[#3366CC] transition hover:bg-blue-50"
        >
          Restablecer filtros
        </button>
      </div>

      {/* Filtros disponibles */}
      <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-3">

        {/* Año */}
        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Año
          </span>

          <select
            value={filtros.anio}
            onChange={(e) => actualizar("anio", e.target.value)}
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            <option value="todos">Todos los años</option>

            {anios.map((anio) => (
              <option key={anio} value={anio}>
                {anio}
              </option>
            ))}
          </select>
        </label>

        {/* Institución educativa */}
        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Institución educativa
          </span>

          <select
            value={filtros.institucion}
            onChange={(e) => actualizar("institucion", e.target.value)}
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            <option value="todas">Todas las instituciones</option>

            {instituciones.map((institucion) => (
              <option key={institucion} value={institucion}>
                {institucion}
              </option>
            ))}
          </select>
        </label>

        {/* Indicador de evaluación */}
        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Indicador de evaluación
          </span>

          <select
            value={filtros.area}
            onChange={(e) =>
              actualizar(
                "area",
                e.target.value as FiltrosDashboard["area"]
              )
            }
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            <option value="puntaje_global">Puntaje global</option>

            {AREAS.map((area) => (
              <option key={area.valor} value={area.valor}>
                {area.etiqueta}
              </option>
            ))}
          </select>
        </label>

      </div>

      <p className="mt-4 text-xs text-gray-500">
        {filtros.area === "puntaje_global"
          ? "Escala del puntaje global: 0 a 500 puntos."
          : "Escala de evaluación por componente: 0 a 100 puntos."}
      </p>

    </section>
  );
}