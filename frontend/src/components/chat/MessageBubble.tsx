import { AlertTriangle, Sparkles } from 'lucide-react'
import type { ChatMessage } from '@/types'
import { Avatar } from '@/components/common/Avatar'
import { MarkdownRenderer } from '@/components/chat/MarkdownRenderer'
import { SourcesList } from '@/components/chat/SourcesList'
import { useAuth } from '@/hooks/useAuth'

function formatTime(timestamp: number): string {
  return new Date(timestamp).toLocaleTimeString('es-CO', {
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function MessageBubble({ message }: { message: ChatMessage }) {
  const { user } = useAuth()
  const isUser = message.role === 'user'

  return (
    <div className={`animate-rise-in flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      {isUser ? (
        <Avatar name={user?.nombre ?? 'Usuario'} size="sm" />
      ) : (
        <span
          className={`flex size-8 shrink-0 items-center justify-center rounded-full text-white ${
            message.isError
              ? 'bg-rose-500'
              : 'bg-gradient-to-br from-brand-600 to-accent-600'
          }`}
        >
          {message.isError ? (
            <AlertTriangle className="size-4" />
          ) : (
            <Sparkles className="size-4" />
          )}
        </span>
      )}

      <div className={`flex max-w-[75%] flex-col gap-2 ${isUser ? 'items-end' : 'items-start'}`}>
        <div
          className={`rounded-2xl px-4 py-3 ${
            isUser
              ? 'rounded-tr-sm bg-brand-600 text-white'
              : message.isError
                ? 'rounded-tl-sm border border-rose-200 bg-rose-50 dark:border-rose-900 dark:bg-rose-950/40'
                : 'rounded-tl-sm border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900'
          }`}
        >
          {isUser ? (
            <p className="text-[14.5px] leading-relaxed">{message.content}</p>
          ) : (
            <MarkdownRenderer content={message.content} />
          )}
        </div>

        {!isUser && message.fuentes && message.fuentes.length > 0 && (
          <div className="w-full">
            <SourcesList sources={message.fuentes} />
          </div>
        )}

        <span className="px-1 text-[11px] text-slate-400">
          {formatTime(message.createdAt)}
        </span>
      </div>
    </div>
  )
}
