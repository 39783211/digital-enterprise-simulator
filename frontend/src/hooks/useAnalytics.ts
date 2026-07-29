import { useCallback, useEffect, useState } from 'react'
import {
  getAnalyticsDashboard,
  type AnalyticsDashboard,
} from '@/services/analytics'

interface UseAnalyticsResult {
  data: AnalyticsDashboard | null
  loading: boolean
  error: string | null
  refresh: () => Promise<void>
}

export function useAnalytics(): UseAnalyticsResult {
  const [data, setData] = useState<AnalyticsDashboard | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refresh = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const dashboard = await getAnalyticsDashboard()
      setData(dashboard)
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : 'No fue posible cargar el dashboard.',
      )
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void refresh()
  }, [refresh])

  return {
    data,
    loading,
    error,
    refresh,
  }
}