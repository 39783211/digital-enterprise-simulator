/**
 * Directorio de empleados simulado para la pantalla de acceso.
 *
 * El backend no expone autenticación real (ver README del backend): el
 * control de acceso ocurre por `user_id` en /ask, /search y /access/validate.
 * Este directorio solo resuelve, en el cliente, qué nombre/rol/departamento
 * mostrar para un `user_id` válido, reutilizando el mismo mapa de roles que
 * usa el RBAC del backend (`data/identity/roles.csv`).
 */

import type { SessionUser } from '@/types'

export const ROLE_LABELS: Record<string, string> = {
  admin: 'Administrador',
  direccion: 'Dirección',
  juridica: 'Jurídica',
  rrhh: 'Recursos Humanos',
  comercial: 'Comercial',
  ingenieria: 'Ingeniería',
  operaciones: 'Operaciones',
  usuario_basico: 'Usuario básico',
}

export const ROLE_DEPARTMENTS: Record<string, string> = {
  admin: 'Administración de Sistemas',
  direccion: 'Dirección Ejecutiva',
  juridica: 'Asesoría Jurídica',
  rrhh: 'Recursos Humanos',
  comercial: 'Comercial & Ventas',
  ingenieria: 'Ingeniería',
  operaciones: 'Operaciones',
  usuario_basico: 'General',
}

export const ROLE_ACCESS_LEVEL: Record<string, string> = {
  admin: '5 · Total',
  direccion: '5 · Ejecutivo',
  juridica: '5 · Legal',
  rrhh: '4 · Alto',
  comercial: '3 · Estándar',
  ingenieria: '3 · Estándar',
  operaciones: '2 · Básico',
  usuario_basico: '1 · General',
}

interface DirectoryEntry {
  userId: string
  nombre: string
  rol: string
}

/** Subconjunto representativo de data/identity/usuarios.csv para la demo. */
const DEMO_DIRECTORY: DirectoryEntry[] = [
  { userId: 'carlos.rojas@novatel.com', nombre: 'Carlos Rojas', rol: 'comercial' },
  { userId: 'maria.gomez@novatel.com', nombre: 'María Gómez', rol: 'comercial' },
  { userId: 'ana.torres@novatel.com', nombre: 'Ana Torres', rol: 'rrhh' },
  { userId: 'paula.mejia@novatel.com', nombre: 'Paula Mejía', rol: 'rrhh' },
  { userId: 'valeria.mendez@novatel.com', nombre: 'Valeria Méndez', rol: 'direccion' },
  { userId: 'laura.pena@novatel.com', nombre: 'Laura Peña', rol: 'juridica' },
  { userId: 'andres.mora@novatel.com', nombre: 'Andrés Mora', rol: 'ingenieria' },
  { userId: 'felipe.castro@novatel.com', nombre: 'Felipe Castro', rol: 'operaciones' },
  { userId: 'sofia.ramirez@novatel.com', nombre: 'Sofía Ramírez', rol: 'admin' },
  { userId: 'santiago.vargas@novatel.com', nombre: 'Santiago Vargas', rol: 'usuario_basico' },
]

export function listDemoUsers(): DirectoryEntry[] {
  return DEMO_DIRECTORY
}

function nameFromEmail(userId: string): string {
  const local = userId.split('@')[0] ?? userId
  return local
    .split('.')
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ')
}

/**
 * Resuelve un `user_id` a un perfil de sesión.
 *
 * Si el usuario no está en el directorio de demo, igual permite el acceso
 * (el backend es la autoridad real vía RBAC) asumiendo rol básico, para que
 * cualquier `user_id` válido del CSV de empleados pueda usarse en el login.
 */
export function resolveSessionUser(userId: string): SessionUser {
  const normalizado = userId.trim().toLowerCase()
  const entrada = DEMO_DIRECTORY.find(
    (usuario) => usuario.userId.toLowerCase() === normalizado,
  )

  const rol = entrada?.rol ?? 'usuario_basico'

  return {
    userId: entrada?.userId ?? userId.trim(),
    nombre: entrada?.nombre ?? nameFromEmail(userId),
    rol: ROLE_LABELS[rol] ?? rol,
    departamento: ROLE_DEPARTMENTS[rol] ?? 'General',
    nivelAcceso: ROLE_ACCESS_LEVEL[rol] ?? '1 · General',
  }
}
