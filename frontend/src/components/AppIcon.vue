<script setup lang="ts">
defineProps<{
  name: 'home' | 'write' | 'works' | 'guide' | 'library' | 'chat' | 'settings' | 'diagram' | 'menu' | 'arrow' | 'plus'
}>()
</script>

<template>
  <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
    <template v-if="name === 'diagram'"><rect x="8" y="2" width="8" height="5" rx="1"/><path d="M12 7v5M5 16v-4h14v4"/><rect x="2" y="16" width="6" height="5" rx="1"/><rect x="16" y="16" width="6" height="5" rx="1"/></template>
    <template v-else-if="name === 'home'"><path d="m3.5 10 8.5-7 8.5 7" /><path d="M5.5 9v11h13V9M9.5 20v-6h5v6" /></template>
    <template v-else-if="name === 'write'"><path d="M13.5 5.5 18.5 10.5" /><path d="m4 20 4.4-.9L19 8.5a2.1 2.1 0 0 0-3-3L5.4 16.1 4 20Z" /><path d="M12 20h8" /></template>
    <template v-else-if="name === 'works'"><path d="M6 3.5h9l4 4V20H6z" /><path d="M15 3.5v4h4M9 12h7M9 15.5h7" /></template>
    <template v-else-if="name === 'guide'"><path d="M3.5 5.5c3.1-.9 5.8-.2 8.5 1.7v13c-2.7-1.9-5.4-2.6-8.5-1.7z" /><path d="M20.5 5.5c-3.1-.9-5.8-.2-8.5 1.7v13c2.7-1.9 5.4-2.6 8.5-1.7z" /></template>
    <template v-else-if="name === 'library'"><path d="m12 3 9 4.5-9 4.5-9-4.5L12 3Z" /><path d="m3 12 9 4.5 9-4.5M3 16.5 12 21l9-4.5" /></template>
    <template v-else-if="name === 'chat'"><path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H5l-2 2v-9.5A7.5 7.5 0 0 1 10.5 4h2A7.5 7.5 0 0 1 20 11.5Z" /><path d="M8 12h.01M12 12h.01M16 12h.01" /></template>
    <template v-else-if="name === 'settings'"><circle cx="12" cy="12" r="3" /><path d="m19.4 15 .1.1a1.7 1.7 0 1 1-2.4 2.4l-.1-.1a1.7 1.7 0 0 0-2.9 1.2v.3a1.7 1.7 0 1 1-3.4 0v-.2a1.7 1.7 0 0 0-2.9-1.2l-.1.1a1.7 1.7 0 1 1-2.4-2.4l.1-.1a1.7 1.7 0 0 0-1.2-2.9h-.3a1.7 1.7 0 1 1 0-3.4h.2a1.7 1.7 0 0 0 1.2-2.9l-.1-.1a1.7 1.7 0 1 1 2.4-2.4l.1.1a1.7 1.7 0 0 0 2.9-1.2v-.3a1.7 1.7 0 1 1 3.4 0v.2a1.7 1.7 0 0 0 2.9 1.2l.1-.1a1.7 1.7 0 1 1 2.4 2.4l-.1.1a1.7 1.7 0 0 0 1.2 2.9h.3a1.7 1.7 0 1 1 0 3.4h-.2a1.7 1.7 0 0 0-1.2 2.9Z" /></template>
    <template v-else-if="name === 'menu'"><path d="M4 7h16M4 12h16M4 17h16" /></template>
    <template v-else-if="name === 'arrow'"><path d="M4 12h15M13 6l6 6-6 6" /></template>
    <template v-else><path d="M12 5v14M5 12h14" /></template>
  </svg>
</template>
