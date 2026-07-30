export interface AnalyticsSummary {
  total_consultas: number
  usuarios_activos: number
  tasa_exito: number
  consultas_bloqueadas: number
  consultas_sin_respuesta: number
  tiempo_promedio: number
  score_promedio: number
}

export interface TopDocument {
  documento: string
  consultas: number
}

export interface FrequentQuestion {
  pregunta: string
  consultas: number
}

export interface AreaMetric {
  area: string
  consultas: number
}

export interface BlockedAreaMetric {
  area: string
  bloqueos: number
}

export interface ActiveUserMetric {
  usuario: string
  consultas: number
}

export interface DailyMetric {
  fecha: string
  consultas: number
}

export interface HourlyMetric {
  hora: string
  consultas: number
}

export interface ModelMetric {
  modelo: string
  consultas: number
}

export interface LatestQuery {
  fecha_hora: string
  usuario: string
  rol: string
  area_usuario: string
  pregunta: string
  documento_consultado: string
  area_documento: string
  score: string
  acceso_permitido: string
  motivo_bloqueo: string
  respuesta_exitosa: string
  tiempo_respuesta: string
  modelo_llm: string
}

export interface AnalyticsDashboard {
  resumen: AnalyticsSummary
  documentos_mas_consultados: TopDocument[]
  preguntas_frecuentes: FrequentQuestion[]
  consultas_por_area: AreaMetric[]
  bloqueos_por_area: BlockedAreaMetric[]
  usuarios_mas_activos: ActiveUserMetric[]
  consultas_por_dia: DailyMetric[]
  consultas_por_hora: HourlyMetric[]
  consultas_por_modelo: ModelMetric[]
  ultimas_consultas: LatestQuery[]
}

const API_BASE_URL =
  import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

export async function getAnalyticsDashboard(): Promise<AnalyticsDashboard> {
  const response = await fetch(`${API_BASE_URL}/analytics/dashboard`)

  if (!response.ok) {
    throw new Error(
      `No fue posible cargar el dashboard: ${response.status}`,
    )
  }

  return response.json() as Promise<AnalyticsDashboard>
}