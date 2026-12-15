<template>
  <div class="asset-card card h-100" @click="$emit('view', asset)">
    <!-- Card Media / Header Banner -->
    <div class="asset-card-media position-relative">
      <img
        v-if="resolvedImageUrl"
        :src="resolvedImageUrl"
        :alt="asset.name"
        width="320"
        height="140"
        class="asset-image w-100 object-fit-cover"
        @error="onImageError"
      />
      <div v-else class="asset-placeholder-banner d-flex align-items-center justify-content-center" aria-hidden="true">
        <i :class="categoryIcon" class="display-5"></i>
      </div>

      <div class="position-absolute top-0 start-0 m-2">
        <span class="badge asset-category-badge">
          <i :class="categoryIcon" class="me-1" aria-hidden="true"></i>
          {{ categoryLabel }}
        </span>
      </div>

      <div class="position-absolute top-0 end-0 m-2">
        <span class="badge" :class="statusBadgeClass">
          {{ statusLabel }}
        </span>
      </div>
    </div>

    <!-- Card Body -->
    <div class="card-body d-flex flex-column p-3">
      <div class="mb-2">
        <h6 class="card-title fw-semibold mb-1 text-truncate" :title="asset.name">
          {{ asset.name }}
        </h6>
        <div class="text-muted small text-truncate">
          <span v-if="asset.brand" class="fw-medium text-body">{{ asset.brand }}</span>
          <span v-if="asset.brand && asset.model"> &bull; </span>
          <span v-if="asset.model">{{ asset.model }}</span>
        </div>
      </div>

      <!-- Vehicle Spec Chips -->
      <div v-if="asset.category === 'vehicle'" class="d-flex align-items-center gap-2 mb-2 flex-wrap">
        <span v-if="asset.license_plate" class="plate-badge">
          <i class="bi bi-card-heading me-1" aria-hidden="true"></i>
          {{ asset.license_plate }}
        </span>
        <span v-if="asset.current_odometer" class="spec-badge">
          <i class="bi bi-speedometer2 me-1" aria-hidden="true"></i>
          {{ Number(asset.current_odometer).toLocaleString('id-ID') }} km
        </span>
      </div>

      <!-- Location & Member Custodian -->
      <div class="d-flex align-items-center justify-content-between text-muted small mb-3 flex-wrap gap-1">
        <span v-if="asset.location" class="d-flex align-items-center gap-1">
          <i class="bi bi-geo-alt text-primary" aria-hidden="true"></i>
          <span>{{ asset.location }}</span>
        </span>
        <span v-if="asset.member" class="d-flex align-items-center gap-1 ms-auto">
          <i class="bi bi-person text-secondary" aria-hidden="true"></i>
          <span>{{ asset.member.name }}</span>
        </span>
      </div>

      <!-- Financial Value -->
      <div class="asset-valuation-box mt-auto p-2 rounded mb-3">
        <div class="d-flex justify-content-between align-items-center">
          <span class="text-muted small">{{ $t('assets.estimatedValue') || 'Estimasi Nilai' }}:</span>
          <span class="fw-bold text-success">
            Rp {{ formattedValuation }}
          </span>
        </div>
      </div>

      <!-- Action Buttons -->
      <div class="d-flex align-items-center justify-content-between pt-2 border-top gap-2" @click.stop>
        <button
          type="button"
          class="btn btn-sm btn-outline-primary flex-grow-1"
          @click="$emit('view', asset)"
        >
          <i class="bi bi-info-circle" aria-hidden="true"></i>
          <span>{{ $t('assets.details') || 'Detail' }}</span>
        </button>

        <button
          type="button"
          class="btn btn-sm btn-outline-success flex-grow-1"
          @click="$emit('log-service', asset)"
        >
          <i class="bi bi-tools" aria-hidden="true"></i>
          <span>{{ $t('assets.logService') || 'Servis' }}</span>
        </button>

        <div class="dropdown">
          <button
            class="btn btn-sm btn-light border dropdown-toggle no-caret"
            type="button"
            data-bs-toggle="dropdown"
            aria-expanded="false"
            :aria-label="`More actions for ${asset.name}`"
          >
            <i class="bi bi-three-dots-vertical" aria-hidden="true"></i>
          </button>
          <ul class="dropdown-menu dropdown-menu-end">
            <li>
              <button type="button" class="dropdown-item d-flex align-items-center gap-2" @click="$emit('edit', asset)">
                <i class="bi bi-pencil text-primary" aria-hidden="true"></i>
                <span>{{ $t('common.edit') || 'Ubah' }}</span>
              </button>
            </li>
            <li>
              <button type="button" class="dropdown-item d-flex align-items-center gap-2" @click="$emit('add-schedule', asset)">
                <i class="bi bi-calendar-plus text-primary" aria-hidden="true"></i>
                <span>{{ $t('assets.addSchedule') || 'Atur Jadwal Servis' }}</span>
              </button>
            </li>
            <li>
              <button type="button" class="dropdown-item d-flex align-items-center gap-2" @click="$emit('add-warranty', asset)">
                <i class="bi bi-shield-plus text-warning" aria-hidden="true"></i>
                <span>{{ $t('assets.addWarranty') || 'Tambah Garansi' }}</span>
              </button>
            </li>
            <li><hr class="dropdown-divider" /></li>
            <li>
              <button type="button" class="dropdown-item d-flex align-items-center gap-2 text-danger" @click="$emit('delete', asset)">
                <i class="bi bi-trash" aria-hidden="true"></i>
                <span>{{ $t('common.delete') || 'Hapus' }}</span>
              </button>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { useLocaleStore } from '../../stores/locale';
