import {
  Activity,
  Clock3,
  FileText,
  RefreshCw,
  ShieldCheck,
  Users,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { Button } from '@/components/ui/Button'
import { Link } from 'react-router-dom'
import { useAnalytics } from '@/hooks/useAnalytics'

const CHART_COLORS = [
  '#2563eb',
  '#7c3aed',
  '#0891b2',
  '#059669',
  '#d97706',
  '#dc2626',
]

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
            <div className="flex gap-3">
              <Link to="/">
                <Button type="button" variant="secondary">
                  Chat
                </Button>
              </Link>

              <Link to="/audit">
                <Button type="button" variant="secondary">
                  Auditoría
                </Button>
              </Link>

              <Button
                type="button"
                variant="secondary"
                onClick={() => void refresh()}
              >
                <RefreshCw className="size-4" />
                Actualizar
              </Button>
          </div>    
          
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

        <section className="mt-6 grid gap-6 xl:grid-cols-3">
          <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm xl:col-span-2 dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-5">
              <h2 className="font-semibold text-slate-900 dark:text-white">
                Evolución de consultas
              </h2>

              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                Consultas registradas por día.
              </p>
            </div>

            {data.consultas_por_dia.length === 0 ? (
              <p className="text-sm text-slate-400">
                Todavía no hay datos históricos de consultas.
              </p>
            ) : (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={data.consultas_por_dia}
                    margin={{
                      top: 10,
                      right: 20,
                      left: -15,
                      bottom: 5,
                    }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="#cbd5e1"
                    />

                    <XAxis
                      dataKey="fecha"
                      tick={{ fontSize: 12 }}
                    />

                    <YAxis
                      allowDecimals={false}
                      tick={{ fontSize: 12 }}
                    />

                    <Tooltip />

                    <Line
                      type="monotone"
                      dataKey="consultas"
                      name="Consultas"
                      stroke="#2563eb"
                      strokeWidth={3}
                      dot={{ r: 5 }}
                      activeDot={{ r: 7 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-5">
              <h2 className="font-semibold text-slate-900 dark:text-white">
                Uso por modelo
              </h2>

              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                Distribución de consultas por proveedor o modelo LLM.
              </p>
            </div>

            {data.consultas_por_modelo.length === 0 ? (
              <p className="text-sm text-slate-400">
                Todavía no hay modelos registrados.
              </p>
            ) : (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={data.consultas_por_modelo}
                      dataKey="consultas"
                      nameKey="modelo"
                      cx="50%"
                      cy="45%"
                      outerRadius={85}
                      innerRadius={45}
                      paddingAngle={3}
                      
                    >
                      {data.consultas_por_modelo.map((item, index) => (
                        <Cell
                          key={`${item.modelo}-${index}`}
                          fill={
                            CHART_COLORS[index % CHART_COLORS.length]
                          }
                        />
                      ))}
                    </Pie>

                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            )}
          </article>
        </section>

        <section className="mt-6 grid gap-6 lg:grid-cols-2">
          <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-5">
              <h2 className="font-semibold text-slate-900 dark:text-white">
                Consultas por área
              </h2>

              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                Participación de las áreas empresariales.
              </p>
            </div>

            {data.consultas_por_area.length === 0 ? (
              <p className="text-sm text-slate-400">
                Todavía no hay consultas clasificadas por área.
              </p>
            ) : (
              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={data.consultas_por_area}
                    margin={{
                      top: 10,
                      right: 20,
                      left: -15,
                      bottom: 5,
                    }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="#cbd5e1"
                    />

                    <XAxis
                      dataKey="area"
                      tick={{ fontSize: 12 }}
                    />

                    <YAxis
                      allowDecimals={false}
                      tick={{ fontSize: 12 }}
                    />

                    <Tooltip />

                    <Bar
                      dataKey="consultas"
                      name="Consultas"
                      fill="#2563eb"
                      radius={[8, 8, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </article>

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
                          {item.consultas === 1
                            ? 'consulta'
                            : 'consultas'}
                        </p>
                      </div>
                    </div>
                  ))}
              </div>
            )}
          </article>
        </section>

        <section className="mt-6 grid gap-6 lg:grid-cols-2">
          <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-5">
              <h2 className="font-semibold text-slate-900 dark:text-white">
                Actividad por hora
              </h2>

              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                Horas con mayor uso del asistente.
              </p>
            </div>

            {data.consultas_por_hora.length === 0 ? (
              <p className="text-sm text-slate-400">
                Todavía no hay actividad horaria registrada.
              </p>
            ) : (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={data.consultas_por_hora}
                    margin={{
                      top: 10,
                      right: 20,
                      left: -15,
                      bottom: 5,
                    }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="#cbd5e1"
                    />

                    <XAxis
                      dataKey="hora"
                      tick={{ fontSize: 12 }}
                    />

                    <YAxis
                      allowDecimals={false}
                      tick={{ fontSize: 12 }}
                    />

                    <Tooltip />

                    <Bar
                      dataKey="consultas"
                      name="Consultas"
                      fill="#7c3aed"
                      radius={[8, 8, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-5">
              <h2 className="font-semibold text-slate-900 dark:text-white">
                Usuarios más activos
              </h2>

              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                Usuarios con mayor número de consultas.
              </p>
            </div>

            {data.usuarios_mas_activos.length === 0 ? (
              <p className="text-sm text-slate-400">
                Todavía no hay usuarios registrados.
              </p>
            ) : (
              <div className="space-y-3">
                {data.usuarios_mas_activos.map((item, index) => (
                  <div
                    key={item.usuario}
                    className="flex items-center gap-3 rounded-xl bg-slate-50 px-4 py-3 dark:bg-slate-800/60"
                  >
                    <span className="flex size-8 shrink-0 items-center justify-center rounded-lg bg-violet-100 text-sm font-semibold text-violet-700 dark:bg-violet-900/40 dark:text-violet-300">
                      {index + 1}
                    </span>

                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium text-slate-700 dark:text-slate-200">
                        {item.usuario}
                      </p>
                    </div>

                    <span className="text-sm font-semibold text-slate-900 dark:text-white">
                      {item.consultas}
                    </span>
                  </div>
                ))}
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