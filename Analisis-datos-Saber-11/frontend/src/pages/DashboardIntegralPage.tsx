// Página del dashboard integral. Reúne las gráficas existentes por secciones,
// comparte filtros globales y permite exportar el informe en PDF o Word.

import { useMemo, useState } from "react";

import AnalisisAI from "../components/AnalisisAI";
import DashboardFiltros from "../components/DashboardFiltros";
import DashboardIndicadores from "../components/DashboardIndicadores";
import GraficaAdicional from "../components/GraficaAdicional";
import GraficaComparacion from "../components/GraficaComparacion";
import GraficasResultados from "../components/GraficaDeBarras";
import GraficaMapaCalor from "../components/GraficaMapaCalor";
import GraficaRanking from "../components/GraficaRanking";
import TablaResultados from "../components/TablaResultados";
import { descargarInforme } from "../services/informes";
import type { FormatoInforme } from "../services/informes";
import type { ResultadoSaber11 } from "../types/resultado";
import {
  SECCIONES_INFORME,
  calcularIndicadores,
  etiquetaArea,
  filtrarRegistros,
} from "../utils/dashboard";
import type {
  FiltrosDashboard,
  SeccionDashboard,
  SeccionInforme,
} from "../utils/dashboard";

interface DashboardIntegralPageProps {
  registros: ResultadoSaber11[];
  onVolver: () => void;
  onIrACargar: () => void;
}

// Valores iniciales de los filtros; "todos" indica que no se filtra por ese campo.
const filtrosIniciales: FiltrosDashboard = {
  anio: "todos",
  periodo: "todos",
  institucion: "todas",
  municipio: "todos",
  departamento: "todos",
  naturaleza: "todas",
  area: "matematicas",
};

const pestanas: {
  id: SeccionDashboard;
  nombre: string;
  descripcion: string;
}[] = [
  {
    id: "resumen",
    nombre: "Resumen y áreas",
    descripcion:
      "Promedios por área y distribución porcentual de los resultados.",
  },
  {
    id: "instituciones",
    nombre: "Instituciones",
    descripcion:
      "Comparación, ranking, mapa de calor y distribución por institución.",
  },
  {
    id: "historico",
    nombre: "Histórico",
    descripcion:
      "Evolución anual del área seleccionada y variación entre años.",
  },
  {
    id: "datos",
    nombre: "Datos",
    descripcion: "Registros incluidos en el análisis según los filtros.",
  },
  {
    id: "ia",
    nombre: "Análisis IA",
    descripcion:
      "Interpretación de los resultados mediante inteligencia artificial.",
  },
];

