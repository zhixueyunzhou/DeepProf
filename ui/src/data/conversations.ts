import type { ChatStreamMetrics } from '@/data/mentors'

export interface ConversationMessage {
  role: 'user' | 'assistant'
  content: string
  metrics?: ChatStreamMetrics | null
}

export interface ConversationSummary {
  id: number
  title: string
  mentorId: string
  mentorName: string
  category: string
  major: string
  createdAt: string
  updatedAt: string
  messageCount: number
  pinned: boolean
}

export interface ConversationDetail extends ConversationSummary {
  messages: ConversationMessage[]
}

interface ConversationListResponse {
  items: ConversationSummary[]
}

interface SaveConversationPayload {
  conversationId?: number
  mentorId: string
  mentorName: string
  messages: ConversationMessage[]
}

interface DeleteConversationsResponse {
  deleted: number
}

interface UpdateConversationPayload {
  title?: string
  pinned?: boolean
}

const configuredApiRoot = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')
const API_ROOT = `${configuredApiRoot}/api`

async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_ROOT}${path}`, {
    ...init,
    cache: 'no-store',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json',
      ...init?.headers,
    },
  })

  if (!response.ok) {
    let message = `后端请求失败（${response.status}）`
    try {
      const payload = (await response.json()) as { detail?: unknown }
      if (typeof payload.detail === 'string') message = payload.detail
    } catch {
      // Keep the status-based fallback.
    }
    throw new Error(message)
  }

  return (await response.json()) as T
}

export async function listConversations(): Promise<ConversationSummary[]> {
  const response = await apiRequest<ConversationListResponse>('/conversations?limit=200')
  return response.items
}

export async function getConversation(
  conversationId: number,
): Promise<ConversationDetail> {
  return apiRequest<ConversationDetail>(`/conversations/${conversationId}`)
}

export async function saveConversation(
  payload: SaveConversationPayload,
): Promise<ConversationDetail> {
  return apiRequest<ConversationDetail>('/conversations', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function updateConversation(
  conversationId: number,
  payload: UpdateConversationPayload,
): Promise<ConversationDetail> {
  return apiRequest<ConversationDetail>(`/conversations/${conversationId}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export async function deleteConversation(conversationId: number): Promise<void> {
  await apiRequest<DeleteConversationsResponse>(
    `/conversations/${conversationId}`,
    { method: 'DELETE' },
  )
}

export async function deleteAllConversationData(): Promise<number> {
  const response = await apiRequest<DeleteConversationsResponse>('/conversations', {
    method: 'DELETE',
  })
  return response.deleted
}
