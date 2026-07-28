/**
 * Estado del chat: historial de conversaciones del usuario actual y envío
 * de preguntas al endpoint POST /ask del backend RAG.
 *
 * Se expone como contexto porque Sidebar, ChatWindow, MessageInput e
 * InfoPanel necesitan leer o disparar distintas partes del mismo estado
 * (conversación activa, mensajes, fuentes de la última respuesta, envío).
 */

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { askAssistant } from '@/services/api'
import { useAuth } from '@/hooks/useAuth'
import type { ChatMessage, Conversation, Fuente } from '@/types'

const TOP_K_DEFAULT = 5
const TITLE_MAX_LENGTH = 48

function storageKey(userId: string): string {
  return `des.conversations.${userId}`
}

function createId(): string {
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`
}

function titleFromQuestion(question: string): string {
  const limpio = question.trim().replace(/\s+/g, ' ')

  if (limpio.length <= TITLE_MAX_LENGTH) {
    return limpio
  }

  return `${limpio.slice(0, TITLE_MAX_LENGTH).trimEnd()}…`
}

function createConversationRecord(): Conversation {
  const now = Date.now()

  return {
    id: createId(),
    title: 'Nueva conversación',
    createdAt: now,
    updatedAt: now,
    messages: [],
  }
}

interface ChatContextValue {
  conversations: Conversation[]
  activeConversation: Conversation | null
  activeConversationId: string | null
  isThinking: boolean
  errorMessage: string | null
  lastSources: Fuente[]
  startNewConversation: () => void
  selectConversation: (id: string) => void
  clearActiveConversation: () => void
  sendMessage: (question: string) => Promise<void>
}

const ChatContext = createContext<ChatContextValue | undefined>(undefined)

export function ChatProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeConversationId, setActiveConversationId] = useState<
    string | null
  >(null)
  const [isThinking, setIsThinking] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  // Carga el historial persistido al cambiar de usuario.
  useEffect(() => {
    if (!user) {
      setConversations([])
      setActiveConversationId(null)
      return
    }

    const raw = window.localStorage.getItem(storageKey(user.userId))

    if (!raw) {
      setConversations([])
      setActiveConversationId(null)
      return
    }

    try {
      const parsed = JSON.parse(raw) as Conversation[]
      setConversations(parsed)
      setActiveConversationId(parsed[0]?.id ?? null)
    } catch {
      setConversations([])
      setActiveConversationId(null)
    }
  }, [user])

  // Persiste el historial en cada cambio.
  useEffect(() => {
    if (!user) return
    window.localStorage.setItem(
      storageKey(user.userId),
      JSON.stringify(conversations),
    )
  }, [conversations, user])

  const activeConversation = useMemo(
    () =>
      conversations.find((c) => c.id === activeConversationId) ?? null,
    [conversations, activeConversationId],
  )

  const startNewConversation = useCallback(() => {
    const nueva = createConversationRecord()
    setConversations((prev) => [nueva, ...prev])
    setActiveConversationId(nueva.id)
    setErrorMessage(null)
  }, [])

  const selectConversation = useCallback((id: string) => {
    setActiveConversationId(id)
    setErrorMessage(null)
  }, [])

  const clearActiveConversation = useCallback(() => {
    if (!activeConversationId) return

    setConversations((prev) =>
      prev.map((conversation) =>
        conversation.id === activeConversationId
          ? { ...conversation, messages: [], updatedAt: Date.now() }
          : conversation,
      ),
    )
    setErrorMessage(null)
  }, [activeConversationId])

  const sendMessage = useCallback(
    async (question: string) => {
      const pregunta = question.trim()

      if (!pregunta || !user) return

      let conversationId = activeConversationId
      let esConversacionNueva = false

      if (!conversationId) {
        const nueva = createConversationRecord()
        conversationId = nueva.id
        esConversacionNueva = true
        setConversations((prev) => [nueva, ...prev])
        setActiveConversationId(nueva.id)
      }

      const userMessage: ChatMessage = {
        id: createId(),
        role: 'user',
        content: pregunta,
        createdAt: Date.now(),
      }

      setConversations((prev) =>
        prev.map((conversation) =>
          conversation.id === conversationId
            ? {
                ...conversation,
                title:
                  esConversacionNueva || conversation.messages.length === 0
                    ? titleFromQuestion(pregunta)
                    : conversation.title,
                messages: [...conversation.messages, userMessage],
                updatedAt: Date.now(),
              }
            : conversation,
        ),
      )

      setIsThinking(true)
      setErrorMessage(null)

      try {
        const respuesta = await askAssistant({
          pregunta,
          user_id: user.userId,
          top_k: TOP_K_DEFAULT,
        })

        const assistantMessage: ChatMessage = {
          id: createId(),
          role: 'assistant',
          content: respuesta.respuesta,
          createdAt: Date.now(),
          fuentes: respuesta.fuentes,
          isError: Boolean(respuesta.error),
        }

        setConversations((prev) =>
          prev.map((conversation) =>
            conversation.id === conversationId
              ? {
                  ...conversation,
                  messages: [...conversation.messages, assistantMessage],
                  updatedAt: Date.now(),
                }
              : conversation,
          ),
        )
      } catch {
        const mensajeError =
          'No fue posible contactar al asistente. Verifica que la API esté disponible.'

        const assistantMessage: ChatMessage = {
          id: createId(),
          role: 'assistant',
          content: mensajeError,
          createdAt: Date.now(),
          isError: true,
        }

        setConversations((prev) =>
          prev.map((conversation) =>
            conversation.id === conversationId
              ? {
                  ...conversation,
                  messages: [...conversation.messages, assistantMessage],
                  updatedAt: Date.now(),
                }
              : conversation,
          ),
        )
        setErrorMessage(mensajeError)
      } finally {
        setIsThinking(false)
      }
    },
    [activeConversationId, user],
  )

  const lastSources = useMemo<Fuente[]>(() => {
    if (!activeConversation) return []

    for (let i = activeConversation.messages.length - 1; i >= 0; i -= 1) {
      const mensaje = activeConversation.messages[i]

      if (mensaje.role === 'assistant' && mensaje.fuentes?.length) {
        return mensaje.fuentes
      }
    }

    return []
  }, [activeConversation])

  const value = useMemo<ChatContextValue>(
    () => ({
      conversations,
      activeConversation,
      activeConversationId,
      isThinking,
      errorMessage,
      lastSources,
      startNewConversation,
      selectConversation,
      clearActiveConversation,
      sendMessage,
    }),
    [
      conversations,
      activeConversation,
      activeConversationId,
      isThinking,
      errorMessage,
      lastSources,
      startNewConversation,
      selectConversation,
      clearActiveConversation,
      sendMessage,
    ],
  )

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>
}

export function useChat(): ChatContextValue {
  const context = useContext(ChatContext)

  if (!context) {
    throw new Error('useChat debe usarse dentro de <ChatProvider>.')
  }

  return context
}
