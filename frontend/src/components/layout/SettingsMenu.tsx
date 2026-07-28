import { useEffect, useRef, useState } from 'react'
import { LogOut, Moon, Settings, Sun } from 'lucide-react'
import { useTheme } from '@/hooks/useTheme'
import { useAuth } from '@/hooks/useAuth'
import { API_BASE_URL } from '@/services/api'
import { IconButton } from '@/components/ui/IconButton'

export function SettingsMenu() {
  const [isOpen, setIsOpen] = useState(false)
  const containerRef = useRef<HTMLDivElement | null>(null)
  const { theme, toggleTheme } = useTheme()
  const { logout } = useAuth()

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (!containerRef.current?.contains(event.target as Node)) {
        setIsOpen(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  return (
    <div ref={containerRef} className="relative">
      <IconButton
        icon={<Settings className="size-5" />}
        label="Configuración"
        active={isOpen}
        onClick={() => setIsOpen((prev) => !prev)}
      />

      {isOpen && (
        <div className="animate-rise-in absolute right-0 top-11 z-50 w-64 rounded-xl border border-slate-200 bg-white p-1.5 shadow-[var(--shadow-float)] dark:border-slate-800 dark:bg-slate-900">
          <div className="px-2.5 py-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
            Preferencias
          </div>

          <button
            onClick={toggleTheme}
            className="flex w-full items-center justify-between rounded-lg px-2.5 py-2 text-sm text-slate-700 hover:bg-slate-50 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            <span className="flex items-center gap-2">
              {theme === 'dark' ? (
                <Moon className="size-4" />
              ) : (
                <Sun className="size-4" />
              )}
              Modo oscuro
            </span>
            <span
              className={`relative h-5 w-9 rounded-full transition-colors ${
                theme === 'dark' ? 'bg-brand-600' : 'bg-slate-300'
              }`}
            >
              <span
                className={`absolute top-0.5 size-4 rounded-full bg-white transition-transform ${
                  theme === 'dark' ? 'translate-x-4' : 'translate-x-0.5'
                }`}
              />
            </span>
          </button>

          <div className="my-1.5 border-t border-slate-100 dark:border-slate-800" />

          <div className="px-2.5 py-1.5 text-xs text-slate-400">
            API:{' '}
            <span className="font-mono text-slate-500 dark:text-slate-400">
              {API_BASE_URL}
            </span>
          </div>

          <div className="my-1.5 border-t border-slate-100 dark:border-slate-800" />

          <button
            onClick={logout}
            className="flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-sm text-rose-600 hover:bg-rose-50 dark:text-rose-400 dark:hover:bg-rose-950/40"
          >
            <LogOut className="size-4" />
            Cerrar sesión
          </button>
        </div>
      )}
    </div>
  )
}
