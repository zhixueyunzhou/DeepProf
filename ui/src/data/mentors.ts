import { withLocalMentorImage } from '@/data/mentorImages'

export interface MentorSuggestion {
  eyebrow: string
  title: string
  prompt: string
  icon: 'sparkles' | 'layers' | 'route'
}

export interface MentorProfile {
  id: string
  category: string
  className: string
  major: string
  name: string
  title: string
  personality: string
  tagline: string
  description: string
  greeting: string
  methods: string[]
  focus: string
  avatarSeed: number
  imageUrl?: string | null
  styleLabel: string
  styleTone: string
  suggestions: MentorSuggestion[]
}

interface MentorListResponse {
  total: number
  count: number
  items: MentorProfile[]
}

export interface ApiRuntimeConfig {
  provider: string
  baseUrl: string
  model: string
  apiKey?: string
}

export interface MentorCustomization {
  name: string
  style: string
}

export interface ChatReply {
  content: string
  mode: 'model' | 'framework'
  model: string | null
  grounded: boolean
  notice?: string | null
}

export interface ModelTestResult {
  ok: boolean
  provider: string
  model: string
  latencyMs: number
  message: string
}

export interface ChatStreamMetrics {
  ttftMs: number
  charsPerSecond: number
  outputChars: number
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
      // Keep the status-based fallback when the server does not return JSON.
    }
    throw new Error(message)
  }

  return (await response.json()) as T
}

export async function fetchMajorMentors(): Promise<MentorProfile[]> {
  const response = await apiRequest<MentorListResponse>('/mentors?limit=600')
  if (!Array.isArray(response.items) || response.items.length === 0) {
    throw new Error('后端导师目录为空，请确认 SQLite 数据库已完成导入')
  }
  return response.items.map(withLocalMentorImage)
}

export async function generateMentorProfile(payload: {
  majorCode: string
  name: string
  style: string
}): Promise<MentorProfile> {
  const mentor = await apiRequest<MentorProfile>('/mentors/generate', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
  return withLocalMentorImage(mentor)
}

export async function chatWithMentor(payload: {
  mentorId: string
  messages: Array<{ role: 'user' | 'assistant'; content: string }>
  modelConfig?: ApiRuntimeConfig
  customization?: MentorCustomization
}): Promise<ChatReply> {
  return apiRequest<ChatReply>('/chat', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function testModelConfig(
  config: ApiRuntimeConfig,
): Promise<ModelTestResult> {
  return apiRequest<ModelTestResult>('/models/test', {
    method: 'POST',
    body: JSON.stringify(config),
  })
}

export async function chatWithMentorStream(
  payload: {
    mentorId: string
    messages: Array<{ role: 'user' | 'assistant'; content: string }>
    modelConfig?: ApiRuntimeConfig
    customization?: MentorCustomization
  },
  onDelta: (content: string) => void,
  signal?: AbortSignal,
): Promise<ChatStreamMetrics> {
  const response = await fetch(`${API_ROOT}/chat/stream`, {
    method: 'POST',
    cache: 'no-store',
    signal,
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/x-ndjson',
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    let message = `后端请求失败（${response.status}）`
    try {
      const errorPayload = (await response.json()) as { detail?: unknown }
      if (typeof errorPayload.detail === 'string') message = errorPayload.detail
    } catch {
      // Keep the status-based fallback.
    }
    throw new Error(message)
  }
  if (!response.body) throw new Error('浏览器未收到流式响应')

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let metrics: ChatStreamMetrics | null = null

  const consumeLine = (line: string) => {
    const trimmed = line.trim()
    if (!trimmed) return
    const event = JSON.parse(trimmed) as {
      type: 'start' | 'delta' | 'done' | 'error'
      content?: string
      message?: string
      ttftMs?: number
      charsPerSecond?: number
      outputChars?: number
    }
    if (event.type === 'delta' && event.content) onDelta(event.content)
    if (event.type === 'error') throw new Error(event.message ?? '模型回复中断')
    if (event.type === 'done') {
      metrics = {
        ttftMs: event.ttftMs ?? 0,
        charsPerSecond: event.charsPerSecond ?? 0,
        outputChars: event.outputChars ?? 0,
      }
    }
  }

  try {
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split(/\r?\n/)
      buffer = lines.pop() ?? ''
      for (const line of lines) consumeLine(line)
    }
    buffer += decoder.decode()
    if (buffer.trim()) consumeLine(buffer)
  } finally {
    reader.releaseLock()
  }

  return metrics ?? { ttftMs: 0, charsPerSecond: 0, outputChars: 0 }
}
