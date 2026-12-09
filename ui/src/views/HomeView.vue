<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, type ComponentPublicInstance } from 'vue'
import DeepProfMark from '@/components/DeepProfMark.vue'

type MessageRole = 'user' | 'assistant'

interface ChatMessage {
  id: number
  role: MessageRole
  content: string
}

interface RecentChat {
  id: number
  title: string
  group: '今天' | '过去 7 天'
  prompt: string
  answer: string
}

const suggestionCards = [
  {
    eyebrow: '解释概念',
    title: '把复杂问题讲得简单',
    prompt: '用一个生活中的例子，向我解释傅里叶变换的核心思想。',
    accent: 'bg-[#edf6f2] text-[#1b705f]',
    icon: 'sparkles',
  },
  {
    eyebrow: '梳理思路',
    title: '建立清晰的知识框架',
    prompt: '帮我梳理机器学习中监督学习和无监督学习的主要区别。',
    accent: 'bg-[#f4f0e9] text-[#8b6632]',
    icon: 'layers',
  },
  {
    eyebrow: '学习规划',
    title: '制定可执行的学习计划',
    prompt: '我想在 8 周内系统入门深度学习，请帮我制定一个学习计划。',
    accent: 'bg-[#f0f1f8] text-[#59628a]',
    icon: 'route',
  },
] as const

const recentChats: RecentChat[] = [
  {
    id: 1,
    title: '傅里叶变换的直观理解',
    group: '今天',
    prompt: '如何直观理解傅里叶变换？',
    answer:
      '可以把傅里叶变换想象成一套“声音拆解器”：它把一段复杂的信号拆成许多不同频率的简谐波。\n\n就像一道菜尝起来很复杂，但味觉能分辨出酸、甜、苦、咸等基本味道。傅里叶变换做的事情类似：它告诉我们，一个复杂信号里分别包含哪些频率，以及每种频率的强度是多少。\n\n如果你愿意，我们还可以从“转动向量”的几何角度继续深入。',
  },
  {
    id: 2,
    title: '优化我的研究计划',
    group: '今天',
    prompt: '帮我优化一下硕士论文的研究计划。',
    answer:
      '可以把研究计划拆成四个更清晰的层次：研究问题、现有缺口、研究设计与预期贡献。\n\n先明确一个可以被验证的核心问题，再用文献说明这个问题的必要性。研究设计部分建议交代数据来源、对照方案和评价指标，最后将预期贡献对应回研究问题。',
  },
  {
    id: 3,
    title: '线性代数的几何直觉',
    group: '过去 7 天',
    prompt: '矩阵乘法到底在几何上意味着什么？',
    answer:
      '矩阵描述的是空间变换。把一个向量乘以矩阵，就是让这个向量经历旋转、缩放、剪切或投影。\n\n多个矩阵相乘，则是在依次执行这些空间变换。理解这一点后，特征向量就能被看作在某个变换下方向保持不变的“骨架”。',
  },
  {
    id: 4,
    title: '如何高效阅读论文',
    group: '过去 7 天',
    prompt: '怎样高效阅读一篇陌生的学术论文？',
    answer:
      '建议使用三遍阅读法：第一遍只读标题、摘要、图表和结论，判断论文是否值得继续；第二遍理解方法框架和实验设计；第三遍复现关键推导或结果，并记录可迁移的研究思路。',
  },
]

const sidebarCollapsed = ref(false)
const searchQuery = ref('')
const draft = ref('')
const messages = ref<ChatMessage[]>([])
const activeChatId = ref<number | null>(null)
const isThinking = ref(false)
const modelMenuOpen = ref(false)
const selectedModel = ref('学术导师')
const composerRef = ref<HTMLTextAreaElement | null>(null)
const scrollAreaRef = ref<HTMLDivElement | null>(null)
let messageId = 0
let responseTimer: ReturnType<typeof setTimeout> | undefined

const filteredChats = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return recentChats
  return recentChats.filter((chat) => chat.title.toLowerCase().includes(query))
})

