import { MessageSquareText, Plus, X } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { useChat } from '@/hooks/useChat'
import { Avatar } from '@/components/common/Avatar'
import { Button } from '@/components/ui/Button'
import { IconButton } from '@/components/ui/IconButton'

interface SidebarProps {
  isOpen: boolean
  onClose: () => void
}

function formatRelativeTime(timestamp: number): string {
  const diffMinutes = Math.round((Date.now() - timestamp) / 60_000)

  if (diffMinutes < 1) return 'Ahora'
  if (diffMinutes < 60) return `${diffMinutes} min`

  const diffHours = Math.round(diffMinutes / 60)
  if (diffHours < 24) return `${diffHours} h`

  const diffDays = Math.round(diffHours / 24)
  return `${diffDays} d`
}

export function Sidebar({ isOpen, onClose }: SidebarProps) {
  const { user } = useAuth()
  const {
    conversations,
    activeConversationId,
    startNewConversation,
    selectConversation,
  } = useChat()

  return (
    <>
      {isOpen && (
        <button
          aria-label="Cerrar historial"
          onClick={onClose}
          className="fixed inset-0 z-30 bg-slate-900/30 backdrop-blur-[1px] lg:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 shrink-0 -translate-x-full flex-col border-r border-slate-200 bg-white transition-transform duration-200 lg:static lg:z-0 lg:h-full lg:translate-x-0 dark:border-slate-800 dark:bg-slate-950 ${
          isOpen ? 'translate-x-0' : ''
        }`}
      >
        <div className="flex items-center justify-between p-3 lg:hidden">
          <span className="px-1 text-sm font-semibold text-slate-700 dark:text-slate-200">
            Conversaciones
          </span>
          <IconButton icon={<X className="size-5" />} label="Cerrar" onClick={onClose} />
        </div>

        <div className="p-3">
          <Button
            variant="secondary"
            className="w-full justify-start"
            onClick={() => {
              startNewConversation()
              onClose()
            }}
          >
            <Plus className="size-4" />
            Nueva conversación
          </Button>
        </div>

        <nav className="flex-1 space-y-0.5 overflow-y-auto px-3 pb-3">
          {conversations.length === 0 && (
            <p className="px-2 py-6 text-center text-xs text-slate-400">
              Aún no hay conversaciones. Inicia una nueva pregunta al
              asistente.
            </p>
          )}

          {conversations.map((conversation) => {
            const isActive = conversation.id === activeConversationId

            return (
              <button
                key={conversation.id}
                onClick={() => {
                  selectConversation(conversation.id)
                  onClose()
                }}
                className={`group flex w-full items-start gap-2 rounded-lg px-2.5 py-2.5 text-left text-sm transition-colors ${
                  isActive
                    ? 'bg-brand-50 text-brand-800 dark:bg-brand-900/30 dark:text-brand-200'
                    : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-900'
                }`}
              >
                <MessageSquareText
                  className={`mt-0.5 size-4 shrink-0 ${
                    isActive ? 'text-brand-600 dark:text-brand-300' : 'text-slate-400'
                  }`}
                />
                <span className="min-w-0 flex-1">
                  <span className="block truncate font-medium">
                    {conversation.title}
                  </span>
                  <span className="block text-xs text-slate-400">
                    {formatRelativeTime(conversation.updatedAt)}
                  </span>
                </span>
              </button>
            )
          })}
        </nav>

        {user && (
          <div className="border-t border-slate-200 p-3 dark:border-slate-800">
            <div className="flex items-center gap-3 rounded-xl bg-slate-50 p-3 dark:bg-slate-900">
              <Avatar name={user.nombre} />
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-semibold text-slate-800 dark:text-slate-100">
                  {user.nombre}
                </p>
                <p className="truncate text-xs text-slate-400">{user.userId}</p>
              </div>
            </div>

            <dl className="mt-3 grid grid-cols-2 gap-2 text-xs">
              <div className="rounded-lg bg-slate-50 px-2.5 py-2 dark:bg-slate-900">
                <dt className="text-slate-400">Rol</dt>
                <dd className="truncate font-medium text-slate-700 dark:text-slate-200">
                  {user.rol}
                </dd>
              </div>
              <div className="rounded-lg bg-slate-50 px-2.5 py-2 dark:bg-slate-900">
                <dt className="text-slate-400">Nivel de acceso</dt>
                <dd className="truncate font-medium text-slate-700 dark:text-slate-200">
                  {user.nivelAcceso}
                </dd>
              </div>
              <div className="col-span-2 rounded-lg bg-slate-50 px-2.5 py-2 dark:bg-slate-900">
                <dt className="text-slate-400">Departamento</dt>
                <dd className="truncate font-medium text-slate-700 dark:text-slate-200">
                  {user.departamento}
                </dd>
              </div>
            </dl>
          </div>
        )}
      </aside>
    </>
  )
}
