
import { useState } from "react";
import type { RespuestaETL } from "../types/resultado";

// Custom Hook para enviar archivos al backend de Django
export function useSubirArchivo() {

  const [resultado, setResultado] = useState<RespuestaETL | null>(null);
  const [cargando, setCargando] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Recibe el archivo y la referencia de las pruebas
  const subirArchivo = async (archivo: File, referencia?: string) => {

    setCargando(true);
    setError(null);
    setResultado(null);

    // Preparar los datos que enviaremos a Django
    const formData = new FormData();
    formData.append("archivo", archivo);

    if (referencia) {
      formData.append("referencia", referencia);
    }

    try {

      // 1. Solicitar la cookie de seguridad CSRF
      const respuestaCSRF = await fetch(
        "http://localhost:8000/api/archivos/csrf/",
        {
          method: "GET",
          credentials: "include",
        }
      );

      if (!respuestaCSRF.ok) {
        throw new Error("No fue posible solicitar el token CSRF.");
      }

      // 2. Obtener el token CSRF
      const token = document.cookie
        .split("; ")
        .find((cookie) => cookie.startsWith("csrftoken="))
        ?.split("=")[1];

      if (!token) {
        throw new Error("No se pudo obtener el token CSRF.");
      }

      // 3. Enviar el archivo y la referencia a Django
      const respuesta = await fetch(
        "http://localhost:8000/api/archivos/subir/",
        {
          method: "POST",
          credentials: "include",
          headers: {
            "X-CSRFToken": decodeURIComponent(token),
          },
          body: formData,
        }
      );

      // 4. Comprobar que la respuesta sea JSON
      const tipoContenido = respuesta.headers.get("content-type");

      if (!tipoContenido?.includes("application/json")) {
        throw new Error(
          `El servidor respondió con un error HTTP ${respuesta.status}.`
        );
      }

      // 5. Convertir la respuesta a JSON
      const datos = await respuesta.json();

      // 6. Verificar errores del backend
      if (!respuesta.ok) {
        throw new Error(
          datos.error || datos.mensaje || "Error al procesar el archivo."
        );
      }

      // 7. Guardar temporalmente los resultados
      setResultado(datos as RespuestaETL);

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : "Ocurrió un error inesperado."
      );

    } finally {

      setCargando(false);

    }
  };

  return {
    resultado,
    cargando,
    error,
    subirArchivo,
  };
}
