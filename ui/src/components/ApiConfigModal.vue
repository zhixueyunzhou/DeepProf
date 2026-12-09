<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue'

interface ProviderPreset {
  id: 'openai' | 'deepseek' | 'custom'
  name: string
  description: string
  baseUrl: string
  model: string
}

const props = defineProps<{
  open: boolean
}>()

const emit = defineEmits<{
  close: []
  save: [config: { provider: string; model: string }]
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

function saveConfig() {
  submitted.value = true
  if (!canSave.value) return

  emit('save', {
    provider: selectedProvider.value?.name ?? '自定义',
    model: form.model.trim(),
  })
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
    nextTick(() => baseUrlRef.value?.focus())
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
            class="flex max-h-[calc(100vh-64px)] w-full max-w-[620px] flex-col overflow-hidden rounded-xl border border-[#e5e5e5] bg-white"
            role="dialog"
            aria-modal="true"
            aria-labelledby="api-config-title"
            aria-describedby="api-config-description"
          >
            <header class="flex shrink-0 items-start justify-between border-b border-[#e5e5e5] px-6 py-5">
              <div class="flex items-center gap-3">
                <span class="grid h-10 w-10 place-items-center rounded-full bg-[#f5f5f5] text-black ring-1 ring-[#e5e5e5]">
                  <svg class="h-5 w-5" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <circle cx="8" cy="12" r="3.2" stroke="currentColor" stroke-width="1.7" />
                    <path d="M11.2 12H21m-3 0v3.2M15 12v2.2" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                  </svg>
                </span>
                <div>
                  <h2 id="api-config-title" class="text-[17px] font-medium tracking-[-0.02em] text-black">
                    API 配置
                  </h2>
                  <p id="api-config-description" class="mt-0.5 text-[11.5px] text-[#737373]">
                    连接你自己的模型服务，开始使用 DeepProf
                  </p>
                </div>
              </div>
              <button
                type="button"
                class="grid h-8 w-8 place-items-center rounded-full text-[#737373] hover:bg-[#f0f0f0] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                aria-label="关闭 API 配置"
                @click="closeModal"
              >
                <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="m6 6 12 12M18 6 6 18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
                </svg>
              </button>
            </header>

            <form class="min-h-0 flex-1 overflow-y-auto px-6 py-5" @submit.prevent="saveConfig">
              <div class="mb-5 flex items-start gap-3 rounded-xl border border-[#e5e5e5] bg-[#fafafa] px-3.5 py-3">
                <span class="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full bg-white text-black">
                  <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                    <path d="M10 2.5 16 5v4.1c0 3.8-2.3 6.8-6 8.1-3.7-1.3-6-4.3-6-8.1V5l6-2.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
                    <path d="m7.2 9.9 1.8 1.8 3.8-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
                  </svg>
                </span>
                <p class="text-[11.5px] leading-5 text-[#525252]">
                  请使用你有权访问的 API。密钥仅用于当前浏览器会话，不会上传到 DeepProf 服务器。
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
                    关闭后，刷新页面将需要重新填写。请勿在公共设备上保存 API Key。
                  </span>
                </span>
              </label>

              <div class="mt-4 flex items-center gap-2 border-t border-[#e5e5e5] pt-4 text-[10.5px] text-[#737373]">
                <svg class="h-3.5 w-3.5 shrink-0" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <circle cx="10" cy="10" r="7.2" stroke="currentColor" stroke-width="1.35" />
                  <path d="M10 9v4.2M10 6.5v.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                </svg>
                不同服务商对浏览器请求的支持可能不同，部署时请根据服务商要求配置代理。
              </div>
            </form>

            <footer class="flex shrink-0 items-center justify-between border-t border-[#e5e5e5] bg-[#fafafa] px-6 py-4">
              <button
                type="button"
                class="rounded-full px-4 py-2 text-[12px] font-medium text-[#737373] hover:bg-[#f0f0f0] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                @click="closeModal"
              >
                取消
              </button>
              <div class="flex items-center gap-2">
                <span class="mr-1 flex items-center gap-1.5 text-[10.5px] text-[#8d928d]">
                  <span class="h-1.5 w-1.5 rounded-full bg-[#a3a3a3]" />
                  未连接
                </span>
                <button
                  type="submit"
                  class="flex h-9 items-center gap-1.5 rounded-full bg-black px-4 text-[12px] font-medium text-white hover:bg-[#262626] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 focus-visible:ring-offset-2"
                >
                  保存配置
                  <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                    <path d="M4 10h11m-4.5-4.5L15 10l-4.5 4.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                  </svg>
                </button>
              </div>
            </footer>
          </section>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>
