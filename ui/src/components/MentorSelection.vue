<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  ref,
  watch,
} from 'vue'
import MajorMentorCard from '@/components/MajorMentorCard.vue'
import type { MentorProfile } from '@/data/mentors'

const props = defineProps<{
  mentors: MentorProfile[]
  searchQuery: string
  category: string
  majorClass: string
  teachingStyle: string
}>()

const emit = defineEmits<{
  select: [mentor: MentorProfile]
}>()

const PAGE_SIZE = 15
const visibleCount = ref(PAGE_SIZE)
const loadSentinel = ref<HTMLElement | null>(null)
let observer: IntersectionObserver | undefined

const filteredMentors = computed(() => {
  const query = props.searchQuery.trim().toLowerCase()

  return props.mentors.filter((mentor) => {
    const matchesCategory = props.category === '全部学科' || mentor.category === props.category
    const matchesClass =
      props.majorClass === '全部专业类' || mentor.className === props.majorClass
    const matchesStyle =
      props.teachingStyle === '全部风格' || mentor.styleLabel === props.teachingStyle
    const matchesQuery =
      !query ||
      mentor.name.toLowerCase().includes(query) ||
      mentor.major.toLowerCase().includes(query) ||
      mentor.category.toLowerCase().includes(query) ||
      mentor.className.toLowerCase().includes(query) ||
      mentor.personality.toLowerCase().includes(query) ||
      mentor.styleLabel.toLowerCase().includes(query) ||
      mentor.methods.some((method) => method.toLowerCase().includes(query))

    return matchesCategory && matchesClass && matchesStyle && matchesQuery
  })
})

const visibleMentors = computed(() => filteredMentors.value.slice(0, visibleCount.value))
const hasMore = computed(() => visibleCount.value < filteredMentors.value.length)

function loadMore() {
  if (!hasMore.value) return
  visibleCount.value = Math.min(visibleCount.value + PAGE_SIZE, filteredMentors.value.length)
}

function observeSentinel() {
  observer?.disconnect()
  if (!loadSentinel.value) return

  observer = new IntersectionObserver(
    (entries) => {
      if (entries[0]?.isIntersecting) loadMore()
    },
    { rootMargin: '700px 0px' },
  )
  observer.observe(loadSentinel.value)
}

watch(
  () => [props.searchQuery, props.category, props.majorClass, props.teachingStyle],
  () => {
    visibleCount.value = PAGE_SIZE
    nextTick(observeSentinel)
  },
)

watch(hasMore, async (value) => {
  if (!value) return
  await nextTick()
  observeSentinel()
})

onMounted(observeSentinel)

onBeforeUnmount(() => {
  observer?.disconnect()
})
</script>

<template>
  <main class="mx-auto w-full max-w-[1500px] pt-5">
    <div class="mx-auto w-full">
      <div
        v-if="filteredMentors.length > 0"
        class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5"
      >
        <MajorMentorCard
          v-for="mentor in visibleMentors"
          :key="mentor.id"
          :mentor="mentor"
          @select="emit('select', $event)"
        />
      </div>

      <div
        v-else
        class="grid min-h-[300px] place-items-center rounded-xl border border-dashed border-[#d4d4d4] bg-[#fafafa] text-center"
      >
        <div>
          <span class="mx-auto grid h-12 w-12 place-items-center rounded-full bg-[#f0f0f0] text-[#737373]">
            <svg class="h-5 w-5" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.7" />
              <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
            </svg>
          </span>
          <p class="mt-3 text-[13px] font-medium text-black">没有找到匹配的导师</p>
          <p class="mt-1 text-[11px] text-[#737373]">尝试更换搜索词或筛选项</p>
        </div>
      </div>

      <div ref="loadSentinel" class="flex h-16 items-center justify-center">
        <button
          v-if="hasMore"
          type="button"
          class="rounded-full border border-[#d4d4d4] bg-white px-4 py-2 text-[11px] font-medium text-[#404040] hover:border-[#a3a3a3] hover:text-black"
          @click="loadMore"
        >
          加载更多导师
        </button>
          <span v-else-if="filteredMentors.length > PAGE_SIZE" class="text-[9.5px] text-[#a3a3a3]">
          已显示全部 {{ filteredMentors.length }} 位导师
        </span>
      </div>
    </div>
  </main>
</template>
