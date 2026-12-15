<template>
  <div class="install-pwa-wrapper" v-if="showInstallPrompt">
    <!-- iOS Instructions Modal -->
    <div v-if="showIosModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" style="z-index: 9999;" @mousedown.self="showIosModal = false">
      <div class="vue-modal" style="max-width: 400px;">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title"><i class="bi bi-apple me-2" aria-hidden="true"></i>Install on iPhone</h5>
          <button type="button" class="btn-close" aria-label="Close" @click="showIosModal = false"></button>
        </div>
        <div class="modal-body py-3">
          <div class="bg-light p-3 rounded border">
            <p class="mb-3 fw-semibold">Add Family Finance to your iPhone home screen:</p>
            <ol class="mb-0 ps-3 small">
              <li class="mb-2">Tap <strong>Share</strong> <i class="bi bi-box-arrow-up mx-1 text-primary" aria-hidden="true"></i> in Safari's bottom toolbar.</li>
              <li>Choose <strong>Add to Home Screen</strong> <i class="bi bi-plus-square mx-1" aria-hidden="true"></i>.</li>
            </ol>
          </div>
        </div>
        <div class="modal-footer border-0 pt-0">
          <button type="button" class="btn btn-primary w-100" @click="showIosModal = false">Close</button>
        </div>
      </div>
    </div>

    <!-- Install Button -->
    <button
      type="button"
      class="btn btn-sm btn-outline-primary d-flex align-items-center gap-1"
      aria-label="Install app"
      title="Install app"
      @click="handleInstallClick"
    >
      <i class="bi bi-download" aria-hidden="true"></i>
      <span class="d-none d-md-inline">Install App</span>
    </button>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const showInstallPrompt = ref(false);
const showIosModal = ref(false);
let deferredPrompt = null;

const isIos = () => {
  const userAgent = window.navigator.userAgent.toLowerCase();
  return /iphone|ipad|ipod/.test(userAgent);
};

const isStandalone = () => {
  return window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
};

function handleInstallClick() {
  if (isIos()) {
    showIosModal.value = true;
  } else if (deferredPrompt) {
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then((choiceResult) => {
      if (choiceResult.outcome === 'accepted') {
        showInstallPrompt.value = false;
      }
      deferredPrompt = null;
    });
  }
}

function handleBeforeInstallPrompt(e) {
  e.preventDefault();
  deferredPrompt = e;
  showInstallPrompt.value = true;
}

onMounted(() => {
  if (isStandalone()) {
    showInstallPrompt.value = false;
    return;
  }

  if (isIos()) {
    showInstallPrompt.value = true;
  } else {
    window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt);
  }
});

onUnmounted(() => {
  window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt);
});
</script>
