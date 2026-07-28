import type { ConnectionStatus } from '@/hooks/useHealth'

interface StatusDotProps {
  status: ConnectionStatus
  label?: string
}

const STATUS_META: Record<ConnectionStatus, { dot: string; text: string; label: string }> = {
  checking: { dot: 'bg-slate-400', text: 'text-slate-500', label: 'Verificando…' },
  online: { dot: 'bg-emerald-500', text: 'text-emerald-600 dark:text-emerald-400', label: 'Operativo' },
  degraded: { dot: 'bg-amber-500', text: 'text-amber-600 dark:text-amber-400', label: 'Degradado' },
  offline: { dot: 'bg-rose-500', text: 'text-rose-600 dark:text-rose-400', label: 'Sin conexión' },
}

export function StatusDot({ status, label }: StatusDotProps) {
  const meta = STATUS_META[status]

  return (
    <span className={`inline-flex items-center gap-2 text-xs font-medium ${meta.text}`}>
      <span className="relative flex size-2">
        {status !== 'offline' && (
          <span
            className={`absolute inline-flex h-full w-full rounded-full ${meta.dot} ${
              status === 'checking' ? 'animate-pulse-dot' : 'opacity-60'
            }`}
          />
        )}
        <span className={`relative inline-flex size-2 rounded-full ${meta.dot}`} />
      </span>
      {label ?? meta.label}
    </span>
  )
}
