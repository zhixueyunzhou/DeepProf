<script setup lang="ts">
import DeepProfMark from '@/components/DeepProfMark.vue'
import { getLocalMentorImageUrl } from '@/data/mentorImages'

const heroImageUrl = getLocalMentorImageUrl('010101')
const studyImageUrl = getLocalMentorImageUrl('020101') ?? heroImageUrl

const capabilities = [
  {
    index: '01',
    title: '从专业出发',
    description:
      '围绕专业知识展开对话，提升提问的针对性',
  },
  {
    index: '02',
    title: '按你的节奏追问',
    description:
      '用自然语言追问，让理解沿上下文持续深入',
  },
  {
    index: '03',
    title: '把理解留下',
    description:
      '从概念到实践，把每次对话沉淀为学习线索',
  },
]

const workflow = [
  {
    number: '01',
    label: '选择导师',
    title: '先找到与你问题匹配的视角',
    description:
      '从当前问题出发，选择更贴近需要的导师视角',
    points: ['贴近真实学习语境', '可按交流风格选择', '清楚了解导师的方法特点'],
  },
  {
    number: '02',
    label: '开始对话',
    title: '从真正卡住的地方开始学习',
    description:
      '描述困惑、材料或目标，导师会从你的起点继续追问',
    points: ['支持连续追问', '围绕上下文深入', '随时更换导师或重新开始'],
  },
]

const faqs = [
  {
    question: 'DeepProf 是什么？',
    answer:
      'DeepProf 从问题出发，把专业知识、思考方法与持续对话结合起来',
  },
  {
    question: '它和普通 AI 问答有什么不同？',
    answer:
      '普通问答止于一次回答，DeepProf 更重视连续追问和逐步理解',
  },
  {
    question: '我应该如何选择导师？',
    answer:
      '先找到适合的交流风格，再从具体问题开始，也可以随时调整思考视角',
  },
]
</script>