import { getReceiptSignedUrl } from '../../services/storageService';

const localeStore = useLocaleStore();
const t = (k) => localeStore.t(k);

const props = defineProps({
  asset: {
    type: Object,
    required: true,
  },
});

defineEmits(['view', 'edit', 'delete', 'log-service', 'add-schedule', 'add-warranty']);

const imageFailed = ref(false);
const resolvedImageUrl = ref(null);

async function resolveImage() {
  imageFailed.value = false;
  if (!props.asset.image_url) {
    resolvedImageUrl.value = null;
    return;
  }
  if (props.asset.image_url.startsWith('http://') || props.asset.image_url.startsWith('https://')) {
    resolvedImageUrl.value = props.asset.image_url;
  } else {
    try {
      resolvedImageUrl.value = await getReceiptSignedUrl(props.asset.image_url);
    } catch {
      resolvedImageUrl.value = null;
    }
  }
}

watch(() => props.asset.image_url, resolveImage);
onMounted(resolveImage);

function onImageError() {
  imageFailed.value = true;
  resolvedImageUrl.value = null;
}

const categoryIcon = computed(() => {
  switch (props.asset.category) {
    case 'vehicle':
      return 'bi bi-car-front';
    case 'appliance':
      return 'bi bi-plug';
    case 'electronics':
      return 'bi bi-laptop';
    case 'property':
      return 'bi bi-house-gear';
    case 'furniture':
      return 'bi bi-lamp';
    default:
      return 'bi bi-box-seam';
  }
});

const categoryLabel = computed(() => {
  const cat = props.asset.category;
  return t(`assets.categories.${cat}`) || cat;
});

const statusBadgeClass = computed(() => {
  switch (props.asset.status) {
    case 'active':
      return 'bg-success';
    case 'under_repair':
      return 'bg-warning';
    case 'disposed':
      return 'bg-secondary';
    case 'sold':
      return 'bg-info';
    default:
      return 'bg-secondary';
  }
});

const statusLabel = computed(() => {
  switch (props.asset.status) {
    case 'active':
      return t('assets.statusActive') || 'Aktif';
    case 'under_repair':
      return t('assets.statusUnderRepair') || 'Servis';
    case 'disposed':
      return t('assets.statusDisposed') || 'Rusak';
    case 'sold':
      return t('assets.statusSold') || 'Terjual';
    default:
      return props.asset.status;
  }
});

const formattedValuation = computed(() => {
  const val = Number(
    props.asset.current_value !== null && props.asset.current_value !== undefined
      ? props.asset.current_value
      : props.asset.purchase_price || 0
  );
  return val.toLocaleString('id-ID');
});
</script>

<style scoped>
.asset-card {
  cursor: pointer;
  border-radius: var(--radius-lg);
  overflow: hidden;
  border: 1px solid var(--line);
  background: var(--surface);
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.asset-card:hover {
  border-color: var(--brand);
}

.asset-card-media {
  height: 140px;
  overflow: hidden;
  background-color: var(--brand-soft);
  border-bottom: 1px solid var(--line);
}

.asset-image {
  height: 140px;
}

.asset-placeholder-banner {
  height: 140px;
  background: var(--brand-soft);
  color: var(--brand);
}

.asset-category-badge {
  background: var(--surface);
  color: var(--ink);
  border: 1px solid var(--line);
}

.plate-badge {
  background: var(--ink);
  color: var(--paper);
  padding: 0.15rem 0.5rem;
  border-radius: var(--radius-sm);
  font-weight: 700;
  font-size: 0.75rem;
}

.spec-badge {
  background: var(--surface-2);
  color: var(--ink);
  padding: 0.15rem 0.5rem;
  border-radius: var(--radius-sm);
  font-size: 0.75rem;
  font-weight: 500;
  border: 1px solid var(--line);
}

.asset-valuation-box {
  background: var(--surface-2);
  border: 1px solid var(--line);
}

.no-caret::after {
  display: none;
}
</style>
