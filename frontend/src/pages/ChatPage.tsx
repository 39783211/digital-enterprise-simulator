import { AppShell } from '@/components/layout/AppShell'
import { ChatWindow } from '@/components/chat/ChatWindow'
import { MessageInput } from '@/components/chat/MessageInput'
import { ChatProvider } from '@/hooks/useChat'

export function ChatPage() {
  return (
    <ChatProvider>
      <AppShell>
        <ChatWindow />
        <MessageInput />
      </AppShell>
    </ChatProvider>
  )
}
