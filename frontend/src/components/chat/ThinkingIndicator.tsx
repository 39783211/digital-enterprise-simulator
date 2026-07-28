import { Sparkles } from 'lucide-react'

export function ThinkingIndicator() {
  return (
    <div className="animate-fade-in flex items-start gap-3">
      <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-brand-600 to-accent-600 text-white">
        <Sparkles className="size-4" />
      </span>

      <div className="flex items-center gap-1.5 rounded-2xl rounded-tl-sm border border-slate-200 bg-white px-4 py-3 dark:border-slate-800 dark:bg-slate-900">
        <span className="size-1.5 animate-pulse-dot rounded-full bg-slate-400 [animation-delay:0ms]" />
        <span className="size-1.5 animate-pulse-dot rounded-full bg-slate-400 [animation-delay:150ms]" />
        <span className="size-1.5 animate-pulse-dot rounded-full bg-slate-400 [animation-delay:300ms]" />
        <span className="ml-1 text-xs text-slate-400">Pensando…</span>
      </div>
    </div>
  )
}