export default function DashboardIntegralPage({
  registros,
  onVolver,
  onIrACargar,
}: DashboardIntegralPageProps) {
  // Estado de filtros, pestaña visible y opciones de exportación.
  const [filtros, setFiltros] =
    useState<FiltrosDashboard>(filtrosIniciales);
  const [pestanaActiva, setPestanaActiva] =
    useState<SeccionDashboard>("resumen");
  const [formato, setFormato] = useState<FormatoInforme>("pdf");
  const [alcance, setAlcance] =
    useState<SeccionInforme>("completo");
  const [exportando, setExportando] = useState(false);
  const [errorExportacion, setErrorExportacion] =
    useState<string | null>(null);

  // Registros e indicadores se recalculan cada vez que cambian los filtros.
  const registrosFiltrados = useMemo(
    () => filtrarRegistros(registros, filtros),
    [registros, filtros]
  );

  const indicadores = useMemo(
    () => calcularIndicadores(registrosFiltrados, filtros.area),
    [registrosFiltrados, filtros.area]
  );

  // Restaura todos los filtros a su valor inicial.
  const restablecerFiltros = () => {
    setFiltros(filtrosIniciales);
  };

  // Envía solo los registros visibles (ya filtrados) y el alcance elegido.
  const exportar = async () => {
    if (registrosFiltrados.length === 0) {
      setErrorExportacion(
        "No hay registros para generar el informe."
      );
      return;
    }

    setExportando(true);
    setErrorExportacion(null);

    try {
      await descargarInforme({
        formato,
        seccion: alcance,
        registros: registrosFiltrados,
        area: filtros.area,
        filtros: {
          anio: filtros.anio,
          periodo: filtros.periodo,
          institucion: filtros.institucion,
          municipio: filtros.municipio,
          departamento: filtros.departamento,
          naturaleza: filtros.naturaleza,
        },
      });
    } catch (error) {
      setErrorExportacion(
        error instanceof Error
          ? error.message
          : "Ocurrió un error al generar el informe."
      );
    } finally {
      setExportando(false);
    }
  };

  const pestanaActual =
    pestanas.find((pestana) => pestana.id === pestanaActiva) ??
    pestanas[0];

  return (
    <div className="min-h-screen bg-[#F4F6F9]">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <button
          type="button"
          onClick={onVolver}
          className="mb-6 rounded-lg border border-gray-300 bg-white px-5 py-2 text-[#3366CC] transition hover:bg-blue-50"
        >
          ← Volver a los resultados
        </button>

        <section className="mb-6">
          <h2 className="text-3xl font-bold text-[#172B4D]">
            Dashboard integral de analítica
          </h2>

          <p className="mt-2 max-w-3xl text-gray-500">
            Centraliza las gráficas y visualizaciones de resultados
            Saber 11 del sistema. Consulta, filtra, compara y exporta
            la información en PDF o Word.
          </p>
        </section>

        {registros.length === 0 ? (
          <section className="rounded-2xl border border-gray-200 bg-white p-8 text-center shadow-sm">
            <h3 className="text-xl font-semibold text-[#172B4D]">
              Aún no hay datos cargados
            </h3>

            <p className="mx-auto mt-2 max-w-xl text-gray-500">
              Para consultar el dashboard integral, primero carga y
              procesa un archivo de resultados Saber 11 en el módulo
              de resultados.
            </p>

            <button
              type="button"
              onClick={onIrACargar}
              className="mt-6 rounded-lg bg-[#3366CC] px-6 py-3 font-semibold text-white transition hover:bg-[#254F9E]"
            >
              Ir a cargar datos
            </button>
          </section>
        ) : (
          <>
            {/* Filtros globales compartidos por todas las secciones */}
            <DashboardFiltros
              registros={registros}
              filtros={filtros}
              onCambiar={setFiltros}
              onRestablecer={restablecerFiltros}
            />

            {/* Indicadores calculados con los registros filtrados */}
            <div className="mt-6">
              <DashboardIndicadores indicadores={indicadores} />
            </div>

            {/* Panel de exportación: formato, alcance y botón de descarga */}
            <section className="mt-6 rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
              <div className="grid grid-cols-1 gap-4 lg:grid-cols-4">
                <label className="block">
                  <span className="mb-2 block text-sm font-medium text-gray-700">
                    Formato del informe
                  </span>

                  <select
                    value={formato}
                    onChange={(evento) =>
                      setFormato(
                        evento.target.value as FormatoInforme
                      )
                    }
                    disabled={exportando}
                    className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm disabled:opacity-60"
                  >
                    <option value="pdf">Documento PDF</option>
                    <option value="word">Documento Word (.docx)</option>
                  </select>
                </label>

                <label className="block">
                  <span className="mb-2 block text-sm font-medium text-gray-700">
                    Contenido del informe
                  </span>

                  <select
                    value={alcance}
                    onChange={(evento) =>
                      setAlcance(
                        evento.target.value as SeccionInforme
                      )
                    }
                    disabled={exportando}
                    className="w-full rounded-lg border border-gray-300 bg-white p-3 text-sm disabled:opacity-60"
                  >
                    {SECCIONES_INFORME.map((seccion) => (
                      <option
                        key={seccion.valor}
                        value={seccion.valor}
                      >
                        {seccion.etiqueta}
                      </option>
                    ))}
                  </select>
                </label>

                <div className="flex items-end lg:col-span-2">
                  <button
                    type="button"
                    onClick={exportar}
                    disabled={
                      exportando ||
                      registrosFiltrados.length === 0
                    }
                    className="w-full rounded-lg bg-[#3366CC] px-6 py-3 font-semibold text-white shadow-sm transition hover:bg-[#254F9E] disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
                  >
                    {exportando
                      ? "Generando informe..."
                      : "Exportar informe"}
                  </button>
                </div>
              </div>

              <p className="mt-3 text-sm text-gray-500">
                El informe respeta los filtros aplicados. Puede
                incluir el dashboard completo o una sección
                específica.
              </p>

              {errorExportacion && (
                <p
                  role="alert"
                  className="mt-3 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700"
                >
                  {errorExportacion}
                </p>
              )}
            </section>

            {/* Pestañas que agrupan las gráficas existentes por temática */}
            <nav
              aria-label="Secciones del dashboard"
              className="mt-6 overflow-x-auto rounded-xl border border-gray-200 bg-white p-2 shadow-sm"
            >
              <div className="flex min-w-max gap-1">
                {pestanas.map((pestana) => (
                  <button
                    key={pestana.id}
                    type="button"
                    onClick={() => setPestanaActiva(pestana.id)}
                    aria-current={
                      pestanaActiva === pestana.id
                        ? "page"
                        : undefined
                    }
                    className={`rounded-lg px-4 py-2.5 text-sm font-medium transition ${
                      pestanaActiva === pestana.id
                        ? "bg-[#EAF1FF] text-[#3366CC]"
                        : "text-gray-600 hover:bg-[#F4F6F9]"
                    }`}
                  >
                    {pestana.nombre}
                  </button>
                ))}
              </div>
            </nav>

            <section className="mt-6">
              <div className="mb-1">
                <h3 className="text-xl font-semibold text-[#172B4D]">
                  {pestanaActual.nombre}
                </h3>

                <p className="mt-1 text-sm text-gray-500">
                  {pestanaActual.descripcion}
                </p>
              </div>

              {registrosFiltrados.length === 0 ? (
                <div className="mt-6 rounded-2xl border border-gray-200 bg-white p-8 text-center shadow-sm">
                  <p className="text-gray-500">
                    No hay registros que coincidan con los filtros
                    seleccionados.
                  </p>

                  <button
                    type="button"
                    onClick={restablecerFiltros}
                    className="mt-4 rounded-lg border border-gray-300 bg-white px-5 py-2 text-sm font-medium text-[#3366CC] hover:bg-blue-50"
                  >
                    Restablecer filtros
                  </button>
                </div>
              ) : pestanaActiva === "resumen" ? (
                <div className="grid items-start gap-6 xl:grid-cols-2">
                  <GraficasResultados
                    registros={registrosFiltrados}
                  />

                  <div className="mt-8">
                    <GraficaAdicional
                      registros={registrosFiltrados}
                      tipo="circular"
                      area={filtros.area}
                    />
                  </div>
                </div>
              ) : pestanaActiva === "instituciones" ? (
                <div className="grid items-start gap-6 xl:grid-cols-2">
                  <GraficaComparacion
                    registros={registrosFiltrados}
                    area={filtros.area}
                  />

                  <GraficaRanking
                    registros={registrosFiltrados}
                    area={filtros.area}
                  />

                  <div className="xl:col-span-2">
                    <GraficaMapaCalor
                      registros={registrosFiltrados}
                    />
                  </div>

                  <div className="xl:col-span-2">
                    <GraficaAdicional
                      registros={registrosFiltrados}
                      tipo="caja_bigotes"
                      area={filtros.area}
                    />
                  </div>
                </div>
              ) : pestanaActiva === "historico" ? (
                <div className="mt-6 space-y-6">
                  <div className="rounded-xl border border-blue-200 bg-blue-50 p-5 text-sm text-gray-600">
                    El área analizada es{" "}
                    <strong>
                      {etiquetaArea(filtros.area)}
                    </strong>
                    . Para comparar varios años, selecciona
                    &quot;Todos los años&quot; en el filtro de año.
                  </div>

                  <div className="mt-8">
                    <GraficaAdicional
                      registros={registrosFiltrados}
                      tipo="evolucion"
                      area={filtros.area}
                    />
                  </div>
                </div>
              ) : pestanaActiva === "datos" ? (
                <div className="mt-6 rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
                  <TablaResultados
                    registros={registrosFiltrados}
                  />
                </div>
              ) : (
                <div className="mt-6">
                  <AnalisisAI
                    key={`${filtros.institucion}-${filtros.anio}-${filtros.periodo}-${filtros.area}`}
                    registros={registrosFiltrados}
                  />
                </div>
              )}
            </section>
          </>
        )}
      </div>
    </div>
  );
}
