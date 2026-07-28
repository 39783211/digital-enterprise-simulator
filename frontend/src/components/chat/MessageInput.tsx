import { useState, type KeyboardEvent } from 'react'
import { Eraser, SendHorizontal } from 'lucide-react'
import { Textarea } from '@/components/ui/Textarea'
import { IconButton } from '@/components/ui/IconButton'
import { Button } from '@/components/ui/Button'
import { useChat } from '@/hooks/useChat'

export function MessageInput() {
  const [value, setValue] = useState('')
  const { sendMessage, clearActiveConversation, isThinking, activeConversation } =
    useChat()

  const hasMessages = (activeConversation?.messages.length ?? 0) > 0

  const handleSend = () => {
    const pregunta = value.trim()
    if (!pregunta || isThinking) return

    setValue('')
    void sendMessage(pregunta)
  }

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="border-t border-slate-200 bg-white/80 p-3 backdrop-blur-sm sm:p-4 dark:border-slate-800 dark:bg-slate-950/80">
      <div className="mx-auto flex max-w-3xl items-end gap-2 rounded-2xl border border-slate-200 bg-white p-2 shadow-[var(--shadow-panel)] focus-within:border-brand-400 focus-within:ring-4 focus-within:ring-brand-500/10 dark:border-slate-700 dark:bg-slate-900">
        <IconButton
          icon={<Eraser className="size-5" />}
          label="Limpiar conversación"
          onClick={clearActiveConversation}
          disabled={!hasMessages || isThinking}
        />

        <Textarea
          value={value}
          onChange={(event) => setValue(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Escribe tu pregunta sobre NovaTel Enterprise…"
          disabled={isThinking}
          className="min-h-9 py-1.5"
          maxHeight={160}
        />

        <Button
          onClick={handleSend}
          disabled={!value.trim()}
          isLoading={isThinking}
          size="md"
          className="shrink-0"
        >
          <SendHorizontal className="size-4" />
          Enviar
        </Button>
      </div>
      <p className="mx-auto mt-2 max-w-3xl text-center text-[11px] text-slate-400">
        El asistente solo responde con documentación autorizada para tu rol.
        Presiona Enter para enviar, Shift + Enter para salto de línea.
      </p>
    </div>
  )
}
