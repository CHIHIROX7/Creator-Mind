<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, RouterView } from 'vue-router'

import AppHeader from '@/components/AppHeader.vue'
import AppSidebar from '@/components/AppSidebar.vue'

const route = useRoute()
const sidebarOpen = ref(false)

watch(
  () => route.fullPath,
  () => {
    sidebarOpen.value = false
  },
)

function closeSidebarOnEscape(event: KeyboardEvent) {
  if (event.key === 'Escape') sidebarOpen.value = false
}

onMounted(() => window.addEventListener('keydown', closeSidebarOnEscape))
onBeforeUnmount(() => window.removeEventListener('keydown', closeSidebarOnEscape))
</script>

<template>
  <div class="min-h-screen bg-[#f8faf7]">
    <AppSidebar :open="sidebarOpen" @close="sidebarOpen = false" />

    <Transition name="sidebar-overlay">
      <button
        v-if="sidebarOpen"
        type="button"
        class="fixed inset-0 z-30 bg-ink-950/45 backdrop-blur-[2px] lg:hidden"
        aria-label="关闭导航"
        @click="sidebarOpen = false"
      ></button>
    </Transition>

    <div class="lg:pl-72">
      <AppHeader :sidebar-open="sidebarOpen" @toggle-sidebar="sidebarOpen = !sidebarOpen" />
      <main class="mx-auto max-w-[1600px] px-4 py-6 sm:px-6 lg:px-10 lg:py-8">
        <RouterView v-slot="{ Component, route: currentRoute }">
          <Transition name="view" mode="out-in">
            <component :is="Component" :key="currentRoute.fullPath" />
          </Transition>
        </RouterView>
      </main>
    </div>
  </div>
</template>
