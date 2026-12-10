<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue'
import {
  clearModelConfig,
  loadModelConfig,
  saveModelConfig,
} from '@/data/modelConfig'
import { deleteAllConversationData } from '@/data/conversations'
import {
  testModelConfig,
  type ApiRuntimeConfig,
  type ModelTestResult,
} from '@/data/mentors'

interface ProviderPreset {
  id: 'openai' | 'deepseek' | 'custom'
  name: string
  description: string
  baseUrl: string
  model: string
}

type SettingsSection = 'general' | 'data' | 'terms'

const props = defineProps<{
  open: boolean
  initialConfig?: ApiRuntimeConfig | null
}>()

const emit = defineEmits<{
  close: []
  save: [config: ApiRuntimeConfig]
  'delete-all-conversations': []
}>()

const providers: ProviderPreset[] = [
  {
    id: 'openai',
    name: 'OpenAI',
    description: 'GPT 系列模型',
    baseUrl: 'https://api.openai.com/v1',
    model: 'gpt-4.1-mini',
  },
  {
    id: 'deepseek',
    name: 'DeepSeek',
    description: 'DeepSeek 系列模型',
    baseUrl: 'https://api.deepseek.com/v1',
    model: 'deepseek-chat',
  },
  {
    id: 'custom',
    name: '自定义',
    description: '兼容 OpenAI 接口',
    baseUrl: '',
    model: '',
  },
]

const form = reactive({
  provider: 'openai' as ProviderPreset['id'],
  baseUrl: providers[0]?.baseUrl ?? '',
  model: providers[0]?.model ?? '',
  apiKey: '',
  remember: true,
})

const baseUrlRef = ref<HTMLInputElement | null>(null)
const showApiKey = ref(false)
const submitted = ref(false)
const activeSection = ref<SettingsSection>('general')
const allowUsageData = ref(false)
const showDeleteConfirm = ref(false)
const isTesting = ref(false)
const testResult = ref<ModelTestResult | null>(null)
const testError = ref('')
const isDeletingConversations = ref(false)
const deleteConversationsError = ref('')

const selectedProvider = computed(
  () => providers.find((provider) => provider.id === form.provider) ?? providers[0],
)

const isBaseUrlValid = computed(() => {
  if (!form.baseUrl.trim()) return false

  try {
    const url = new URL(form.baseUrl.trim())
    return url.protocol === 'http:' || url.protocol === 'https:'
  } catch {
    return false
  }
})

const isModelValid = computed(() => Boolean(form.model.trim()))
const canSave = computed(() => isBaseUrlValid.value && isModelValid.value)
const canTest = computed(
  () => canSave.value && Boolean(form.apiKey.trim()) && !isTesting.value,
)

function chooseProvider(provider: ProviderPreset) {
  form.provider = provider.id
  if (provider.id !== 'custom') {
    form.baseUrl = provider.baseUrl
    form.model = provider.model
  }
  submitted.value = false
}

function closeModal() {
  emit('close')
}

function currentConfig(): ApiRuntimeConfig {
  return {
    provider: selectedProvider.value?.name ?? '自定义',
    baseUrl: form.baseUrl.trim(),
    model: form.model.trim(),
    apiKey: form.apiKey.trim() || undefined,
  }
}

function applyConfig(config: ApiRuntimeConfig) {
  const provider =
    providers.find(
      (item) =>
        item.name === config.provider ||
        (item.baseUrl && item.baseUrl === config.baseUrl),
    ) ?? providers.find((item) => item.id === 'custom')

  form.provider = provider?.id ?? 'custom'
  form.baseUrl = config.baseUrl
  form.model = config.model
  form.apiKey = config.apiKey ?? ''
  form.remember = true
}

