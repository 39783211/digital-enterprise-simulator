/**
 * Sesión simulada del usuario autenticado.
 *
 * No hay backend de autenticación: este contexto solo guarda en
 * localStorage qué `user_id` "inició sesión" para que el resto de la app
 * (chat, sidebar, panel de información) sepa con qué usuario llamar a la
 * API RAG/RBAC real.
 */

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { resolveSessionUser } from '@/services/directory'
import type { SessionUser } from '@/types'

const STORAGE_KEY = 'des.session.user'

interface AuthContextValue {
  user: SessionUser | null
  isAuthenticated: boolean
  isReady: boolean
  login: (userId: string) => SessionUser
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<SessionUser | null>(null)
  const [isReady, setIsReady] = useState(false)

  useEffect(() => {
    const raw = window.localStorage.getItem(STORAGE_KEY)

    if (raw) {
      try {
        setUser(JSON.parse(raw) as SessionUser)
      } catch {
        window.localStorage.removeItem(STORAGE_KEY)
      }
    }

    setIsReady(true)
  }, [])

  const login = useCallback((userId: string) => {
    const sessionUser = resolveSessionUser(userId)
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(sessionUser))
    setUser(sessionUser)
    return sessionUser
  }, [])

  const logout = useCallback(() => {
    window.localStorage.removeItem(STORAGE_KEY)
    setUser(null)
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isAuthenticated: user !== null,
      isReady,
      login,
      logout,
    }),
    [user, isReady, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth debe usarse dentro de <AuthProvider>.')
  }

  return context
}
