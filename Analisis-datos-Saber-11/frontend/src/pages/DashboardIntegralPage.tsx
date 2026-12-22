import { useMemo, useState } from "react";
import AnalisisAI from "../components/AnalisisAI";
import DashboardFiltros from "../components/DashboardFiltros";
import GraficaAdicional from "../components/GraficaAdicional";
import GraficaComparacion from "../components/GraficaComparacion";
import GraficasResultados from "../components/GraficaDeBarras";
import GraficaMapaCalor from "../components/GraficaMapaCalor";
import TablaResultados from "../components/TablaResultados";
import AnalisisDesempeno from "../components/AnalisisDesempeno";

import { descargarInforme } from "../services/informes";
import type { FormatoInforme } from "../services/informes";
import type { ResultadoSaber11 } from "../types/resultado";

import {
  etiquetaArea,
  filtrarRegistros,
} from "../utils/dashboard";

import type {
  FiltrosDashboard,
  SeccionDashboard,
} from "../utils/dashboard";

interface DashboardIntegralPageProps {
  registros: ResultadoSaber11[];
  onVolver: () => void;
  onIrACargar: () => void;
}

// ================= FILTROS INICIALES =================

const filtrosIniciales: FiltrosDashboard = {
  anio: "todos",
  periodo: "todos",
  institucion: "todas",
  municipio: "todos",
  departamento: "todos",
  naturaleza: "todas",
  area: "matematicas",
};

// ================= SECCIONES =================

const pestanas: {
  id: SeccionDashboard;
  nombre: string;
  descripcion: string;
}[] = [
  {
    id: "resumen",
    nombre: "Resumen y áreas",
    descripcion: "Promedios de los componentes evaluados en Saber 11.",
  },
  {
    id: "instituciones",
    nombre: "Instituciones",
    descripcion: "Comparación y análisis del desempeño institucional.",
  },
  {
    id: "historico",
    nombre: "Histórico",
    descripcion: "Evolución anual de los resultados.",
  },
  {
    id: "datos",
    nombre: "Datos",
    descripcion: "Registros incluidos según los filtros seleccionados.",
  },
  {
    id: "ia",
    nombre: "Análisis IA",
    descripcion: "Interpretación mediante inteligencia artificial.",
  },
];

