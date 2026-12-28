<script setup lang="ts">
import AppIcon from '@/components/AppIcon.vue'
defineProps<{ hasWork: boolean; title?: string }>()
</script>
<template>
  <div class="guide-welcome panel">
    <div class="reading-cover" aria-hidden="true"><span class="cover-edition">阅读手册 / 01</span><AppIcon name="guide" class="cover-icon" /><span class="cover-main">读一篇，<br />多问一步。</span><span class="cover-rule"></span><span class="cover-note">问题 · 解释 · 依据</span></div>
    <div class="reading-intro"><p class="intro-label">{{ hasWork ? '阅读准备' : '从一篇文章开始' }}</p><h3>{{ hasWork ? '把文章读得更明白。' : '先保存一篇文章' }}</h3><p v-if="hasWork" class="selected-work">当前文章：{{ title }}</p><p>{{ hasWork ? '选好参考范围后，生成阅读问题。先看结论，再展开解释和证据。' : '导读围绕你的作品展开。先写完并保存一篇正文，再回来制作阅读卡。' }}</p><ol><li><span>01</span>提炼值得追问的问题</li><li><span>02</span>结合资料解释关键内容</li><li><span>03</span>回查出处与核查状态</li></ol><RouterLink v-if="!hasWork" :to="{ name: 'creation' }" class="btn-primary">去写文章<AppIcon name="arrow" class="h-5 w-5" /></RouterLink><p v-else class="reading-note">在左侧点击“生成互动导读”开始。</p></div>
  </div>
</template>
<style scoped>
.guide-welcome { display:grid; grid-template-columns:minmax(0,0.85fr) minmax(0,1.15fr); gap:clamp(1.5rem,3vw,2.5rem); align-items:center; min-height:32rem; padding:clamp(1.25rem,3vw,2.5rem); background:#f4f8ef; border-color:#d3e0c9; }
.reading-cover { display:flex; flex-direction:column; justify-content:space-between; min-height:24rem; padding:1.5rem; border:1px solid #bbccad; border-left:7px solid #749261; border-radius:0.2rem 0.65rem 0.65rem 0.2rem; background:#e3edd8; box-shadow:4px 5px 0 #cfdcc5; transform:rotate(-2deg); transition:transform 200ms ease; color:#4b673c; }
.reading-cover:hover { transform:rotate(0); }
.cover-edition,.cover-note { font-size:1rem; letter-spacing:0.03em; }
.cover-icon { width:2.5rem; height:2.5rem; margin:1.5rem 0 0.8rem; }
.cover-main { font-family:'Songti SC',SimSun,serif; font-size:clamp(1.8rem,3vw,2.5rem); line-height:1.5; font-weight:600; }
.cover-rule { height:1px; width:100%; margin:1.5rem 0 0.8rem; background:#b1c39d; }
.intro-label { color:#7a9469; font-size:1rem; }
.reading-intro h3 { margin:0.75rem 0; font-family:'Songti SC',SimSun,serif; font-size:clamp(1.7rem,2.5vw,2.1rem); line-height:1.5; color:#344c29; }
.reading-intro > p:not(.intro-label) { color:#78886e; font-size:1.125rem; line-height:1.8; }
.reading-intro .selected-work { margin-bottom:0.7rem; overflow-wrap:anywhere; }
.reading-intro ol { display:grid; gap:0.75rem; margin:1.5rem 0; padding:1rem 0; border-top:1px solid #d5e0ca; border-bottom:1px solid #d5e0ca; }
.reading-intro li { display:flex; align-items:baseline; gap:0.75rem; font-size:1.0625rem; color:#607950; }
.reading-intro li span { color:#8ca17c; font-family:Georgia,serif; font-style:italic; }
.reading-intro .reading-note { font-size:1rem; }
@media(max-width:850px) { .guide-welcome { grid-template-columns:1fr; } .reading-cover { min-height:17rem; max-width:20rem; width:100%; margin:auto; } .cover-icon { margin-top:1rem; } }
</style>
