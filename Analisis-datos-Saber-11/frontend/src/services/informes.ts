// Cliente HTTP para descargar los informes (PDF o Word) del dashboard.
// Obtiene el token CSRF y envía los registros y filtros al backend.

import type { AreaSaber11 } from "../components/FiltrosGraficas";
import type { ResultadoSaber11 } from "../types/resultado";
import type { SeccionInforme } from "../utils/dashboard";

const API_BASE = "http://localhost:8000";

export type FormatoInforme = "pdf" | "word";

export interface FiltrosInforme {
  anio: string;
  periodo: string;
  institucion: string;
  municipio: string;
  departamento: string;
  naturaleza: string;
}

export interface OpcionesInforme {
  formato: FormatoInforme;
  seccion: SeccionInforme;
  registros: ResultadoSaber11[];
  area: AreaSaber11;
  filtros: FiltrosInforme;
}

// Solicita la cookie CSRF al backend y extrae su valor para el header.
async function obtenerTokenCSRF(): Promise<string> {
  const respuesta = await fetch(`${API_BASE}/api/archivos/csrf/`, {
    credentials: "include",
  });

  if (!respuesta.ok) {
    throw new Error("No fue posible solicitar el token CSRF.");
  }

  const token = document.cookie
    .split("; ")
    .find((cookie) => cookie.startsWith("csrftoken="))
    ?.split("=")[1];

  if (!token) {
    throw new Error("No se encontró el token CSRF.");
  }

  return decodeURIComponent(token);
}

// Envía los datos al endpoint de exportación y dispara la descarga del archivo.
// El backend vuelve a filtrar para garantizar que el informe respete los filtros.
export async function descargarInforme({
  formato,
  seccion,
  registros,
  area,
  filtros,
}: OpcionesInforme): Promise<void> {
  if (registros.length === 0) {
    throw new Error("No hay registros para generar el informe.");
  }

  const token = await obtenerTokenCSRF();
  const ruta = formato === "pdf" ? "informe-pdf/" : "informe-word/";

  const respuesta = await fetch(`${API_BASE}/api/exportar/${ruta}`, {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": token,
    },
    body: JSON.stringify({
      registros,
      area,
      seccion,
      filtros,
    }),
  });

  if (!respuesta.ok) {
    const error = await respuesta.json().catch(() => null);

    throw new Error(
      error?.error || "No fue posible generar el informe solicitado."
    );
  }

  const archivo = await respuesta.blob();
  const url = URL.createObjectURL(archivo);
  const enlace = document.createElement("a");
  const extension = formato === "pdf" ? "pdf" : "docx";

  enlace.href = url;
  enlace.download = `Informe_Saber11_${seccion}.${extension}`;
  document.body.appendChild(enlace);
  enlace.click();
  enlace.remove();
  URL.revokeObjectURL(url);
}
