import { Radio } from 'lucide-react'

export function Logo() {
  return (
    <div className="flex items-center gap-2.5">
      <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand-600 to-accent-600 text-white shadow-sm">
        <Radio className="size-5" strokeWidth={2.25} />
      </span>
      <div className="flex flex-col leading-tight">
        <span className="text-sm font-semibold text-slate-900 dark:text-slate-50">
          NovaTel Enterprise
        </span>
        <span className="text-[11px] font-medium uppercase tracking-wide text-slate-400 dark:text-slate-500">
          Asistente de Conocimiento
        </span>
      </div>
    </div>
  )
}
