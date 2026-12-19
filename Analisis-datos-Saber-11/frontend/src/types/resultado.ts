
// Representa un registro procesado por nuestro ETL
export interface ResultadoSaber11 {
  codigo_icfes?: string | null;
  codigo_dane: string | null;
  nombre_institucion: string;
  ciudad: string;
  anio: number;
  periodo: number | null;
  puntaje_global?: number | null;
  lectura_critica: number | null;
  matematicas: number | null;
  ciencias_sociales: number | null;
  ciencias_naturales: number | null;
  ingles: number | null;
  estado_dane: string;
  // Campos opcionales usados por los filtros y el dashboard integral.
  codigo_municipio?: string | null;
  departamento?: string | null;
  naturaleza?: string | null;
  puntaje_global?: number | null;
  periodo_icfes?: string | null;
}

// Representa un error encontrado durante la validación
export interface ErrorETL {
  fila: number;
  campo: string;
  mensaje: string;
}

// Representa el diagnóstico del archivo
export interface DiagnosticoETL {
  total_registros: number;
  total_columnas: number;
  columnas: string[];
  valores_nulos: Record<string, number>;
  tipos_datos: Record<string, string>;
  filas_duplicadas: number;
}

// Representa la respuesta de Django
export interface RespuestaETL {
  mensaje: string;
  diagnostico: DiagnosticoETL;
  errores: string[];
  total_errores: number;
  registros: ResultadoSaber11[];
  guardado: boolean;
}
