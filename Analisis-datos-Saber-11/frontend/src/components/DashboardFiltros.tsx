// Panel de filtros del dashboard integral. Las opciones se calculan
// dinámicamente a partir de los registros cargados por el ETL.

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
  // Opciones disponibles para cada filtro, sin valores repetidos ni vacíos.
  const anios = useMemo(
    () => aniosDisponibles(registros),
    [registros]
  );

  const instituciones = useMemo(
    () =>
      valoresUnicos(
        registros,
        (registro) => registro.nombre_institucion
      ),
    [registros]
  );

  const municipios = useMemo(
    () => valoresUnicos(registros, (registro) => registro.ciudad),
    [registros]
  );

  const departamentos = useMemo(
    () =>
      valoresUnicos(
        registros,
        (registro) => registro.departamento
      ),
    [registros]
  );

  const naturalezas = useMemo(
    () =>
      valoresUnicos(
        registros,
        (registro) => registro.naturaleza
      ),
    [registros]
  );

  const periodos = useMemo(
    () =>
      [
        ...new Set(
          registros
            .map((registro) => Number(registro.periodo))
            .filter((periodo) => Number.isFinite(periodo))
        ),
      ].sort((a, b) => a - b),
    [registros]
  );

  // Actualiza un filtro conservando los demás valores seleccionados.
  const actualizar = <K extends keyof FiltrosDashboard>(
    campo: K,
    valor: FiltrosDashboard[K]
  ) => {
    onCambiar({ ...filtros, [campo]: valor });
  };

  return (
    <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-lg font-semibold text-[#172B4D]">
            Filtros del dashboard
          </h2>

          <p className="mt-1 text-sm text-gray-500">
            Las gráficas, indicadores y exportaciones se actualizan con
            los criterios seleccionados.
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

      <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Año
          </span>

          <select
            value={filtros.anio}
            onChange={(evento) =>
              actualizar("anio", evento.target.value)
            }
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

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Periodo
          </span>

          <select
            value={filtros.periodo}
            onChange={(evento) =>
              actualizar("periodo", evento.target.value)
            }
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            <option value="todos">Todos los periodos</option>
            {periodos.map((periodo) => (
              <option key={periodo} value={periodo}>
                {periodo}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Institución educativa
          </span>

          <select
            value={filtros.institucion}
            onChange={(evento) =>
              actualizar("institucion", evento.target.value)
            }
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

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Municipio
          </span>

          <select
            value={filtros.municipio}
            onChange={(evento) =>
              actualizar("municipio", evento.target.value)
            }
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            <option value="todos">Todos los municipios</option>
            {municipios.map((municipio) => (
              <option key={municipio} value={municipio}>
                {municipio}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Departamento
          </span>

          <select
            value={filtros.departamento}
            onChange={(evento) =>
              actualizar("departamento", evento.target.value)
            }
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            <option value="todos">Todos los departamentos</option>
            {departamentos.map((departamento) => (
              <option key={departamento} value={departamento}>
                {departamento}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Naturaleza
          </span>

          <select
            value={filtros.naturaleza}
            onChange={(evento) =>
              actualizar("naturaleza", evento.target.value)
            }
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            <option value="todas">Todas las naturalezas</option>
            {naturalezas.map((naturaleza) => (
              <option key={naturaleza} value={naturaleza}>
                {naturaleza}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-gray-700">
            Área de conocimiento
          </span>

          <select
            value={filtros.area}
            onChange={(evento) =>
              actualizar(
                "area",
                evento.target.value as FiltrosDashboard["area"]
              )
            }
            className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm"
          >
            {AREAS.map((area) => (
              <option key={area.valor} value={area.valor}>
                {area.etiqueta}
              </option>
            ))}
          </select>
        </label>
      </div>

      <p className="mt-3 text-xs text-gray-500">
        El área seleccionada se utiliza en las gráficas de comparación,
        ranking, evolución y caja y bigotes. Las gráficas de promedios,
        distribución y mapa de calor muestran todas las áreas.
      </p>
    </section>
  );
}
