<script setup lang="ts">
import { computed } from 'vue'
import MajorMentorAvatar from '@/components/MajorMentorAvatar.vue'
import type { MentorProfile } from '@/data/mentors'

const props = defineProps<{
  mentor: MentorProfile
}>()

const focusAreas = computed(() =>
  props.mentor.methods.slice(0, 3).map((method) => method.replace('型', '')),
)
</script>

<template>
  <aside
    class="portrait-panel relative h-full w-[clamp(380px,34vw,520px)] shrink-0 overflow-hidden border-l border-[#deded9] bg-[#161616] text-white"
    aria-label="导师形象与资料"
  >
    <div class="portrait-backdrop absolute inset-0" />

    <img
      v-if="mentor.imageUrl"
      :key="mentor.id"
      :src="mentor.imageUrl"
      :alt="`${mentor.name} 的导师形象`"
      class="portrait-photo absolute inset-0 h-full w-full object-cover object-[50%_18%] transition-transform duration-700 ease-out hover:scale-[1.015]"
    />

    <div v-else class="portrait-placeholder absolute inset-0 flex items-center justify-center">
      <div class="portrait-orbit portrait-orbit-large" />
      <div class="portrait-orbit portrait-orbit-small" />
      <span class="portrait-grid" />
      <div class="relative z-10 flex flex-col items-center text-center">
        <span class="mb-5 text-[10px] font-medium uppercase tracking-[0.24em] text-white/55">
          {{ mentor.category }} · {{ mentor.className }}
        </span>
        <MajorMentorAvatar :mentor="mentor" :size="172" class="portrait-avatar" />
        <span class="mt-6 text-[22px] font-medium tracking-[-0.04em] text-white">
          {{ mentor.name }}
        </span>
        <span class="mt-1.5 text-[12px] text-white/55">{{ mentor.title }}</span>
      </div>
    </div>

    <div class="pointer-events-none absolute inset-0 bg-gradient-to-b from-black/25 via-transparent to-black/90" />
    <div class="pointer-events-none absolute inset-x-0 bottom-0 h-[62%] bg-gradient-to-t from-black via-black/55 to-transparent" />

    <div class="absolute inset-x-0 bottom-0 z-20 px-5 pb-6 pt-28">
      <div class="flex items-start gap-3">
        <span class="shrink-0 overflow-hidden rounded-full border-2 border-white/35 shadow-lg">
          <MajorMentorAvatar :mentor="mentor" :size="51" />
        </span>
        <div class="min-w-0 flex-1 pt-0.5">
          <h2 class="truncate text-[24px] font-semibold leading-tight tracking-[-0.045em] text-white">
            {{ mentor.name }}
          </h2>
          <p class="mt-1.5 truncate text-[11px] text-white/65">
            {{ mentor.title }} · {{ mentor.category }}
          </p>
        </div>
      </div>

      <p class="mt-4 line-clamp-2 text-[13px] leading-6 text-white/82">
        {{ mentor.tagline }}
      </p>

      <div class="mt-4 flex flex-wrap gap-1.5">
        <span
          v-for="focus in focusAreas"
          :key="focus"
          class="rounded-full border border-white/15 bg-white/10 px-2.5 py-1 text-[9.5px] font-medium text-white/75 backdrop-blur-sm"
        >
          {{ focus }}
        </span>
      </div>
    </div>
  </aside>
</template>

<style scoped>
.portrait-backdrop {
  background:
    radial-gradient(circle at 50% 18%, rgba(255, 255, 255, 0.42), transparent 34%),
    linear-gradient(145deg, #d8d0c6 0%, #b8aea2 44%, #756e67 100%);
}

.portrait-photo {
  filter: saturate(0.88) contrast(1.02);
}

.portrait-placeholder {
  overflow: hidden;
  background:
    radial-gradient(circle at 50% 28%, rgba(255, 255, 255, 0.18), transparent 32%),
    linear-gradient(150deg, #7c877e 0%, #3e4b46 46%, #171c1a 100%);
}

.portrait-placeholder::after {
  position: absolute;
  inset: 0;
  content: '';
  background: linear-gradient(125deg, rgba(255, 255, 255, 0.09), transparent 32%, rgba(0, 0, 0, 0.18));
}

.portrait-grid {
  position: absolute;
  inset: 0;
  opacity: 0.22;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.12) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.12) 1px, transparent 1px);
  background-size: 38px 38px;
  mask-image: linear-gradient(to bottom, black, transparent 72%);
}

.portrait-orbit {
  position: absolute;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 999px;
}

.portrait-orbit-large {
  width: 310px;
  height: 310px;
  transform: translateY(-24px);
}

.portrait-orbit-small {
  width: 228px;
  height: 228px;
  transform: translateY(-24px);
  background: rgba(255, 255, 255, 0.055);
  box-shadow: 0 30px 90px rgba(0, 0, 0, 0.22);
}

.portrait-avatar {
  box-shadow:
    0 0 0 8px rgba(255, 255, 255, 0.09),
    0 24px 70px rgba(0, 0, 0, 0.28);
}
</style>
