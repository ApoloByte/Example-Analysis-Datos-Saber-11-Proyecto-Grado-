
import { useEffect, useState } from "react";
import type { ResultadoSaber11 } from "../types/resultado";

// Propiedades que recibe el componente
interface GraficasResultadosProps {
  registros: ResultadoSaber11[];
}

export default function GraficasResultados({
  registros,
}: GraficasResultadosProps) {

  // Guarda la imagen generada por Django
  const [imagen, setImagen] = useState<string | null>(null);

  // Controla el estado de carga
  const [cargando, setCargando] = useState(false);

  // Guarda los posibles errores
  const [error, setError] = useState<string | null>(null);

  // Calculamos la media de los puntajes globales disponibles
  let sumaGlobal = 0;
  let cantidadGlobal = 0;

  for (const registro of registros) {

    const puntaje = registro.puntaje_global;

    if (
      typeof puntaje === "number" &&
      Number.isFinite(puntaje) &&
      puntaje >= 0 &&
      puntaje <= 500
    ) {
      sumaGlobal += puntaje;
      cantidadGlobal++;
    }

  }

  const promedioGlobal =
    cantidadGlobal > 0
      ? sumaGlobal / cantidadGlobal
      : null;

  // Calculamos el ancho de la barra respecto a 500 puntos
  const porcentajeGlobal =
    promedioGlobal !== null
      ? (promedioGlobal / 500) * 100
      : 0;

  useEffect(() => {

    const controlador = new AbortController();
    let urlImagen: string | null = null;

    // Evitamos generar una gráfica sin registros
    if (registros.length === 0) {
      setImagen(null);
      setCargando(false);
      setError(null);
      return;
    }

    const generarGrafica = async () => {

      setCargando(true);
      setError(null);
      setImagen(null);

      try {

        // Solicitamos la cookie CSRF a Django
        const respuestaCSRF = await fetch(
          "http://localhost:8000/api/archivos/csrf/",
          {
            method: "GET",
            credentials: "include",
            signal: controlador.signal,
          }
        );

        if (!respuestaCSRF.ok) {
          throw new Error("No se pudo solicitar el token CSRF.");
        }

        // Obtenemos el token de seguridad
        const token = document.cookie
          .split("; ")
          .find((cookie) => cookie.startsWith("csrftoken="))
          ?.split("=")[1];

        if (!token) {
          throw new Error("No se encontró el token CSRF.");
        }

        // Enviamos los registros procesados a Django
        const respuesta = await fetch(
          "http://localhost:8000/api/resultados/grafica-areas/",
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

        if (!respuesta.ok) {

          const detalle = await respuesta.json().catch(() => null);

          throw new Error(
            detalle?.error ||
            `No se pudo generar la gráfica. Error HTTP ${respuesta.status}.`
          );

        }

        // Django devuelve una imagen PNG
        const archivoImagen = await respuesta.blob();

        if (!archivoImagen.type.includes("image/png")) {
          throw new Error("Django no devolvió una imagen PNG.");
        }

        // Creamos una URL temporal para mostrar la imagen
        if (!controlador.signal.aborted) {
          urlImagen = URL.createObjectURL(archivoImagen);
          setImagen(urlImagen);
        }

      } catch (err) {

        if (!controlador.signal.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Ocurrió un error al generar la gráfica."
          );
        }

      } finally {

        if (!controlador.signal.aborted) {
          setCargando(false);
        }

      }
    };

    generarGrafica();

    // Cancelamos solicitudes y liberamos la imagen anterior
    return () => {
      controlador.abort();

      if (urlImagen) {
        URL.revokeObjectURL(urlImagen);
      }
    };

  }, [registros]);

  return (
    <div className="space-y-6">

      {/* Gráfica de los cinco componentes */}
      <section className="mt-8 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

        <h3 className="text-xl font-semibold text-[#172B4D]">
          Promedio de puntajes por componente
        </h3>

        <p className="mt-2 text-sm text-gray-500">
          Comparación de los promedios obtenidos en los cinco
          componentes evaluados de las pruebas Saber 11.
        </p>

        <p className="mt-2 text-xs text-gray-500">
          Escala de evaluación: 0 a 100 puntos.
        </p>

        {cargando && (
          <p className="mt-6 text-center text-gray-500">
            Generando gráfica...
          </p>
        )}

        {error && (
          <p className="mt-6 rounded-lg bg-red-50 p-4 text-red-700">
            {error}
          </p>
        )}

        {imagen && !cargando && (
          <div className="mt-6 flex justify-center">
            <img
              src={imagen}
              alt="Promedios de los cinco componentes Saber 11"
              className="w-full max-w-4xl"
            />
          </div>
        )}

      </section>

      {/* Gráfica independiente del puntaje global */}
      <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

        <h3 className="text-xl font-semibold text-[#172B4D]">
          {registros.length === 1
            ? "Puntaje global"
            : "Media de puntajes globales institucionales"}
        </h3>

        <p className="mt-2 text-sm text-gray-500">
          Resultado global de los registros seleccionados.
        </p>

        <p className="mt-2 text-xs text-gray-500">
          Escala de evaluación: 0 a 500 puntos.
        </p>

        {promedioGlobal !== null ? (

          <div className="mt-6">

            {/* Valor del puntaje global */}
            <div className="mb-4 flex items-center gap-2">

              <span className="text-4xl font-bold text-[#3366CC]">
                {promedioGlobal.toFixed(1)}
              </span>

              <span className="text-sm text-gray-500">
                / 500 puntos
              </span>

            </div>

            {/* Barra horizontal del puntaje global */}
            <div className="h-8 overflow-hidden rounded-lg bg-gray-200">

              <div
                className="h-full rounded-lg bg-[#3366CC] transition-all"
                style={{
                  width: `${porcentajeGlobal}%`,
                }}
              />

            </div>

            {/* Escala de la gráfica */}
            <div className="mt-2 flex justify-between text-xs text-gray-500">

              <span>0</span>
              <span>100</span>
              <span>200</span>
              <span>300</span>
              <span>400</span>
              <span>500</span>

            </div>

            <p className="mt-4 text-xs text-gray-500">
              Registros con puntaje global disponible:
              {" "}{cantidadGlobal} de {registros.length}.
            </p>

          </div>

        ) : (

          <p className="mt-6 rounded-lg bg-gray-50 p-4 text-gray-500">
            No hay puntajes globales disponibles para visualizar.
          </p>

        )}

      </section>

    </div>
  );
}
