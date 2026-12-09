<script setup lang="ts">
import type { MentorProfile } from '@/data/mentors'

defineProps<{
  mentor: MentorProfile
}>()

const emit = defineEmits<{
  select: [mentor: MentorProfile]
}>()
</script>

<template>
  <button
    type="button"
    class="group relative aspect-[3/4] min-w-0 overflow-hidden rounded-xl border border-[#e5e5e5] bg-[#f5f5f5] text-left hover:border-[#a3a3a3] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50 focus-visible:ring-offset-2"
    :aria-label="`选择 ${mentor.name}，${mentor.major}`"
    @click="emit('select', mentor)"
  >
    <span
      class="absolute inset-0"
      role="img"
      :aria-label="`${mentor.major}图片预留位置`"
    >
      <img
        v-if="mentor.imageUrl"
        :src="mentor.imageUrl"
        alt=""
        class="absolute inset-0 h-full w-full object-cover object-top"
      />
      <span v-else class="absolute inset-0 grid place-items-center">
        <span class="grid h-10 w-10 place-items-center rounded-full border border-dashed border-[#c7c7c7] text-[#a3a3a3] group-hover:border-[#737373] group-hover:text-[#404040]">
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" />
          </svg>
        </span>
      </span>
    </span>

    <span
      class="absolute right-2.5 top-2.5 z-30 max-w-[calc(100%-20px)] truncate rounded-full border border-white/20 bg-black/70 px-3 py-1.5 text-[11px] font-medium text-white backdrop-blur-md"
    >
      {{ mentor.major }}
    </span>

    <span
      class="absolute inset-x-0 bottom-0 z-30 block px-3 pb-3 pt-14 text-white"
      style="background: linear-gradient(to top, rgba(0, 0, 0, 0.92) 0%, rgba(0, 0, 0, 0.5) 34%, rgba(0, 0, 0, 0) 64%)"
    >
      <span class="block truncate text-[17px] font-semibold leading-tight">
        {{ mentor.name }}
        <span class="text-[13px] font-normal text-white/80">
          {{ mentor.focus }}
        </span>
      </span>
      <span class="mt-1 line-clamp-2 block text-[13px] font-normal leading-snug text-white/90">
        {{ mentor.tagline }}
      </span>
      <span class="mt-2 flex min-w-0 items-center gap-2 whitespace-nowrap text-[12px] font-medium">
        <span class="inline-flex shrink-0 items-center gap-1 font-semibold text-white">
          <svg class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          {{ mentor.methods[0] }}
        </span>
        <span class="min-w-0 truncate text-white/80">
          {{ mentor.styleLabel.replace('型', '') }}
        </span>
      </span>
    </span>
  </button>
</template>
