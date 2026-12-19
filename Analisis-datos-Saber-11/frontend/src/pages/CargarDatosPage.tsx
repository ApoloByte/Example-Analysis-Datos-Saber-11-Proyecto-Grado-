
import SubirArchivo from "../components/SubirArchivo";
import TablaResultados from "../components/TablaResultados";
import type { RespuestaETL } from "../types/resultado";

// Propiedades que recibimos desde App.tsx
interface CargarDatosPageProps {
  resultado: RespuestaETL | null;
  cargando: boolean;
  error: string | null;
  subirArchivo: (archivo: File, referencia?: string) => Promise<void>;
  onVerGraficas: () => void;
  onAbrirDashboard: () => void;
}

export default function CargarDatosPage({
  resultado,
  cargando,
  error,
  subirArchivo,
  onVerGraficas,
  onAbrirDashboard,
}: CargarDatosPageProps) {

  // Verifica que el procesamiento haya finalizado correctamente
  const procesamientoExitoso =
    resultado !== null &&
    resultado.registros.length > 0 &&
    resultado.total_errores === 0 &&
    !cargando &&
    !error;

  // Determina el estado del procesamiento
  const estadoProcesamiento = cargando
    ? "Procesando..."
    : error
      ? "Error de procesamiento"
      : resultado
        ? procesamientoExitoso
          ? "Completado"
          : "Requiere revisión"
        : "Pendiente";

  return (
    <div className="min-h-screen bg-[#F4F6F9]">
      <div className="mx-auto max-w-6xl px-6 py-10">

        {/* Título del módulo */}
        <section className="mb-8">
          <h2 className="text-3xl font-bold text-[#172B4D]">
            Análisis de resultados Saber 11
          </h2>

          <p className="mt-2 text-gray-500">
            Carga y análisis de información académica
            de las instituciones educativas oficiales de Popayán.
          </p>
        </section>

        {/* Componente para subir archivos */}
        <SubirArchivo
          onSubirArchivo={subirArchivo}
          cargando={cargando}
        />

        {/* Mensaje de error */}
        {error && (
          <div className="mt-6 rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
            {error}
          </div>
        )}

        {/* Tarjetas de estadísticas */}
        <section className="mt-8 grid grid-cols-1 gap-5 md:grid-cols-3">

          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <p className="text-sm text-gray-500">
              Registros procesados
            </p>

            <p className="mt-2 text-3xl font-bold text-[#3366CC]">
              {resultado ? resultado.registros.length : "—"}
            </p>
          </div>

          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <p className="text-sm text-gray-500">
              Errores detectados
            </p>

            <p className={`mt-2 text-3xl font-bold ${
              resultado && resultado.total_errores > 0
                ? "text-red-600"
                : "text-[#3366CC]"
            }`}>
              {resultado ? resultado.total_errores : "—"}
            </p>
          </div>

          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <p className="text-sm text-gray-500">
              Estado del procesamiento
            </p>

            <p className={`mt-2 text-lg font-semibold ${
              procesamientoExitoso
                ? "text-green-600"
                : error
                  ? "text-red-600"
                  : resultado && !cargando
                    ? "text-orange-600"
                    : "text-[#3366CC]"
            }`}>
              {estadoProcesamiento}
            </p>
          </div>

        </section>

        {/* Errores de validación del ETL */}
        {!cargando && !error && resultado && resultado.total_errores > 0 && (
          <section className="mt-6 rounded-lg border border-orange-200 bg-orange-50 p-5">

            <h3 className="font-semibold text-orange-800">
              Se encontraron errores de validación
            </h3>

            <p className="mt-2 text-sm text-orange-700">
              Corrige los errores del archivo antes de acceder
              al análisis de resultados.
            </p>

            <ul className="mt-3 max-h-48 list-disc space-y-1 overflow-y-auto pl-5 text-sm text-orange-700">
              {resultado.errores.map((mensaje, indice) => (
                <li key={indice}>{mensaje}</li>
              ))}
            </ul>

          </section>
        )}

        {/* Vista previa de resultados */}
        <section className="mt-8 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">

          <h3 className="text-xl font-semibold text-[#172B4D]">
            Vista previa de resultados
          </h3>

          <p className="mt-2 text-sm text-gray-500">
            Aquí se muestran los resultados procesados
            de las instituciones educativas de Popayán.
          </p>

          <div className="mt-6">

            {cargando ? (
              <p className="py-8 text-center text-gray-500">
                Procesando archivo...
              </p>
            ) : resultado && !error ? (
              <TablaResultados registros={resultado.registros} />
            ) : (
              <div className="rounded-lg border border-gray-200 bg-gray-50 p-8 text-center">
                <p className="text-gray-400">
                  No hay resultados disponibles para mostrar.
                </p>
              </div>
            )}

          </div>
        </section>

        {/* Acceso al análisis únicamente después de una carga exitosa */}
        {procesamientoExitoso && (
          <div className="mt-8 flex flex-col justify-end gap-3 sm:flex-row">

            <button
              type="button"
              onClick={onVerGraficas}
              className="rounded-lg border border-[#3366CC] bg-white px-6 py-3 font-semibold text-[#3366CC] shadow-sm transition hover:bg-blue-50"
            >
              Visualizar gráficas
            </button>

            <button
              type="button"
              onClick={onAbrirDashboard}
              className="rounded-lg bg-[#3366CC] px-8 py-3 font-semibold text-white shadow-sm transition hover:bg-[#254E9E]"
            >
              Abrir dashboard integral →
            </button>

          </div>
        )}

        {/* Información del procesamiento temporal */}
        <p className="mt-6 text-center text-sm text-gray-500">
          Los archivos se procesan temporalmente.
          No se almacenan en la base de datos.
        </p>

      </div>
    </div>
  );
}
