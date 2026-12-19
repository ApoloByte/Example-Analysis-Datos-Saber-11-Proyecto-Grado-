
import { useEffect, useState } from "react";
import type { ResultadoSaber11 } from "../types/resultado";
import type { AreaSaber11 } from "./FiltrosGraficas";

interface GraficaComparacionProps {
  registros: ResultadoSaber11[];
  area: AreaSaber11;
}

// Nombres de los indicadores de evaluación
const NOMBRES_AREAS: Record<AreaSaber11, string> = {
  puntaje_global: "Puntaje global",
  lectura_critica: "Lectura crítica",
  matematicas: "Matemáticas",
  ciencias_sociales: "Sociales y ciudadanas",
  ciencias_naturales: "Ciencias naturales",
  ingles: "Inglés",
};

export default function GraficaComparacion({
  registros,
  area,
}: GraficaComparacionProps) {

  const [imagen, setImagen] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Determina la escala del indicador seleccionado
  const escala = area === "puntaje_global" ? 500 : 100;

  useEffect(() => {
    const controlador = new AbortController();
    let urlImagen: string | null = null;

    const obtenerGrafica = async () => {
      setCargando(true);
      setError(null);
      setImagen(null);

      try {

        // Solicitamos el token CSRF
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

        // Solicitamos la gráfica comparativa a Django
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
            body: JSON.stringify({
              registros,
              area,
            }),
          }
        );

        // Verificamos si Django devolvió algún error
        if (!respuesta.ok) {
          const mensaje = await respuesta.json().catch(() => null);

          throw new Error(
            mensaje?.error || "No fue posible generar la comparación."
          );
        }

        // Convertimos la respuesta en una imagen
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

    // Generamos la gráfica si existen registros
    if (registros.length > 0) {
      obtenerGrafica();
    } else {
      setImagen(null);
      setError(null);
      setCargando(false);
    }

    // Cancelamos solicitudes y liberamos la imagen anterior
    return () => {
      controlador.abort();

      if (urlImagen) {
        URL.revokeObjectURL(urlImagen);
      }
    };

  }, [registros, area]);

  return (
    <section className="mt-8 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

      {/* Título de la gráfica */}
      <h3 className="text-xl font-semibold text-[#172B4D]">
        Comparación entre instituciones educativas
      </h3>

      {/* Indicador seleccionado */}
      <p className="mt-2 font-medium text-[#3366CC]">
        {NOMBRES_AREAS[area]}
      </p>

      {/* Descripción */}
      <p className="mt-2 text-sm text-gray-500">
        Comparación de los resultados de las instituciones
        educativas oficiales según el indicador seleccionado.
      </p>

      {/* Escala de evaluación */}
      <p className="mt-2 text-xs text-gray-500">
        Escala de evaluación: 0 a {escala} puntos.
      </p>

      {/* Mensaje de carga */}
      {cargando && (
        <p className="mt-4 text-gray-500">
          Generando gráfica comparativa...
        </p>
      )}

      {/* Mensaje de error */}
      {error && (
        <p className="mt-4 text-red-600">
          {error}
        </p>
      )}

      {/* Imagen generada por Django */}
      {imagen && (
        <img
          src={imagen}
          alt={`Comparación de instituciones por ${NOMBRES_AREAS[area]}`}
          className="mt-6 w-full"
        />
      )}

    </section>
  );
}
