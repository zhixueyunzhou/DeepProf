<script setup lang="ts">
import { computed } from 'vue'
import type { MentorProfile } from '@/data/mentors'

const props = withDefaults(
  defineProps<{
    mentor: Pick<MentorProfile, 'name' | 'category' | 'avatarSeed' | 'imageUrl'>
    size?: number
  }>(),
  {
    size: 38,
  },
)

const avatarStyle = computed(() => ({
  width: `${props.size}px`,
  height: `${props.size}px`,
  color: '#262626',
  background: '#f5f5f5',
  boxShadow: 'inset 0 0 0 1px #e5e5e5',
}))

const initial = computed(() => props.mentor.name.slice(0, 1))
const accent = computed(() => '#0a0a0a')
</script>

<template>
  <span
    class="relative inline-grid shrink-0 place-items-center overflow-hidden rounded-[34%]"
    :style="avatarStyle"
    aria-hidden="true"
  >
    <img
      v-if="mentor.imageUrl"
      :src="mentor.imageUrl"
      alt=""
      class="absolute inset-0 h-full w-full object-cover object-top"
    />
    <span v-else class="absolute -right-2 -top-2 h-1/2 w-1/2 rounded-full border border-white/50" />
    <span
      v-if="!mentor.imageUrl"
      class="absolute bottom-[16%] right-[16%] h-1.5 w-1.5 rounded-full ring-2 ring-white/70"
      :style="{ backgroundColor: accent }"
    />
    <span
      v-if="!mentor.imageUrl"
      class="relative -translate-y-px font-medium tracking-[-0.08em]"
      :style="{ fontSize: `${Math.max(size * 0.34, 8)}px` }"
    >
      {{ initial }}
    </span>
  </span>
</template>