<template>
  <div class="min-h-screen overflow-x-hidden bg-white text-[#0a0a0a]">
    <header
      class="sticky top-0 z-40 border-b border-[#e5e5e5] bg-white/92 backdrop-blur-xl"
    >
      <div
        class="mx-auto flex h-[68px] w-full max-w-[1180px] items-center justify-between px-5 md:px-8"
      >
        <RouterLink
          to="/"
          class="flex items-center gap-2.5 rounded-lg outline-none focus-visible:ring-2 focus-visible:ring-[#3b82f6]/50"
          aria-label="DeepProf 首页"
        >
          <DeepProfMark :size="34" />
          <span class="text-[18px] font-medium tracking-[-0.035em] text-black">
            DeepProf
          </span>
        </RouterLink>
      </div>
    </header>

    <main>
      <section
        class="mx-auto grid w-full max-w-[1180px] items-center gap-10 px-5 pb-14 pt-10 md:grid-cols-[minmax(0,1fr)_minmax(300px,400px)] md:gap-14 md:px-8 md:pb-20 md:pt-16"
      >
        <div>
          <p class="flex items-center gap-2 text-[12px] font-medium tracking-[0.08em] text-black">
            <span class="h-px w-7 bg-black" />
            你的学科导师
          </p>

          <h1
            class="mt-5 max-w-[760px] text-[36px] font-medium leading-[1.08] tracking-[-0.055em] text-black sm:text-[44px] md:text-[54px]"
          >
            和
            <span>人工智能导师</span>
            把问题聊透
          </h1>

          <p class="mt-5 max-w-[680px] text-[15px] leading-7 text-[#737373] md:text-[17px] md:leading-8">
            DeepProf 陪你从具体困惑出发，在追问中理清思路并建立自己的知识路径
          </p>

          <div class="mt-7 flex flex-wrap gap-3">
            <RouterLink
              :to="{ name: 'chat', query: { view: 'mentors' } }"
              class="inline-flex min-h-11 items-center justify-center rounded-full bg-black px-6 text-[13px] font-medium text-white hover:bg-[#262626]"
            >
              探索导师
            </RouterLink>
            <RouterLink
              :to="{ name: 'chat', query: { view: 'generator' } }"
              class="inline-flex min-h-11 items-center justify-center rounded-full border border-[#d4d4d4] bg-white px-6 text-[13px] font-medium text-[#404040] hover:bg-[#fafafa]"
            >
              浏览导师生成器
            </RouterLink>
          </div>
        </div>

        <figure
          class="rounded-xl border border-[#e5e5e5] bg-white p-2"
        >
          <div
            class="relative aspect-[4/5] overflow-hidden rounded-xl border border-[#e5e5e5] bg-[#fafafa]"
            role="img"
            aria-label="DeepProf 哲学导师林知远的人物封面"
          >
            <img
              v-if="heroImageUrl"
              :src="heroImageUrl"
              alt=""
              class="absolute inset-0 h-full w-full object-cover object-center"
            />
            <span class="absolute left-4 top-4 rounded-full border border-[#e5e5e5] bg-white px-3 py-1 text-[9px] font-medium tracking-[0.12em] text-[#737373]">
              MENTOR PORTRAIT
            </span>
            <span v-if="!heroImageUrl" class="absolute inset-0 grid place-items-center">
              <span class="grid h-14 w-14 place-items-center rounded-full border border-dashed border-[#d4d4d4] bg-white text-[#a3a3a3]">
                <svg class="h-6 w-6" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" />
                </svg>
              </span>
            </span>
            <span class="absolute bottom-4 left-4 right-4 flex items-center justify-between text-[9px] font-medium tracking-[0.1em] text-white">
              <span class="rounded-full bg-black/45 px-2.5 py-1 backdrop-blur-sm">林知远 · 哲学导师</span>
              <span class="rounded-full bg-black/45 px-2.5 py-1 backdrop-blur-sm">COVER 3:4</span>
            </span>
          </div>
          <figcaption class="px-3 pb-2 pt-3 text-[11px] leading-5 text-[#737373]">
            真实导师肖像，帮助你在进入对话前先认识这位同行者
          </figcaption>
        </figure>
      </section>

      <section
        id="capabilities"
        class="scroll-mt-20 border-y border-[#e5e5e5] bg-[#fafafa]"
        aria-labelledby="capabilities-heading"
      >
        <div class="mx-auto w-full max-w-[1180px] px-5 py-12 md:px-8 md:py-16">
          <div class="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
            <div>
              <p class="text-[11px] font-medium uppercase tracking-[0.16em] text-[#737373]">从问题开始</p>
              <h2 id="capabilities-heading" class="mt-3 text-[27px] font-medium tracking-[-0.035em] text-black md:text-[34px]">
                不以“给答案”结束，而是让理解真正发生
              </h2>
            </div>
            <p class="max-w-[390px] text-[13px] leading-6 text-[#737373]">
              导师把专业方法带进对话，帮你从不同角度看问题
            </p>
          </div>

          <div class="mt-8 grid gap-3 md:grid-cols-3">
            <article
              v-for="capability in capabilities"
              :key="capability.index"
              class="rounded-xl border border-[#e5e5e5] bg-white p-5 md:p-6"
            >
              <div class="flex items-center justify-between">
                <span class="grid h-9 w-9 place-items-center rounded-full border border-[#e5e5e5] bg-[#fafafa] text-black">
                  <svg class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <path d="m12 3 2.2 5.1L20 10l-5.8 1.9L12 17l-2.2-5.1L4 10l5.8-1.9L12 3Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" />
                  </svg>
                </span>
                <span class="text-[10px] font-medium tracking-[0.14em] text-[#a3a3a3]">{{ capability.index }}</span>
              </div>
              <h3 class="mt-5 text-[17px] font-medium tracking-[-0.02em] text-black">{{ capability.title }}</h3>
              <p class="mt-2.5 text-[13px] leading-6 text-[#737373]">{{ capability.description }}</p>
            </article>
          </div>
        </div>
      </section>

      <section
        id="how-it-works"
        class="scroll-mt-20 border-y border-[#e5e5e5] bg-[#fafafa]"
        aria-labelledby="workflow-heading"
      >
        <div class="mx-auto w-full max-w-[1180px] px-5 py-12 md:px-8 md:py-16">
          <div class="max-w-[720px]">
            <p class="text-[11px] font-medium uppercase tracking-[0.16em] text-[#737373]">它如何运作</p>
            <h2 id="workflow-heading" class="mt-3 text-[27px] font-medium tracking-[-0.035em] text-black md:text-[34px]">
              一次对话，如何成为一次真正的学习
            </h2>
            <p class="mt-3 text-[14px] leading-7 text-[#737373]">
              从具体困惑进入，再用连续对话连接概念、方法和应用
            </p>
          </div>

          <div class="mt-8 grid gap-4 md:grid-cols-2">
            <article
              v-for="step in workflow"
              :key="step.number"
              class="rounded-xl border border-[#e5e5e5] bg-white p-6 md:p-7"
            >
              <div class="flex items-center justify-between">
                <span class="rounded-full bg-[#f5f5f5] px-3 py-1 text-[9px] font-medium tracking-[0.1em] text-[#404040]">
                  {{ step.label }}
                </span>
                <span class="font-mono text-[12px] font-medium text-[#a3a3a3]">{{ step.number }}</span>
              </div>
              <h3 class="mt-5 max-w-[440px] text-[21px] font-medium leading-8 tracking-[-0.025em] text-black">
                {{ step.title }}
              </h3>
              <p class="mt-3 text-[13px] leading-6 text-[#737373]">{{ step.description }}</p>
              <ul class="mt-5 space-y-2.5 border-t border-[#e5e5e5] pt-4">
                <li
                  v-for="point in step.points"
                  :key="point"
                  class="flex items-center gap-2.5 text-[12px] font-medium text-[#525252]"
                >
                  <span class="grid h-4 w-4 place-items-center rounded-full bg-[#f0f0f0] text-black">
                    <svg class="h-2.5 w-2.5" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                      <path d="m2.5 6 2.2 2.2 4.8-4.8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                  </span>
                  {{ point }}
                </li>
              </ul>
            </article>
          </div>

        </div>
      </section>

      <section
        id="faq"
        class="scroll-mt-20 border-t border-[#e5e5e5] bg-[#fafafa]"
        aria-labelledby="faq-heading"
      >
        <div class="mx-auto grid w-full max-w-[1180px] gap-10 px-5 py-12 md:grid-cols-[minmax(0,1fr)_minmax(280px,350px)] md:px-8 md:py-16">
          <div>
            <p class="text-[11px] font-medium uppercase tracking-[0.16em] text-[#737373]">关于 DeepProf</p>
            <h2 id="faq-heading" class="mt-3 text-[27px] font-medium tracking-[-0.035em] text-black md:text-[34px]">
              开始之前，你可能想知道
            </h2>
            <div class="mt-6 space-y-2.5">
              <details
                v-for="faq in faqs"
                :key="faq.question"
                class="group rounded-xl border border-[#e5e5e5] bg-white px-5 py-4"
              >
                <summary class="flex cursor-pointer list-none items-center justify-between gap-4 text-[13px] font-medium text-black [&::-webkit-details-marker]:hidden">
                  {{ faq.question }}
                  <span class="relative grid h-5 w-5 shrink-0 place-items-center text-[#737373]">
                    <span class="absolute h-px w-3 bg-current" />
                    <span class="absolute h-3 w-px bg-current transition-transform group-open:rotate-90" />
                  </span>
                </summary>
                <p class="mt-3 border-t border-[#e5e5e5] pt-3 text-[12px] leading-6 text-[#737373]">
                  {{ faq.answer }}
                </p>
              </details>
            </div>
          </div>

          <aside>
            <h2 class="text-[20px] font-medium tracking-[-0.025em] text-black">学习原则</h2>
            <div class="mt-4 overflow-hidden rounded-xl border border-[#e5e5e5] bg-white">
              <p class="border-b border-[#e5e5e5] px-4 py-3.5 text-[12px] leading-5 text-[#525252]">
                从一个具体问题开始，而不是从现成答案开始
              </p>
              <p class="border-b border-[#e5e5e5] px-4 py-3.5 text-[12px] leading-5 text-[#525252]">
                允许追问、停顿和反复，让理解按自己的节奏展开
              </p>
              <p class="px-4 py-3.5 text-[12px] leading-5 text-[#525252]">
                最终留下的是方法，而不只是一次对话记录
              </p>
            </div>

            <figure class="mt-6 rounded-xl border border-[#e5e5e5] bg-white p-2">
              <div
                class="relative grid aspect-[4/5] place-items-center overflow-hidden rounded-xl border border-[#e5e5e5] bg-[#fafafa] text-[#a3a3a3]"
                role="img"
                aria-label="DeepProf 导师指导与学习场景"
              >
                <img
                  v-if="studyImageUrl"
                  :src="studyImageUrl"
                  alt=""
                  class="absolute inset-0 h-full w-full object-cover object-center"
                />
                <span v-else class="relative grid h-11 w-11 place-items-center rounded-full border border-dashed border-[#d4d4d4]">
                  <svg class="h-5 w-5" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" />
                  </svg>
                </span>
              </div>
              <figcaption class="px-2 pb-1 pt-2.5 text-[10px] leading-5 text-[#737373]">
                从真实问题出发，在持续对话中形成自己的学习路径
              </figcaption>
            </figure>
          </aside>
        </div>
      </section>

    </main>

    <footer class="border-t border-[#e5e5e5] bg-[#fafafa]">
      <div
        class="mx-auto flex w-full max-w-[1180px] flex-col gap-6 px-5 py-9 text-[11px] text-[#737373] md:flex-row md:items-center md:justify-between md:px-8"
      >
        <div class="flex items-center gap-2.5">
          <DeepProfMark :size="26" />
          <div>
            <p class="font-medium text-black">DeepProf</p>
            <p class="mt-0.5">从问题出发，真正理解知识</p>
          </div>
        </div>
        <p class="max-w-[360px] leading-5">以问题为起点，以理解为目的</p>
      </div>
    </footer>
  </div>
</template>
