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

export interface AreaMetric {
  area: string
  consultas: number
}

export interface AnalyticsDashboard {
  resumen: AnalyticsSummary
  documentos_mas_consultados: TopDocument[]
  preguntas_frecuentes: unknown[]
  consultas_por_area: AreaMetric[]
  bloqueos_por_area: unknown[]
  usuarios_mas_activos: unknown[]
  ultimas_consultas: unknown[]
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