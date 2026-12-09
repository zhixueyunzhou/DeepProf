<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    category: string
    size?: number
  }>(),
  {
    size: 56,
  },
)

const avatarClass = computed(() => 'bg-[#f5f5f5] text-[#262626] ring-[#e5e5e5]')
</script>

<template>
  <span
    class="relative inline-grid shrink-0 place-items-center overflow-hidden rounded-[32%] ring-1"
    :class="avatarClass"
    :style="{ width: `${size}px`, height: `${size}px` }"
    aria-hidden="true"
  >
    <svg
      v-if="category === '工学'"
      class="relative h-[54%] w-[54%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M12 4.2h4l.6 2.4c.8.3 1.5.7 2.2 1.2l2.3-.8 2 3.4-1.8 1.7a9 9 0 0 1 0 2.5l1.8 1.7-2 3.4-2.3-.8c-.7.5-1.4.9-2.2 1.2l-.6 2.4h-4l-.6-2.4a9.7 9.7 0 0 1-2.2-1.2l-2.3.8-2-3.4 1.8-1.7a9 9 0 0 1 0-2.5L3.9 10.4l2-3.4 2.3.8c.7-.5 1.4-.9 2.2-1.2l.6-2.4Z" stroke="currentColor" stroke-width="1.55" stroke-linejoin="round" />
      <circle cx="14" cy="14.7" r="3.2" stroke="currentColor" stroke-width="1.55" />
    </svg>
    <svg
      v-else-if="category === '理学'"
      class="relative h-[57%] w-[57%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <ellipse cx="14" cy="14" rx="11" ry="4.4" stroke="currentColor" stroke-width="1.5" />
      <ellipse cx="14" cy="14" rx="11" ry="4.4" stroke="currentColor" stroke-width="1.5" transform="rotate(60 14 14)" />
      <ellipse cx="14" cy="14" rx="11" ry="4.4" stroke="currentColor" stroke-width="1.5" transform="rotate(120 14 14)" />
      <circle cx="14" cy="14" r="1.8" fill="currentColor" />
    </svg>
    <svg
      v-else-if="category === '经济学'"
      class="relative h-[54%] w-[54%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M4.5 21.5h19M6.5 18V12m5 6V7.5m5 10.5v-4m5 4V4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
      <path d="m6 8 5.5-3 5 2.5 5-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    </svg>
    <svg
      v-else-if="category === '医学'"
      class="relative h-[55%] w-[55%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M14 23.2S4.3 18 4.3 10.9a5.2 5.2 0 0 1 9.7-2.7 5.2 5.2 0 0 1 9.7 2.7c0 7.1-9.7 12.3-9.7 12.3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" />
      <path d="M7.8 14h3.3l1.4-3.3 2.4 7 1.6-3.7h3.7" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" />
    </svg>
    <svg
      v-else-if="category === '法学'"
      class="relative h-[54%] w-[54%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M14 4v20M8 24h12M6 8h16M8 8l-4 8h8L8 8Zm12 0-4 8h8l-4-8Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    </svg>
    <svg
      v-else-if="category === '文学'"
      class="relative h-[54%] w-[54%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="m5 21.5.8-4.3L18.4 4.6a2.1 2.1 0 0 1 3 0l2 2a2.1 2.1 0 0 1 0 3L10.8 22.2l-5.8-.7Z" stroke="currentColor" stroke-width="1.55" stroke-linejoin="round" />
      <path d="m16.7 6.3 5 5M5.8 17.2l5 5" stroke="currentColor" stroke-width="1.45" />
    </svg>
    <svg
      v-else-if="category === '艺术学'"
      class="relative h-[55%] w-[55%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M14 4.2a9.8 9.8 0 1 0 0 19.6h1.1a2.2 2.2 0 0 0 .8-4.3 2.1 2.1 0 0 1 1.1-4h2.4A4.6 4.6 0 0 0 24 11c-.2-3.9-4.4-6.8-10-6.8Z" stroke="currentColor" stroke-width="1.5" />
      <circle cx="8.4" cy="11" r="1.2" fill="currentColor" />
      <circle cx="12" cy="7.6" r="1.2" fill="currentColor" />
      <circle cx="17" cy="7.9" r="1.2" fill="currentColor" />
      <circle cx="7.9" cy="16" r="1.2" fill="currentColor" />
    </svg>
    <svg
      v-else-if="category === '管理学'"
      class="relative h-[55%] w-[55%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <rect x="4" y="4.5" width="7.5" height="7.5" rx="1.5" stroke="currentColor" stroke-width="1.5" />
      <rect x="16.5" y="4.5" width="7.5" height="7.5" rx="1.5" stroke="currentColor" stroke-width="1.5" />
      <rect x="4" y="16" width="7.5" height="7.5" rx="1.5" stroke="currentColor" stroke-width="1.5" />
      <rect x="16.5" y="16" width="7.5" height="7.5" rx="1.5" stroke="currentColor" stroke-width="1.5" />
      <path d="M11.5 8.2h5M7.8 12v4M20.2 12v4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" />
    </svg>
    <svg
      v-else-if="category === '教育学'"
      class="relative h-[55%] w-[55%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M4 6.5c3.6-.9 7-.3 10 1.5v15c-3-1.8-6.4-2.4-10-1.5v-15ZM24 6.5c-3.6-.9-7-.3-10 1.5v15c3-1.8 6.4-2.4 10-1.5v-15Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
      <path d="M7 10.5c1.5-.2 2.7 0 4 .7M7 14c1.5-.2 2.7 0 4 .7M21 10.5c-1.5-.2-2.7 0-4 .7" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" />
    </svg>
    <svg
      v-else-if="category === '农学'"
      class="relative h-[55%] w-[55%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M14 23V11.5M14 15c-4.8 0-8-2.5-8-7 4.8 0 8 2.5 8 7Zm0-3.5c4.8 0 8-2.5 8-7-4.8 0-8 2.5-8 7Z" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round" />
      <path d="M9 23h10" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" />
    </svg>
    <svg
      v-else-if="category === '历史学'"
      class="relative h-[55%] w-[55%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <path d="M6 8h16M7.5 8v13M20.5 8v13M4.5 23h19M5.5 6h17L14 3.2 5.5 6Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
      <path d="M10.5 12v5m3.5-5v5m3.5-5v5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
    </svg>
    <svg
      v-else
      class="relative h-[55%] w-[55%]"
      viewBox="0 0 28 28"
      fill="none"
    >
      <circle cx="14" cy="14" r="10" stroke="currentColor" stroke-width="1.5" />
      <path d="M14 8.2c.4 3.4 2 5 5.4 5.4-3.4.4-5 2-5.4 5.4-.4-3.4-2-5-5.4-5.4 3.4-.4 5-2 5.4-5.4Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
    </svg>
  </span>
</template>
