<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  ref,
  watch,
  type ComponentPublicInstance,
} from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ApiConfigModal from '@/components/ApiConfigModal.vue'
import DeepProfMark from '@/components/DeepProfMark.vue'
import MajorMentorAvatar from '@/components/MajorMentorAvatar.vue'
import MarkdownContent from '@/components/MarkdownContent.vue'
import MentorPortraitPanel from '@/components/MentorPortraitPanel.vue'
import MentorSelection from '@/components/MentorSelection.vue'
import {
  deleteConversation,
  getConversation,
  listConversations,
  saveConversation,
  updateConversation,
  type ConversationSummary,
} from '@/data/conversations'
import { loadModelConfig } from '@/data/modelConfig'
import {
  chatWithMentorStream,
  fetchMajorMentors,
  generateMentorProfile,
  type ApiRuntimeConfig,
  type ChatStreamMetrics,
  type MentorProfile,
} from '@/data/mentors'
import { copyText } from '@/utils/clipboard'

type MessageRole = 'user' | 'assistant'
type WorkspaceView = 'chat' | 'mentors' | 'generator'
type RecentChatGroup = '置顶' | '今天' | '过去 7 天' | '更早'

function resolveWorkspaceView(value: unknown): WorkspaceView {
  return value === 'mentors' || value === 'generator' ? value : 'chat'
}

interface ChatMessage {
  id: number
  role: MessageRole
  content: string
  metrics?: ChatStreamMetrics | null
}

interface RecentChat {
  id: number
  title: string
  group: RecentChatGroup
  category: string
  major: string
  mentorId: string
  pinned: boolean
}

const recentChats = ref<RecentChat[]>([])
const conversationListLoading = ref(true)
const conversationListError = ref('')
const conversationActionError = ref('')
const chatActionMenuId = ref<number | null>(null)
const chatActionPendingId = ref<number | null>(null)
const renameDialogOpen = ref(false)
const renameChatId = ref<number | null>(null)
const renameDraft = ref('')
const renameError = ref('')
const isRenamingChat = ref(false)
const renameInputRef = ref<HTMLInputElement | null>(null)
const deleteChatTarget = ref<RecentChat | null>(null)
const deleteChatError = ref('')
const isDeletingChat = ref(false)

const sidebarCollapsed = ref(false)
const searchQuery = ref('')
const draft = ref('')
const messages = ref<ChatMessage[]>([])
const activeChatId = ref<number | null>(null)
const isThinking = ref(false)
const isStreaming = ref(false)
const chatSearchOpen = ref(false)
const chatSearchInput = ref<HTMLInputElement | null>(null)
const route = useRoute()
const router = useRouter()
const workspaceView = ref<WorkspaceView>(resolveWorkspaceView(route.query.view))
const majorMentors = ref<MentorProfile[]>([])
const selectedMentorId = ref('')
const generatedMentor = ref<MentorProfile | null>(null)
const mentorCategory = ref('全部学科')
const mentorClass = ref('全部专业类')
const mentorSearchQuery = ref('')
const mentorLoading = ref(true)
const mentorLoadError = ref('')
const mentorCategoryOptions = computed(() => [
  '全部学科',
  ...new Set(majorMentors.value.map((mentor) => mentor.category)),
])
const mentorClassOptions = computed(() => [
  '全部专业类',
  ...new Set(
    majorMentors.value
      .filter(
        (mentor) =>
          mentorCategory.value === '全部学科' || mentor.category === mentorCategory.value,
      )
      .map((mentor) => mentor.className),
  ),
])
const emptyMentor: MentorProfile = {
  id: '',
  category: '',
  className: '',
  major: '',
  name: '专业导师',
  title: '正在载入',
  personality: '',
  tagline: '',
  description: '',
  greeting: '正在载入专业导师。',
  methods: [],
  focus: '',
  avatarSeed: 0,
  imageUrl: null,
  styleLabel: '启发追问型',
  styleTone: 'bg-[#f4f0e8] text-[#806342]',
  suggestions: [],
}
const selectedMentor = computed<MentorProfile>(() => {
  if (generatedMentor.value?.id === selectedMentorId.value) return generatedMentor.value
  return (
    majorMentors.value.find((mentor) => mentor.id === selectedMentorId.value) ??
    majorMentors.value[0] ??
    emptyMentor
  )
})
const generatorName = ref('')
const generatorMajorCode = ref('')
const generatorStyle = ref('启发追问型')
const generatorError = ref('')
const isGeneratingMentor = ref(false)
const apiConfigOpen = ref(false)
const configuredApi = ref<ApiRuntimeConfig | null>(loadModelConfig())
const chatError = ref('')
const composerRef = ref<HTMLTextAreaElement | null>(null)
const scrollAreaRef = ref<HTMLDivElement | null>(null)
const copyStatus = ref<Record<number, 'copied' | 'error'>>({})
let messageId = 0
let requestSequence = 0
let streamController: AbortController | null = null
const copyFeedbackTimers = new Map<number, number>()

