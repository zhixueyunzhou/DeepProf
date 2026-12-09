<script setup lang="ts">
withDefaults(
  defineProps<{
    size?: number
  }>(),
  {
    size: 36,
  },
)
</script>

<template>
  <span
    class="relative inline-grid shrink-0 place-items-center overflow-hidden rounded-[30%] bg-[#176b5b] shadow-[0_8px_20px_rgba(23,107,91,0.18)] ring-1 ring-black/5"
    :style="{ width: `${size}px`, height: `${size}px` }"
    aria-hidden="true"
  >
    <span
      class="absolute inset-0 bg-[radial-gradient(circle_at_24%_16%,rgba(255,255,255,0.28),transparent_40%),linear-gradient(145deg,#238372_0%,#176b5b_55%,#0f4e43_100%)]"
    />
    <svg
      class="relative z-10 h-[66%] w-[66%] text-white"
      viewBox="0 0 28 28"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      <path
        d="M6.2 5.4h6.1c5.8 0 9.5 3.3 9.5 8.6 0 5.4-3.7 8.6-9.5 8.6H6.2V5.4Z"
        stroke="currentColor"
        stroke-width="2.25"
        stroke-linejoin="round"
      />
      <path
        d="M11.1 10.2v8.2h1.4c3 0 5-1.4 5-4.4s-2-3.8-5-3.8h-1.4Z"
        fill="currentColor"
        fill-opacity=".92"
      />
      <circle cx="22.1" cy="5.8" r="1.7" fill="#F4C86B" />
    </svg>
  </span>
</template>
