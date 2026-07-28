import { EmptyState } from '@/components/chat/EmptyState'
import { MessageBubble } from '@/components/chat/MessageBubble'
import { ThinkingIndicator } from '@/components/chat/ThinkingIndicator'
import { useAutoScroll } from '@/hooks/useAutoScroll'
import { useChat } from '@/hooks/useChat'

export function ChatWindow() {
  const { activeConversation, isThinking, sendMessage } = useChat()
  const messages = activeConversation?.messages ?? []
  const scrollRef = useAutoScroll<HTMLDivElement>(
    `${messages.length}-${isThinking}`,
  )

  if (messages.length === 0 && !isThinking) {
    return (
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <EmptyState onSelectSuggestion={(question) => void sendMessage(question)} />
      </div>
    )
  }

  return (
    <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-6 sm:px-6">
      <div className="mx-auto flex max-w-3xl flex-col gap-5">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {isThinking && <ThinkingIndicator />}
      </div>
    </div>
  )
}