async function runConnectionTest() {
  submitted.value = true
  testResult.value = null
  testError.value = ''
  if (!canTest.value) {
    testError.value = form.apiKey.trim()
      ? '请先填写有效的 API 地址和模型名称'
      : '测试连接前请填写 API Key'
    return
  }

  isTesting.value = true
  try {
    testResult.value = await testModelConfig(currentConfig())
  } catch (error) {
    testError.value =
      error instanceof Error ? error.message : '模型服务连接失败'
  } finally {
    isTesting.value = false
  }
}

function saveConfig() {
  submitted.value = true
  if (!canSave.value) return

  const config = currentConfig()
  testError.value = ''
  if (form.remember && !saveModelConfig(config)) {
    testError.value = '浏览器无法保存配置，请检查隐私设置或关闭“记住配置”'
    return
  }
  if (!form.remember) clearModelConfig()
  emit('save', config)
}

async function deleteAllConversations() {
  if (isDeletingConversations.value) return

  isDeletingConversations.value = true
  deleteConversationsError.value = ''
  try {
    await deleteAllConversationData()
    showDeleteConfirm.value = false
    emit('delete-all-conversations')
    closeModal()
  } catch (error) {
    deleteConversationsError.value =
      error instanceof Error ? error.message : '删除对话数据失败'
  } finally {
    isDeletingConversations.value = false
  }
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape' && props.open) {
    closeModal()
  }
}

watch(
  () => props.open,
  (isOpen) => {
    if (!isOpen) return

    submitted.value = false
    activeSection.value = 'general'
    showDeleteConfirm.value = false
    isDeletingConversations.value = false
    deleteConversationsError.value = ''
    testResult.value = null
    testError.value = ''
    const savedConfig = loadModelConfig() ?? props.initialConfig
    if (savedConfig) applyConfig(savedConfig)
    nextTick(() => {
      if (savedConfig) {
        document.getElementById('settings-model-test')?.focus()
      } else {
        baseUrlRef.value?.focus()
      }
    })
  },
)

watch(
  () => [form.baseUrl, form.model, form.apiKey, form.provider],
  () => {
    testResult.value = null
    testError.value = ''
  },
)

if (typeof window !== 'undefined') {
  window.addEventListener('keydown', handleKeydown)
}

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleKeydown)
})
</script>

