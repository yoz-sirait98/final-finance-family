<template>
  <div class="icons-gem-page fade-in">
    <div class="page-header d-flex flex-column flex-md-row justify-content-between align-items-md-end gap-3">
      <div>
        <h4>Bootstrap Icon Reference</h4>
        <p>Select any icon below to copy its class name for accounts or categories.</p>
      </div>
      <div style="min-width: 260px;">
        <label for="iconSearchInput" class="form-label small mb-1">Filter icons</label>
        <input
          id="iconSearchInput"
          v-model="search"
          type="search"
          class="form-control"
          placeholder="e.g. bank, cart, house"
        />
      </div>
    </div>

    <div v-if="copied" class="alert alert-success small py-2 px-3 mb-3" role="status">
      <i class="bi bi-check-circle me-2" aria-hidden="true"></i>
      Copied <strong>{{ copied }}</strong> to clipboard.
    </div>

    <div v-if="filteredIcons.length === 0" class="stat-card state-block">
      <i class="bi bi-search" aria-hidden="true"></i>
      <span>No icons match "{{ search }}".</span>
    </div>

    <div v-else class="row g-2 g-md-3">
      <div v-for="icon in filteredIcons" :key="icon" class="col-4 col-sm-3 col-md-2">
        <button
          type="button"
          class="stat-card icon-card w-100 text-center p-3"
          :aria-label="`Copy icon class ${icon}`"
          @click="copyIcon(icon)"
        >
          <div class="mb-2" style="font-size: 1.4rem; color: var(--brand);" aria-hidden="true">
            <i :class="icon"></i>
          </div>
          <div class="text-muted text-truncate" style="font-size: 0.74rem;" :title="icon">{{ icon }}</div>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';

const search = ref('');
const copied = ref('');

const allIcons = [
  'bi-bank', 'bi-wallet', 'bi-wallet2', 'bi-cash', 'bi-cash-coin', 'bi-coin', 'bi-credit-card',
  'bi-currency-dollar', 'bi-currency-euro', 'bi-currency-pound', 'bi-currency-yen', 'bi-currency-bitcoin',
  'bi-piggy-bank', 'bi-safe', 'bi-receipt', 'bi-cart', 'bi-cart-check', 'bi-basket', 'bi-bag',
  'bi-shop', 'bi-house', 'bi-house-door', 'bi-building', 'bi-car-front', 'bi-airplane', 'bi-bicycle',
  'bi-train-freight-front', 'bi-bus-front', 'bi-fuel-pump', 'bi-ev-station',
  'bi-cup-hot', 'bi-cup-straw', 'bi-egg-fried', 'bi-cake',
  'bi-controller', 'bi-dpad', 'bi-film', 'bi-music-note', 'bi-headphones', 'bi-ticket',
  'bi-heart-pulse', 'bi-bandaid', 'bi-hospital', 'bi-prescription',
  'bi-book', 'bi-mortarboard', 'bi-laptop', 'bi-phone', 'bi-tv', 'bi-smartwatch',
  'bi-plug', 'bi-droplet', 'bi-fire', 'bi-wrench', 'bi-tools', 'bi-hammer',
  'bi-scissors', 'bi-brush', 'bi-palette', 'bi-camera', 'bi-gift', 'bi-balloon', 'bi-tree', 'bi-flower1',
  'bi-airplane-engines', 'bi-briefcase', 'bi-clipboard', 'bi-file-earmark-text', 'bi-gear', 'bi-shield-lock',
  'bi-person', 'bi-people', 'bi-person-workspace', 'bi-send', 'bi-envelope'
];

const filteredIcons = computed(() => {
  if (!search.value) return allIcons;
  const s = search.value.toLowerCase();
  return allIcons.filter(icon => icon.toLowerCase().includes(s));
});

function copyIcon(icon) {
  navigator.clipboard.writeText(icon);
  copied.value = icon;
  setTimeout(() => { copied.value = ''; }, 2000);
}
</script>

<style scoped>
.icon-card {
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.icon-card:hover {
  background: var(--surface-2);
  border-color: var(--brand);
}
</style>
