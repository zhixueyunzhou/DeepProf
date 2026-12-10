<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  ref,
  watch,
  type ComponentPublicInstance,
} from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ApiConfigModal from '@/components/ApiConfigModal.vue'
import DeepProfMark from '@/components/DeepProfMark.vue'
import MajorMentorAvatar from '@/components/MajorMentorAvatar.vue'
import MentorPortraitPanel from '@/components/MentorPortraitPanel.vue'
import MentorSelection from '@/components/MentorSelection.vue'
import { majorMentors, type MentorProfile } from '@/data/mentors'

type MessageRole = 'user' | 'assistant'
type WorkspaceView = 'chat' | 'mentors' | 'generator'

function resolveWorkspaceView(value: unknown): WorkspaceView {
  return value === 'mentors' || value === 'generator' ? value : 'chat'
}

interface ChatMessage {
  id: number
  role: MessageRole
  content: string
}

interface RecentChat {
  id: number
  title: string
  group: '今天' | '过去 7 天'
  category: string
  major: string
  prompt: string
  answer: string
}

const suggestionCards = [
  {
    eyebrow: '解释概念',
    title: '把复杂问题讲得简单',
    prompt: '用一个生活中的例子，向我解释傅里叶变换的核心思想。',
    accent: 'bg-[#f5f5f5] text-[#0a0a0a]',
    icon: 'sparkles',
  },
  {
    eyebrow: '梳理思路',
    title: '建立清晰的知识框架',
    prompt: '帮我梳理机器学习中监督学习和无监督学习的主要区别。',
    accent: 'bg-[#f5f5f5] text-[#404040]',
    icon: 'layers',
  },
  {
    eyebrow: '学习规划',
    title: '制定可执行的学习计划',
    prompt: '我想在 8 周内系统入门深度学习，请帮我制定一个学习计划。',
    accent: 'bg-[#f5f5f5] text-[#262626]',
    icon: 'route',
  },
] as const

const mentorPromptMap: Record<string, string[]> = {
  哲学: [
    '用思想实验解释“自由意志”，并说明不同立场的主要分歧。',
    '比较功利主义与义务论在道德判断上的核心差异。',
    '帮我检查一段关于“存在的意义”的论证逻辑。',
  ],
  经济学: [
    '用供求模型解释一项价格管制政策可能带来的影响。',
    '分析利率变化会通过哪些路径影响普通家庭。',
    '帮我读懂一篇计量经济学论文中的识别策略。',
  ],
  法学: [
    '用请求权基础方法分析一个合同纠纷案例。',
    '比较法律解释中目的解释与文义解释的适用边界。',
    '帮我训练一段结构清晰的法律论证。',
  ],
  教育学: [
    '用建构主义学习理论解释学生为什么会形成错误概念。',
    '帮我设计一节以问题驱动的小组学习课。',
    '如何判断一项教育实验是否真正有效？',
  ],
  文学: [
    '细读一段文本，帮我分析意象与叙事视角。',
    '比较两部作品如何处理“离开故乡”这一主题。',
    '修改一段文学评论，让论点更集中、证据更充分。',
  ],
  历史学: [
    '分析一场历史事件背后的长期结构与短期诱因。',
    '比较两份立场不同的史料，应该如何处理它们的可信度？',
    '帮我从选题、史料和论证三个层面规划一篇历史论文。',
  ],
  理学: [
    '用直观的例子解释傅里叶变换到底在做什么。',
    '从空间变换的角度解释矩阵乘法和特征向量。',
    '帮我设计一个可以验证守恒定律的物理实验。',
  ],
  工学: [
    '把 Transformer 的核心机制拆解成我能理解的工程模块。',
    '帮我设计一个全栈项目，并说明关键技术选型。',
    '我的系统响应很慢，应该如何定位和优化？',
  ],
  农学: [
    '从生态系统角度分析一种作物病害的形成机制。',
    '帮我设计一个田间对照实验并确定评价指标。',
    '比较传统农业与精准农业在资源利用上的差异。',
  ],
  医学: [
    '从病理机制出发解释一种常见疾病的临床表现。',
    '帮我梳理一个病例中的关键鉴别诊断思路。',
    '如何快速判断一篇临床研究论文的证据等级？',
  ],
  管理学: [
    '用商业画布分析一家公司的价值创造逻辑。',
    '帮我拆解一个组织协作效率低下的问题。',
    '比较几种市场进入策略的风险与适用条件。',
  ],
  艺术学: [
    '从形式、媒介和语境三个层面分析一件艺术作品。',
    '帮我梳理现代主义设计的主要风格与思想变化。',
    '我的创作缺少重点，应该怎样调整构图和叙事？',
  ],
}