export default function DashboardIntegralPage({
  registros,
  onVolver,
  onIrACargar,
}: DashboardIntegralPageProps) {

  // ================= ESTADOS =================

  const [filtros, setFiltros] =
    useState<FiltrosDashboard>(filtrosIniciales);

  const [pestanaActiva, setPestanaActiva] =
    useState<SeccionDashboard>("resumen");

  const [exportando, setExportando] =
    useState<FormatoInforme | null>(null);

  const [errorExportacion, setErrorExportacion] =
    useState<string | null>(null);

  // ================= FILTRADO =================

  const registrosFiltrados = useMemo(
    () => filtrarRegistros(registros, filtros),
    [registros, filtros]
  );

  const restablecerFiltros = () => setFiltros(filtrosIniciales);

  const pestanaActual =
    pestanas.find((pestana) => pestana.id === pestanaActiva)
    ?? pestanas[0];

  // ================= EXPORTACIÓN =================

  const exportar = async (formato: FormatoInforme) => {

    if (exportando !== null) return;

    if (registrosFiltrados.length === 0) {
      setErrorExportacion("No hay registros para generar el informe.");
      return;
    }

    setExportando(formato);
    setErrorExportacion(null);

    try {
      await descargarInforme({
        formato,
        registros: registrosFiltrados,
        filtros: {
          anio: filtros.anio,
          institucion: filtros.institucion,
        },
  });

    } catch (error) {
      setErrorExportacion(
        error instanceof Error
          ? error.message
          : "Ocurrió un error al generar el informe."
      );

    } finally {
      setExportando(null);
    }
  };

  const descargaDeshabilitada =
    exportando !== null || registrosFiltrados.length === 0;

  // ================= INTERFAZ =================

  return (
    <div className="min-h-screen bg-[#F4F6F9]">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">

        <button
          type="button"
          onClick={onVolver}
          className="mb-6 rounded-lg border border-gray-300 bg-white px-5 py-2 text-[#3366CC] hover:bg-blue-50"
        >
          ← Volver
        </button>

        <section className="mb-6">
          <h2 className="text-3xl font-bold text-[#172B4D]">
            Panel de análisis
          </h2>

          <p className="mt-2 max-w-3xl text-gray-500">
            Consulta, analiza y compara los resultados Saber 11 de las
            instituciones educativas oficiales de Popayán.
          </p>
        </section>

        {registros.length === 0 ? (
          <section className="rounded-2xl border border-gray-200 bg-white p-8 text-center shadow-sm">
            <h3 className="text-xl font-semibold text-[#172B4D]">
              Aún no hay datos cargados
            </h3>

            <p className="mt-2 text-gray-500">
              Primero carga y procesa un archivo de resultados Saber 11.
            </p>

            <button
              type="button"
              onClick={onIrACargar}
              className="mt-6 rounded-lg bg-[#3366CC] px-6 py-3 font-semibold text-white hover:bg-[#254F9E]"
            >
              Ir a cargar datos
            </button>
          </section>
        ) : (
          <>
            {/* Filtros generales */}
            <DashboardFiltros
              registros={registros}
              filtros={filtros}
              onCambiar={setFiltros}
              onRestablecer={restablecerFiltros}
            />

            {/* Exportación de informes */}
            <section className="mt-6 rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">

              <h3 className="text-lg font-semibold text-[#172B4D]">
                Informe de resultados Saber 11
              </h3>

              <p className="mt-2 text-sm text-gray-500">
                Descarga el informe de los cinco componentes evaluados,
                con sus respectivas gráficas y análisis de desempeño
                institucional.
              </p>

              <div className="mt-4 flex flex-wrap gap-3">

                <button
                  type="button"
                  onClick={() => exportar("pdf")}
                  disabled={descargaDeshabilitada}
                  className="rounded-lg bg-[#B91C1C] px-6 py-3 font-semibold text-white hover:bg-[#991B1B] disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {exportando === "pdf"
                    ? "Generando PDF..."
                    : "Descargar PDF"}
                </button>

                <button
                  type="button"
                  onClick={() => exportar("word")}
                  disabled={descargaDeshabilitada}
                  className="rounded-lg bg-[#3366CC] px-6 py-3 font-semibold text-white hover:bg-[#254F9E] disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {exportando === "word"
                    ? "Generando Word..."
                    : "Descargar Word"}
                </button>

              </div>

              {errorExportacion && (
                <p role="alert" className="mt-3 rounded-lg bg-red-50 p-3 text-sm text-red-700">
                  {errorExportacion}
                </p>
              )}
            </section>

            {/* Navegación */}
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
                    aria-current={pestanaActiva === pestana.id ? "page" : undefined}
                    className={`rounded-lg px-4 py-2.5 text-sm font-medium ${
                      pestanaActiva === pestana.id
                        ? "bg-[#EAF1FF] text-[#3366CC]"
                        : "text-gray-600 hover:bg-gray-100"
                    }`}
                  >
                    {pestana.nombre}
                  </button>
                ))}
              </div>
            </nav>

            {/* Contenido de las secciones */}
            <section className="mt-6 space-y-6">
              <div>
                <h3 className="text-xl font-semibold text-[#172B4D]">
                  {pestanaActual.nombre}
                </h3>
                <p className="mt-1 text-sm text-gray-500">
                  {pestanaActual.descripcion}
                </p>
              </div>

              {registrosFiltrados.length === 0 ? (
                <div className="rounded-xl bg-white p-8 text-center shadow-sm">
                  <p className="text-gray-500">No hay registros para mostrar.</p>
                  <button type="button" onClick={restablecerFiltros} className="mt-4 text-[#3366CC]">
                    Restablecer filtros
                  </button>
                </div>
              ) : pestanaActiva === "resumen" ? (
                <GraficasResultados registros={registrosFiltrados} />
              ) : pestanaActiva === "instituciones" ? (
                <>
                  <GraficaComparacion registros={registrosFiltrados} area={filtros.area} />
                  <AnalisisDesempeno registros={registrosFiltrados} area={filtros.area} />
                  <GraficaMapaCalor registros={registrosFiltrados} />
                  <GraficaAdicional registros={registrosFiltrados} tipo="caja_bigotes" area={filtros.area} />
                </>
              ) : pestanaActiva === "historico" ? (
                <>
                  <div className="rounded-xl border border-blue-200 bg-blue-50 p-5 text-sm text-gray-600">
                    Indicador analizado: <strong>{etiquetaArea(filtros.area)}</strong>.
                    Selecciona todos los años para consultar su evolución.
                  </div>
                  <GraficaAdicional registros={registrosFiltrados} tipo="evolucion" area={filtros.area} />
                </>
              ) : pestanaActiva === "datos" ? (
                <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
                  <TablaResultados registros={registrosFiltrados} />
                </div>
              ) : (
                <AnalisisAI
                  key={`${filtros.institucion}-${filtros.anio}-${filtros.periodo}-${filtros.area}`}
                  registros={registrosFiltrados}
                />
              )}
            </section>
          </>
        )}
      </div>
    </div>
  );
}