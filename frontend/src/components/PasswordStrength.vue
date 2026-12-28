<script setup lang="ts">
import { computed } from 'vue'
const props = defineProps<{ password: string }>()
const rules = computed(() => [
  { label: '最多 128 个字符', valid: Array.from(props.password).length > 0 && Array.from(props.password).length <= 128 },
  { label: '英文字母', valid: /[A-Za-z]/.test(props.password) },
  { label: '数字', valid: /[0-9]/.test(props.password) },
  { label: '特殊字符（空格除外）', valid: /[^\p{L}\p{N}\s]/u.test(props.password) },
])
const valid = computed(() => rules.value.every(rule => rule.valid))
const strength = computed(() => !props.password ? '未输入' : !valid.value ? '未达到要求' : Array.from(props.password).length < 12 ? '较弱' : Array.from(props.password).length >= 20 && /[a-z]/.test(props.password) && /[A-Z]/.test(props.password) ? '较强' : '符合要求')
</script>

<template>
  <div class="password-strength" aria-live="polite">
    <p>密码强度：<strong>{{ strength }}</strong></p>
    <ul><li v-for="rule in rules" :key="rule.label" :class="{ met: rule.valid }">{{ rule.valid ? '✓' : '○' }} {{ rule.label }}</li></ul>
  </div>
</template>

<style scoped>
.password-strength { color:#71806f; font-size:0.8rem; line-height:1.6; }
.password-strength strong,.met { color:#356a4c; }
ul { display:flex; flex-wrap:wrap; gap:0.25rem 1rem; margin-top:0.3rem; padding:0; list-style:none; }
</style>
