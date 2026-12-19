
import { useEffect, useState } from "react";
import type { ResultadoSaber11 } from "../types/resultado";

// Define los registros que recibe el componente
interface GraficaMapaCalorProps {
  registros: ResultadoSaber11[];
}

export default function GraficaMapaCalor({
  registros,
}: GraficaMapaCalorProps) {

  // Guarda la imagen, el estado de carga y los errores
  const [imagen, setImagen] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {

    const controlador = new AbortController();
    let urlImagen: string | null = null;

    // Solicita a Django la generación del mapa de calor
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

        // Obtenemos el token almacenado en las cookies
        const token = document.cookie
          .split("; ")
          .find((cookie) => cookie.startsWith("csrftoken="))
          ?.split("=")[1];

        if (!token) {
          throw new Error("No se encontró el token CSRF.");
        }

        // Enviamos los registros procesados a Django
        const respuesta = await fetch(
          "http://localhost:8000/api/resultados/grafica-mapa-calor/",
          {
            method: "POST",
            credentials: "include",
            signal: controlador.signal,
            headers: {
              "Content-Type": "application/json",
              "X-CSRFToken": decodeURIComponent(token),
            },
            body: JSON.stringify({ registros }),
          }
        );

        // Verificamos si Django devolvió algún error
        if (!respuesta.ok) {

          const contenidoError = await respuesta.json().catch(() => null);

          throw new Error(
            contenidoError?.error ||
            "No fue posible generar el mapa de calor."
          );

        }

        // Convertimos la respuesta en una imagen
        const archivo = await respuesta.blob();

        if (!archivo.type.includes("image/png")) {
          throw new Error("Django no devolvió una imagen PNG.");
        }

        // Mostramos la imagen si la solicitud sigue activa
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
      setCargando(false);
      setError(
        "No hay registros disponibles para generar el mapa de calor."
      );
    }

    // Cancelamos solicitudes y liberamos la imagen anterior
    return () => {
      controlador.abort();

      if (urlImagen) {
        URL.revokeObjectURL(urlImagen);
      }
    };

  }, [registros]);

  return (
    <section className="mt-8 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

      {/* Título de la gráfica */}
      <h3 className="text-xl font-semibold text-[#172B4D]">
        Mapa de calor de resultados por institución
      </h3>

      {/* Descripción */}
      <p className="mt-2 text-sm text-gray-500">
        Comparación visual del rendimiento de las instituciones
        educativas oficiales en los cinco componentes evaluados
        de las pruebas Saber 11.
      </p>

      {/* Escala de evaluación */}
      <p className="mt-2 text-xs text-gray-500">
        Escala de evaluación: 0 a 100 puntos.
        No incluye el puntaje global.
      </p>

      {/* Mensaje de carga */}
      {cargando && (
        <p className="mt-6 text-gray-500">
          Generando mapa de calor...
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
        <div className="mt-6 overflow-x-auto">
          <img
            src={imagen}
            alt="Mapa de calor de los cinco componentes Saber 11 por institución"
            className="mx-auto h-auto max-w-full"
          />
        </div>
      )}

    </section>
  );
}
