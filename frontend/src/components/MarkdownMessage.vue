<script setup lang="ts">
import { computed } from 'vue'
import MarkdownIt from 'markdown-it'
const props = defineProps<{ content: string }>()
const markdown = new MarkdownIt({ html: false, breaks: true, linkify: true })
const originalLink = markdown.renderer.rules.link_open
markdown.renderer.rules.link_open = (tokens, index, options, env, self) => {
 tokens[index].attrSet('target', '_blank')
 tokens[index].attrSet('rel', 'noopener noreferrer')
 return originalLink ? originalLink(tokens, index, options, env, self) : self.renderToken(tokens, index, options)
}
// Show image descriptions without automatically requesting remote media.
markdown.renderer.rules.image = (tokens, index) => markdown.utils.escapeHtml(tokens[index].content || '图片')
markdown.renderer.rules.table_open = () => '<div class="markdown-table"><table>'
markdown.renderer.rules.table_close = () => '</table></div>'
const html = computed(() => markdown.render(props.content))
</script>
<template><div class="markdown-message" v-html="html"></div></template>
<style scoped>
.markdown-message { min-width:0; white-space:normal!important; overflow-wrap:anywhere; font-size:1.0625rem; line-height:1.85; }
.markdown-message :deep(> :first-child) { margin-top:0; }
.markdown-message :deep(> :last-child) { margin-bottom:0; }
.markdown-message :deep(p) { margin:.7em 0; }
.markdown-message :deep(strong) { font-weight:700; color:#294637; }
.markdown-message :deep(em) { font-style:italic; }
.markdown-message :deep(h1),.markdown-message :deep(h2),.markdown-message :deep(h3),.markdown-message :deep(h4),.markdown-message :deep(h5),.markdown-message :deep(h6) { margin:1.2em 0 .5em; font-weight:650; line-height:1.5; color:#294637; }
.markdown-message :deep(h1) { font-size:1.5em; }.markdown-message :deep(h2) { font-size:1.3em; }.markdown-message :deep(h3) { font-size:1.15em; }
.markdown-message :deep(ul),.markdown-message :deep(ol) { margin:.7em 0; padding-left:1.6em; }
.markdown-message :deep(ul) { list-style:disc; }.markdown-message :deep(ol) { list-style:decimal; }.markdown-message :deep(li) { margin:.3em 0; }
.markdown-message :deep(blockquote) { margin:1em 0; padding:.4em 1em; border-left:3px solid #a8c0a0; background:#f4f7f0; color:#5c705d; }
.markdown-message :deep(a) { color:#34735a; text-decoration:underline; text-underline-offset:3px; }
.markdown-message :deep(a:focus-visible) { outline:2px solid #75a48b; outline-offset:3px; }
.markdown-message :deep(code) { padding:.15em .35em; border-radius:.3em; background:#edf1e8; font-size:.9em; font-family:Consolas,monospace; }
.markdown-message :deep(pre) { max-width:100%; overflow:auto; margin:1em 0; padding:1em; border:1px solid #dce5d6; border-radius:.55em; background:#f5f7f1; white-space:pre; }
.markdown-message :deep(pre code) { padding:0; background:transparent; font-size:.9em; }
.markdown-message :deep(.markdown-table) { max-width:100%; overflow-x:auto; margin:1em 0; }
.markdown-message :deep(table) { width:100%; border-collapse:collapse; font-size:.95em; }
.markdown-message :deep(th),.markdown-message :deep(td) { border:1px solid #dbe4d5; padding:.5em .75em; text-align:left; min-width:6em; }
.markdown-message :deep(th) { background:#edf3e7; font-weight:650; }
.markdown-message :deep(hr) { margin:1.3em 0; border:0; border-top:1px solid #dce5d7; }
</style>
