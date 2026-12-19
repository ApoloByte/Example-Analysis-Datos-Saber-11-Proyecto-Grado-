
import { useState } from "react";
import GraficaAdicional from "../components/GraficaAdicional";
import GraficaMapaCalor from "../components/GraficaMapaCalor";
import GraficaRanking from "../components/GraficaRanking";
import GraficasResultados from "../components/GraficaDeBarras";
import FiltrosGraficas from "../components/FiltrosGraficas";
import GraficaComparacion from "../components/GraficaComparacion";
import type { ResultadoSaber11 } from "../types/resultado";
import AnalisisAI from "../components/AnalisisAI";
import type {
  AreaSaber11,
  TipoGrafica,
} from "../components/FiltrosGraficas";

// Define las propiedades que recibe la página
interface VisualizarGraficasPageProps {
  registros: ResultadoSaber11[];
  onVolver: () => void;
}

export default function VisualizarGraficasPage({
  registros,
  onVolver,
}: VisualizarGraficasPageProps) {

  // Guarda los filtros seleccionados
  const [institucion, setInstitucion] = useState("todas");
  const [area, setArea] = useState<AreaSaber11>("matematicas");
  const [tipoGrafica, setTipoGrafica] =
    useState<TipoGrafica>("promedios");

  // Filtra los registros según la institución seleccionada
  const registrosFiltrados =
    institucion === "todas"
      ? registros
      : registros.filter(
          (registro) =>
            registro.nombre_institucion === institucion
        );
  // Identifica si se está mostrando un único registro
  const institucionSeleccionada =
    institucion !== "todas" && registrosFiltrados.length === 1
      ? registrosFiltrados[0]
      : null;

  // Calcula la media de los puntajes globales disponibles
  let sumaGlobal = 0;
  let cantidadGlobal = 0;

  for (const registro of registrosFiltrados) {

    if (typeof registro.puntaje_global === "number" &&Number.isFinite(registro.puntaje_global)) {
      sumaGlobal += registro.puntaje_global;cantidadGlobal++;}}

  const promedioGlobal =cantidadGlobal > 0 ? (sumaGlobal / cantidadGlobal).toFixed(1) : "N.D.";

  // Solicita a Django la generación del informe PDF
  const descargarPDF = async () => {

    if (registrosFiltrados.length === 0) { alert("No hay resultados para generar el informe.");
      return;}

    try {
      // Solicita la cookie CSRF
      const respuestaCSRF = await fetch("http://localhost:8000/api/archivos/csrf/", { credentials: "include" });

      if (!respuestaCSRF.ok) {throw new Error("No se pudo solicitar el token CSRF.");}

      const token = document.cookie
        .split("; ") .find((cookie) => cookie.startsWith("csrftoken=")) ?.split("=")[1];

      if (!token) { throw new Error("No se encontró el token CSRF."); }

      // Envía los registros filtrados y el área seleccionada
      const respuesta = await fetch(
        "http://localhost:8000/api/exportar/pdf-completo/",
        { method: "POST", credentials: "include", headers: { "Content-Type": "application/json", "X-CSRFToken": decodeURIComponent(token),},
          body: JSON.stringify({ registros: registrosFiltrados, area,}),});

      if (!respuesta.ok) {
        const error = await respuesta.json().catch(() => null);

      throw new Error(error?.error || "No fue posible generar el PDF.");}

      // Convierte la respuesta en un archivo descargable
      const archivo = await respuesta.blob();
      const url = URL.createObjectURL(archivo);
      const enlace = document.createElement("a");

      enlace.href = url;
      enlace.download = "Informe_Completo_Saber11.pdf";

      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();

      URL.revokeObjectURL(url);

    } catch (error) { alert( error instanceof Error ? error.message  : "Ocurrió un error al descargar el PDF." ); } };

  return (
    <div className="min-h-screen bg-[#F4F6F9]">
      <div className="mx-auto max-w-6xl px-6 py-10">
        {/* Botón para regresar */}
        <button
          type="button"
          onClick={onVolver}
          className="mb-6 rounded-lg border border-gray-300 bg-white px-5 py-2 text-[#3366CC] hover:bg-blue-50"
        >
          ← Volver a los resultados
        </button>

        {/* Título de la página */}
        <section className="mb-8">

          <h2 className="text-3xl font-bold text-[#172B4D]">
            Análisis y visualización de resultados
          </h2>

          <p className="mt-2 text-gray-500">
            Consulta y comparación de los resultados Saber 11
            de las instituciones educativas oficiales de Popayán.
          </p>

        </section>

        {/* Filtros de las gráficas */}
        <FiltrosGraficas
          registros={registros}
          institucion={institucion}
          area={area}
          tipoGrafica={tipoGrafica}
          onInstitucionChange={setInstitucion}
          onAreaChange={setArea}
          onTipoGraficaChange={setTipoGrafica}
        />

        {/* Indicadores generales */}
        <section className="mt-6 grid grid-cols-1 gap-5 md:grid-cols-2">

          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

            <p className="text-sm text-gray-500">
              Registros seleccionados
            </p>

            <p className="mt-2 text-3xl font-bold text-[#3366CC]">
              {registrosFiltrados.length}
            </p>

          </div>

          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

            <p className="text-sm text-gray-500">
              {institucionSeleccionada
                ? "Puntaje global"
                : "Media de puntajes globales institucionales"}
            </p>

            <p className="mt-2 text-3xl font-bold text-[#3366CC]">

              {institucionSeleccionada
                ? institucionSeleccionada.puntaje_global ?? "N.D."
                : promedioGlobal}

              {cantidadGlobal > 0 && (
                <span className="ml-2 text-sm font-normal text-gray-500">
                  / 500
                </span>
              )}

            </p>

            {!institucionSeleccionada && (
              <p className="mt-2 text-xs text-gray-500">
                Calculado con {cantidadGlobal} registros con puntaje disponible.
              </p>
            )}

          </div>

        </section>

        {/* Información de la institución seleccionada */}
        {institucionSeleccionada && (

          <section className="mt-6 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

            <h3 className="text-xl font-semibold text-[#172B4D]">
              {institucionSeleccionada.nombre_institucion}
            </h3>

            <div className="mt-5 grid grid-cols-1 gap-5 md:grid-cols-3">

              <div>
                <p className="text-sm text-gray-500">
                  Código DANE
                </p>

                <p className="mt-1 font-semibold text-[#172B4D]">
                  {institucionSeleccionada.codigo_dane ?? "N.D."}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-500">
                  Año de presentación
                </p>

                <p className="mt-1 font-semibold text-[#172B4D]">
                  {institucionSeleccionada.anio}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-500">
                  Municipio
                </p>

                <p className="mt-1 font-semibold text-[#172B4D]">
                  {institucionSeleccionada.ciudad}
                </p>
              </div>

            </div>

          </section>

        )}

        {/* Presenta la gráfica seleccionada */}
        {registrosFiltrados.length === 0 ? (

          <p className="mt-6 text-gray-500">
            No hay registros para mostrar.
          </p>

        ) : tipoGrafica === "promedios" ? (

          <GraficasResultados
            registros={registrosFiltrados}
          />

        ) : tipoGrafica === "comparacion" ? (

          <GraficaComparacion
            registros={registrosFiltrados}
            area={area}
          />

        ) : tipoGrafica === "ranking" ? (

          <GraficaRanking
            registros={registrosFiltrados}
            area={area}
          />

        ) : tipoGrafica === "mapa_calor" ? (

          <GraficaMapaCalor
            registros={registrosFiltrados}
          />

        ) : tipoGrafica === "circular" ? (

          <GraficaAdicional
            registros={registrosFiltrados}
            tipo="circular"
            area={area}
          />

        ) : tipoGrafica === "evolucion" ? (

          <GraficaAdicional
            registros={registrosFiltrados}
            tipo="evolucion"
            area={area}
          />

        ) : tipoGrafica === "caja_bigotes" ? (

          <GraficaAdicional
            registros={registrosFiltrados}
            tipo="caja_bigotes"
            area={area}
          />

        ) : null}

        {/* Análisis mediante inteligencia artificial */}
        {registrosFiltrados.length > 0 && (

          <AnalisisAI
            key={institucion}
            registros={registrosFiltrados}
          />

        )}

        {/* Descargar informe PDF */}
        <div className="mt-8 flex justify-end">

          <button
            type="button"
            onClick={descargarPDF}
            disabled={registrosFiltrados.length === 0}
            className="rounded-lg bg-[#3366CC] px-6 py-3 font-semibold text-white shadow-sm hover:bg-[#254F9E] disabled:cursor-not-allowed disabled:opacity-50"
          >
            Descargar informe PDF
          </button>

        </div>

      </div>
    </div>
  );
}
