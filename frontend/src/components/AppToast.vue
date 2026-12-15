<template>
  <div class="app-toast-stack position-fixed bottom-0 start-50 translate-middle-x p-3" style="z-index: 9999; margin-bottom: 12px;">
    <TransitionGroup name="toast-fade">
      <div
        v-for="toast in toastStore.toasts"
        :key="toast.id"
        class="custom-toast"
        :class="`custom-toast-${toast.type}`"
        role="alert"
      >
        <div class="toast-icon" aria-hidden="true">
          <i v-if="toast.type === 'success'" class="bi bi-check-lg"></i>
          <i v-else-if="toast.type === 'error'" class="bi bi-x-lg"></i>
          <i v-else-if="toast.type === 'warning'" class="bi bi-exclamation-triangle"></i>
          <i v-else class="bi bi-info-lg"></i>
        </div>
        <div class="toast-message">{{ toast.message }}</div>
        <button
          type="button"
          class="toast-close"
          aria-label="Dismiss notification"
          @click="toastStore.remove(toast.id)"
        >
          <i class="bi bi-x-lg" aria-hidden="true"></i>
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { useToastStore } from '../stores/toast';
const toastStore = useToastStore();
</script>

<style scoped>
.app-toast-stack {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: min(420px, calc(100vw - 16px));
  pointer-events: none;
}

.custom-toast {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: var(--radius);
  width: 100%;
  background: var(--surface);
  color: var(--ink);
  border: 1px solid var(--line);
  box-shadow: var(--shadow-pop);
  pointer-events: auto;
}

.custom-toast-success { border-color: var(--bs-success-border-subtle); }
.custom-toast-success .toast-icon { background: var(--income-soft); color: var(--income); }

.custom-toast-error { border-color: var(--bs-danger-border-subtle); }
.custom-toast-error .toast-icon { background: var(--expense-soft); color: var(--expense); }

.custom-toast-warning { border-color: var(--bs-warning-border-subtle); }
.custom-toast-warning .toast-icon { background: var(--warning-soft); color: var(--warning-ink); }

.custom-toast-info { border-color: var(--brand-border); }
.custom-toast-info .toast-icon { background: var(--brand-soft); color: var(--brand); }

.toast-icon {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.05rem;
  flex-shrink: 0;
}

.toast-message {
  flex-grow: 1;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--ink);
  min-width: 0;
}

.toast-close {
  background: none;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  width: 36px;
  height: 36px;
  color: var(--ink-muted);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.toast-close:hover {
  background: var(--surface-2);
  color: var(--ink);
}

.toast-fade-enter-active,
.toast-fade-leave-active {
  transition: opacity 0.18s ease;
}

.toast-fade-enter-from,
.toast-fade-leave-to {
  opacity: 0;
}
</style>