const filteredChats = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return recentChats.value
  return recentChats.value.filter((chat) => chat.title.toLowerCase().includes(query))
})

const groupedChats = computed(() => {
  return [
    {
      label: '置顶' as const,
      chats: filteredChats.value.filter((chat) => chat.group === '置顶'),
    },
    {
      label: '今天' as const,
      chats: filteredChats.value.filter((chat) => chat.group === '今天'),
    },
    {
      label: '过去 7 天' as const,
      chats: filteredChats.value.filter((chat) => chat.group === '过去 7 天'),
    },
    {
      label: '更早' as const,
      chats: filteredChats.value.filter((chat) => chat.group === '更早'),
    },
  ].filter((group) => group.chats.length > 0)
})

const emptySearch = computed(() => searchQuery.value.trim() && filteredChats.value.length === 0)

const suggestionAccents = [
  'bg-[#f5f5f5] text-[#0a0a0a]',
  'bg-[#f5f5f5] text-[#404040]',
  'bg-[#f5f5f5] text-[#262626]',
]
const activeSuggestionCards = computed(() =>
  selectedMentor.value.suggestions.map((suggestion, index) => ({
    ...suggestion,
    accent: suggestionAccents[index % suggestionAccents.length]!,
  })),
)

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

function scrollToBottom(behavior: ScrollBehavior = 'smooth') {
  nextTick(() => {
    if (!scrollAreaRef.value) return
    scrollAreaRef.value.scrollTo({
      top: scrollAreaRef.value.scrollHeight,
      behavior,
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

function cancelPendingResponse() {
  requestSequence += 1
  streamController?.abort()
  streamController = null
  isThinking.value = false
  isStreaming.value = false
}

function conversationGroup(createdAt: string): RecentChatGroup {
  const created = new Date(createdAt)
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const sevenDaysAgo = new Date(today)
  sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7)

  if (created >= today) return '今天'
  if (created >= sevenDaysAgo) return '过去 7 天'
  return '更早'
}

function toRecentChat(conversation: ConversationSummary): RecentChat {
  return {
    id: conversation.id,
    title: conversation.title,
    group: conversation.pinned ? '置顶' : conversationGroup(conversation.updatedAt),
    category: conversation.category,
    major: conversation.major,
    mentorId: conversation.mentorId,
    pinned: conversation.pinned,
  }
}

async function loadConversations(silent = false) {
  if (!silent) conversationListLoading.value = true
  conversationListError.value = ''
  conversationActionError.value = ''
  try {
    const conversations = await listConversations()
    recentChats.value = conversations.map(toRecentChat)
  } catch (error) {
    conversationListError.value =
      error instanceof Error ? error.message : '无法载入历史对话'
  } finally {
    conversationListLoading.value = false
  }
}

function replaceRecentChat(conversation: ConversationSummary) {
  recentChats.value = recentChats.value.map((chat) =>
    chat.id === conversation.id ? toRecentChat(conversation) : chat,
  )
}

function toggleChatActions(chat: RecentChat) {
  chatActionMenuId.value = chatActionMenuId.value === chat.id ? null : chat.id
  conversationActionError.value = ''
}

function closeChatActions() {
  chatActionMenuId.value = null
}

async function toggleConversationPin(chat: RecentChat) {
  closeChatActions()
  chatActionPendingId.value = chat.id
  conversationActionError.value = ''
  try {
    const updated = await updateConversation(chat.id, { pinned: !chat.pinned })
    replaceRecentChat(updated)
    await loadConversations(true)
  } catch (error) {
    conversationActionError.value =
      error instanceof Error ? error.message : '更新置顶状态失败'
  } finally {
    chatActionPendingId.value = null
  }
}

function openRenameDialog(chat: RecentChat) {
  closeChatActions()
  renameChatId.value = chat.id
  renameDraft.value = chat.title
  renameError.value = ''
  renameDialogOpen.value = true
  nextTick(() => {
    renameInputRef.value?.focus()
    renameInputRef.value?.select()
  })
}

function closeRenameDialog() {
  if (isRenamingChat.value) return
  renameDialogOpen.value = false
  renameChatId.value = null
  renameError.value = ''
}

async function renameConversation() {
  const conversationId = renameChatId.value
  const title = renameDraft.value.trim()
  if (!conversationId) return
  if (!title) {
    renameError.value = '对话名称不能为空'
    return
  }

  isRenamingChat.value = true
  renameError.value = ''
  try {
    const updated = await updateConversation(conversationId, { title })
    replaceRecentChat(updated)
    renameDialogOpen.value = false
    renameChatId.value = null
    await loadConversations(true)
  } catch (error) {
    renameError.value =
      error instanceof Error ? error.message : '重命名失败'
  } finally {
    isRenamingChat.value = false
  }
}

function openDeleteChatDialog(chat: RecentChat) {
  closeChatActions()
  deleteChatTarget.value = chat
  deleteChatError.value = ''
}

function closeDeleteChatDialog() {
  if (isDeletingChat.value) return
  deleteChatTarget.value = null
  deleteChatError.value = ''
}

async function deleteRecentChat() {
  const chat = deleteChatTarget.value
  if (!chat) return

  isDeletingChat.value = true
  deleteChatError.value = ''
  try {
    await deleteConversation(chat.id)
    recentChats.value = recentChats.value.filter((item) => item.id !== chat.id)
    if (activeChatId.value === chat.id) {
      messages.value = []
      activeChatId.value = null
      draft.value = ''
      chatError.value = ''
    }
    deleteChatTarget.value = null
  } catch (error) {
    deleteChatError.value =
      error instanceof Error ? error.message : '删除对话失败'
  } finally {
    isDeletingChat.value = false
  }
}

function handleDocumentPointerDown(event: PointerEvent) {
  const target = event.target
  if (!(target instanceof Element) || chatActionMenuId.value === null) return
  if (
    target.closest('[data-chat-action-menu]') ||
    target.closest('[data-chat-actions-trigger]')
  ) {
    return
  }
  closeChatActions()
}

function handleDocumentKeydown(event: KeyboardEvent) {
  if (event.key !== 'Escape') return
  if (renameDialogOpen.value) {
    closeRenameDialog()
  } else if (deleteChatTarget.value) {
    closeDeleteChatDialog()
  } else {
    closeChatActions()
  }
}

async function persistConversation(
  sequence: number,
  mentorId: string,
  mentorName: string,
) {
  if (messages.value.length === 0) return

  try {
    const saved = await saveConversation({
      conversationId: activeChatId.value ?? undefined,
      mentorId,
      mentorName,
      messages: messages.value.map(({ role, content, metrics }) => ({
        role,
        content,
        metrics: metrics ?? undefined,
      })),
    })
    if (sequence === requestSequence) activeChatId.value = saved.id
    await loadConversations(true)
  } catch (error) {
    if (sequence !== requestSequence) return
    const message = error instanceof Error ? error.message : '对话保存失败'
    chatError.value = `回复已生成，但未能保存到数据库：${message}`
  }
}

async function copyMessage(message: ChatMessage) {
  const previousTimer = copyFeedbackTimers.get(message.id)
  if (previousTimer) window.clearTimeout(previousTimer)

  try {
    await copyText(message.content)
    copyStatus.value = { ...copyStatus.value, [message.id]: 'copied' }
  } catch {
    copyStatus.value = { ...copyStatus.value, [message.id]: 'error' }
  }

  copyFeedbackTimers.set(
    message.id,
    window.setTimeout(() => {
      const nextStatus = { ...copyStatus.value }
      delete nextStatus[message.id]
      copyStatus.value = nextStatus
      copyFeedbackTimers.delete(message.id)
    }, 1600),
  )
}

async function loadMentors() {
  mentorLoading.value = true
  mentorLoadError.value = ''
  try {
    const mentors = await fetchMajorMentors()
    majorMentors.value = mentors
    if (!selectedMentorId.value || !mentors.some((mentor) => mentor.id === selectedMentorId.value)) {
      selectedMentorId.value = mentors[0]?.id ?? ''
    }
    if (!generatorMajorCode.value) {
      generatorMajorCode.value = selectedMentorId.value
    }
  } catch (error) {
    mentorLoadError.value =
      error instanceof Error ? error.message : '无法载入导师目录'
  } finally {
    mentorLoading.value = false
  }
}

function newChat() {
  cancelPendingResponse()
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  chatError.value = ''
  setWorkspaceView('chat')
  resetComposerHeight()
}

function deleteAllConversations() {
  cancelPendingResponse()
  recentChats.value = []
  conversationListError.value = ''
  conversationListLoading.value = false
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  searchQuery.value = ''
  chatError.value = ''
  setWorkspaceView('chat')
  resetComposerHeight()
}

function useSuggestion(prompt: string) {
  draft.value = prompt
  resizeComposer()
  sendMessage()
}

async function openRecentChat(chat: RecentChat) {
  cancelPendingResponse()
  const sequence = requestSequence
  const mentor = majorMentors.value.find((item) => item.id === chat.mentorId)
  if (!mentor) {
    chatError.value = '无法找到该对话对应的导师'
    return
  }

  try {
    const conversation = await getConversation(chat.id)
    if (sequence !== requestSequence) return

    generatedMentor.value = null
    selectedMentorId.value = mentor.id
    setWorkspaceView('chat')
    activeChatId.value = conversation.id
    messages.value = conversation.messages.map((message) => ({
      id: ++messageId,
      role: message.role,
      content: message.content,
      metrics: message.metrics ?? null,
    }))
    chatError.value = ''
    scrollToBottom()
  } catch (error) {
    chatError.value =
      error instanceof Error ? error.message : '无法载入这段对话'
  }
}

function goToMentorSelection() {
  cancelPendingResponse()
  activeChatId.value = null
  chatError.value = ''
  setWorkspaceView('mentors')
}

function selectMentor(mentor: MentorProfile) {
  cancelPendingResponse()
  generatedMentor.value = null
  selectedMentorId.value = mentor.id
  messages.value = []
  activeChatId.value = null
  draft.value = ''
  chatError.value = ''
  setWorkspaceView('chat')
  focusComposer()
}

function openGenerator() {
  cancelPendingResponse()
  generatorError.value = ''
  setWorkspaceView('generator')
}

async function generateMentor() {
  generatorError.value = ''
  if (!generatorMajorCode.value) {
    generatorError.value = '请选择一个专业'
    return
  }

  isGeneratingMentor.value = true
  try {
    const profile = await generateMentorProfile({
      majorCode: generatorMajorCode.value,
      name: generatorName.value.trim(),
      style: generatorStyle.value,
    })
    generatedMentor.value = profile
    selectedMentorId.value = profile.id
    messages.value = []
    activeChatId.value = null
    draft.value = ''
    setWorkspaceView('chat')
    focusComposer()
  } catch (error) {
    generatorError.value =
      error instanceof Error ? error.message : '导师生成失败，请稍后重试'
  } finally {
    isGeneratingMentor.value = false
  }
}

function goHome() {
  router.push({ name: 'home' })
}

async function sendMessage() {
  const content = draft.value.trim()
  if (
    !content ||
    isThinking.value ||
    isStreaming.value ||
    mentorLoading.value ||
    !selectedMentor.value.id
  ) return

  messages.value.push({
    id: ++messageId,
    role: 'user',
    content,
  })
  draft.value = ''
  resetComposerHeight()
  scrollToBottom()
  isThinking.value = true
  isStreaming.value = true
  chatError.value = ''
  const sequence = ++requestSequence
  const mentorId = selectedMentor.value.id
  const customization =
    generatedMentor.value?.id === mentorId
      ? {
          name: generatedMentor.value.name,
          style: generatedMentor.value.styleLabel,
        }
      : undefined
  const controller = new AbortController()
  streamController = controller
  let assistantMessageId: number | null = null

  try {
    const metrics = await chatWithMentorStream(
      {
        mentorId,
        messages: messages.value.map(({ role, content: messageContent }) => ({
          role,
          content: messageContent,
        })),
        modelConfig: configuredApi.value ?? undefined,
        customization,
      },
      (delta) => {
        if (sequence !== requestSequence) return
        if (assistantMessageId === null) {
          assistantMessageId = ++messageId
          messages.value.push({
            id: assistantMessageId,
            role: 'assistant',
            content: delta,
            metrics: null,
          })
          isThinking.value = false
        } else {
          const assistant = messages.value.find(
            (message) => message.id === assistantMessageId,
          )
          if (assistant) assistant.content += delta
        }
        scrollToBottom('auto')
      },
      controller.signal,
    )
    if (sequence !== requestSequence) return
    if (assistantMessageId === null) {
      throw new Error('导师没有返回内容，请重试')
    }
    const assistant = messages.value.find(
      (message) => message.id === assistantMessageId,
    )
    if (assistant) assistant.metrics = metrics
    scrollToBottom('auto')
    await persistConversation(sequence, mentorId, selectedMentor.value.name)
  } catch (error) {
    if (sequence !== requestSequence) return
    if (error instanceof DOMException && error.name === 'AbortError') return
    chatError.value = error instanceof Error ? error.message : '导师回复失败，请稍后重试'
  } finally {
    if (sequence === requestSequence) {
      isThinking.value = false
      isStreaming.value = false
      streamController = null
    }
  }
}

function saveApiConfig(config: ApiRuntimeConfig) {
  configuredApi.value = config
  apiConfigOpen.value = false
}

function setComposerRef(element: Element | ComponentPublicInstance | null) {
  composerRef.value = element as HTMLTextAreaElement | null
}

onMounted(() => {
  void loadMentors()
  void loadConversations()
  document.addEventListener('pointerdown', handleDocumentPointerDown)
  document.addEventListener('keydown', handleDocumentKeydown)
})

onBeforeUnmount(() => {
  requestSequence += 1
  streamController?.abort()
  copyFeedbackTimers.forEach((timer) => window.clearTimeout(timer))
  copyFeedbackTimers.clear()
  document.removeEventListener('pointerdown', handleDocumentPointerDown)
  document.removeEventListener('keydown', handleDocumentKeydown)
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
        <div v-if="conversationListLoading" class="px-3 py-5 text-[12px] leading-5 text-[#737373]">
          正在载入对话记录…
        </div>
        <div v-else-if="conversationListError" class="px-3 py-4">
          <p class="text-[11px] leading-5 text-[#737373]">{{ conversationListError }}</p>
          <button
            type="button"
            class="mt-2 rounded-full border border-[#d4d4d4] bg-white px-3 py-1 text-[10.5px] font-medium text-[#404040] hover:border-[#a3a3a3]"
            @click="loadConversations()"
          >
            重新载入
          </button>
        </div>
        <div v-else-if="recentChats.length === 0" class="px-3 py-5 text-[12px] leading-5 text-[#737373]">
          暂无对话记录
        </div>
        <div v-else-if="!emptySearch" class="space-y-4">
          <section v-for="group in groupedChats" :key="group.label">
            <p class="px-3 pb-1 pt-1 text-[10px] font-medium text-[#a3a3a3]">{{ group.label }}</p>
            <div
              v-for="chat in group.chats"
              :key="chat.id"
              class="group relative"
            >
              <button
                type="button"
                class="flex h-9 w-full items-center rounded-full px-3 pr-9 text-left text-[12.5px] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                :class="
                  activeChatId === chat.id
                    ? 'bg-[#e5e5e5] font-medium text-black'
                    : 'text-[#525252] hover:bg-[#f0f0f0] hover:text-black'
                "
                @click="openRecentChat(chat)"
              >
                <span class="min-w-0 flex-1 truncate">{{ chat.title }}</span>
                <svg
                  v-if="chat.pinned"
                  class="ml-2 h-3 w-3 shrink-0 text-[#737373]"
                  viewBox="0 0 20 20"
                  fill="none"
                  aria-label="已置顶"
                >
                  <path d="m7 3 6 6M6.2 9.8l4-4 4 4-1.4 1.4.8 3.2-2.8 2.8-2.1-4.2-4.2-2.1 2.8-2.8 3.2.8 1.4-1.4M5 15l-2 2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </button>
              <button
                type="button"
                data-chat-actions-trigger
                class="absolute right-1 top-1 grid h-7 w-7 place-items-center rounded-full text-[#737373] opacity-0 transition-[opacity,background-color,color] hover:bg-[#dedede] hover:text-black focus-visible:opacity-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 group-hover:opacity-100"
                :class="{ 'opacity-100': chatActionMenuId === chat.id }"
                :aria-label="`${chat.title} 的对话操作`"
                :aria-expanded="chatActionMenuId === chat.id"
                @click.stop="toggleChatActions(chat)"
              >
                <svg class="h-3.5 w-3.5 shrink-0" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <circle cx="4" cy="10" r="1.2" fill="currentColor" />
                  <circle cx="10" cy="10" r="1.2" fill="currentColor" />
                  <circle cx="16" cy="10" r="1.2" fill="currentColor" />
                </svg>
              </button>

              <Transition
                enter-active-class="transition duration-150 ease-out"
                enter-from-class="-translate-y-1 opacity-0"
                enter-to-class="translate-y-0 opacity-100"
                leave-active-class="transition duration-100 ease-in"
                leave-from-class="opacity-100"
                leave-to-class="opacity-0"
              >
                <div
                  v-if="chatActionMenuId === chat.id"
                  data-chat-action-menu
                  class="absolute right-1 top-9 z-30 w-36 rounded-xl border border-[#e5e5e5] bg-white p-1 shadow-[0_8px_28px_rgba(0,0,0,0.12)]"
                  role="menu"
                  @click.stop
                >
                  <button
                    type="button"
                    class="flex h-8 w-full items-center gap-2 rounded-lg px-2.5 text-left text-[11.5px] text-[#404040] hover:bg-[#f5f5f5] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                    role="menuitem"
                    @click="openRenameDialog(chat)"
                  >
                    <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="m4 14.5-.5 2 2-.5 9-9-1.5-1.5-9 9ZM12 3.5 16.5 8" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                    重命名
                  </button>
                  <button
                    type="button"
                    class="flex h-8 w-full items-center gap-2 rounded-lg px-2.5 text-left text-[11.5px] text-[#404040] hover:bg-[#f5f5f5] hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 disabled:opacity-50"
                    role="menuitem"
                    :disabled="chatActionPendingId === chat.id"
                    @click="toggleConversationPin(chat)"
                  >
                    <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="m7 3 6 6M6.2 9.8l4-4 4 4-1.4 1.4.8 3.2-2.8 2.8-2.1-4.2-4.2-2.1 2.8-2.8 3.2.8 1.4-1.4M5 15l-2 2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                    {{ chat.pinned ? '取消置顶' : '置顶' }}
                  </button>
                  <div class="my-1 h-px bg-[#ececec]" />
                  <button
                    type="button"
                    class="flex h-8 w-full items-center gap-2 rounded-lg px-2.5 text-left text-[11.5px] text-[#b42318] hover:bg-[#fff1f0] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
                    role="menuitem"
                    @click="openDeleteChatDialog(chat)"
                  >
                    <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path d="M3.5 5.5h13M8 5.5V3.8h4v1.7M5.2 5.5l.7 10.1h8.2l.7-10.1M8.2 8v5M11.8 8v5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                    删除
                  </button>
                </div>
              </Transition>
            </div>
          </section>
        </div>
        <div v-else class="px-3 py-5 text-[12px] leading-5 text-[#737373]">
          没有找到匹配的对话
        </div>
        <p
          v-if="conversationActionError"
          class="mt-2 rounded-lg bg-[#fafafa] px-3 py-2 text-[10.5px] leading-5 text-[#737373]"
        >
          {{ conversationActionError }}
        </p>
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

      <div
        v-if="mentorLoadError"
        class="flex shrink-0 items-center justify-between gap-4 border-b border-[#e5e5e5] bg-[#fafafa] px-5 py-2.5 text-[11px] text-[#525252]"
        role="alert"
      >
        <span>{{ mentorLoadError }}</span>
        <button
          type="button"
          class="shrink-0 rounded-full border border-[#d4d4d4] bg-white px-3 py-1 font-medium text-[#262626] hover:border-[#a3a3a3]"
          @click="loadMentors"
        >
          重新载入
        </button>
      </div>
      <div
        v-else-if="mentorLoading"
        class="shrink-0 border-b border-[#e5e5e5] bg-[#fafafa] px-5 py-2.5 text-[11px] text-[#737373]"
      >
        正在载入 491 个专业导师…
      </div>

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
              :mentors="majorMentors"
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
                选择专业与交流风格，创建一位适合你的专业导师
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
                <span class="mb-1.5 block text-[11px] font-medium text-black">专业方向</span>
                <select
                  v-model="generatorMajorCode"
                  class="h-11 w-full rounded-full border border-[#e5e5e5] bg-white px-4 text-[13px] text-black outline-none placeholder:text-[#a3a3a3] focus:border-[#a3a3a3] focus:ring-2 focus:ring-[#3b82f6]/50"
                >
                  <option disabled value="">请选择专业</option>
                  <option
                    v-for="mentor in majorMentors"
                    :key="mentor.id"
                    :value="mentor.id"
                  >
                    {{ mentor.major }} · {{ mentor.className }}
                  </option>
                </select>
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

            <p
              v-if="generatorError"
              class="mt-4 rounded-xl border border-[#e5e5e5] bg-[#fafafa] px-3.5 py-2.5 text-[10.5px] leading-5 text-[#525252]"
            >
              {{ generatorError }}
            </p>

            <div class="mt-5 flex items-center justify-between gap-4 border-t border-[#ecece7] pt-4">
              <p class="max-w-[430px] text-[10.5px] leading-5 text-[#929791]">
                自定义名称和交流风格，专业内容会保持一致
              </p>
              <button
                type="submit"
                class="inline-flex h-10 shrink-0 items-center gap-2 rounded-full bg-black px-5 text-[11.5px] font-medium text-white hover:bg-[#262626] disabled:cursor-not-allowed disabled:bg-[#e5e5e5] disabled:text-[#a3a3a3]"
                :disabled="isGeneratingMentor || !generatorMajorCode"
              >
                {{ isGeneratingMentor ? '正在生成' : '生成并开始对话' }}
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

        <div v-else class="mx-auto w-full max-w-[1080px] px-8 py-9">
          <template v-for="message in messages" :key="message.id">
            <div v-if="message.role === 'user'" class="mb-8 flex justify-end">
              <div class="max-w-[76%] rounded-xl bg-[#f5f5f5] px-4.5 py-3">
                <MarkdownContent :content="message.content" />
              </div>
            </div>
            <div v-else class="mb-9 flex items-start gap-3.5">
              <MajorMentorAvatar :mentor="selectedMentor" :size="29" class="mt-0.5" />
              <div class="min-w-0 flex-1">
                <p class="mb-2 text-[12px] font-medium text-black">
                  {{ selectedMentor.name }}
                </p>
                <MarkdownContent :content="message.content" />
                <div class="mt-3 flex items-center gap-0.5">
                  <button
                    type="button"
                    class="grid h-7 w-7 place-items-center rounded-md text-[#a0a49f] transition-colors hover:bg-[#f2f2ef] hover:text-[#626863]"
                    :class="{
                      'text-[#238636]': copyStatus[message.id] === 'copied',
                      'text-[#da3633]': copyStatus[message.id] === 'error',
                    }"
                    :aria-label="
                      copyStatus[message.id] === 'copied'
                        ? '已复制'
                        : copyStatus[message.id] === 'error'
                          ? '复制失败'
                          : '复制回复'
                    "
                    :title="
                      copyStatus[message.id] === 'copied'
                        ? '已复制'
                        : copyStatus[message.id] === 'error'
                          ? '复制失败'
                          : '复制回复'
                    "
                    @click="copyMessage(message)"
                  >
                    <svg
                      v-if="copyStatus[message.id] === 'copied'"
                      class="h-3.5 w-3.5"
                      viewBox="0 0 20 20"
                      fill="none"
                      aria-hidden="true"
                    >
                      <path d="m4.5 10.5 3.4 3.4 7.6-8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                    <svg
                      v-else
                      class="h-3.5 w-3.5"
                      viewBox="0 0 20 20"
                      fill="none"
                      aria-hidden="true"
                    >
                      <rect x="7" y="6" width="9" height="10" rx="1.5" stroke="currentColor" stroke-width="1.4" />
                      <path d="M13 6V4.5A1.5 1.5 0 0 0 11.5 3h-7A1.5 1.5 0 0 0 3 4.5v8A1.5 1.5 0 0 0 4.5 14H7" stroke="currentColor" stroke-width="1.4" />
                    </svg>
                  </button>
                  <p
                    v-if="message.metrics"
                    class="ml-auto text-[9.5px] tracking-[0.02em] text-[#a0a49f]"
                  >
                    TTFT {{ message.metrics.ttftMs }} ms
                    <span class="px-1 text-[#d4d4d4]">·</span>
                    {{ message.metrics.charsPerSecond.toFixed(1) }} 字符/秒
                    <span class="px-1 text-[#d4d4d4]">·</span>
                    {{ message.metrics.outputChars }} 字符
                  </p>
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
          class="mx-auto w-full max-w-[1080px] rounded-xl border border-[#e5e5e5] bg-white px-3 pb-2.5 pt-2.5 focus-within:border-[#a3a3a3]"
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
            :disabled="mentorLoading || !selectedMentor.id"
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
                :disabled="!draft.trim() || isThinking || isStreaming || mentorLoading || !selectedMentor.id"
                aria-label="发送消息"
              >
                <svg class="h-[17px] w-[17px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="M12 19V5m0 0-5.5 5.5M12 5l5.5 5.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </button>
            </div>
          </div>
        </form>
        <p
          v-if="chatError"
          class="mx-auto mt-2 w-full max-w-[1080px] rounded-lg border border-[#e5e5e5] bg-[#fafafa] px-3 py-2 text-[10.5px] leading-5 text-[#525252]"
          role="alert"
        >
          {{ chatError }}
        </p>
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

    <Teleport to="body">
      <Transition
        enter-active-class="transition duration-150 ease-out"
        enter-from-class="opacity-0"
        enter-to-class="opacity-100"
        leave-active-class="transition duration-100 ease-in"
        leave-from-class="opacity-100"
        leave-to-class="opacity-0"
      >
        <div
          v-if="renameDialogOpen"
          class="fixed inset-0 z-[90] grid place-items-center bg-black/20 px-5 backdrop-blur-[2px]"
          role="presentation"
          @mousedown.self="closeRenameDialog"
        >
          <form
            class="w-full max-w-[420px] rounded-2xl border border-[#e5e5e5] bg-white p-5 shadow-[0_18px_60px_rgba(0,0,0,0.18)]"
            role="dialog"
            aria-modal="true"
            aria-labelledby="rename-conversation-title"
            @submit.prevent="renameConversation"
          >
            <h2 id="rename-conversation-title" class="text-[16px] font-medium text-black">
              重命名对话
            </h2>
            <p class="mt-1 text-[11px] leading-5 text-[#737373]">
              新名称会同步保存到数据库。
            </p>
            <label class="mt-4 block">
              <span class="mb-1.5 block text-[11px] font-medium text-[#404040]">对话名称</span>
              <input
                ref="renameInputRef"
                v-model="renameDraft"
                class="h-10 w-full rounded-full border border-[#d4d4d4] px-4 text-[12.5px] text-black outline-none focus:border-[#a3a3a3] focus:ring-2 focus:ring-[#3b82f6]/50"
                type="text"
                maxlength="80"
                autocomplete="off"
              />
            </label>
            <p v-if="renameError" class="mt-2 text-[10.5px] leading-5 text-[#b42318]">
              {{ renameError }}
            </p>
            <div class="mt-5 flex justify-end gap-2">
              <button
                type="button"
                class="h-9 rounded-full px-4 text-[11px] font-medium text-[#737373] hover:bg-[#f5f5f5] hover:text-black"
                :disabled="isRenamingChat"
                @click="closeRenameDialog"
              >
                取消
              </button>
              <button
                type="submit"
                class="h-9 rounded-full bg-black px-4 text-[11px] font-medium text-white hover:bg-[#262626] disabled:cursor-not-allowed disabled:bg-[#d4d4d4]"
                :disabled="isRenamingChat || !renameDraft.trim()"
              >
                {{ isRenamingChat ? '正在保存…' : '保存' }}
              </button>
            </div>
          </form>
        </div>
      </Transition>

      <Transition
        enter-active-class="transition duration-150 ease-out"
        enter-from-class="opacity-0"
        enter-to-class="opacity-100"
        leave-active-class="transition duration-100 ease-in"
        leave-from-class="opacity-100"
        leave-to-class="opacity-0"
      >
        <div
          v-if="deleteChatTarget"
          class="fixed inset-0 z-[90] grid place-items-center bg-black/20 px-5 backdrop-blur-[2px]"
          role="presentation"
          @mousedown.self="closeDeleteChatDialog"
        >
          <section
            class="w-full max-w-[420px] rounded-2xl border border-[#e5e5e5] bg-white p-5 shadow-[0_18px_60px_rgba(0,0,0,0.18)]"
            role="dialog"
            aria-modal="true"
            aria-labelledby="delete-conversation-title"
          >
            <h2 id="delete-conversation-title" class="text-[16px] font-medium text-black">
              删除这段对话？
            </h2>
            <p class="mt-2 text-[11.5px] leading-6 text-[#737373]">
              “{{ deleteChatTarget.title }}”及其全部消息将从数据库中永久删除，此操作无法撤销。
            </p>
            <p v-if="deleteChatError" class="mt-2 text-[10.5px] leading-5 text-[#b42318]">
              {{ deleteChatError }}
            </p>
            <div class="mt-5 flex justify-end gap-2">
              <button
                type="button"
                class="h-9 rounded-full px-4 text-[11px] font-medium text-[#737373] hover:bg-[#f5f5f5] hover:text-black"
                :disabled="isDeletingChat"
                @click="closeDeleteChatDialog"
              >
                取消
              </button>
              <button
                type="button"
                class="h-9 rounded-full bg-[#b42318] px-4 text-[11px] font-medium text-white hover:bg-[#8e1b13] disabled:cursor-not-allowed disabled:bg-[#d4d4d4]"
                :disabled="isDeletingChat"
                @click="deleteRecentChat"
              >
                {{ isDeletingChat ? '正在删除…' : '确认删除' }}
              </button>
            </div>
          </section>
        </div>
      </Transition>
    </Teleport>

    <ApiConfigModal
      :open="apiConfigOpen"
      :initial-config="configuredApi"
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