const groupedChats = computed(() => {
  return [
    {
      label: '今天' as const,
      chats: filteredChats.value.filter((chat) => chat.group === '今天'),
    },
    {
      label: '过去 7 天' as const,
      chats: filteredChats.value.filter((chat) => chat.group === '过去 7 天'),
    },
  ].filter((group) => group.chats.length > 0)
})

const emptySearch = computed(() => searchQuery.value.trim() && filteredChats.value.length === 0)

function focusComposer() {
  nextTick(() => composerRef.value?.focus())
}

function resetComposerHeight() {
  nextTick(() => {
    if (!composerRef.value) return
    composerRef.value.style.height = 'auto'
  })
}

function resizeComposer() {
  if (!composerRef.value) return
  composerRef.value.style.height = 'auto'
  composerRef.value.style.height = `${Math.min(composerRef.value.scrollHeight, 160)}px`
}

function scrollToBottom() {
  nextTick(() => {
    if (!scrollAreaRef.value) return
    scrollAreaRef.value.scrollTo({
      top: scrollAreaRef.value.scrollHeight,
      behavior: 'smooth',
    })
  })
}

function newChat() {
  if (responseTimer) clearTimeout(responseTimer)
  isThinking.value = false
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  resetComposerHeight()
  focusComposer()
}

function useSuggestion(prompt: string) {
  draft.value = prompt
  resizeComposer()
  sendMessage()
}

function openRecentChat(chat: RecentChat) {
  if (responseTimer) clearTimeout(responseTimer)
  isThinking.value = false
  activeChatId.value = chat.id
  messages.value = [
    { id: ++messageId, role: 'user', content: chat.prompt },
    { id: ++messageId, role: 'assistant', content: chat.answer },
  ]
  scrollToBottom()
}

function buildDemoResponse(question: string) {
  if (question.includes('傅里叶') || question.includes('生活')) {
    return '可以把傅里叶变换想成一台“频率分离器”：它把一段复杂的信号拆成许多不同频率的简谐波。\n\n就像一段和弦听起来很丰富，但音乐家可以分辨出其中包含的各个音高。傅里叶变换会告诉我们：原信号里有哪些频率，它们各自占多大比重。\n\n如果你想继续，我可以再用旋转向量或钢琴和弦的例子，带你建立更直观的几何理解。'
  }

  if (question.includes('深度学习') || question.includes('学习计划')) {
    return '好的，我会按“先建立直觉，再动手实现，最后完成项目”的顺序来规划。\n\n第 1–2 周：掌握神经网络、反向传播与优化基础；第 3–4 周：学习 CNN 与 Transformer；第 5–6 周：完成两个小型实践项目；第 7–8 周：复现一篇论文并整理作品集。\n\n如果你告诉我每周可投入的时间和数学基础，我可以把计划细化到每天。'
  }

  return `这是个很好的切入点。关于“${question.trim()}”，我建议先拆成三个层次：核心概念、具体例子和实际应用。\n\n我可以先帮你厘清最关键的直觉，再结合一个贴近实际的例子说明，最后给出可以继续深入的方向。你希望我们从哪一层开始？`
}

function sendMessage() {
  const content = draft.value.trim()
  if (!content || isThinking.value) return

  messages.value.push({
    id: ++messageId,
    role: 'user',
    content,
  })
  activeChatId.value = null
  draft.value = ''
  resetComposerHeight()
  scrollToBottom()
  isThinking.value = true

  responseTimer = setTimeout(() => {
    messages.value.push({
      id: ++messageId,
      role: 'assistant',
      content: buildDemoResponse(content),
    })
    isThinking.value = false
    scrollToBottom()
  }, 850)
}

function chooseModel(model: string) {
  selectedModel.value = model
  modelMenuOpen.value = false
}

function setComposerRef(element: Element | ComponentPublicInstance | null) {
  composerRef.value = element as HTMLTextAreaElement | null
}

onBeforeUnmount(() => {
  if (responseTimer) clearTimeout(responseTimer)
})
</script>

