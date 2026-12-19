import { useEffect, useState } from "react";
import type { ResultadoSaber11 } from "../types/resultado";
import type { AreaSaber11 } from "./FiltrosGraficas";

interface Props {
  registros: ResultadoSaber11[];
  area: AreaSaber11;
}

// Estructura de los resultados enviados por Django
interface Institucion {
  institucion: string;
  puntaje: number;
}

interface Categoria {
  cantidad: number;
  porcentaje: number;
  instituciones: Institucion[];
}

interface RespuestaAnalisis {
  area: string;
  nombre_area: string;
  total_instituciones: number;
  promedio_general: number | null;

  desempeno: {
    alto: Categoria;
    intermedio: Categoria;
    bajo: Categoria;
  };

  descripcion: {
    introduccion: string;
    destacados: string;
    intermedio: string;
    oportunidades: string;
  };
}

// Configuración visual de las categorías
const CATEGORIAS = [
  {
    clave: "alto",
    titulo: "Desempeño alto",
    rango: "65 a 100 puntos",
    color: "text-green-700",
    fondo: "bg-green-50 border-green-200",
  },
  {
    clave: "intermedio",
    titulo: "Desempeño intermedio",
    rango: "50 a menos de 65 puntos",
    color: "text-orange-600",
    fondo: "bg-orange-50 border-orange-200",
  },
  {
    clave: "bajo",
    titulo: "Desempeño bajo",
    rango: "Menos de 50 puntos",
    color: "text-red-600",
    fondo: "bg-red-50 border-red-200",
  },
] as const;

export default function AnalisisDesempeno({
  registros,
  area,
}: Props) {

  const [analisis, setAnalisis] =
    useState<RespuestaAnalisis | null>(null);

  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {

    const controlador = new AbortController();

    setAnalisis(null);
    setError(null);

    // El análisis utiliza únicamente los cinco componentes
    if (registros.length === 0 || area === "puntaje_global") {
      setCargando(false);
      return () => controlador.abort();
    }

    const obtenerAnalisis = async () => {

      setCargando(true);

      try {

        // Solicitar token CSRF
        const csrf = await fetch(
          "http://localhost:8000/api/archivos/csrf/",
          {
            credentials: "include",
            signal: controlador.signal,
          }
        );

        if (!csrf.ok) {
          throw new Error("No se pudo solicitar el token CSRF.");
        }

        const token = document.cookie
          .split("; ")
          .find((cookie) => cookie.startsWith("csrftoken="))
          ?.split("=")[1];

        if (!token) {
          throw new Error("No se encontró el token CSRF.");
        }

        // Enviar los registros al backend
        const respuesta = await fetch(
          "http://localhost:8000/api/resultados/analisis-desempeno/",
          {
            method: "POST",
            credentials: "include",
            signal: controlador.signal,
            headers: {
              "Content-Type": "application/json",
              "X-CSRFToken": decodeURIComponent(token),
            },
            body: JSON.stringify({ registros, area }),
          }
        );

        const datos = await respuesta.json();

        if (!respuesta.ok) {
          throw new Error(
            datos.error || "No fue posible generar el análisis."
          );
        }

        if (!controlador.signal.aborted) {
          setAnalisis(datos);
        }

      } catch (err) {

        if (!controlador.signal.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Ocurrió un error inesperado."
          );
        }

      } finally {

        if (!controlador.signal.aborted) {
          setCargando(false);
        }

      }
    };

    obtenerAnalisis();

    return () => controlador.abort();

  }, [registros, area]);

  return (
    <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

      <h3 className="text-xl font-semibold text-[#172B4D]">
        Análisis del desempeño institucional
      </h3>

      <p className="mt-2 text-sm text-gray-500">
        Identificación de fortalezas y oportunidades de
        mejoramiento en las instituciones educativas oficiales.
      </p>

      {area === "puntaje_global" && (
        <p className="mt-4 text-sm text-gray-500">
          Selecciona uno de los cinco componentes para
          consultar el análisis de desempeño.
        </p>
      )}

      {registros.length === 0 && (
        <p className="mt-4 text-gray-500">
          No hay registros disponibles.
        </p>
      )}

      {cargando && (
        <p className="mt-4 text-gray-500">
          Generando análisis institucional...
        </p>
      )}

      {error && (
        <p className="mt-4 text-red-600">{error}</p>
      )}

      {analisis && (
        <div className="mt-5 space-y-6">

          <h4 className="font-semibold text-[#3366CC]">
            {analisis.nombre_area}
          </h4>

          {/* Indicadores generales */}
          <div className="grid grid-cols-2 gap-4">

            <div className="rounded-lg bg-gray-50 p-4">
              <p className="text-sm text-gray-500">
                Instituciones analizadas
              </p>
              <p className="text-2xl font-bold text-[#172B4D]">
                {analisis.total_instituciones}
              </p>
            </div>

            <div className="rounded-lg bg-gray-50 p-4">
              <p className="text-sm text-gray-500">
                Media institucional
              </p>
              <p className="text-2xl font-bold text-[#172B4D]">
                {analisis.promedio_general?.toFixed(1) ?? "N.D."}
              </p>
            </div>

          </div>

          {/* Tarjetas de desempeño */}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">

            {CATEGORIAS.map((categoria) => {

              const datos = analisis.desempeno[categoria.clave];

              return (
                <div
                  key={categoria.clave}
                  className={`rounded-lg border p-4 ${categoria.fondo}`}
                >
                  <p className={`text-sm font-semibold ${categoria.color}`}>
                    {categoria.titulo}
                  </p>

                  <p className={`mt-2 text-3xl font-bold ${categoria.color}`}>
                    {datos.cantidad}
                  </p>

                  <p className="text-sm text-gray-600">
                    {datos.porcentaje.toFixed(1)}%
                  </p>

                  <p className="mt-2 text-xs text-gray-500">
                    {categoria.rango}
                  </p>
                </div>
              );
            })}

          </div>

          {/* Introducción del análisis */}
          <p className="text-sm leading-relaxed text-gray-700">
            {analisis.descripcion.introduccion}
          </p>

          {/* Análisis descriptivo por categoría */}
          {CATEGORIAS.map((categoria) => {

            const datos = analisis.desempeno[categoria.clave];

            const descripcion =
              categoria.clave === "alto"
                ? analisis.descripcion.destacados
                : categoria.clave === "intermedio"
                  ? analisis.descripcion.intermedio
                  : analisis.descripcion.oportunidades;

            return (
              <div
                key={categoria.clave}
                className="border-t border-gray-200 pt-5"
              >

                <h4 className={`font-semibold ${categoria.color}`}>
                  {categoria.titulo}
                </h4>

                <p className="mt-3 text-sm leading-relaxed text-gray-700">
                  {descripcion}
                </p>

                {/* Listado de instituciones */}
                {datos.instituciones.length > 0 && (
                  <ol className="mt-3 list-decimal space-y-2 pl-6 text-sm text-gray-700">

                    {datos.instituciones.map((institucion, indice) => (
                      <li key={`${institucion.institucion}-${indice}`}>
                        {institucion.institucion}
                        {" — "}
                        <span className={`font-semibold ${categoria.color}`}>
                          {institucion.puntaje}
                        </span>
                      </li>
                    ))}

                  </ol>
                )}

              </div>
            );
          })}

          <p className="border-t pt-4 text-xs text-gray-500">
            Los rangos corresponden a criterios de análisis
            definidos para la aplicación y no constituyen
            niveles oficiales de desempeño del ICFES.
          </p>

        </div>
      )}

    </section>
  );
}