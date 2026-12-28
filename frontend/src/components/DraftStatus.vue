<script setup lang="ts">
defineProps<{ state: string; at?: string; recovery: boolean }>()
defineEmits<{ recover: []; discard: [] }>()
</script>
<template>
  <section class="draft-status" :class="{ 'has-recovery': recovery }" aria-label="草稿保存状态">
    <span class="save-dot" :class="{ saving: state.includes('正在') }" aria-hidden="true"></span>
    <div role="status"><strong>{{ recovery ? '找到上次未完成的编辑' : state }}</strong><p>{{ recovery ? '请选择恢复或丢弃草稿，再继续编辑。恢复后会回到上次的位置。' : '本地草稿仅保存在当前浏览器，正式归档请保存到作品。' }}<span v-if="at"> · {{ new Date(at).toLocaleTimeString('zh-CN') }}</span></p></div>
    <div v-if="recovery" class="draft-actions"><button type="button" class="btn-primary" @click="$emit('recover')">恢复草稿</button><button type="button" class="btn-secondary" @click="$emit('discard')">丢弃草稿</button></div>
  </section>
</template>
<style scoped>
.draft-status { display:flex; flex-wrap:wrap; gap:0.8rem; align-items:center; padding:1rem 1.2rem; background:#eef5e8; border:1px solid #cfdec6; border-left:3px solid #83a96d; border-radius:0.5rem; font-size:1rem; color:#496641; }
.draft-status strong { font-weight:600; }.draft-status p { margin-top:0.3rem; line-height:1.6; color:#6d7f65; }.draft-actions { display:flex; flex-wrap:wrap; gap:0.6rem; margin-left:auto; }.save-dot { width:0.65rem; height:0.65rem; flex-shrink:0; border-radius:50%; background:#76a561; }.saving { animation:save-pulse 800ms infinite alternate; }.has-recovery { background:#faf6e9; border-color:#ddcfaa; }
@keyframes save-pulse { to { opacity:0.3; transform:scale(0.7); } }@media(prefers-reduced-motion:reduce) { .saving { animation:none; } }
</style>
