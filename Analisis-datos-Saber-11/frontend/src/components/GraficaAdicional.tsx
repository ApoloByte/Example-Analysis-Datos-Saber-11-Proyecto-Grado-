
import { useEffect, useState } from "react";
import type { ResultadoSaber11 } from "../types/resultado";
import type { AreaSaber11, TipoGrafica } from "./FiltrosGraficas";

interface GraficaAdicionalProps {
  registros: ResultadoSaber11[];
  tipo: Extract<TipoGrafica, "circular" | "evolucion" | "caja_bigotes">;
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

// Relaciona cada tipo de gráfica con su ruta y título
const configuracion = {
  circular: {
    ruta: "grafica-circular/",
    titulo: "Distribución de los promedios por componente",
    necesitaArea: false,
  },
  evolucion: {
    ruta: "grafica-evolucion/",
    titulo: "Evolución anual de resultados",
    necesitaArea: true,
  },
  caja_bigotes: {
    ruta: "grafica-caja-bigotes/",
    titulo: "Distribución de los puntajes",
    necesitaArea: true,
  },
} as const;

export default function GraficaAdicional({
  registros,
  tipo,
  area,
}: GraficaAdicionalProps) {

  const [imagen, setImagen] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Determina la escala del indicador seleccionado
  const escala = area === "puntaje_global" ? 500 : 100;

  // Obtiene la configuración de la gráfica seleccionada
  const opciones = configuracion[tipo];

  // La gráfica circular no depende del indicador seleccionado
  const areaSolicitada = opciones.necesitaArea ? area : null;

  useEffect(() => {

    let urlImagen: string | null = null;
    const controlador = new AbortController();

    async function cargarGrafica() {

      if (registros.length === 0) {
        setImagen(null);
        setError("No hay registros para generar la gráfica.");
        setCargando(false);
        return;
      }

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
          },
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

        // Solicitamos la gráfica correspondiente a Django
        const respuesta = await fetch(
          `http://localhost:8000/api/resultados/${configuracion[tipo].ruta}`,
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
              ...(areaSolicitada ? { area: areaSolicitada } : {}),
            }),
          },
        );

        // Verificamos si Django devolvió algún error
        if (!respuesta.ok) {
          const detalle = await respuesta.json().catch(() => null);

          throw new Error(
            detalle?.error || "No fue posible generar la gráfica.",
          );
        }

        // Convertimos la respuesta en una imagen
        const archivo = await respuesta.blob();

        if (!controlador.signal.aborted) {
          urlImagen = URL.createObjectURL(archivo);
          setImagen(urlImagen);
        }

      } catch (errorCapturado) {

        if (!controlador.signal.aborted) {
          setError(
            errorCapturado instanceof Error
              ? errorCapturado.message
              : "Ocurrió un error al generar la gráfica.",
          );
        }

      } finally {

        if (!controlador.signal.aborted) {
          setCargando(false);
        }

      }
    }

    cargarGrafica();

    // Cancela solicitudes y libera la imagen anterior
    return () => {
      controlador.abort();

      if (urlImagen) {
        URL.revokeObjectURL(urlImagen);
      }
    };

  }, [registros, tipo, areaSolicitada]);

  return (
    <section className="mt-8 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

      {/* Título de la gráfica */}
      <h3 className="text-xl font-semibold text-[#172B4D]">
        {opciones.titulo}
      </h3>

      {/* Indicador seleccionado */}
      {opciones.necesitaArea && (
        <>
          <p className="mt-2 font-medium text-[#3366CC]">
            {NOMBRES_AREAS[area]}
          </p>

          <p className="mt-2 text-xs text-gray-500">
            Escala de evaluación: 0 a {escala} puntos.
          </p>
        </>
      )}

      {/* Descripción de la gráfica circular */}
      {tipo === "circular" && (
        <p className="mt-2 text-sm text-gray-500">
          Representación proporcional de los promedios
          de los cinco componentes evaluados en Saber 11.
          No incluye el puntaje global.
        </p>
      )}

      {/* Descripción de la evolución anual */}
      {tipo === "evolucion" && (
        <p className="mt-2 text-sm text-gray-500">
          Resultados del indicador seleccionado según
          los años de presentación disponibles.
        </p>
      )}

      {/* Descripción de caja y bigotes */}
      {tipo === "caja_bigotes" && (
        <p className="mt-2 text-sm text-gray-500">
          Distribución de los puntajes disponibles,
          mediana, cuartiles y posibles valores atípicos.
        </p>
      )}

      {/* Mensaje de carga */}
      {cargando && (
        <p className="mt-6 text-gray-500">
          Generando gráfica...
        </p>
      )}

      {/* Mensaje de error */}
      {error && (
        <p role="alert" className="mt-6 text-red-600">
          {error}
        </p>
      )}

      {/* Imagen generada por Django */}
      {imagen && !cargando && (
        <img
          src={imagen}
          alt={
            opciones.necesitaArea
              ? `${opciones.titulo}: ${NOMBRES_AREAS[area]}`
              : opciones.titulo
          }
          className="mx-auto mt-6 h-auto max-w-full"
        />
      )}

    </section>
  );
}
