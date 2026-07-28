/**
 * Cliente HTTP hacia la API FastAPI del Digital Enterprise Simulator.
 *
 * Cada función corresponde a un endpoint de `src/app.py` en el backend.
 * Este módulo no contiene lógica de negocio: solo tipa y despacha peticiones.
 */

import axios from 'axios'
import type {
  AccesoRequest,
  AccesoResponse,
  AskRequest,
  AskResponse,
  EstadoResponse,
  IndiceStats,
  PermisoRol,
  PermisosUsuario,
  RegistroAuditoria,
  ResultadoAcceso,
  SearchRequest,
  SearchResponse,
  Usuario,
} from '@/types'

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export const httpClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30_000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// ---------------------------------------------------------------------------
// Sistema
// ---------------------------------------------------------------------------

export async function getHealth(): Promise<EstadoResponse> {
  const { data } = await httpClient.get<EstadoResponse>('/health')
  return data
}

export async function getIndexStats(): Promise<IndiceStats> {
  const { data } = await httpClient.get<IndiceStats>('/index/stats')
  return data
}

// ---------------------------------------------------------------------------
// RAG
// ---------------------------------------------------------------------------

export async function askAssistant(payload: AskRequest): Promise<AskResponse> {
  const { data } = await httpClient.post<AskResponse>('/ask', payload)
  return data
}

export async function searchChunks(
  payload: SearchRequest,
): Promise<SearchResponse> {
  const { data } = await httpClient.post<SearchResponse>('/search', payload)
  return data
}

// ---------------------------------------------------------------------------
// Identidad y RBAC
// ---------------------------------------------------------------------------

export interface ListarUsuariosParams {
  rol?: string
  estado?: string
}

export async function getUsers(
  params: ListarUsuariosParams = {},
): Promise<Usuario[]> {
  const { data } = await httpClient.get<Usuario[]>('/users', { params })
  return data
}

export async function getRoles(): Promise<Record<string, string>[]> {
  const { data } = await httpClient.get<Record<string, string>[]>('/roles')
  return data
}

export async function getPermissions(rol?: string): Promise<PermisoRol[]> {
  const { data } = await httpClient.get<PermisoRol[]>('/permissions', {
    params: rol ? { rol } : undefined,
  })
  return data
}

export async function getUserPermissions(
  userId: string,
): Promise<PermisosUsuario> {
  const { data } = await httpClient.get<PermisosUsuario>(
    `/users/${encodeURIComponent(userId)}/permissions`,
  )
  return data
}

export async function validateAccess(
  payload: AccesoRequest,
): Promise<AccesoResponse> {
  const { data } = await httpClient.post<AccesoResponse>(
    '/access/validate',
    payload,
  )
  return data
}

export interface ListarAuditoriaParams {
  usuario?: string
  resultado?: ResultadoAcceso
  limite?: number
}

export async function getAuditLogs(
  params: ListarAuditoriaParams = {},
): Promise<RegistroAuditoria[]> {
  const { data } = await httpClient.get<RegistroAuditoria[]>('/audit/logs', {
    params,
  })
  return data
}
