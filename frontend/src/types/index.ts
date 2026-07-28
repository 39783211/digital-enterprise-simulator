/**
 * Tipos compartidos por el frontend, alineados con los esquemas
 * Pydantic expuestos por la API FastAPI (src/app.py del backend).
 */

export type EstadoSistema = 'ok' | 'degradado'

export type AccionRbac = 'leer' | 'descargar'

export type ResultadoAcceso = 'PERMITIDO' | 'DENEGADO'

export interface Fuente {
  numero: number
  titulo: string
  document_id: string
  area: string
  tipo: string
  archivo: string
  chunk_id: string
}

export interface AskRequest {
  pregunta: string
  user_id: string
  top_k?: number
}

export interface AskResponse {
  respuesta: string
  fuentes: Fuente[]
  error?: string | null
}

export interface SearchRequest {
  pregunta: string
  user_id: string
  top_k?: number
  candidates?: number
}

export interface ChunkResultado {
  chunk_id: string
  content: string
  metadata: Record<string, unknown>
  score?: number | null
}

export interface SearchResponse {
  user_id: string
  rol: string | null
  total: number
  resultados: ChunkResultado[]
}

export interface Usuario {
  employee_id: string
  usuario: string
  rol: string
  nivel_acceso: string
  estado: string
}

export interface PermisoRol {
  rol: string
  area_documental: string
  puede_leer: string
  puede_descargar: string
}

export interface PermisosUsuario {
  usuario: string
  rol: string
  nivel_acceso: string
  estado: string
  permisos: PermisoRol[]
}

export interface AccesoRequest {
  user_id: string
  documento: Record<string, unknown>
  accion?: AccionRbac
}

export interface AccesoResponse {
  autorizado: boolean
  motivo: string
  usuario: string
  accion: AccionRbac
  registrado_en_auditoria: boolean
}

export interface RegistroAuditoria {
  fecha_hora: string
  usuario: string
  documento: string
  area: string
  accion: string
  resultado: ResultadoAcceso | string
  motivo: string
}

export interface EstadoResponse {
  estado: EstadoSistema | string
  elasticsearch: string
  indice: string
  documentos_indexados: number | null
  usuarios_cargados: number | null
  detalle?: string | null
}

export interface IndiceStats {
  indice: string
  existe: boolean
  documentos: number
}

/** Modelo de vista: mensaje de chat renderizado en la interfaz. */
export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  createdAt: number
  fuentes?: Fuente[]
  isError?: boolean
}

/** Modelo de vista: conversación listada en el historial del sidebar. */
export interface Conversation {
  id: string
  title: string
  createdAt: number
  updatedAt: number
  messages: ChatMessage[]
}

/** Usuario autenticado (sesión simulada, sin backend de auth real). */
export interface SessionUser {
  userId: string
  nombre: string
  rol: string
  departamento: string
  nivelAcceso: string
}