<template>
  <Teleport to="body">
    <Transition
      enter-active-class="transition duration-200 ease-out"
      enter-from-class="opacity-0"
      enter-to-class="opacity-100"
      leave-active-class="transition duration-150 ease-in"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 z-50 grid place-items-center bg-black/20 px-6 py-8 backdrop-blur-[3px]"
        role="presentation"
        @mousedown.self="closeModal"
      >
        <Transition
          appear
          enter-active-class="transition duration-250 ease-out"
          enter-from-class="translate-y-3 scale-[0.985] opacity-0"
          enter-to-class="translate-y-0 scale-100 opacity-100"
        >
          <section
            class="flex h-[640px] max-h-[calc(100vh-64px)] w-full max-w-[860px] flex-col overflow-hidden rounded-xl border border-[#e5e5e5] bg-white"
            role="dialog"
            aria-modal="true"
            aria-labelledby="system-settings-title"
            aria-describedby="system-settings-description"
          >
            <header class="flex shrink-0 items-start justify-between border-b border-[#e5e5e5] px-6 py-5">
              <div class="flex items-center gap-3">
                <span class="grid h-10 w-10 place-items-center rounded-full bg-[#f5f5f5] text-black ring-1 ring-[#e5e5e5]">
                  <svg class="h-5 w-5" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <path d="M9.7 4.5h4.6l.7 2.2c.6.2 1.1.5 1.6.9l2.2-.8 2.3 4-1.7 1.6a8 8 0 0 1 0 1.8l1.7 1.6-2.3 4-2.2-.8c-.5.4-1 .7-1.6.9l-.7 2.2H9.7l-.7-2.2c-.6-.2-1.1-.5-1.6-.9l-2.2.8-2.3-4 1.7-1.6a8 8 0 0 1 0-1.8L2.9 10.8l2.3-4 2.2.8c.5-.4 1-.7 1.6-.9l.7-2.2Z" stroke="currentColor" stroke-width="1.45" stroke-linejoin="round" />
                    <circle cx="12" cy="12" r="2.8" stroke="currentColor" stroke-width="1.45" />
                  </svg>
                </span>
                <div>
                  <h2 id="system-settings-title" class="text-[17px] font-medium tracking-[-0.02em] text-black">
                    系统设置
                  </h2>
                  <p id="system-settings-description" class="mt-0.5 text-[11.5px] text-[#737373]">
                    管理模型服务、数据库数据与使用条款
                  </p>
                </div>
              </div>
              <button
                type="button"
                class="grid h-8 w-8 place-items-center rounded-full text-[#737373] hover:bg-[#f0f0f0] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                aria-label="关闭系统设置"
                @click="closeModal"
              >
                <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="m6 6 12 12M18 6 6 18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
                </svg>
              </button>
            </header>

            <div class="flex min-h-0 flex-1">
              <aside class="w-[184px] shrink-0 border-r border-[#e5e5e5] bg-[#fafafa] p-3">
                <p class="px-3 pb-2 pt-1 text-[9.5px] font-medium uppercase tracking-[0.12em] text-[#a3a3a3]">
                  设置
                </p>
                <nav class="space-y-1" role="tablist" aria-label="系统设置分区" aria-orientation="vertical">
                  <button
                    id="settings-tab-general"
                    type="button"
                    role="tab"
                    class="flex h-10 w-full items-center gap-3 rounded-full px-3 text-left text-[12px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                    :class="
                      activeSection === 'general'
                        ? 'bg-[#e5e5e5] text-black'
                        : 'text-[#525252] hover:bg-[#f0f0f0] hover:text-black'
                    "
                    :aria-selected="activeSection === 'general'"
                    aria-controls="settings-general-form"
                    @click="activeSection = 'general'"
                  >
                    <svg class="h-4 w-4 shrink-0" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="M3 6h14M3 10h14M3 14h14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" />
                      <circle cx="7" cy="6" r="1.7" fill="#fafafa" stroke="currentColor" stroke-width="1.4" />
                      <circle cx="13" cy="10" r="1.7" fill="#fafafa" stroke="currentColor" stroke-width="1.4" />
                      <circle cx="8" cy="14" r="1.7" fill="#fafafa" stroke="currentColor" stroke-width="1.4" />
                    </svg>
                    通用设置
                  </button>
                  <button
                    id="settings-tab-data"
                    type="button"
                    role="tab"
                    class="flex h-10 w-full items-center gap-3 rounded-full px-3 text-left text-[12px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                    :class="
                      activeSection === 'data'
                        ? 'bg-[#e5e5e5] text-black'
                        : 'text-[#525252] hover:bg-[#f0f0f0] hover:text-black'
                    "
                    :aria-selected="activeSection === 'data'"
                    aria-controls="settings-panel-data"
                    @click="activeSection = 'data'"
                  >
                    <svg class="h-4 w-4 shrink-0" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <ellipse cx="10" cy="4.8" rx="5.8" ry="2.3" stroke="currentColor" stroke-width="1.4" />
                      <path d="M4.2 4.8v4.1c0 1.3 2.6 2.3 5.8 2.3s5.8-1 5.8-2.3V4.8M4.2 8.9v4.1c0 1.3 2.6 2.3 5.8 2.3s5.8-1 5.8-2.3V8.9" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" />
                    </svg>
                    数据管理
                  </button>
                  <button
                    id="settings-tab-terms"
                    type="button"
                    role="tab"
                    class="flex h-10 w-full items-center gap-3 rounded-full px-3 text-left text-[12px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                    :class="
                      activeSection === 'terms'
                        ? 'bg-[#e5e5e5] text-black'
                        : 'text-[#525252] hover:bg-[#f0f0f0] hover:text-black'
                    "
                    :aria-selected="activeSection === 'terms'"
                    aria-controls="settings-panel-terms"
                    @click="activeSection = 'terms'"
                  >
                    <svg class="h-4 w-4 shrink-0" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="M5 2.8h7l3 3V17H5V2.8Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
                      <path d="M12 2.8V6h3M7.5 9h5M7.5 12h5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                    服务协议
                  </button>
                </nav>
              </aside>

              <div class="min-w-0 flex-1 overflow-y-auto">
                <form
                  v-if="activeSection === 'general'"
                  id="settings-general-form"
                  class="px-6 py-5"
                  role="tabpanel"
                  aria-labelledby="settings-tab-general"
                  @submit.prevent="saveConfig"
                >
                  <div class="mb-5 flex items-start gap-3 rounded-xl border border-[#e5e5e5] bg-[#fafafa] px-3.5 py-3">
                    <span class="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full bg-white text-black">
                      <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                        <path d="M10 2.5 16 5v4.1c0 3.8-2.3 6.8-6 8.1-3.7-1.3-6-4.3-6-8.1V5l6-2.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
                        <path d="m7.2 9.9 1.8 1.8 3.8-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
                      </svg>
                    </span>
                    <p class="text-[11.5px] leading-5 text-[#525252]">
                      请使用你有权访问的 API。密钥会随请求转发给模型服务，不会写入 DeepProf 后端存储；开启“记住配置”后会保存在当前浏览器。
                    </p>
                  </div>

                  <fieldset>
                    <legend class="mb-2.5 text-[12px] font-medium text-black">选择服务商</legend>
                    <div class="grid grid-cols-3 gap-2.5">
                      <button
                        v-for="provider in providers"
                        :key="provider.id"
                        type="button"
                        class="group flex items-center gap-3 rounded-xl border bg-white px-3 py-3 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                        :class="
                          form.provider === provider.id
                            ? 'border-black'
                            : 'border-[#e5e5e5] hover:border-[#a3a3a3] hover:bg-[#fafafa]'
                        "
                        @click="chooseProvider(provider)"
                      >
                        <span
                          class="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-[#f5f5f5] text-[12px] font-medium text-black"
                        >
                          <svg v-if="provider.id === 'custom'" class="h-4 w-4" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                            <path d="M4 6h12M4 10h12M4 14h12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                            <circle cx="7" cy="6" r="1.6" fill="currentColor" />
                            <circle cx="13" cy="10" r="1.6" fill="currentColor" />
                            <circle cx="8.5" cy="14" r="1.6" fill="currentColor" />
                          </svg>
                          <span v-else>{{ provider.name.charAt(0) }}</span>
                        </span>
                        <span class="min-w-0">
                          <span class="flex items-center gap-1 text-[12px] font-medium text-black">
                            {{ provider.name }}
                            <svg
                              v-if="form.provider === provider.id"
                              class="h-3.5 w-3.5 text-black"
                              viewBox="0 0 20 20"
                              fill="none"
                              aria-hidden="true"
                            >
                              <path d="m4.5 10 3.5 3.5 7.5-7.5" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" />
                            </svg>
                          </span>
                          <span class="mt-0.5 block truncate text-[10px] text-[#737373]">{{ provider.description }}</span>
                        </span>
                      </button>
                    </div>
                  </fieldset>

                  <div class="mt-5 space-y-4">
                    <label class="block">
                      <span class="mb-1.5 flex items-center justify-between text-[12px] font-medium text-black">
                        API 地址
                        <span class="font-normal text-[#a3a3a3]">兼容 OpenAI 格式</span>
                      </span>
                      <span
                        class="flex h-10 items-center gap-2.5 rounded-full border bg-white px-4 focus-within:border-[#a3a3a3] focus-within:ring-2 focus-within:ring-[#3b82f6]/50"
                        :class="submitted && !isBaseUrlValid ? 'border-[#a3a3a3]' : 'border-[#e5e5e5]'"
                      >
                        <svg class="h-4 w-4 shrink-0 text-[#737373]" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                          <path d="M8.2 11.8 11.8 8M7.1 13.5l-1.5 1.5a2.9 2.9 0 0 1-4.1-4.1l3-3a2.9 2.9 0 0 1 4.1 0M12.9 6.5l1.5-1.5a2.9 2.9 0 1 1 4.1 4.1l-3 3a2.9 2.9 0 0 1-4.1 0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" />
                        </svg>
                        <input
                          ref="baseUrlRef"
                          v-model="form.baseUrl"
                          class="min-w-0 flex-1 bg-transparent text-[12.5px] text-black outline-none placeholder:text-[#a3a3a3]"
                          type="url"
                          placeholder="https://api.example.com/v1"
                          autocomplete="url"
                        />
                      </span>
                      <span v-if="submitted && !isBaseUrlValid" class="mt-1 block text-[10.5px] text-[#525252]">
                        请输入有效的 HTTP 或 HTTPS 地址
                      </span>
                    </label>

                    <div class="grid grid-cols-[1fr_1.45fr] gap-3">
                      <label class="block">
                        <span class="mb-1.5 block text-[12px] font-medium text-black">模型名称</span>
                        <span
                          class="flex h-10 items-center gap-2.5 rounded-full border bg-white px-4 focus-within:border-[#a3a3a3] focus-within:ring-2 focus-within:ring-[#3b82f6]/50"
                          :class="submitted && !isModelValid ? 'border-[#a3a3a3]' : 'border-[#e5e5e5]'"
                        >
                          <svg class="h-4 w-4 shrink-0 text-[#737373]" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                            <path d="m10 2.5 2.1 4.3 4.8.7-3.5 3.4.8 4.8-4.2-2.3-4.2 2.3.8-4.8L3.1 7.5l4.8-.7L10 2.5Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
                          </svg>
                          <input
                            v-model="form.model"
                            class="min-w-0 flex-1 bg-transparent text-[12.5px] text-black outline-none placeholder:text-[#a3a3a3]"
                            type="text"
                            placeholder="例如 gpt-4.1-mini"
                            autocomplete="off"
                          />
                        </span>
                      </label>

                      <label class="block">
                        <span class="mb-1.5 block text-[12px] font-medium text-black">API Key</span>
                        <span class="flex h-10 items-center gap-2.5 rounded-full border border-[#e5e5e5] bg-white px-4 focus-within:border-[#a3a3a3] focus-within:ring-2 focus-within:ring-[#3b82f6]/50">
                          <svg class="h-4 w-4 shrink-0 text-[#737373]" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                            <circle cx="7" cy="10" r="2.5" stroke="currentColor" stroke-width="1.4" />
                            <path d="M9.5 10H17m-2.2 0v2.3M12.5 10v1.7" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" />
                          </svg>
                          <input
                            v-model="form.apiKey"
                            class="min-w-0 flex-1 bg-transparent text-[12.5px] text-black outline-none placeholder:text-[#a3a3a3]"
                            :type="showApiKey ? 'text' : 'password'"
                            placeholder="sk-••••••••••••••••"
                            autocomplete="off"
                            spellcheck="false"
                          />
                          <button
                            type="button"
                            class="grid h-6 w-6 shrink-0 place-items-center rounded-full text-[#737373] hover:bg-[#f0f0f0] hover:text-black"
                            :aria-label="showApiKey ? '隐藏 API Key' : '显示 API Key'"
                            @click="showApiKey = !showApiKey"
                          >
                            <svg v-if="showApiKey" class="h-4 w-4" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                              <path d="M2.5 10s2.7-5 7.5-5 7.5 5 7.5 5-2.7 5-7.5 5-7.5-5-7.5-5Z" stroke="currentColor" stroke-width="1.35" />
                              <circle cx="10" cy="10" r="2.2" stroke="currentColor" stroke-width="1.35" />
                            </svg>
                            <svg v-else class="h-4 w-4" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                              <path d="M3 3 17 17M8.3 5.3A7.7 7.7 0 0 1 10 5c4.8 0 7.5 5 7.5 5a11 11 0 0 1-2.1 2.6M12 14.7a6.8 6.8 0 0 1-2 .3c-4.8 0-7.5-5-7.5-5a11.8 11.8 0 0 1 2.4-2.8M8.6 8.6a2 2 0 0 0 2.8 2.8" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" />
                            </svg>
                          </button>
                        </span>
                      </label>
                    </div>
                  </div>

                  <label class="mt-4 flex cursor-pointer items-start gap-2.5 rounded-xl px-1 py-1.5">
                    <input
                      v-model="form.remember"
                      class="mt-0.5 h-4 w-4 shrink-0 cursor-pointer rounded border-[#a3a3a3] text-black accent-black"
                      type="checkbox"
                    />
                    <span>
                      <span class="block text-[11.5px] font-medium text-black">记住此设备上的配置</span>
                      <span class="mt-0.5 block text-[10.5px] leading-4 text-[#737373]">
                        开启后保存在当前浏览器 localStorage；关闭后刷新页面需要重新填写。请勿在公共设备上保存 API Key。
                      </span>
                    </span>
                  </label>

                  <div
                    v-if="testResult"
                    class="mt-3 flex items-start gap-2.5 rounded-xl border border-[#d4d4d4] bg-[#f5f5f5] px-3.5 py-3 text-[10.5px] leading-5 text-[#404040]"
                    role="status"
                  >
                    <span class="mt-1 h-2 w-2 shrink-0 rounded-full bg-[#16803c]" />
                    <span>
                      连接成功 · {{ testResult.model }} · {{ testResult.latencyMs }} ms
                      <span class="block text-[#737373]">服务返回：{{ testResult.message }}</span>
                    </span>
                  </div>
                  <div
                    v-if="testError"
                    class="mt-3 rounded-xl border border-[#d4d4d4] bg-[#fafafa] px-3.5 py-3 text-[10.5px] leading-5 text-[#525252]"
                    role="alert"
                  >
                    {{ testError }}
                  </div>

                  <div class="mt-4 flex items-center gap-2 border-t border-[#e5e5e5] pt-4 text-[10.5px] text-[#737373]">
                    <svg class="h-3.5 w-3.5 shrink-0" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <circle cx="10" cy="10" r="7.2" stroke="currentColor" stroke-width="1.35" />
                      <path d="M10 9v4.2M10 6.5v.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                    </svg>
                    对话请求由 FastAPI 后端代理；生产环境请使用 HTTPS，并优先通过服务端环境变量配置密钥。
                  </div>
                </form>

                <section
                  v-else-if="activeSection === 'data'"
                  id="settings-panel-data"
                  class="px-6 py-5"
                  role="tabpanel"
                  aria-labelledby="settings-tab-data"
                >
                  <p class="text-[10px] font-medium uppercase tracking-[0.14em] text-[#737373]">数据管理</p>
                  <h3 class="mt-2 text-[20px] font-medium tracking-[-0.025em] text-black">数据库数据与隐私</h3>
                  <div class="mt-5 space-y-3">
                    <div class="flex items-start justify-between gap-5 rounded-xl border border-[#e5e5e5] px-4 py-4">
                      <div class="flex min-w-0 gap-3">
                        <span class="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-[#f5f5f5] text-[#525252]">
                          <svg class="h-4 w-4" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                            <path d="M10 2.5 16 5v4.1c0 3.8-2.3 6.8-6 8.1-3.7-1.3-6-4.3-6-8.1V5l6-2.5Z" stroke="currentColor" stroke-width="1.45" stroke-linejoin="round" />
                            <path d="m7.2 9.9 1.8 1.8 3.8-4" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" />
                          </svg>
                        </span>
                        <div>
                          <p class="text-[12px] font-medium text-black">数据用于优化体验</p>
                          <p class="mt-1 max-w-[420px] text-[10.5px] leading-5 text-[#737373]">
                            允许我们将你的对话内容用于优化 DeepProf 的使用体验。我们保障你的数据隐私安全。
                          </p>
                        </div>
                      </div>
                      <button
                        type="button"
                        role="switch"
                        class="relative mt-0.5 h-6 w-11 shrink-0 rounded-full transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 focus-visible:ring-offset-2"
                        :class="allowUsageData ? 'bg-black' : 'bg-[#d4d4d4]'"
                        :aria-checked="allowUsageData"
                        aria-label="允许将对话内容用于优化体验"
                        @click="allowUsageData = !allowUsageData"
                      >
                        <span
                          class="absolute top-1 h-4 w-4 rounded-full bg-white shadow-sm transition-[left] duration-200"
                          :class="allowUsageData ? 'left-6' : 'left-1'"
                        />
                      </button>
                    </div>

                    <div class="rounded-xl border border-[#e5e5e5] px-4 py-4">
                      <div class="flex items-start justify-between gap-5">
                        <div class="flex min-w-0 gap-3">
                          <span class="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-[#f5f5f5] text-[#525252]">
                            <svg class="h-4 w-4" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                              <path d="M3.5 5.5h13M8 5.5V3.8h4v1.7M5.2 5.5l.7 10.1h8.2l.7-10.1M8.2 8v5M11.8 8v5" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" />
                            </svg>
                          </span>
                          <div>
                            <p class="text-[12px] font-medium text-black">删除所有对话</p>
                            <p class="mt-1 text-[10.5px] leading-5 text-[#737373]">
                              删除数据库中保存的全部对话记录，此操作无法撤销。
                            </p>
                          </div>
                        </div>
                        <button
                          type="button"
                          class="flex h-8 shrink-0 items-center rounded-full border border-[#d4d4d4] bg-white px-3.5 text-[10.5px] font-medium text-[#404040] hover:border-[#a3a3a3] hover:bg-[#fafafa] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                          :disabled="isDeletingConversations"
                          @click="showDeleteConfirm = !showDeleteConfirm"
                        >
                          删除
                        </button>
                      </div>

                      <div
                        v-if="showDeleteConfirm"
                        class="mt-4 flex items-center justify-between gap-4 border-t border-[#e5e5e5] pt-4"
                      >
                        <p class="text-[10.5px] leading-5 text-[#525252]">
                          确认删除全部对话？删除后无法恢复。
                        </p>
                        <div class="flex shrink-0 items-center gap-2">
                          <button
                            type="button"
                            class="h-8 rounded-full px-3 text-[10.5px] font-medium text-[#737373] hover:bg-[#f0f0f0] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                            :disabled="isDeletingConversations"
                            @click="showDeleteConfirm = false"
                          >
                            取消
                          </button>
                          <button
                            type="button"
                            class="h-8 rounded-full bg-black px-3.5 text-[10.5px] font-medium text-white hover:bg-[#262626] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 focus-visible:ring-offset-2"
                            :disabled="isDeletingConversations"
                            @click="deleteAllConversations"
                          >
                            {{ isDeletingConversations ? '正在删除…' : '确认删除' }}
                          </button>
                        </div>
                      </div>
                      <p
                        v-if="deleteConversationsError"
                        class="mt-3 rounded-lg border border-[#e5e5e5] bg-[#fafafa] px-3 py-2 text-[10.5px] leading-5 text-[#525252]"
                        role="alert"
                      >
                        {{ deleteConversationsError }}
                      </p>
                    </div>
                  </div>
                </section>

                <section
                  v-else
                  id="settings-panel-terms"
                  class="px-6 py-5"
                  role="tabpanel"
                  aria-labelledby="settings-tab-terms"
                >
                  <p class="text-[10px] font-medium uppercase tracking-[0.14em] text-[#737373]">服务协议</p>
                  <h3 class="mt-2 text-[20px] font-medium tracking-[-0.025em] text-black">开源软件与第三方服务</h3>
                  <p class="mt-2 max-w-[520px] text-[12px] leading-6 text-[#737373]">
                    DeepProf 项目按其源代码仓库中的许可证提供。部署实例的补充条款应由部署者明确说明。
                  </p>

                  <div class="mt-5 space-y-3">
                    <div class="rounded-xl border border-[#e5e5e5] px-4 py-3.5">
                      <h4 class="text-[12px] font-medium text-black">开源许可</h4>
                      <p class="mt-1.5 text-[10.5px] leading-5 text-[#737373]">
                        使用、修改和分发本项目时，请遵守项目仓库中的开源许可证。
                      </p>
                    </div>
                    <div class="rounded-xl border border-[#e5e5e5] px-4 py-3.5">
                      <h4 class="text-[12px] font-medium text-black">模型服务</h4>
                      <p class="mt-1.5 text-[10.5px] leading-5 text-[#737373]">
                        OpenAI、DeepSeek 或自定义服务由相应提供方独立运营，调用时还需遵守其服务条款和隐私政策。
                      </p>
                    </div>
                    <div class="rounded-xl border border-[#e5e5e5] px-4 py-3.5">
                      <h4 class="text-[12px] font-medium text-black">使用责任</h4>
                      <p class="mt-1.5 text-[10.5px] leading-5 text-[#737373]">
                        请确保有权使用所配置的 API，并对调用产生的费用、内容与数据承担相应责任。
                      </p>
                    </div>
                  </div>
                </section>
              </div>
            </div>

            <footer class="flex shrink-0 items-center justify-between border-t border-[#e5e5e5] bg-[#fafafa] px-6 py-4">
              <button
                type="button"
                class="rounded-full px-4 py-2 text-[12px] font-medium text-[#737373] hover:bg-[#f0f0f0] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                @click="closeModal"
              >
                {{ activeSection === 'general' ? '取消' : '关闭' }}
              </button>
              <div v-if="activeSection === 'general'" class="flex items-center gap-2">
                <span class="mr-1 flex items-center gap-1.5 text-[10.5px] text-[#8d928d]">
                  <span
                    class="h-1.5 w-1.5 rounded-full"
                    :class="
                      testResult
                        ? 'bg-[#16803c]'
                        : testError
                          ? 'bg-[#a3a3a3]'
                          : isTesting
                            ? 'animate-pulse bg-[#525252]'
                            : 'bg-[#a3a3a3]'
                    "
                  />
                  {{
                    isTesting
                      ? '测试中'
                      : testResult
                        ? '已连接'
                        : testError
                          ? '连接失败'
                          : '未测试'
                  }}
                </span>
                <button
                  id="settings-model-test"
                  type="button"
                  class="flex h-9 items-center rounded-full border border-[#d4d4d4] bg-white px-3.5 text-[11px] font-medium text-[#404040] hover:border-[#a3a3a3] hover:bg-[#fafafa] disabled:cursor-not-allowed disabled:opacity-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                  :disabled="!canTest"
                  @click="runConnectionTest"
                >
                  {{ isTesting ? '测试中…' : '测试连接' }}
                </button>
                <button
                  type="submit"
                  form="settings-general-form"
                  class="flex h-9 items-center gap-1.5 rounded-full bg-black px-4 text-[12px] font-medium text-white hover:bg-[#262626] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 focus-visible:ring-offset-2"
                >
                  保存配置
                  <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                    <path d="M4 10h11m-4.5-4.5L15 10l-4.5 4.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                  </svg>
                </button>
              </div>
              <button
                v-else
                type="button"
                class="flex h-9 items-center rounded-full bg-black px-5 text-[12px] font-medium text-white hover:bg-[#262626] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 focus-visible:ring-offset-2"
                @click="closeModal"
              >
                完成
              </button>
            </footer>
          </section>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>
