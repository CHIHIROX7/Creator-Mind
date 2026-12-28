<script setup lang="ts">
defineProps<{ modelValue: string; disabled?: boolean }>()
defineEmits<{ 'update:modelValue': [value: string] }>()
const categories = ['音乐', '美术', '人文历史', '科技', '生物', '物理', '化学', '数学', '地理', '文学', '社会科学', '环境', '建筑与设计']
</script>

<template>
  <label class="block text-sm text-ink-700">共享素材分类
    <select class="field mt-2" :value="modelValue" :disabled="disabled" @change="$emit('update:modelValue', ($event.target as HTMLSelectElement).value)">
      <option value="">全部分类</option>
      <option v-for="category in categories" :key="category" :value="category">{{ category }}</option>
    </select>
  </label>
</template>
