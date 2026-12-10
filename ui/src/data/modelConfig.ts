import type { ApiRuntimeConfig } from '@/data/mentors'

const STORAGE_KEY = 'deepprof.model-config.v1'

interface StoredModelConfig extends ApiRuntimeConfig {
  savedAt: string
}

export function loadModelConfig(): ApiRuntimeConfig | null {
  if (typeof window === 'undefined') return null

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const parsed = JSON.parse(raw) as Partial<StoredModelConfig>
    if (
      typeof parsed.provider !== 'string' ||
      typeof parsed.baseUrl !== 'string' ||
      typeof parsed.model !== 'string'
    ) {
      return null
    }
    return {
      provider: parsed.provider,
      baseUrl: parsed.baseUrl,
      model: parsed.model,
      apiKey: typeof parsed.apiKey === 'string' ? parsed.apiKey : undefined,
    }
  } catch {
    return null
  }
}

export function saveModelConfig(config: ApiRuntimeConfig): boolean {
  if (typeof window === 'undefined') return false

  try {
    const value: StoredModelConfig = {
      ...config,
      savedAt: new Date().toISOString(),
    }
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(value))
    return true
  } catch {
    return false
  }
}

export function clearModelConfig(): void {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.removeItem(STORAGE_KEY)
  } catch {
    // Storage can be unavailable in private or restricted browser contexts.
  }
}
