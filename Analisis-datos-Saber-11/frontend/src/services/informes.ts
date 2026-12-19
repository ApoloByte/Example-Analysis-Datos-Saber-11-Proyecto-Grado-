// Servicio HTTP para descargar los informes Saber 11 en PDF o Word.

import type { ResultadoSaber11 } from "../types/resultado";

const API_BASE = "http://localhost:8000";

export type FormatoInforme = "pdf" | "word";

export interface FiltrosInforme {
  anio: string;
  institucion: string;
}

export interface OpcionesInforme {
  formato: FormatoInforme;
  registros: ResultadoSaber11[];
  filtros: FiltrosInforme;
}

// ================= TOKEN CSRF =================

async function obtenerTokenCSRF(): Promise<string> {
  const respuesta = await fetch(
    `${API_BASE}/api/archivos/csrf/`,
    {
      credentials: "include",
    }
  );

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

// ================= DESCARGA DEL INFORME =================

export async function descargarInforme({
  formato,
  registros,
  filtros,
}: OpcionesInforme): Promise<void> {

  if (registros.length === 0) {
    throw new Error("No hay registros para generar el informe.");
  }

  const token = await obtenerTokenCSRF();

  const ruta =
    formato === "pdf"
      ? "informe-pdf/"
      : "informe-word/";

  const respuesta = await fetch(
    `${API_BASE}/api/exportar/${ruta}`,
    {
      method: "POST",
      credentials: "include",

      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token,
      },

      body: JSON.stringify({
        registros,
        filtros,
      }),
    }
  );

  // Validar respuesta del backend
  if (!respuesta.ok) {
    const error = await respuesta.json().catch(() => null);

    throw new Error(
      error?.error ||
      "No fue posible generar el informe solicitado."
    );
  }

  // Obtener el documento generado
  const archivo = await respuesta.blob();
  const url = URL.createObjectURL(archivo);

  const enlace = document.createElement("a");

  const extension =
    formato === "pdf" ? "pdf" : "docx";

  enlace.href = url;

  enlace.download =
    `Informe_Resultados_Saber11.${extension}`;

  document.body.appendChild(enlace);

  enlace.click();
  enlace.remove();

  URL.revokeObjectURL(url);
}