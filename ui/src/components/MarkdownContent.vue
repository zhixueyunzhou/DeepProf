<script setup lang="ts">
import { computed } from 'vue'
import { copyText } from '@/utils/clipboard'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{
  content: string
}>()

const renderedContent = computed(() => renderMarkdown(props.content))
const copyTimers = new WeakMap<HTMLButtonElement, number>()

function showCopyState(
  button: HTMLButtonElement,
  state: 'copied' | 'error',
) {
  const previousTimer = copyTimers.get(button)
  if (previousTimer) window.clearTimeout(previousTimer)

  button.classList.toggle('is-copied', state === 'copied')
  button.classList.toggle('is-error', state === 'error')
  const label = state === 'copied' ? '已复制' : '复制失败'
  button.setAttribute('aria-label', label)
  button.title = label

  copyTimers.set(
    button,
    window.setTimeout(() => {
      button.classList.remove('is-copied', 'is-error')
      button.setAttribute('aria-label', '复制代码')
      button.title = '复制代码'
    }, 1600),
  )
}

async function handleContentClick(event: MouseEvent) {
  const target = event.target
  if (!(target instanceof Element)) return

  const button = target.closest<HTMLButtonElement>('.code-copy')
  if (!button || !event.currentTarget || !(event.currentTarget as Element).contains(button)) {
    return
  }

  const code = button.closest('.code-block')?.querySelector('code')?.textContent
  if (!code) return

  try {
    await copyText(code)
    showCopyState(button, 'copied')
  } catch {
    showCopyState(button, 'error')
  }
}
</script>

<template>
  <div
    class="markdown-body"
    v-html="renderedContent"
    @click="handleContentClick"
  />
</template>
