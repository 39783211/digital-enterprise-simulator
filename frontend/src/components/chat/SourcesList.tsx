import { FileText } from 'lucide-react'
import type { Fuente } from '@/types'
import { Badge } from '@/components/common/Badge'

export function SourcesList({ sources }: { sources: Fuente[] }) {
  if (sources.length === 0) return null

  return (
    <ul className="space-y-2">
      {sources.map((fuente) => (
        <li
          key={`${fuente.numero}-${fuente.chunk_id}`}
          className="flex items-start gap-2.5 rounded-lg border border-slate-200 bg-white p-2.5 dark:border-slate-800 dark:bg-slate-900"
        >
          <span className="flex size-5 shrink-0 items-center justify-center rounded-md bg-brand-50 text-[11px] font-semibold text-brand-700 dark:bg-brand-900/40 dark:text-brand-300">
            {fuente.numero}
          </span>

          <div className="min-w-0 flex-1">
            <p className="flex items-center gap-1.5 truncate text-sm font-medium text-slate-700 dark:text-slate-200">
              <FileText className="size-3.5 shrink-0 text-slate-400" />
              <span className="truncate">{fuente.titulo || 'Sin título'}</span>
            </p>
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {fuente.area && <Badge tone="brand">{fuente.area}</Badge>}
              {fuente.tipo && <Badge tone="neutral">{fuente.tipo}</Badge>}
            </div>
          </div>
        </li>
      ))}
    </ul>
  )
}
