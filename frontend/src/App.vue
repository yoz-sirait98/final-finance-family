<template>
  <router-view />
  <AppToast />
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue';
import AppToast from './components/AppToast.vue';
import { useAuthStore } from './stores/auth';
import { useThemeStore } from './stores/theme';
import { initializeRealtime } from './lib/realtime';

const authStore = useAuthStore();
const themeStore = useThemeStore();

// Global Escape safety net for any open Vue modal dialog (R-32)
function handleGlobalEscape(e) {
  if (e.key !== 'Escape' || e.defaultPrevented) return;
  const openBackdrops = document.querySelectorAll('.vue-modal-backdrop, .modal-backdrop-custom, .modal.show.d-block, .alarm-overlay');
  if (!openBackdrops.length) return;
  const topBackdrop = openBackdrops[openBackdrops.length - 1];
  const closeBtn = topBackdrop.querySelector('.btn-close, .btn-close-custom, [data-modal-dismiss]');
  if (closeBtn) {
    closeBtn.click();
  }
}

onMounted(() => {
  themeStore.initTheme();
  authStore.initialize();
  initializeRealtime();
  window.addEventListener('keydown', handleGlobalEscape);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleGlobalEscape);
});
</script>
