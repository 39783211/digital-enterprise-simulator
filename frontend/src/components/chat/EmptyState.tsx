import { FileSearch, ShieldQuestion, Sparkles } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'

const SUGGESTIONS = [
  '¿Qué descuento puedo ofrecer a un cliente grande?',
  '¿Cuántos días de vacaciones tiene un empleado?',
  '¿Cuál es el procedimiento para escalar una falla crítica?',
  '¿Qué política aplica para el tratamiento de datos personales?',
]

export function EmptyState({
  onSelectSuggestion,
}: {
  onSelectSuggestion: (question: string) => void
}) {
  const { user } = useAuth()

  return (
    <div className="animate-fade-in mx-auto flex h-full max-w-2xl flex-col items-center justify-center px-4 text-center">
      <span className="mb-4 flex size-14 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-600 to-accent-600 text-white shadow-[var(--shadow-float)]">
        <Sparkles className="size-7" />
      </span>

      <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-50">
        Hola{user ? `, ${user.nombre.split(' ')[0]}` : ''}. ¿En qué puedo
        ayudarte?
      </h1>
      <p className="mt-2 max-w-md text-sm text-slate-500 dark:text-slate-400">
        Pregúntame sobre políticas, procedimientos o documentación interna de
        NovaTel Enterprise. Solo verás información autorizada para tu rol.
      </p>

      <div className="mt-6 grid w-full gap-2 sm:grid-cols-2">
        {SUGGESTIONS.map((suggestion) => (
          <button
            key={suggestion}
            onClick={() => onSelectSuggestion(suggestion)}
            className="rounded-xl border border-slate-200 bg-white p-3 text-left text-sm text-slate-600 shadow-sm transition-colors hover:border-brand-300 hover:bg-brand-50/50 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300 dark:hover:border-brand-700"
          >
            {suggestion}
          </button>
        ))}
      </div>

      <div className="mt-6 flex items-center gap-1.5 text-xs text-slate-400">
        <ShieldQuestion className="size-3.5" />
        Control de acceso por rol (RBAC)
        <span className="mx-1">·</span>
        <FileSearch className="size-3.5" />
        Retrieval híbrido BM25 + vectorial
      </div>
    </div>
  )
}
