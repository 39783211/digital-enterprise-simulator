/**
 * Estado de salud del backend (Elasticsearch + índice), consultado
 * periódicamente para el badge del Header y el panel de información.
 */

import { useCallback, useEffect, useRef, useState } from 'react'
import { getHealth } from '@/services/api'
import type { EstadoResponse } from '@/types'

const POLL_INTERVAL_MS = 30_000

export type ConnectionStatus = 'checking' | 'online' | 'degraded' | 'offline'

interface UseHealthResult {
  status: ConnectionStatus
  health: EstadoResponse | null
  refresh: () => void
}

export function useHealth(): UseHealthResult {
  const [health, setHealth] = useState<EstadoResponse | null>(null)
  const [status, setStatus] = useState<ConnectionStatus>('checking')
  const inFlight = useRef(false)

  const refresh = useCallback(() => {
    if (inFlight.current) return
    inFlight.current = true

    getHealth()
      .then((data) => {
        setHealth(data)
        setStatus(data.estado === 'ok' ? 'online' : 'degraded')
      })
      .catch(() => {
        setHealth(null)
        setStatus('offline')
      })
      .finally(() => {
        inFlight.current = false
      })
  }, [])

  useEffect(() => {
    refresh()
    const interval = window.setInterval(refresh, POLL_INTERVAL_MS)
    return () => window.clearInterval(interval)
  }, [refresh])

  return { status, health, refresh }
}