<template>
  <div class="flex h-screen min-h-[640px] min-w-[900px] overflow-hidden bg-[#fbfbfa] text-[#202321]">
    <aside
      class="relative z-20 flex h-full shrink-0 flex-col border-r border-[#e8e8e4] bg-[#f6f6f3] px-3 py-3 transition-[width] duration-300 ease-out"
      :class="sidebarCollapsed ? 'w-[72px]' : 'w-[272px]'"
    >
      <div class="flex h-11 items-center" :class="sidebarCollapsed ? 'justify-center' : 'justify-between px-1'">
        <button
          class="flex min-w-0 items-center gap-2.5 rounded-xl outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/30"
          type="button"
          :aria-label="sidebarCollapsed ? '展开侧边栏' : 'DeepProf 首页'"
          @click="sidebarCollapsed = !sidebarCollapsed"
        >
          <DeepProfMark :size="34" />
          <span v-if="!sidebarCollapsed" class="truncate text-[17px] font-semibold tracking-[-0.02em] text-[#1e2825]">
            DeepProf
          </span>
        </button>

        <button
          v-if="!sidebarCollapsed"
          class="grid h-8 w-8 place-items-center rounded-lg text-[#737874] transition-colors hover:bg-[#eaeae6] hover:text-[#262b29] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/30"
          type="button"
          aria-label="收起侧边栏"
          @click="sidebarCollapsed = true"
        >
          <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M5 5h14a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Z" stroke="currentColor" stroke-width="1.7" />
            <path d="M9 5v14" stroke="currentColor" stroke-width="1.7" />
          </svg>
        </button>
      </div>

      <div class="mt-2">
        <button
          type="button"
          class="group flex h-11 w-full items-center rounded-xl bg-white text-[14px] font-medium text-[#26312d] shadow-[0_1px_2px_rgba(0,0,0,0.05)] ring-1 ring-[#e6e6e2] transition-all hover:-translate-y-px hover:shadow-[0_5px_14px_rgba(25,35,30,0.07)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/35"
          :class="sidebarCollapsed ? 'justify-center px-0' : 'justify-between px-3.5'"
          aria-label="新建对话"
          @click="newChat"
        >
          <span class="flex items-center gap-2.5">
            <svg class="h-[18px] w-[18px] text-[#176b5b]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" />
            </svg>
            <span v-if="!sidebarCollapsed">新建对话</span>
          </span>
          <span
            v-if="!sidebarCollapsed"
            class="rounded-md bg-[#f3f3f0] px-1.5 py-0.5 text-[10px] font-medium tracking-wide text-[#858984]"
          >
            ⌘ K
          </span>
        </button>
      </div>

      <div class="mt-2">
        <label
          v-if="!sidebarCollapsed"
          class="flex h-10 items-center gap-2.5 rounded-xl px-3 text-[#777c78] transition-colors focus-within:bg-[#ecece8] hover:bg-[#ecece8]"
        >
          <svg class="h-[17px] w-[17px] shrink-0" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.8" />
            <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
          </svg>
          <input
            v-model="searchQuery"
            class="w-full bg-transparent text-[13px] text-[#303632] outline-none placeholder:text-[#8d918e]"
            type="search"
            placeholder="搜索对话"
            aria-label="搜索对话"
          />
        </label>
        <button
          v-else
          class="grid h-10 w-full place-items-center rounded-xl text-[#747975] transition-colors hover:bg-[#eaeae6] hover:text-[#2d3431]"
          type="button"
          aria-label="搜索对话"
          @click="sidebarCollapsed = false"
        >
          <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.8" />
            <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
          </svg>
        </button>
      </div>

      <nav class="mt-2 space-y-0.5" aria-label="主导航">
        <button
          type="button"
          class="flex h-10 w-full items-center gap-3 rounded-xl text-[13px] font-medium text-[#4d5450] transition-colors hover:bg-[#eaeae6]"
          :class="sidebarCollapsed ? 'justify-center' : 'px-3'"
          title="AI 导师"
        >
          <svg class="h-[18px] w-[18px] shrink-0 text-[#6f7571]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="m2.8 8.7 8.3-4.3a2 2 0 0 1 1.8 0l8.3 4.3-9.2 4.8-9.2-4.8Z" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" />
            <path d="M6.2 10.8v4.8c0 1 2.6 2.9 5.8 2.9s5.8-1.9 5.8-2.9v-4.8M21.2 8.8v5.4" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" />
          </svg>
          <span v-if="!sidebarCollapsed">AI 导师</span>
        </button>
        <button
          type="button"
          class="flex h-10 w-full items-center gap-3 rounded-xl text-[13px] font-medium text-[#4d5450] transition-colors hover:bg-[#eaeae6]"
          :class="sidebarCollapsed ? 'justify-center' : 'px-3'"
          title="知识库"
        >
          <svg class="h-[18px] w-[18px] shrink-0 text-[#6f7571]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M4 5.7c2.7-.7 5.3-.2 8 1.3v12c-2.7-1.5-5.3-2-8-1.3v-12ZM20 5.7c-2.7-.7-5.3-.2-8 1.3v12c2.7-1.5 5.3-2 8-1.3v-12Z" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" />
          </svg>
          <span v-if="!sidebarCollapsed">知识库</span>
        </button>
        <button
          type="button"
          class="flex h-10 w-full items-center gap-3 rounded-xl text-[13px] font-medium text-[#4d5450] transition-colors hover:bg-[#eaeae6]"
          :class="sidebarCollapsed ? 'justify-center' : 'px-3'"
          title="学习空间"
        >
          <svg class="h-[18px] w-[18px] shrink-0 text-[#6f7571]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M3.5 7.5A1.5 1.5 0 0 1 5 6h4l2 2h8a1.5 1.5 0 0 1 1.5 1.5v8A1.5 1.5 0 0 1 19 19H5a1.5 1.5 0 0 1-1.5-1.5v-10Z" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" />
          </svg>
          <span v-if="!sidebarCollapsed">学习空间</span>
        </button>
      </nav>

      <div v-if="!sidebarCollapsed" class="mt-5 min-h-0 flex-1 overflow-y-auto pr-0.5">
        <p class="px-3 pb-2 text-[10px] font-semibold uppercase tracking-[0.12em] text-[#9a9e9a]">近期对话</p>
        <div v-if="!emptySearch" class="space-y-4">
          <section v-for="group in groupedChats" :key="group.label">
            <p class="px-3 pb-1 pt-1 text-[10px] font-medium text-[#a3a6a2]">{{ group.label }}</p>
            <button
              v-for="chat in group.chats"
              :key="chat.id"
              type="button"
              class="group flex h-9 w-full items-center gap-2.5 rounded-lg px-3 text-left text-[12.5px] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/25"
              :class="
                activeChatId === chat.id
                  ? 'bg-[#e7e7e2] font-medium text-[#28302d]'
                  : 'text-[#656b67] hover:bg-[#ebebe7] hover:text-[#303632]'
              "
              @click="openRecentChat(chat)"
            >
              <span class="min-w-0 flex-1 truncate">{{ chat.title }}</span>
              <svg
                class="h-3.5 w-3.5 shrink-0 opacity-0 transition-opacity group-hover:opacity-100"
                viewBox="0 0 20 20"
                fill="none"
                aria-hidden="true"
              >
                <circle cx="4" cy="10" r="1.2" fill="currentColor" />
                <circle cx="10" cy="10" r="1.2" fill="currentColor" />
                <circle cx="16" cy="10" r="1.2" fill="currentColor" />
              </svg>
            </button>
          </section>
        </div>
        <div v-else class="px-3 py-5 text-[12px] leading-5 text-[#929690]">
          没有找到匹配的对话
        </div>
      </div>

      <div class="mt-auto border-t border-[#e5e5e0] pt-3">
        <button
          type="button"
          class="flex w-full items-center rounded-xl transition-colors hover:bg-[#eaeae6] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/25"
          :class="sidebarCollapsed ? 'justify-center p-1.5' : 'gap-3 p-2'"
          aria-label="个人账户"
        >
          <span class="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-[#ded8ca] text-[12px] font-semibold text-[#5b5141] ring-1 ring-black/5">
            林
          </span>
          <span v-if="!sidebarCollapsed" class="min-w-0 flex-1 text-left">
            <span class="block truncate text-[12.5px] font-semibold text-[#353b37]">林同学</span>
            <span class="block truncate text-[10.5px] text-[#8c908c]">免费版</span>
          </span>
          <svg
            v-if="!sidebarCollapsed"
            class="h-4 w-4 shrink-0 text-[#8c908c]"
            viewBox="0 0 20 20"
            fill="none"
            aria-hidden="true"
          >
            <circle cx="4" cy="10" r="1.1" fill="currentColor" />
            <circle cx="10" cy="10" r="1.1" fill="currentColor" />
            <circle cx="16" cy="10" r="1.1" fill="currentColor" />
          </svg>
        </button>
      </div>
    </aside>

    <main class="relative flex min-w-0 flex-1 flex-col bg-[#fdfdfc]">
      <header class="flex h-[62px] shrink-0 items-center justify-between border-b border-[#f0f0ed] px-5">
        <div class="relative">
          <button
            type="button"
            class="flex h-9 items-center gap-2 rounded-lg px-2.5 text-[13px] font-semibold text-[#3f4642] transition-colors hover:bg-[#f1f1ee] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/25"
            :aria-expanded="modelMenuOpen"
            @click="modelMenuOpen = !modelMenuOpen"
          >
            <span class="relative">
              <DeepProfMark :size="23" />
              <span class="absolute -bottom-0.5 -right-0.5 h-2 w-2 rounded-full border border-white bg-[#5ca86e]" />
            </span>
            <span>DeepProf</span>
            <span class="font-normal text-[#92968f]">·</span>
            <span class="font-medium text-[#717671]">{{ selectedModel }}</span>
            <svg
              class="h-3.5 w-3.5 text-[#919691] transition-transform"
              :class="{ 'rotate-180': modelMenuOpen }"
              viewBox="0 0 20 20"
              fill="none"
              aria-hidden="true"
            >
              <path d="m5 7.5 5 5 5-5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>

          <div
            v-if="modelMenuOpen"
            class="absolute left-0 top-11 z-30 w-[280px] rounded-2xl border border-[#e8e8e3] bg-white p-1.5 shadow-[0_16px_50px_rgba(25,35,30,0.13)]"
          >
            <p class="px-3 pb-1.5 pt-2 text-[10px] font-semibold uppercase tracking-[0.12em] text-[#9da19c]">
              选择对话模式
            </p>
            <button
              v-for="model in [
                { name: '学术导师', description: '深入讲解概念，建立知识体系', icon: 'graduation' },
                { name: '学习教练', description: '启发式提问，陪你一步步思考', icon: 'message' },
              ]"
              :key="model.name"
              type="button"
              class="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition-colors hover:bg-[#f4f4f1]"
              @click="chooseModel(model.name)"
            >
              <span class="grid h-8 w-8 place-items-center rounded-lg bg-[#edf5f1] text-[#176b5b]">
                <svg v-if="model.icon === 'graduation'" class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="m3 8.6 8.2-4.2c.5-.2 1.1-.2 1.6 0L21 8.6l-9 4.6L3 8.6Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" />
                  <path d="M6.5 10.7v4.8c0 .9 2.5 2.7 5.5 2.7s5.5-1.8 5.5-2.7v-4.8" stroke="currentColor" stroke-width="1.7" />
                </svg>
                <svg v-else class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="M20 11.5a7.5 7.5 0 0 1-8 7.5 8.4 8.4 0 0 1-3.2-.7L4 20l1.6-4.2A7.3 7.3 0 0 1 4.5 12 7.5 7.5 0 0 1 12 4.5h.5a7.5 7.5 0 0 1 7.5 7Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" />
                </svg>
              </span>
              <span class="min-w-0 flex-1">
                <span class="flex items-center gap-1.5 text-[12.5px] font-semibold text-[#343b37]">
                  {{ model.name }}
                  <svg v-if="selectedModel === model.name" class="h-3.5 w-3.5 text-[#176b5b]" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                    <path d="m4.5 10 3.5 3.5 7.5-7.5" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" />
                  </svg>
                </span>
                <span class="mt-0.5 block text-[11px] text-[#8c918c]">{{ model.description }}</span>
              </span>
            </button>
          </div>
        </div>

        <div class="flex items-center gap-1">
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-lg text-[#747a75] transition-colors hover:bg-[#f1f1ee] hover:text-[#343b37] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/25"
            aria-label="分享对话"
          >
            <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path d="M12 15V4m0 0L8 8m4-4 4 4M5 13v5.5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5V13" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-lg text-[#747a75] transition-colors hover:bg-[#f1f1ee] hover:text-[#343b37] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/25"
            aria-label="更多选项"
          >
            <svg class="h-[19px] w-[19px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <circle cx="5" cy="12" r="1.3" fill="currentColor" />
              <circle cx="12" cy="12" r="1.3" fill="currentColor" />
              <circle cx="19" cy="12" r="1.3" fill="currentColor" />
            </svg>
          </button>
        </div>
      </header>

      <div ref="scrollAreaRef" class="min-h-0 flex-1 overflow-y-auto overscroll-contain">
        <div
          v-if="messages.length === 0"
          class="mx-auto flex min-h-full w-full max-w-[1040px] flex-col items-center justify-center px-10 pb-28 pt-8"
        >
          <div class="w-full max-w-[810px] -translate-y-3">
            <div class="mb-7 flex flex-col items-center text-center">
              <div class="relative mb-5">
                <span class="absolute inset-0 scale-150 rounded-full bg-[#176b5b]/10 blur-2xl" />
                <DeepProfMark :size="58" />
              </div>
              <h1 class="text-[30px] font-semibold tracking-[-0.035em] text-[#202723]">
                今天想深入探索什么？
              </h1>
              <p class="mt-2.5 text-[13.5px] leading-6 text-[#7b817c]">
                从一个问题出发，和 DeepProf 一起把知识真正弄懂。
              </p>
            </div>

            <div class="grid grid-cols-3 gap-3">
              <button
                v-for="card in suggestionCards"
                :key="card.eyebrow"
                type="button"
                class="group relative flex min-h-[142px] flex-col rounded-2xl border border-[#e9e9e4] bg-white p-4 text-left shadow-[0_1px_1px_rgba(0,0,0,0.015)] transition-all duration-200 hover:-translate-y-0.5 hover:border-[#d9ddd8] hover:shadow-[0_10px_28px_rgba(30,45,38,0.07)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/30"
                @click="useSuggestion(card.prompt)"
              >
                <span class="grid h-8 w-8 place-items-center rounded-lg" :class="card.accent">
                  <svg v-if="card.icon === 'sparkles'" class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <path d="M12 3.5c.4 4.4 2.1 6.1 6.5 6.5-4.4.4-6.1 2.1-6.5 6.5-.4-4.4-2.1-6.1-6.5-6.5 4.4-.4 6.1-2.1 6.5-6.5ZM19 15.5c.2 2 1 2.8 3 3-2 .2-2.8 1-3 3-.2-2-1-2.8-3-3 2-.2 2.8-1 3-3Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
                  </svg>
                  <svg v-else-if="card.icon === 'layers'" class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <path d="m12 4 8 4-8 4-8-4 8-4Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" />
                    <path d="m4 12 8 4 8-4M4 16l8 4 8-4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
                  </svg>
                  <svg v-else class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <circle cx="6" cy="6" r="2" stroke="currentColor" stroke-width="1.6" />
                    <circle cx="18" cy="18" r="2" stroke="currentColor" stroke-width="1.6" />
                    <path d="M8 6h4a3 3 0 0 1 3 3v2a3 3 0 0 0 3 3M12 18H8a3 3 0 0 1-3-3v-2a3 3 0 0 0-3-3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                  </svg>
                </span>
                <span class="mt-4 text-[10px] font-semibold uppercase tracking-[0.12em] text-[#9a9f99]">{{ card.eyebrow }}</span>
                <span class="mt-1 text-[13px] font-semibold leading-5 text-[#343b37]">{{ card.title }}</span>
                <span class="mt-auto pt-3 text-[11px] leading-[18px] text-[#8a8f8a]">
                  {{ card.prompt }}
                </span>
                <span class="absolute right-4 top-4 grid h-6 w-6 place-items-center rounded-full text-[#b2b5b0] opacity-0 transition-all group-hover:translate-x-0 group-hover:bg-[#f4f4f1] group-hover:text-[#59615c] group-hover:opacity-100">
                  <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                    <path d="M4 10h11m-4.5-4.5L15 10l-4.5 4.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                  </svg>
                </span>
              </button>
            </div>
          </div>
        </div>

        <div v-else class="mx-auto w-full max-w-[790px] px-6 py-9">
          <template v-for="message in messages" :key="message.id">
            <div v-if="message.role === 'user'" class="mb-8 flex justify-end">
              <div class="max-w-[76%] rounded-[22px] rounded-br-md bg-[#f0f0ec] px-4.5 py-3 text-[14px] leading-6 text-[#303633]">
                {{ message.content }}
              </div>
            </div>
            <div v-else class="mb-9 flex items-start gap-3.5">
              <DeepProfMark :size="29" class="mt-0.5" />
              <div class="min-w-0 flex-1">
                <p class="mb-2 text-[12px] font-semibold text-[#3d4540]">DeepProf</p>
                <div class="whitespace-pre-wrap text-[14px] leading-[1.8] text-[#343a36]">
                  {{ message.content }}
                </div>
                <div class="mt-3 flex items-center gap-0.5">
                  <button
                    type="button"
                    class="grid h-7 w-7 place-items-center rounded-md text-[#a0a49f] transition-colors hover:bg-[#f2f2ef] hover:text-[#626863]"
                    aria-label="复制回复"
                  >
                    <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <rect x="7" y="6" width="9" height="10" rx="1.5" stroke="currentColor" stroke-width="1.4" />
                      <path d="M13 6V4.5A1.5 1.5 0 0 0 11.5 3h-7A1.5 1.5 0 0 0 3 4.5v8A1.5 1.5 0 0 0 4.5 14H7" stroke="currentColor" stroke-width="1.4" />
                    </svg>
                  </button>
                  <button
                    type="button"
                    class="grid h-7 w-7 place-items-center rounded-md text-[#a0a49f] transition-colors hover:bg-[#f2f2ef] hover:text-[#626863]"
                    aria-label="有帮助"
                  >
                    <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="M6.5 9 9 3.5c.2-.4.6-.5 1-.5.9 0 1.5.8 1.3 1.7L10.8 8H16a1.3 1.3 0 0 1 1.3 1.6l-1 5A1.4 1.4 0 0 1 15 16H6.5V9ZM6.5 9H3v7h3.5V9Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
                    </svg>
                  </button>
                  <button
                    type="button"
                    class="grid h-7 w-7 place-items-center rounded-md text-[#a0a49f] transition-colors hover:bg-[#f2f2ef] hover:text-[#626863]"
                    aria-label="没有帮助"
                  >
                    <svg class="h-3.5 w-3.5 rotate-180" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="M6.5 9 9 3.5c.2-.4.6-.5 1-.5.9 0 1.5.8 1.3 1.7L10.8 8H16a1.3 1.3 0 0 1 1.3 1.6l-1 5A1.4 1.4 0 0 1 15 16H6.5V9ZM6.5 9H3v7h3.5V9Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </template>

          <div v-if="isThinking" class="mb-9 flex items-start gap-3.5">
            <DeepProfMark :size="29" class="mt-0.5" />
            <div class="flex h-7 items-center gap-1.5" aria-label="DeepProf 正在思考">
              <span class="thinking-dot" />
              <span class="thinking-dot [animation-delay:150ms]" />
              <span class="thinking-dot [animation-delay:300ms]" />
            </div>
          </div>
        </div>
      </div>

      <div class="shrink-0 bg-gradient-to-t from-[#fdfdfc] via-[#fdfdfc] to-[#fdfdfc]/0 px-6 pb-3 pt-2">
        <form
          class="mx-auto w-full max-w-[790px] rounded-[26px] border border-[#ddddd8] bg-white px-3 pb-2.5 pt-2.5 shadow-[0_8px_30px_rgba(32,45,38,0.08)] transition-shadow focus-within:border-[#c7cec8] focus-within:shadow-[0_10px_38px_rgba(32,45,38,0.11)]"
          @submit.prevent="sendMessage"
        >
          <label for="chat-input" class="sr-only">向 DeepProf 提问</label>
          <textarea
            id="chat-input"
            ref="setComposerRef"
            v-model="draft"
            rows="1"
            class="block max-h-40 min-h-[30px] w-full resize-none bg-transparent px-2.5 pt-1 text-[14px] leading-6 text-[#2d3430] outline-none placeholder:text-[#9a9e99]"
            placeholder="向 DeepProf 提问"
            @input="resizeComposer"
            @keydown.enter.exact.prevent="sendMessage"
          />
          <div class="mt-1.5 flex items-center justify-between">
            <div class="flex items-center gap-1">
              <button
                type="button"
                class="grid h-8 w-8 place-items-center rounded-full text-[#767c77] transition-colors hover:bg-[#f1f1ee] hover:text-[#343b37] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/25"
                aria-label="添加附件"
              >
                <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
                </svg>
              </button>
              <button
                type="button"
                class="flex h-8 items-center gap-1.5 rounded-full px-2.5 text-[11.5px] font-medium text-[#6f7570] transition-colors hover:bg-[#f1f2ef] hover:text-[#343b37]"
              >
                <svg class="h-3.5 w-3.5 text-[#176b5b]" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <path d="M10 2.5c.3 3.7 1.8 5.2 5.5 5.5-3.7.3-5.2 1.8-5.5 5.5-.3-3.7-1.8-5.2-5.5-5.5 3.7-.3 5.2-1.8 5.5-5.5ZM16 13.2c.1 1.4.8 2.1 2.2 2.2-1.4.1-2.1.8-2.2 2.2-.1-1.4-.8-2.1-2.2-2.2 1.4-.1 2.1-.8 2.2-2.2Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
                </svg>
                深度思考
              </button>
            </div>
            <div class="flex items-center gap-1.5">
              <button
                type="button"
                class="grid h-8 w-8 place-items-center rounded-full text-[#767c77] transition-colors hover:bg-[#f1f1ee] hover:text-[#343b37] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/25"
                aria-label="语音输入"
              >
                <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <rect x="9" y="3" width="6" height="11" rx="3" stroke="currentColor" stroke-width="1.7" />
                  <path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                </svg>
              </button>
              <button
                type="submit"
                class="grid h-8 w-8 place-items-center rounded-full bg-[#176b5b] text-white shadow-sm transition-all hover:bg-[#115b4d] disabled:cursor-not-allowed disabled:bg-[#e7e8e4] disabled:text-[#a6aaa5] disabled:shadow-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#176b5b]/35 focus-visible:ring-offset-2"
                :disabled="!draft.trim() || isThinking"
                aria-label="发送消息"
              >
                <svg class="h-[17px] w-[17px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="M12 19V5m0 0-5.5 5.5M12 5l5.5 5.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </button>
            </div>
          </div>
        </form>
        <p class="mt-2 text-center text-[10.5px] text-[#a1a59f]">
          DeepProf 可能会犯错。请核查重要信息。
        </p>
      </div>
    </main>
  </div>
</template>

<style scoped>
.thinking-dot {
  width: 5px;
  height: 5px;
  border-radius: 999px;
  background: #8a918c;
  animation: thinking 1.2s ease-in-out infinite;
}

@keyframes thinking {
  0%,
  60%,
  100% {
    opacity: 0.35;
    transform: translateY(0);
  }
  30% {
    opacity: 1;
    transform: translateY(-3px);
  }
}
</style>
