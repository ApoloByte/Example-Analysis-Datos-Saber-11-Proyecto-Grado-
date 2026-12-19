import { useEffect, useState } from "react";
import type { ResultadoSaber11 } from "../types/resultado";
import type { AreaSaber11 } from "./FiltrosGraficas";
import { etiquetaArea, COLORES_DESEMPENO } from "../utils/dashboard";

interface GraficaComparacionProps {
  registros: ResultadoSaber11[];
  area: AreaSaber11;
}

export default function GraficaComparacion({
  registros,
  area,
}: GraficaComparacionProps) {

  const [imagen, setImagen] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const esGlobal = area === "puntaje_global";
  const escala = esGlobal ? 500 : 100;

  // Determina el ancho según la cantidad de instituciones
  const totalInstituciones = new Set(
    registros.map((registro) => registro.nombre_institucion)
  ).size;

  const anchoGrafica = Math.max(750, totalInstituciones * 45);

  useEffect(() => {
    const controlador = new AbortController();
    let urlImagen: string | null = null;

    const obtenerGrafica = async () => {
      setCargando(true);
      setError(null);
      setImagen(null);

      try {
        // Solicita el token CSRF
        const respuestaCSRF = await fetch(
          "http://localhost:8000/api/archivos/csrf/",
          {
            credentials: "include",
            signal: controlador.signal,
          }
        );

        if (!respuestaCSRF.ok) {
          throw new Error("No se pudo solicitar el token CSRF.");
        }

        const token = document.cookie
          .split("; ")
          .find((cookie) => cookie.startsWith("csrftoken="))
          ?.split("=")[1];

        if (!token) {
          throw new Error("No se encontró el token CSRF.");
        }

        // Solicita la gráfica comparativa a Django
        const respuesta = await fetch(
          "http://localhost:8000/api/resultados/grafica-comparacion/",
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

        if (!respuesta.ok) {
          const mensaje = await respuesta.json().catch(() => null);
          throw new Error(
            mensaje?.error || "No fue posible generar la comparación."
          );
        }

        // Verifica que Django devuelva una imagen
        if (!respuesta.headers.get("content-type")?.includes("image/png")) {
          throw new Error("El servidor no devolvió una imagen válida.");
        }

        const archivo = await respuesta.blob();

        if (!controlador.signal.aborted) {
          urlImagen = URL.createObjectURL(archivo);
          setImagen(urlImagen);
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

    if (registros.length > 0) {
      obtenerGrafica();
    } else {
      setImagen(null);
      setError(null);
      setCargando(false);
    }

    // Libera los recursos cuando cambian los filtros
    return () => {
      controlador.abort();

      if (urlImagen) {
        URL.revokeObjectURL(urlImagen);
      }
    };
  }, [registros, area]);

  return (
    <section className="mt-6 min-w-0 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

      {/* Encabezado */}
      <h3 className="text-xl font-semibold text-[#172B4D]">
        Comparación entre instituciones educativas
      </h3>

      <p className="mt-2 font-medium text-[#3366CC]">
        {etiquetaArea(area)}
      </p>

      <p className="mt-2 text-sm text-gray-500">
        Comparación de los puntajes de las instituciones educativas
        oficiales de Popayán, ordenados de mayor a menor.
      </p>

      <p className="mt-2 text-xs text-gray-500">
        Escala de evaluación: 0 a {escala} puntos.
      </p>

      {/* Clasificación del desempeño por componente */}
      {!esGlobal && (
        <div className="mt-5 rounded-lg border border-gray-200 bg-gray-50 p-4">

          <h4 className="mb-3 text-sm font-semibold text-[#172B4D]">
            Criterios de desempeño institucional
          </h4>

          <div className="flex flex-wrap gap-x-6 gap-y-3 text-sm">

            <div className="flex items-center gap-2">
              <span
                className="h-3 w-3 rounded-sm"
                style={{ backgroundColor: COLORES_DESEMPENO.alto }}
              />
              Alto: 65 a 100
            </div>

            <div className="flex items-center gap-2">
              <span
                className="h-3 w-3 rounded-sm"
                style={{ backgroundColor: COLORES_DESEMPENO.intermedio }}
              />
              Intermedio: 50 a menos de 65
            </div>

            <div className="flex items-center gap-2">
              <span
                className="h-3 w-3 rounded-sm"
                style={{ backgroundColor: COLORES_DESEMPENO.bajo }}
              />
              Bajo: menos de 50
            </div>

          </div>

          <p className="mt-3 text-xs text-gray-500">
            Rangos de referencia utilizados para el análisis institucional.
            No corresponden a los niveles oficiales del ICFES.
          </p>

        </div>
      )}

      {/* Estados de la solicitud */}
      {cargando && (
        <p className="mt-6 text-center text-gray-500">
          Generando gráfica comparativa...
        </p>
      )}

      {error && (
        <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-600">
          {error}
        </p>
      )}

      {registros.length === 0 && (
        <p className="mt-4 text-gray-500">
          No existen registros para realizar la comparación.
        </p>
      )}

      {/* Gráfica con desplazamiento horizontal */}
      {imagen && (
        <>
          <div className="mt-6 w-full overflow-x-auto rounded-lg border border-gray-100">

            <img
              src={imagen}
              alt={`Comparación institucional por ${etiquetaArea(area)}`}
              className="block h-auto max-w-none"
              style={{ width: "100%", minWidth: anchoGrafica }}
            />

          </div>

          <p className="mt-3 text-xs text-gray-500">
            Desplaza horizontalmente la gráfica si necesitas consultar
            todas las instituciones educativas.
          </p>
        </>
      )}

    </section>
  );
}