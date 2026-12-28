<script setup lang="ts">
import type { Work } from '@/api/works'
import type { Diagram } from '@/api/diagrams'
import type { SavedGuide } from '@/api/works'
defineProps<{ work: Work }>()
</script>
<template>
  <div class="work-thumbnail" :class="work.kind || 'article'" aria-hidden="true">
    <template v-if="work.kind === 'diagram'"><span class="preview-label">{{ (work.data as Diagram)?.template === 'timeline' ? '时间线' : (work.data as Diagram)?.template === 'outline' ? '内容脉络' : '流程图' }}</span><div class="mini-flow"><template v-for="node in (work.data as Diagram)?.nodes?.slice(0, 3)" :key="node.order"><i></i><span>{{ node.heading || node.text }}</span></template></div></template>
    <template v-else-if="work.kind === 'guide'"><span class="preview-label">阅读问题卡</span><div class="mini-cards"><span v-for="(card, i) in (work.data as SavedGuide)?.cards?.slice(0, 3)" :key="i"><b>0{{ i + 1 }}</b>{{ card.question }}</span></div></template>
    <template v-else><span class="preview-label">MANUSCRIPT / 正文</span><strong>{{ work.title }}</strong><p>{{ work.content.slice(0, 130) }}</p><div class="paper-rule"></div></template>
  </div>
</template>
<style scoped>
.work-thumbnail { min-height:10rem; overflow:hidden; padding:1.1rem 1.25rem; margin-bottom:1rem; border:1px solid #d9e2d0; border-left:4px solid #c5d4b9; background:repeating-linear-gradient(#fbfcf8 0 29px,#e8eddf 30px,#fbfcf8 31px); border-radius:0.25rem; color:#4c6540; }.preview-label { display:block; font-size:1rem; color:#87987a; margin-bottom:0.8rem; }.work-thumbnail strong { display:block; font-family:SimSun,serif; font-size:1.2rem; }.work-thumbnail p { margin-top:0.5rem; font-size:1rem; line-height:1.7; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }.mini-flow { display:flex; align-items:center; gap:0.4rem; min-height:5rem; }.mini-flow span { flex:1; padding:0.6rem; background:#f0f5e9; border:1px solid #b7cba6; border-radius:0.4rem; font-size:1rem; overflow-wrap:anywhere; }.mini-flow i { width:0.8rem; border-top:1px solid #a7bd93; }.mini-flow i:first-child { display:none; }.mini-cards { display:flex; gap:0.5rem; }.mini-cards span { flex:1; padding:0.6rem; border:1px solid #c6d6b9; background:white; font-size:1rem; box-shadow:2px 3px #e0e9d7; overflow-wrap:anywhere; }.mini-cards b { display:block; color:#93aa7d; font-family:Georgia,serif; font-size:1.3rem; }
</style>
