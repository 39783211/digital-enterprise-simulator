import {
  Activity,
  Clock3,
  FileText,
  RefreshCw,
  ShieldCheck,
  Users,
} from 'lucide-react'

import { useAnalytics } from '@/hooks/useAnalytics'
import { Button } from '@/components/ui/Button'

export function DashboardPage() {
  const { data, loading, error, refresh } = useAnalytics()

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50 p-6 dark:bg-slate-950">
        <div className="text-center">
          <RefreshCw className="mx-auto size-8 animate-spin text-brand-600" />
          <p className="mt-3 text-sm text-slate-500 dark:text-slate-400">
            Cargando indicadores ejecutivos...
          </p>
        </div>
      </main>
    )
  }

  if (error || !data) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50 p-6 dark:bg-slate-950">
        <div className="max-w-md rounded-2xl border border-rose-200 bg-white p-6 text-center shadow-sm dark:border-rose-900 dark:bg-slate-900">
          <p className="font-semibold text-rose-600">
            No fue posible cargar el dashboard
          </p>

          <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
            {error ?? 'No se recibieron datos desde la API.'}
          </p>

          <Button
            type="button"
            variant="secondary"
            className="mt-5"
            onClick={() => void refresh()}
          >
            <RefreshCw className="size-4" />
            Reintentar
          </Button>
        </div>
      </main>
    )
  }

  const { resumen } = data

  const kpis = [
    {
      label: 'Usuarios activos',
      value: resumen.usuarios_activos.toLocaleString(),
      icon: Users,
    },
    {
      label: 'Consultas registradas',
      value: resumen.total_consultas.toLocaleString(),
      icon: Activity,
    },
    {
      label: 'Tiempo promedio',
      value: `${resumen.tiempo_promedio.toFixed(2)} s`,
      icon: Clock3,
    },
    {
      label: 'Respuestas exitosas',
      value: `${resumen.tasa_exito.toFixed(1)}%`,
      icon: ShieldCheck,
    },
  ]

  const totalConsultasPorArea = data.consultas_por_area.reduce(
    (total, item) => total + item.consultas,
    0,
  )

  return (
    <main className="min-h-screen bg-slate-50 p-6 dark:bg-slate-950">
      <div className="mx-auto max-w-7xl">
        <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-sm font-medium text-brand-600 dark:text-brand-300">
              Knowb2 Insights
            </p>

            <h1 className="mt-1 text-3xl font-semibold text-slate-900 dark:text-white">
              Dashboard ejecutivo
            </h1>

            <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
              Indicadores reales de uso, conocimiento y desempeño del asistente
              empresarial.
            </p>
          </div>

          <Button
            type="button"
            variant="secondary"
            onClick={() => void refresh()}
          >
            <RefreshCw className="size-4" />
            Actualizar
          </Button>
        </div>

        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {kpis.map(({ label, value, icon: Icon }) => (
            <article
              key={label}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500 dark:text-slate-400">
                  {label}
                </p>

                <span className="rounded-xl bg-brand-50 p-2 text-brand-600 dark:bg-brand-900/30 dark:text-brand-300">
                  <Icon className="size-5" />
                </span>
              </div>

              <p className="mt-4 text-3xl font-semibold text-slate-900 dark:text-white">
                {value}
              </p>
            </article>
          ))}
        </section>

        <section className="mt-6 grid gap-6 lg:grid-cols-2">
          <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-5 flex items-center gap-2">
              <FileText className="size-5 text-brand-600 dark:text-brand-300" />

              <h2 className="font-semibold text-slate-900 dark:text-white">
                Documentos más consultados
              </h2>
            </div>

            {data.documentos_mas_consultados.length === 0 ? (
              <p className="text-sm text-slate-400">
                Todavía no hay documentos consultados.
              </p>
            ) : (
              <div className="space-y-3">
                {data.documentos_mas_consultados
                  .slice(0, 5)
                  .map((item, index) => (
                    <div
                      key={`${item.documento}-${index}`}
                      className="flex items-center gap-3 rounded-xl bg-slate-50 px-4 py-3 dark:bg-slate-800/60"
                    >
                      <span className="flex size-8 items-center justify-center rounded-lg bg-brand-100 text-sm font-semibold text-brand-700 dark:bg-brand-900/40 dark:text-brand-300">
                        {index + 1}
                      </span>

                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-medium text-slate-700 dark:text-slate-200">
                          {item.documento}
                        </p>

                        <p className="mt-0.5 text-xs text-slate-400">
                          {item.consultas}{' '}
                          {item.consultas === 1 ? 'consulta' : 'consultas'}
                        </p>
                      </div>
                    </div>
                  ))}
              </div>
            )}
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="mb-5 font-semibold text-slate-900 dark:text-white">
              Consultas por área
            </h2>

            {data.consultas_por_area.length === 0 ? (
              <p className="text-sm text-slate-400">
                Todavía no hay consultas clasificadas por área.
              </p>
            ) : (
              <div className="space-y-5">
                {data.consultas_por_area.map((area) => {
                  const porcentaje =
                    totalConsultasPorArea > 0
                      ? (area.consultas / totalConsultasPorArea) * 100
                      : 0

                  return (
                    <div key={area.area}>
                      <div className="mb-2 flex items-center justify-between text-sm">
                        <span className="font-medium text-slate-700 dark:text-slate-200">
                          {area.area || 'Sin clasificar'}
                        </span>

                        <span className="text-slate-400">
                          {area.consultas} · {porcentaje.toFixed(1)}%
                        </span>
                      </div>

                      <div className="h-2 rounded-full bg-slate-100 dark:bg-slate-800">
                        <div
                          className="h-2 rounded-full bg-brand-500 transition-all"
                          style={{ width: `${porcentaje}%` }}
                        />
                      </div>
                    </div>
                  )
                })}
              </div>
            )}
          </article>
        </section>

        <section className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Consultas bloqueadas
            </p>

            <p className="mt-3 text-2xl font-semibold text-slate-900 dark:text-white">
              {resumen.consultas_bloqueadas}
            </p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Consultas sin respuesta
            </p>

            <p className="mt-3 text-2xl font-semibold text-slate-900 dark:text-white">
              {resumen.consultas_sin_respuesta}
            </p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Score promedio
            </p>

            <p className="mt-3 text-2xl font-semibold text-slate-900 dark:text-white">
              {resumen.score_promedio.toFixed(2)}
            </p>
          </article>
        </section>
      </div>
    </main>
  )
}