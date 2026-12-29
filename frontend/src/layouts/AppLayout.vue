<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, RouterView } from 'vue-router'

import AppHeader from '@/components/AppHeader.vue'
import AppSidebar from '@/components/AppSidebar.vue'

const route = useRoute()
const sidebarOpen = ref(false)
const desktopCollapsed = ref(false)
const desktop = ref(false)
let desktopMedia: MediaQueryList
function syncDesktop() { desktop.value = desktopMedia.matches; sidebarOpen.value = false }
function toggleNavigation() {
  if (!desktop.value) { sidebarOpen.value = !sidebarOpen.value; return }
  desktopCollapsed.value = !desktopCollapsed.value
  try { localStorage.setItem('creatormind-sidebar-collapsed', String(desktopCollapsed.value)) } catch { /* Storage may be disabled. */ }
}

watch(
  () => route.fullPath,
  () => {
    sidebarOpen.value = false
  },
)

function closeSidebarOnEscape(event: KeyboardEvent) {
  if (event.key === 'Escape') sidebarOpen.value = false
}

onMounted(() => {
  desktopMedia = window.matchMedia('(min-width: 1024px)')
  syncDesktop()
  try { desktopCollapsed.value = localStorage.getItem('creatormind-sidebar-collapsed') === 'true' } catch { /* Storage may be disabled. */ }
  desktopMedia.addEventListener('change', syncDesktop)
  window.addEventListener('keydown', closeSidebarOnEscape)
})
onBeforeUnmount(() => {
  desktopMedia?.removeEventListener('change', syncDesktop)
  window.removeEventListener('keydown', closeSidebarOnEscape)
})
</script>

<template>
  <div class="min-h-screen bg-[#f8faf7]">
    <AppSidebar :open="sidebarOpen" :collapsed="desktopCollapsed" @close="sidebarOpen = false" />

    <Transition name="sidebar-overlay">
      <button
        v-if="sidebarOpen"
        type="button"
        class="fixed inset-0 z-30 bg-ink-950/45 backdrop-blur-[2px] lg:hidden"
        aria-label="关闭导航"
        @click="sidebarOpen = false"
      ></button>
    </Transition>

    <div :class="desktopCollapsed ? '' : 'lg:pl-72'">
      <AppHeader :sidebar-open="desktop ? !desktopCollapsed : sidebarOpen" @toggle-sidebar="toggleNavigation" />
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
