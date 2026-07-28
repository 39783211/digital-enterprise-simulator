import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { Lock, LogIn, Mail, Radio } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { listDemoUsers } from '@/services/directory'
import { Button } from '@/components/ui/Button'
import { TextField } from '@/components/ui/TextField'

export function LoginPage() {
  const [userId, setUserId] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const { login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!userId.trim() || !password.trim()) {
      setError('Ingresa tu usuario corporativo y contraseña.')
      return
    }

    login(userId.trim())
    navigate('/', { replace: true })
  }

  return (
    <div className="flex min-h-svh items-center justify-center bg-gradient-to-br from-brand-950 via-slate-950 to-accent-950 px-4 py-10">
      <div className="w-full max-w-md">
        <div className="mb-6 flex flex-col items-center text-center">
          <span className="mb-4 flex size-14 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-500 to-accent-500 text-white shadow-[var(--shadow-float)]">
            <Radio className="size-7" strokeWidth={2.25} />
          </span>
          <h1 className="text-lg font-semibold text-white">NovaTel Enterprise</h1>
          <p className="text-sm text-slate-400">Asistente de Conocimiento Interno</p>
        </div>

        <div className="animate-rise-in rounded-2xl border border-white/10 bg-white p-6 shadow-[var(--shadow-float)] sm:p-8 dark:bg-slate-900">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-slate-50">
            Iniciar sesión
          </h2>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Accede con tu cuenta corporativa para consultar el asistente.
          </p>

          <form onSubmit={handleSubmit} className="mt-6 flex flex-col gap-4">
            <TextField
              label="Usuario"
              type="email"
              placeholder="nombre.apellido@novatel.com"
              icon={<Mail className="size-4" />}
              value={userId}
              onChange={(event) => setUserId(event.target.value)}
              autoComplete="username"
            />

            <TextField
              label="Contraseña"
              type="password"
              placeholder="••••••••"
              icon={<Lock className="size-4" />}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete="current-password"
            />

            {error && <p className="text-sm text-rose-500">{error}</p>}

            <Button type="submit" size="lg" className="mt-1 w-full">
              <LogIn className="size-4" />
              Iniciar sesión
            </Button>
          </form>

          <div className="mt-6 border-t border-slate-100 pt-4 dark:border-slate-800">
            <p className="mb-2 text-xs font-medium uppercase tracking-wide text-slate-400">
              Usuarios de demostración
            </p>
            <div className="flex flex-wrap gap-1.5">
              {listDemoUsers().map((demo) => (
                <button
                  key={demo.userId}
                  type="button"
                  onClick={() => {
                    setUserId(demo.userId)
                    setPassword('demo')
                    setError(null)
                  }}
                  className="rounded-full border border-slate-200 px-2.5 py-1 text-xs text-slate-500 transition-colors hover:border-brand-300 hover:text-brand-700 dark:border-slate-700 dark:text-slate-400 dark:hover:border-brand-700 dark:hover:text-brand-300"
                >
                  {demo.nombre}
                </button>
              ))}
            </div>
          </div>
        </div>

        <p className="mt-6 text-center text-xs text-slate-500">
          Proyecto académico · Simulador de empresa digital NovaTel Enterprise
        </p>
      </div>
    </div>
  )
}