const recentChats = ref<RecentChat[]>([
  {
    id: 1,
    title: '傅里叶变换的直观理解',
    group: '今天',
    category: '工学',
    major: '电子信息工程',
    prompt: '如何直观理解傅里叶变换？',
    answer:
      '可以把傅里叶变换想象成一套“声音拆解器”：它把一段复杂的信号拆成许多不同频率的简谐波。\n\n就像一道菜尝起来很复杂，但味觉能分辨出酸、甜、苦、咸等基本味道。傅里叶变换做的事情类似：它告诉我们，一个复杂信号里分别包含哪些频率，以及每种频率的强度是多少。\n\n如果你愿意，我们还可以从“转动向量”的几何角度继续深入。',
  },
  {
    id: 2,
    title: '优化我的研究计划',
    group: '今天',
    category: '管理学',
    major: '工商管理',
    prompt: '帮我优化一下硕士论文的研究计划。',
    answer:
      '可以把研究计划拆成四个更清晰的层次：研究问题、现有缺口、研究设计与预期贡献。\n\n先明确一个可以被验证的核心问题，再用文献说明这个问题的必要性。研究设计部分建议交代数据来源、对照方案和评价指标，最后将预期贡献对应回研究问题。',
  },
  {
    id: 3,
    title: '线性代数的几何直觉',
    group: '过去 7 天',
    category: '理学',
    major: '数学与应用数学',
    prompt: '矩阵乘法到底在几何上意味着什么？',
    answer:
      '矩阵描述的是空间变换。把一个向量乘以矩阵，就是让这个向量经历旋转、缩放、剪切或投影。\n\n多个矩阵相乘，则是在依次执行这些空间变换。理解这一点后，特征向量就能被看作在某个变换下方向保持不变的“骨架”。',
  },
  {
    id: 4,
    title: '如何高效阅读论文',
    group: '过去 7 天',
    category: '理学',
    major: '信息与计算科学',
    prompt: '怎样高效阅读一篇陌生的学术论文？',
    answer:
      '建议使用三遍阅读法：第一遍只读标题、摘要、图表和结论，判断论文是否值得继续；第二遍理解方法框架和实验设计；第三遍复现关键推导或结果，并记录可迁移的研究思路。',
  },
])

const sidebarCollapsed = ref(false)
const searchQuery = ref('')
const draft = ref('')
const messages = ref<ChatMessage[]>([])
const activeChatId = ref<number | null>(null)
const isThinking = ref(false)
const chatSearchOpen = ref(false)
const chatSearchInput = ref<HTMLInputElement | null>(null)
const route = useRoute()
const router = useRouter()
const workspaceView = ref<WorkspaceView>(resolveWorkspaceView(route.query.view))
const selectedMentorId = ref(majorMentors[0]?.id ?? '')
const generatedMentor = ref<MentorProfile | null>(null)
const mentorCategory = ref('全部学科')
const mentorClass = ref('全部专业类')
const mentorSearchQuery = ref('')
const mentorCategoryOptions = [
  '全部学科',
  ...new Set(majorMentors.map((mentor) => mentor.category)),
]
const mentorClassOptions = computed(() => [
  '全部专业类',
  ...new Set(
    majorMentors
      .filter(
        (mentor) =>
          mentorCategory.value === '全部学科' || mentor.category === mentorCategory.value,
      )
      .map((mentor) => mentor.className),
  ),
])
const selectedMentor = computed<MentorProfile>(() => {
  if (generatedMentor.value?.id === selectedMentorId.value) return generatedMentor.value
  return majorMentors.find((mentor) => mentor.id === selectedMentorId.value) ?? majorMentors[0]!
})
const generatorName = ref('')
const generatorDirection = ref('')
const generatorStyle = ref('启发追问型')
const apiConfigOpen = ref(false)
const configuredApi = ref<{ provider: string; model: string } | null>(null)
const composerRef = ref<HTMLTextAreaElement | null>(null)
const scrollAreaRef = ref<HTMLDivElement | null>(null)
let messageId = 0
let responseTimer: ReturnType<typeof setTimeout> | undefined

const filteredChats = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return recentChats.value
  return recentChats.value.filter((chat) => chat.title.toLowerCase().includes(query))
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

const activeSuggestionCards = computed(() => {
  const prompts = mentorPromptMap[selectedMentor.value.category]
  if (!prompts) return suggestionCards

  return suggestionCards.map((card, index) => ({
    ...card,
    prompt: prompts[index] ?? card.prompt,
  }))
})

watch(mentorCategory, () => {
  mentorClass.value = '全部专业类'
})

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

function setWorkspaceView(view: WorkspaceView) {
  workspaceView.value = view
  void router.replace({
    name: 'chat',
    query: view === 'chat' ? {} : { view },
  })
}

function openChatSearch() {
  chatSearchOpen.value = true
  nextTick(() => chatSearchInput.value?.focus())
}

function closeChatSearch() {
  chatSearchOpen.value = false
  searchQuery.value = ''
}

function newChat() {
  if (responseTimer) clearTimeout(responseTimer)
  isThinking.value = false
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  setWorkspaceView('chat')
  resetComposerHeight()
}

