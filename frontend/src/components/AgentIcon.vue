<script setup lang="ts">
import type { AgentRole } from '@/api/conversations'
defineProps<{ role: AgentRole }>()
</script>
<template>
  <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
    <template v-if="role === 'auto'"><rect x="8" y="2.5" width="8" height="5" rx="1.5"/><path d="M12 7.5v4M5 15v-3.5h14V15"/><rect x="2" y="15" width="6" height="6" rx="1.5"/><rect x="16" y="15" width="6" height="6" rx="1.5"/></template>
    <template v-else-if="role === 'editor'"><path d="m4 20 4.5-1L20 7.5a2.1 2.1 0 0 0-3-3L5.5 16 4 20ZM14.5 7l3 3M12 20h8"/></template>
    <template v-else-if="role === 'researcher'"><path d="m12 3 9 4.5-9 4.5-9-4.5L12 3ZM3 12l9 4.5 9-4.5M3 16.5l9 4.5 9-4.5"/></template>
    <template v-else-if="role === 'writer'"><path d="M5 3h10l4 4v14H5V3ZM15 3v5h4M9 12h6M9 16h4"/></template>
    <template v-else><path d="m12 2 8 3v6c0 5-4 8.5-8 11-4-2.5-8-6-8-11V5l8-3Z"/><path d="m8 11 3 3 5-6"/></template>
  </svg>
</template>
