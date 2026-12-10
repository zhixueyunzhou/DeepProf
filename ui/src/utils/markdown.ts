import DOMPurify from 'dompurify'
import hljs from 'highlight.js/lib/common'
import katex from 'katex'
import MarkdownIt from 'markdown-it'
import type { StateBlock, StateInline } from 'markdown-it'

function escapeHtml(value: string) {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;')
}

function renderMath(source: string, displayMode: boolean) {
  try {
    return katex.renderToString(source, {
      displayMode,
      throwOnError: false,
      strict: 'ignore',
      trust: false,
      output: 'htmlAndMathml',
    })
  } catch {
    return `<span class="math-error">${escapeHtml(source)}</span>`
  }
}

function mathInline(state: StateInline, silent: boolean) {
  const start = state.pos
  const source = state.src
  let opener: '$' | '\\('
  let closer: '$' | '\\)'
  let contentStart: number

  if (source.startsWith('\\(', start)) {
    opener = '\\('
    closer = '\\)'
    contentStart = start + 2
  } else if (source[start] === '$' && source[start + 1] !== '$') {
    opener = '$'
    closer = '$'
    contentStart = start + 1
  } else {
    return false
  }

  if (
    contentStart >= state.posMax ||
    /\s/.test(source[contentStart] ?? '') ||
    (opener === '$' && source[contentStart] === '$')
  ) {
    return false
  }

  let close = source.indexOf(closer, contentStart)
  while (close !== -1 && close < state.posMax && source[close - 1] === '\\') {
    close = source.indexOf(closer, close + closer.length)
  }

  if (close === -1 || close >= state.posMax) return false

  const content = source.slice(contentStart, close)
  if (
    !content.trim() ||
    content.includes('\n') ||
    /\s$/.test(content) ||
    (opener === '$' && /^\d/.test(source[close + 1] ?? ''))
  ) {
    return false
  }

  if (!silent) {
    const token = state.push('math_inline', 'math', 0)
    token.content = content
    token.markup = opener
  }

  state.pos = close + closer.length
  return true
}

function mathBlock(
  state: StateBlock,
  startLine: number,
  endLine: number,
  silent: boolean,
) {
  if (state.sCount[startLine]! - state.blkIndent >= 4) return false

  const lineStart = state.bMarks[startLine]! + state.tShift[startLine]!
  const lineEnd = state.eMarks[startLine]!
  const firstLine = state.src.slice(lineStart, lineEnd)
  let opener: '$$' | '\\['
  let closer: '$$' | '\\]'

  if (firstLine.startsWith('$$') && !firstLine.startsWith('$$$')) {
    opener = '$$'
    closer = '$$'
  } else if (firstLine.startsWith('\\[')) {
    opener = '\\['
    closer = '\\]'
  } else {
    return false
  }

  if (silent) return true

  const lines: string[] = []
  const firstContent = firstLine.slice(opener.length)
  const sameLineClose = firstContent.indexOf(closer)
  let lastLine = startLine
  let content: string

  if (sameLineClose !== -1) {
    if (firstContent.slice(sameLineClose + closer.length).trim()) return false
    content = firstContent.slice(0, sameLineClose)
  } else {
    lines.push(firstContent)
    let foundClose = false

    for (let line = startLine + 1; line < endLine; line += 1) {
      const currentStart = state.bMarks[line]! + state.tShift[line]!
      const currentEnd = state.eMarks[line]!
      const currentLine = state.src.slice(currentStart, currentEnd)
      const closeIndex = currentLine.indexOf(closer)

      if (closeIndex === -1) {
        lines.push(currentLine)
        continue
      }

      if (currentLine.slice(closeIndex + closer.length).trim()) return false
      lines.push(currentLine.slice(0, closeIndex))
      lastLine = line
      foundClose = true
      break
    }

    if (!foundClose) return false
    content = lines.join('\n')
  }

  if (!content.trim()) return false

  const token = state.push('math_block', 'math', 0)
  token.block = true
  token.content = content
  token.markup = opener
  token.map = [startLine, lastLine + 1]
  state.line = lastLine + 1
  return true
}

function highlightCode(code: string, language: string) {
  const languageName = language.trim().split(/\s+/)[0] ?? ''
  let highlighted: string

  if (languageName && hljs.getLanguage(languageName)) {
    highlighted = hljs.highlight(code, {
      language: languageName,
      ignoreIllegals: true,
    }).value
  } else {
    highlighted = hljs.highlightAuto(code).value
  }

  const languageClass = languageName
    ? ` language-${escapeHtml(languageName)}`
    : ''

  return `<div class="code-block">
    <button type="button" class="code-copy" aria-label="复制代码" title="复制代码">
      <svg class="copy-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <rect x="8" y="8" width="11" height="11" rx="2" stroke="currentColor" stroke-width="1.8" />
        <path d="M16 8V6.5A2.5 2.5 0 0 0 13.5 4h-8A2.5 2.5 0 0 0 3 6.5v8A2.5 2.5 0 0 0 5.5 17H8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
      </svg>
      <svg class="copied-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="m5 12.5 4.2 4.2L19 7" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </button>
    <pre class="hljs"><code class="hljs${languageClass}">${highlighted}</code></pre>
  </div>`
}

const markdown = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true,
})

markdown.inline.ruler.before('escape', 'math_inline', mathInline)
markdown.block.ruler.before('fence', 'math_block', mathBlock, {
  alt: ['paragraph', 'reference', 'blockquote', 'list'],
})

markdown.renderer.rules.math_inline = (tokens, index) =>
  renderMath(tokens[index]?.content ?? '', false)
markdown.renderer.rules.math_block = (tokens, index) =>
  `<div class="math-block">${renderMath(tokens[index]?.content ?? '', true)}</div>\n`
markdown.renderer.rules.fence = (tokens, index) => {
  const token = tokens[index]
  const language = token?.info.trim().split(/\s+/)[0] ?? ''
  return `${highlightCode(token?.content ?? '', language)}\n`
}
markdown.renderer.rules.code_block = (tokens, index) =>
  `${highlightCode(tokens[index]?.content ?? '', '')}\n`

const defaultLinkOpen =
  markdown.renderer.rules.link_open ??
  ((tokens, index, options, _environment, renderer) =>
    renderer.renderToken(tokens, index, options))

markdown.renderer.rules.link_open = (
  tokens,
  index,
  options,
  environment,
  renderer,
) => {
  const token = tokens[index]
  token?.attrSet('target', '_blank')
  token?.attrSet('rel', 'noopener noreferrer')
  return defaultLinkOpen(tokens, index, options, environment, renderer)
}

export function renderMarkdown(content: string) {
  const rendered = markdown.render(content)

  return DOMPurify.sanitize(rendered, {
    USE_PROFILES: {
      html: true,
      svg: true,
      mathMl: true,
    },
  })
}