function deleteAllConversations() {
  if (responseTimer) clearTimeout(responseTimer)
  isThinking.value = false
  recentChats.value = []
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  searchQuery.value = ''
  setWorkspaceView('chat')
  resetComposerHeight()
}

function useSuggestion(prompt: string) {
  draft.value = prompt
  resizeComposer()
  sendMessage()
}

function openRecentChat(chat: RecentChat) {
  if (responseTimer) clearTimeout(responseTimer)
  isThinking.value = false
  const mentor = majorMentors.find((item) => item.major === chat.major)
  if (!mentor) return

  generatedMentor.value = null
  selectedMentorId.value = mentor.id
  setWorkspaceView('chat')
  activeChatId.value = chat.id
  messages.value = [
    { id: ++messageId, role: 'user', content: chat.prompt },
    { id: ++messageId, role: 'assistant', content: chat.answer },
  ]
  scrollToBottom()
}

function goToMentorSelection() {
  if (responseTimer) clearTimeout(responseTimer)
  isThinking.value = false
  activeChatId.value = null
  setWorkspaceView('mentors')
}

function selectMentor(mentor: MentorProfile) {
  if (responseTimer) clearTimeout(responseTimer)
  generatedMentor.value = null
  selectedMentorId.value = mentor.id
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  setWorkspaceView('chat')
  focusComposer()
}

function openGenerator() {
  if (responseTimer) clearTimeout(responseTimer)
  isThinking.value = false
  setWorkspaceView('generator')
}

function generateMentor() {
  const name = generatorName.value.trim() || '知远导师'
  const direction = generatorDirection.value.trim() || '跨学科学习'
  const style = generatorStyle.value
  generatedMentor.value = {
    id: 'generated-mentor',
    category: direction,
    className: '自定义导师',
    major: direction,
    majorCode: 'CUSTOM',
    name,
    title: `${style.replace('型', '')}导师`,
    personality: '开放、耐心、善于追问',
    tagline: `围绕${direction}展开对话`,
    description: `一位按照你的描述生成的${direction}学习伙伴`,
    greeting: `你好，我是${name}。我们从你在${direction}中真正想弄明白的问题开始吧`,
    methods: ['问题拆解', '连续追问'],
    focus: direction,
    avatarSeed: 12,
    styleLabel: style,
    styleTone: 'bg-[#f5f5f5] text-[#262626]',
  }
  selectedMentorId.value = generatedMentor.value.id
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  setWorkspaceView('chat')
  focusComposer()
}

