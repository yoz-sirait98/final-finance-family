<template>
  <div class="skeleton-wrapper w-100" aria-hidden="true">
    <div v-if="type === 'table-row'" class="d-flex align-items-center py-3 border-bottom">
      <div class="skeleton-box rounded me-3" style="width: 40px; height: 40px;"></div>
      <div class="flex-grow-1">
        <div class="skeleton-box rounded mb-2" style="width: 40%; height: 16px;"></div>
        <div class="skeleton-box rounded" style="width: 25%; height: 12px;"></div>
      </div>
      <div class="skeleton-box rounded" style="width: 80px; height: 24px;"></div>
    </div>

    <div v-else class="skeleton-box rounded w-100" :style="{ height: height || '20px' }"></div>
  </div>
</template>

<script setup>
defineProps({
  type: {
    type: String,
    default: 'block'
  },
  height: {
    type: String,
    default: '20px'
  }
});
</script>

<style scoped>
.skeleton-box {
  background-color: var(--surface-2);
  animation: skeletonFade 1.4s ease-in-out infinite;
}

@keyframes skeletonFade {
  0%, 100% { opacity: 0.9; }
  50% { opacity: 0.45; }
}
</style>
