import { BrainCircuit, Database, FileStack, ShieldCheck, X } from 'lucide-react'
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card'
import { Badge } from '@/components/common/Badge'
import { IconButton } from '@/components/ui/IconButton'
import { StatusDot } from '@/components/common/StatusDot'
import { SourcesList } from '@/components/chat/SourcesList'
import { useAuth } from '@/hooks/useAuth'
import { useChat } from '@/hooks/useChat'
import { useHealth } from '@/hooks/useHealth'

const LLM_MODEL_NAME = import.meta.env.VITE_LLM_MODEL_NAME ?? 'gpt-4o-mini'

interface InfoPanelProps {
  isOpen: boolean
  onClose: () => void
}

export function InfoPanel({ isOpen, onClose }: InfoPanelProps) {
  const { user } = useAuth()
  const { status, health } = useHealth()
  const { lastSources } = useChat()

  return (
    <>
      {isOpen && (
        <button
          aria-label="Cerrar panel de información"
          onClick={onClose}
          className="fixed inset-0 z-30 bg-slate-900/30 backdrop-blur-[1px] xl:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 right-0 z-40 flex w-80 shrink-0 translate-x-full flex-col gap-3 overflow-y-auto border-l border-slate-200 bg-slate-50 p-3 transition-transform duration-200 xl:static xl:z-0 xl:h-full xl:translate-x-0 dark:border-slate-800 dark:bg-slate-950 ${
          isOpen ? 'translate-x-0' : ''
        }`}
      >
        <div className="flex items-center justify-between px-1 xl:hidden">
          <span className="text-sm font-semibold text-slate-700 dark:text-slate-200">
            Información
          </span>
          <IconButton icon={<X className="size-5" />} label="Cerrar" onClick={onClose} />
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Motor de respuesta</CardTitle>
            <BrainCircuit className="size-4 text-accent-600" />
          </CardHeader>
          <CardBody className="flex items-center justify-between">
            <span className="text-sm font-medium text-slate-700 dark:text-slate-200">
              Modelo LLM
            </span>
            <Badge tone="accent">{LLM_MODEL_NAME}</Badge>
          </CardBody>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Estado de datos</CardTitle>
            <Database className="size-4 text-brand-600" />
          </CardHeader>
          <CardBody className="space-y-2.5">
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-500 dark:text-slate-400">Elasticsearch</span>
              <StatusDot status={status} />
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-500 dark:text-slate-400">Índice</span>
              <span className="font-mono text-xs text-slate-600 dark:text-slate-300">
                {health?.indice ?? '—'}
              </span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-500 dark:text-slate-400">Documentos indexados</span>
              <span className="font-semibold text-slate-800 dark:text-slate-100">
                {health?.documentos_indexados ?? '—'}
              </span>
            </div>
          </CardBody>
        </Card>

        {user && (
          <Card>
            <CardHeader>
              <CardTitle>Tu acceso</CardTitle>
              <ShieldCheck className="size-4 text-emerald-600" />
            </CardHeader>
            <CardBody className="space-y-2.5">
              <div className="flex items-center justify-between text-sm">
                <span className="text-slate-500 dark:text-slate-400">Rol</span>
                <Badge tone="brand">{user.rol}</Badge>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-slate-500 dark:text-slate-400">Nivel de acceso</span>
                <span className="font-medium text-slate-700 dark:text-slate-200">
                  {user.nivelAcceso}
                </span>
              </div>
            </CardBody>
          </Card>
        )}

        <Card className="flex-1">
          <CardHeader>
            <CardTitle>Fuentes de la respuesta</CardTitle>
            <FileStack className="size-4 text-slate-400" />
          </CardHeader>
          <CardBody>
            {lastSources.length === 0 ? (
              <p className="text-sm text-slate-400">
                Las fuentes autorizadas usadas en la última respuesta
                aparecerán aquí.
              </p>
            ) : (
              <SourcesList sources={lastSources} />
            )}
          </CardBody>
        </Card>
      </aside>
    </>
  )
}