function goHome() {
  router.push({ name: 'home' })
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

function saveApiConfig(config: { provider: string; model: string }) {
  configuredApi.value = config
  apiConfigOpen.value = false
}

function setComposerRef(element: Element | ComponentPublicInstance | null) {
  composerRef.value = element as HTMLTextAreaElement | null
}

onBeforeUnmount(() => {
  if (responseTimer) clearTimeout(responseTimer)
})
</script>

<template>
  <div class="flex h-screen min-h-[640px] min-w-[1024px] overflow-hidden bg-white text-[#0a0a0a]">
    <aside
      class="relative z-20 flex h-full shrink-0 flex-col border-r border-[#e5e5e5] bg-[#fafafa] px-3 py-3 transition-[width] duration-300 ease-out"
      :class="sidebarCollapsed ? 'w-[72px]' : 'w-[272px]'"
    >
      <div class="flex h-11 items-center" :class="sidebarCollapsed ? 'justify-center' : 'justify-between px-1'">
        <button
          class="flex min-w-0 items-center gap-2.5 rounded-xl outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
          type="button"
          :aria-label="sidebarCollapsed ? '展开侧边栏' : '返回首页'"
          @click="sidebarCollapsed ? (sidebarCollapsed = false) : goHome()"
        >
          <DeepProfMark :size="34" />
          <span v-if="!sidebarCollapsed" class="truncate text-[17px] font-medium tracking-[-0.02em] text-black">
            DeepProf
          </span>
        </button>

        <div v-if="!sidebarCollapsed" class="flex items-center gap-1">
          <button
            class="grid h-8 w-8 place-items-center rounded-full text-[#737373] transition-colors hover:bg-[#e5e5e5] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
            type="button"
            aria-label="搜索对话"
            @click="openChatSearch"
          >
            <svg class="h-[17px] w-[17px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.8" />
              <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
            </svg>
          </button>
          <button
            class="grid h-8 w-8 place-items-center rounded-full text-[#737373] transition-colors hover:bg-[#e5e5e5] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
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
      </div>

      <div class="mt-5">
        <button
          type="button"
          class="flex h-11 w-full items-center justify-center rounded-full border border-[#e5e5e5] bg-white px-3.5 text-[14px] font-medium text-black hover:bg-[#f5f5f5] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
          aria-label="开启新对话"
          @click="newChat"
        >
          <span class="flex items-center justify-center gap-2.5">
            <svg class="h-[18px] w-[18px] text-black" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" />
            </svg>
            <span v-if="!sidebarCollapsed">开启新对话</span>
          </span>
        </button>
      </div>

      <nav class="mt-2 space-y-0.5" aria-label="主导航">
        <button
          type="button"
          class="flex h-10 w-full items-center gap-3 rounded-full text-[13px] font-medium transition-colors"
          :class="[
            sidebarCollapsed ? 'justify-center' : 'px-3',
            workspaceView === 'mentors'
              ? 'bg-[#e5e5e5] text-black'
              : 'text-[#525252] hover:bg-[#f0f0f0]'
          ]"
          title="选择导师"
          @click="goToMentorSelection"
        >
          <svg class="h-[18px] w-[18px] shrink-0 text-[#525252]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="m2.8 8.7 8.3-4.3a2 2 0 0 1 1.8 0l8.3 4.3-9.2 4.8-9.2-4.8Z" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" />
            <path d="M6.2 10.8v4.8c0 1 2.6 2.9 5.8 2.9s5.8-1.9 5.8-2.9v-4.8M21.2 8.8v5.4" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" />
          </svg>
          <span v-if="!sidebarCollapsed">选择导师</span>
        </button>
        <button
          type="button"
          class="flex h-10 w-full items-center gap-3 rounded-full text-[13px] font-medium transition-colors"
          :class="[
            sidebarCollapsed ? 'justify-center' : 'px-3',
            workspaceView === 'generator'
              ? 'bg-[#e5e5e5] text-black'
              : 'text-[#525252] hover:bg-[#f0f0f0]'
          ]"
          title="导师生成器"
          @click="openGenerator"
        >
          <svg class="h-[18px] w-[18px] shrink-0 text-[#525252]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="m12 3 1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8L12 3ZM18.5 15l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9.9-2.1Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
          </svg>
          <span v-if="!sidebarCollapsed">导师生成器</span>
        </button>
      </nav>

      <div v-if="!sidebarCollapsed" class="mt-5 min-h-0 flex-1 overflow-y-auto pr-0.5">
        <p class="px-3 pb-2 text-[10px] font-medium uppercase tracking-[0.12em] text-[#a3a3a3]">最近学习</p>
        <div v-if="recentChats.length === 0" class="px-3 py-5 text-[12px] leading-5 text-[#737373]">
          暂无对话记录
        </div>
        <div v-else-if="!emptySearch" class="space-y-4">
          <section v-for="group in groupedChats" :key="group.label">
            <p class="px-3 pb-1 pt-1 text-[10px] font-medium text-[#a3a3a3]">{{ group.label }}</p>
            <button
              v-for="chat in group.chats"
              :key="chat.id"
              type="button"
              class="group flex h-9 w-full items-center gap-2.5 rounded-full px-3 text-left text-[12.5px] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
              :class="
                activeChatId === chat.id
                  ? 'bg-[#e5e5e5] font-medium text-black'
                  : 'text-[#525252] hover:bg-[#f0f0f0] hover:text-black'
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
        <div v-else class="px-3 py-5 text-[12px] leading-5 text-[#737373]">
          没有找到匹配的对话
        </div>
      </div>

      <div class="mt-auto border-t border-[#e5e5e5] pt-3">
        <button
          type="button"
          class="flex w-full items-center rounded-full transition-colors hover:bg-[#f0f0f0] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
          :class="sidebarCollapsed ? 'justify-center p-1.5' : 'gap-3 p-2'"
          aria-label="打开系统设置"
          @click="apiConfigOpen = true"
        >
          <span class="relative grid h-8 w-8 shrink-0 place-items-center rounded-full bg-[#e5e5e5] text-[11px] font-medium text-black ring-1 ring-[#d4d4d4]">
            <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path d="M9.7 4.5h4.6l.7 2.2c.6.2 1.1.5 1.6.9l2.2-.8 2.3 4-1.7 1.6a8 8 0 0 1 0 1.8l1.7 1.6-2.3 4-2.2-.8c-.5.4-1 .7-1.6.9l-.7 2.2H9.7l-.7-2.2c-.6-.2-1.1-.5-1.6-.9l-2.2.8-2.3-4 1.7-1.6a8 8 0 0 1 0-1.8L2.9 10.8l2.3-4 2.2.8c.5-.4 1-.7 1.6-.9l.7-2.2Z" stroke="currentColor" stroke-width="1.45" stroke-linejoin="round" />
              <circle cx="12" cy="12" r="2.8" stroke="currentColor" stroke-width="1.45" />
            </svg>
            <span
              class="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border-2 border-[#f6f6f3]"
              :class="configuredApi ? 'bg-black' : 'bg-[#a3a3a3]'"
            />
          </span>
          <span v-if="!sidebarCollapsed" class="min-w-0 flex-1 text-left">
            <span class="block truncate text-[12.5px] font-medium text-black">
              系统设置
            </span>
            <span class="block truncate text-[10.5px] text-[#8c908c]">
              {{ configuredApi ? `${configuredApi.provider} · ${configuredApi.model}` : '配置模型服务与运行参数' }}
            </span>
          </span>
          <svg
            v-if="!sidebarCollapsed"
            class="h-3.5 w-3.5 shrink-0 text-[#8c908c]"
            viewBox="0 0 20 20"
            fill="none"
            aria-hidden="true"
          >
            <path d="m7.5 5 5 5-5 5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
        </button>
      </div>
    </aside>

    <main class="relative flex min-w-0 flex-1 flex-col bg-white">
      <header class="flex h-[62px] shrink-0 items-center justify-between border-b border-[#e5e5e5] px-5">
        <div v-if="workspaceView === 'chat'" class="flex h-9 items-center gap-2 rounded-full border border-[#e5e5e5] bg-[#fafafa] px-3 text-[13px]">
          <MajorMentorAvatar :mentor="selectedMentor" :size="23" />
          <span class="font-medium text-black">{{ selectedMentor.name }}</span>
          <span class="text-[#a3a3a3]">·</span>
          <span class="font-normal text-[#737373]">{{ selectedMentor.title }}</span>
          <span class="ml-0.5 rounded-full bg-[#e5e5e5] px-2 py-0.5 text-[9px] font-medium text-[#525252]">
            {{ selectedMentor.category }}
          </span>
        </div>
        <div v-else class="flex h-9 items-center gap-2.5 rounded-lg px-2.5 text-[13px]">
          <span class="grid h-6 w-6 place-items-center rounded-full bg-[#f0f0f0] text-black">
            <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
              <path d="m10 2.5 1.4 3.4 3.4 1.4-3.4 1.4L10 12l-1.4-3.3-3.4-1.4 3.4-1.4L10 2.5ZM15.5 12l.8 1.9 1.9.8-1.9.8-.8 1.9-.8-1.9-1.9-.8 1.9-.8.8-1.9Z" stroke="currentColor" stroke-width="1.35" stroke-linejoin="round" />
            </svg>
          </span>
          <span class="font-medium text-black">
            {{ workspaceView === 'mentors' ? '选择导师' : '导师生成器' }}
          </span>
        </div>

      </header>

      <section
        v-if="workspaceView === 'mentors'"
        class="min-h-0 flex-1 overflow-y-auto"
      >
        <div class="flex min-h-full w-full flex-col">
          <div class="px-8 pt-6 lg:px-12 2xl:px-16">
            <div class="mx-auto w-full max-w-[1500px]">
              <div class="flex items-end justify-between gap-5">
              <div>
                <p class="text-[10px] font-medium uppercase tracking-[0.14em] text-[#737373]">选择导师</p>
                <h1 class="mt-2 text-[25px] font-medium tracking-[-0.035em] text-black">
                  学科分类
                </h1>
              </div>
              <label class="flex h-10 w-[280px] items-center gap-2.5 rounded-full border border-[#e5e5e5] bg-white px-4 focus-within:border-[#a3a3a3] focus-within:ring-2 focus-within:ring-[#3b82f6]/50">
                <svg class="h-4 w-4 shrink-0 text-[#737373]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.8" />
                  <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
                </svg>
                <input
                  v-model="mentorSearchQuery"
                  class="h-full min-w-0 flex-1 bg-transparent text-[12px] text-black outline-none placeholder:text-[#a3a3a3]"
                  type="search"
                  placeholder="搜索导师"
                  aria-label="搜索导师"
                />
                <button
                  v-if="mentorSearchQuery"
                  type="button"
                  class="grid h-5 w-5 shrink-0 place-items-center rounded-full text-[#737373] hover:bg-[#f0f0f0] hover:text-black"
                  aria-label="清除导师搜索"
                  @click="mentorSearchQuery = ''"
                >
                  <svg class="h-3 w-3" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                    <path d="m6 6 8 8m0-8-8 8" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                  </svg>
                </button>
              </label>
            </div>
            <div class="mt-4 flex flex-wrap gap-2">
              <button
                v-for="category in mentorCategoryOptions"
                :key="category"
                type="button"
                class="min-h-8 rounded-full border px-3 text-[10px] font-medium"
                :class="
                  mentorCategory === category
                    ? 'border-black bg-black text-white'
                    : 'border-[#e5e5e5] bg-white text-[#525252] hover:border-[#a3a3a3] hover:text-black'
                "
                @click="mentorCategory = category"
              >
                {{ category }}
              </button>
            </div>
            <div
              v-if="mentorCategory !== '全部学科'"
              class="mt-3 flex flex-wrap items-center gap-2 border-t border-[#e5e5e5] pt-3"
            >
              <span class="mr-1 text-[10px] font-medium text-[#737373]">专业类</span>
              <button
                v-for="className in mentorClassOptions"
                :key="className"
                type="button"
                class="min-h-7 rounded-full border px-2.5 text-[9.5px] font-medium"
                :class="
                  mentorClass === className
                    ? 'border-black bg-black text-white'
                    : 'border-[#e5e5e5] bg-white text-[#525252] hover:border-[#a3a3a3] hover:text-black'
                "
                @click="mentorClass = className"
              >
                {{ className }}
              </button>
            </div>
            </div>
          </div>

          <div class="mt-5 w-full flex-1 px-8 pb-8 lg:px-12 2xl:px-16">
            <MentorSelection
              :search-query="mentorSearchQuery"
              :category="mentorCategory"
              :major-class="mentorClass"
              teaching-style="全部风格"
              @select="selectMentor"
            />
          </div>
        </div>
      </section>

      <section
        v-else-if="workspaceView === 'generator'"
        class="min-h-0 flex-1 overflow-y-auto px-6 py-8"
      >
        <div class="mx-auto w-full max-w-[760px]">
          <div class="flex items-start justify-between gap-6">
            <div>
              <p class="text-[10px] font-medium uppercase tracking-[0.14em] text-[#737373]">导师生成器</p>
              <h1 class="mt-2 text-[28px] font-medium tracking-[-0.04em] text-black">
                创建一个属于你的导师
              </h1>
              <p class="mt-2 text-[12.5px] leading-6 text-[#737373]">
                描述导师的名称、关注方向和交流风格，然后直接开始对话
              </p>
            </div>
            <button
              type="button"
              class="shrink-0 rounded-full border border-[#d4d4d4] bg-white px-4 py-2 text-[11px] font-medium text-[#404040] hover:bg-[#fafafa]"
              @click="setWorkspaceView('chat')"
            >
              返回对话
            </button>
          </div>

          <form
            class="mt-6 rounded-xl border border-[#e5e5e5] bg-white p-5 md:p-6"
            @submit.prevent="generateMentor"
          >
            <div class="grid gap-4 md:grid-cols-2">
              <label class="block">
                <span class="mb-1.5 block text-[11px] font-medium text-black">导师名称</span>
                <input
                  v-model="generatorName"
                  class="h-11 w-full rounded-full border border-[#e5e5e5] bg-white px-4 text-[13px] text-black outline-none placeholder:text-[#a3a3a3] focus:border-[#a3a3a3] focus:ring-2 focus:ring-[#3b82f6]/50"
                  type="text"
                  placeholder="例如：知远老师"
                />
              </label>

              <label class="block">
                <span class="mb-1.5 block text-[11px] font-medium text-black">关注方向</span>
                <input
                  v-model="generatorDirection"
                  class="h-11 w-full rounded-full border border-[#e5e5e5] bg-white px-4 text-[13px] text-black outline-none placeholder:text-[#a3a3a3] focus:border-[#a3a3a3] focus:ring-2 focus:ring-[#3b82f6]/50"
                  type="text"
                  placeholder="例如：学习方法与研究规划"
                />
              </label>
            </div>

            <label class="mt-4 block">
              <span class="mb-1.5 block text-[11px] font-medium text-black">交流风格</span>
              <select
                v-model="generatorStyle"
                class="h-11 w-full cursor-pointer rounded-full border border-[#e5e5e5] bg-white px-4 text-[13px] text-black outline-none focus:border-[#a3a3a3] focus:ring-2 focus:ring-[#3b82f6]/50"
              >
                <option>启发追问型</option>
                <option>体系建构型</option>
                <option>案例诊断型</option>
                <option>项目陪练型</option>
                <option>文献研读型</option>
                <option>复盘提效型</option>
              </select>
            </label>

            <div class="mt-5 flex items-center justify-between gap-4 border-t border-[#ecece7] pt-4">
              <p class="max-w-[430px] text-[10.5px] leading-5 text-[#929791]">
                生成器会根据你的描述创建导师角色，并直接进入对话界面
              </p>
              <button
                type="submit"
                class="inline-flex h-10 shrink-0 items-center gap-2 rounded-full bg-black px-5 text-[11.5px] font-medium text-white hover:bg-[#262626]"
              >
                生成并开始对话
                <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <path d="M4 10h11m-4.5-4.5L15 10l-4.5 4.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </button>
            </div>
          </form>
        </div>
      </section>

      <div
        v-show="workspaceView === 'chat'"
        ref="scrollAreaRef"
        class="min-h-0 flex-1 overflow-y-auto overscroll-contain"
      >
        <div
          v-if="messages.length === 0"
          class="mx-auto flex min-h-full w-full max-w-[1040px] flex-col items-center justify-center px-10 pb-28 pt-8"
        >
          <div class="w-full max-w-[810px] -translate-y-3">
            <div class="mb-7 flex flex-col items-center text-center">
              <div class="relative mb-5">
                <span class="absolute inset-0 scale-150 rounded-full bg-[#f0f0f0]" />
                <MajorMentorAvatar :mentor="selectedMentor" :size="58" />
              </div>
              <h1 class="text-[30px] font-medium tracking-[-0.035em] text-black">
                和 {{ selectedMentor.name }} 一起深入探索
              </h1>
              <p class="mt-2.5 max-w-[620px] text-[13.5px] leading-6 text-[#737373]">
                {{ selectedMentor.greeting }}
              </p>
              <button
                type="button"
                class="mt-3 flex items-center gap-1.5 rounded-full border border-[#e5e5e5] bg-white px-3 py-1 text-[10px] font-medium text-[#737373] hover:border-[#a3a3a3] hover:text-black"
                @click="goToMentorSelection"
              >
                <MajorMentorAvatar :mentor="selectedMentor" :size="16" />
                {{ selectedMentor.title }} · {{ selectedMentor.category }}
                <span class="text-[#a3a3a3]">更换</span>
              </button>
            </div>

            <div class="grid grid-cols-3 gap-3">
              <button
                v-for="card in activeSuggestionCards"
                :key="card.eyebrow"
                type="button"
                class="group relative flex min-h-[142px] flex-col rounded-xl border border-[#e5e5e5] bg-white p-4 text-left hover:border-[#a3a3a3] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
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
                <span class="mt-4 text-[10px] font-medium uppercase tracking-[0.12em] text-[#a3a3a3]">{{ card.eyebrow }}</span>
                <span class="mt-1 text-[13px] font-medium leading-5 text-black">{{ card.title }}</span>
                <span class="mt-auto pt-3 text-[11px] leading-[18px] text-[#737373]">
                  {{ card.prompt }}
                </span>
                <span class="absolute right-4 top-4 grid h-6 w-6 place-items-center rounded-full text-[#a3a3a3] opacity-0 group-hover:bg-[#f0f0f0] group-hover:text-black group-hover:opacity-100">
                  <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                    <path d="M4 10h11m-4.5-4.5L15 10l-4.5 4.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                  </svg>
                </span>
              </button>
            </div>
          </div>
        </div>

        <div v-else class="mx-auto w-full max-w-[760px] px-6 py-9">
          <template v-for="message in messages" :key="message.id">
            <div v-if="message.role === 'user'" class="mb-8 flex justify-end">
              <div class="max-w-[76%] rounded-xl bg-[#f5f5f5] px-4.5 py-3 text-[14px] leading-6 text-black">
                {{ message.content }}
              </div>
            </div>
            <div v-else class="mb-9 flex items-start gap-3.5">
              <MajorMentorAvatar :mentor="selectedMentor" :size="29" class="mt-0.5" />
              <div class="min-w-0 flex-1">
                <p class="mb-2 text-[12px] font-medium text-black">
                  {{ selectedMentor.name }}
                </p>
                <div class="whitespace-pre-wrap text-[14px] leading-[1.8] text-[#262626]">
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
            <MajorMentorAvatar :mentor="selectedMentor" :size="29" class="mt-0.5" />
            <div class="flex h-7 items-center gap-1.5" :aria-label="`${selectedMentor.name} 正在思考`">
              <span class="thinking-dot" />
              <span class="thinking-dot [animation-delay:150ms]" />
              <span class="thinking-dot [animation-delay:300ms]" />
            </div>
          </div>
        </div>
      </div>

      <div
        v-show="workspaceView === 'chat'"
        class="shrink-0 bg-white px-6 pb-3 pt-2"
      >
        <form
          class="mx-auto w-full max-w-[760px] rounded-xl border border-[#e5e5e5] bg-white px-3 pb-2.5 pt-2.5 focus-within:border-[#a3a3a3]"
          @submit.prevent="sendMessage"
        >
          <label for="chat-input" class="sr-only">向导师提问</label>
          <textarea
            id="chat-input"
            ref="setComposerRef"
            v-model="draft"
            rows="1"
            class="block max-h-40 min-h-[30px] w-full resize-none bg-transparent px-2.5 pt-1 text-[14px] leading-6 text-[#2d3430] outline-none placeholder:text-[#9a9e99]"
            :placeholder="`向 ${selectedMentor.name} 提问`"
            @input="resizeComposer"
            @keydown.enter.exact.prevent="sendMessage"
          />
          <div class="mt-1.5 flex items-center justify-between">
            <div class="flex items-center gap-1">
              <button
                type="button"
                class="grid h-8 w-8 place-items-center rounded-full text-[#737373] hover:bg-[#f0f0f0] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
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
                <svg class="h-3.5 w-3.5 text-black" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <path d="M10 2.5c.3 3.7 1.8 5.2 5.5 5.5-3.7.3-5.2 1.8-5.5 5.5-.3-3.7-1.8-5.2-5.5-5.5 3.7-.3 5.2-1.8 5.5-5.5ZM16 13.2c.1 1.4.8 2.1 2.2 2.2-1.4.1-2.1.8-2.2 2.2-.1-1.4-.8-2.1-2.2-2.2 1.4-.1 2.1-.8 2.2-2.2Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
                </svg>
                深度思考
              </button>
            </div>
            <div class="flex items-center gap-1.5">
              <button
                type="button"
                class="grid h-8 w-8 place-items-center rounded-full text-[#737373] hover:bg-[#f0f0f0] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                aria-label="语音输入"
              >
                <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <rect x="9" y="3" width="6" height="11" rx="3" stroke="currentColor" stroke-width="1.7" />
                  <path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                </svg>
              </button>
              <button
                type="submit"
                class="grid h-8 w-8 place-items-center rounded-full bg-black text-white hover:bg-[#262626] disabled:cursor-not-allowed disabled:bg-[#e5e5e5] disabled:text-[#a3a3a3] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 focus-visible:ring-offset-2"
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

    <MentorPortraitPanel
      v-if="workspaceView === 'chat'"
      :mentor="selectedMentor"
    />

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
          v-if="chatSearchOpen"
          class="fixed inset-0 z-[80] flex items-start justify-center bg-black/20 px-5 pt-[7vh] backdrop-blur-[3px]"
          role="presentation"
          @mousedown.self="closeChatSearch"
          @keydown.esc="closeChatSearch"
        >
          <section
            class="flex h-[72vh] min-h-[500px] max-h-[800px] w-[1040px] max-w-[calc(100vw-40px)] shrink-0 flex-col overflow-hidden rounded-xl border border-[#e5e5e5] bg-white"
            role="dialog"
            aria-modal="true"
            aria-labelledby="chat-search-title"
          >
            <header class="flex h-16 shrink-0 items-center gap-3 border-b border-[#e5e5e5] px-5">
              <svg class="h-[18px] w-[18px] shrink-0 text-[#737373]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.8" />
                <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
              </svg>
              <label for="chat-search-input" class="sr-only" id="chat-search-title">搜索对话</label>
              <input
                id="chat-search-input"
                ref="chatSearchInput"
                v-model="searchQuery"
                class="h-full min-w-0 flex-1 bg-transparent text-[14px] text-black outline-none placeholder:text-[#a3a3a3]"
                type="search"
                placeholder="搜索对话"
                autocomplete="off"
              />
              <button
                type="button"
                class="grid h-8 w-8 shrink-0 place-items-center rounded-full text-[#737373] hover:bg-[#f0f0f0] hover:text-black"
                aria-label="关闭搜索"
                @click="closeChatSearch"
              >
                <svg class="h-4 w-4" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <path d="m6 6 8 8m0-8-8 8" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                </svg>
              </button>
            </header>

            <div class="min-h-0 flex-1 overflow-y-auto p-3">
              <template v-if="filteredChats.length > 0">
                <section v-for="group in groupedChats" :key="group.label" class="mb-2 last:mb-0">
                  <p class="px-3 pb-1.5 pt-2 text-[9.5px] font-medium uppercase tracking-[0.12em] text-[#a3a3a3]">
                    {{ group.label }}
                  </p>
                  <button
                    v-for="chat in group.chats"
                    :key="chat.id"
                    type="button"
                    class="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left hover:bg-[#f5f5f5] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                    @click="openRecentChat(chat); closeChatSearch()"
                  >
                    <span class="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-white text-[#525252] ring-1 ring-[#e5e5e5]">
                      <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                        <path d="M4 4.5h12v9H8l-4 3v-12Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
                      </svg>
                    </span>
                    <span class="min-w-0 flex-1">
                      <span class="block truncate text-[12.5px] font-medium text-black">{{ chat.title }}</span>
                      <span class="mt-0.5 block truncate text-[10.5px] text-[#737373]">{{ chat.major }} · {{ chat.category }}</span>
                    </span>
                    <svg class="h-3.5 w-3.5 shrink-0 text-[#a3a3a3]" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="m7.5 5 5 5-5 5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                  </button>
                </section>
              </template>
              <div v-else class="grid min-h-[180px] place-items-center text-center">
                <div>
                  <span class="mx-auto grid h-10 w-10 place-items-center rounded-full bg-[#f5f5f5] text-[#737373]">
                    <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                      <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.7" />
                      <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                    </svg>
                  </span>
                  <p class="mt-3 text-[12px] font-medium text-black">没有找到匹配的对话</p>
                  <p class="mt-1 text-[10.5px] text-[#737373]">尝试输入其他关键词</p>
                </div>
              </div>
            </div>

            <footer class="flex shrink-0 items-center justify-between border-t border-[#e5e5e5] bg-[#fafafa] px-5 py-3 text-[9.5px] text-[#737373]">
              <span>搜索你之前的学习对话</span>
              <span class="rounded-full border border-[#d4d4d4] bg-white px-2 py-0.5 text-[8.5px]">ESC 关闭</span>
            </footer>
          </section>
        </div>
      </Transition>
    </Teleport>

    <ApiConfigModal
      :open="apiConfigOpen"
      @close="apiConfigOpen = false"
      @save="saveApiConfig"
      @delete-all-conversations="deleteAllConversations"
    />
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
