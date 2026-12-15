<template>
  <div
    v-if="show"
    class="vue-modal-backdrop"
    role="dialog"
    aria-modal="true"
    aria-labelledby="pantry-item-modal-title"
    @mousedown.self="close"
  >
    <div class="vue-modal meal-modal-container">
      <div class="modal-header border-bottom pb-3">
        <div class="d-flex align-items-center gap-2">
          <div class="modal-icon-badge" :class="itemForm.location" aria-hidden="true">
            <i class="bi" :class="getLocationIcon(itemForm.location)"></i>
          </div>
          <div>
            <h2 id="pantry-item-modal-title" class="h5 modal-title fw-bold mb-0">
              {{ isEditing ? (isId ? 'Edit Bahan Dapur' : 'Edit Pantry Item') : (isId ? 'Tambah Bahan Dapur' : 'Add Pantry Item') }}
            </h2>
            <span class="text-muted small">
              {{ isId ? 'Catat stok kulkas & lemari agar tidak terbuang' : 'Track stock and expiration dates' }}
            </span>
          </div>
        </div>
        <button type="button" class="btn-close" aria-label="Close dialog" @click="close"></button>
      </div>

      <form @submit.prevent="handleSubmit">
        <div class="modal-body py-3">
          <!-- Zone Selector Chips -->
          <span class="form-label small fw-bold text-muted mb-2 d-block">
            {{ isId ? 'Zona Penyimpanan' : 'Storage Zone' }}
          </span>
          <div class="zone-chips-grid mb-3" role="group" aria-label="Storage zone">
            <button
              type="button"
              class="zone-btn"
              :class="{ active: itemForm.location === 'fridge' }"
              :aria-pressed="itemForm.location === 'fridge'"
              @click="itemForm.location = 'fridge'"
            >
              <i class="bi bi-snow2 text-primary" aria-hidden="true"></i>
              <span>{{ isId ? 'Kulkas' : 'Fridge' }}</span>
            </button>
            <button
              type="button"
              class="zone-btn"
              :class="{ active: itemForm.location === 'freezer' }"
              :aria-pressed="itemForm.location === 'freezer'"
              @click="itemForm.location = 'freezer'"
            >
              <i class="bi bi-badge-vr-fill text-primary" aria-hidden="true"></i>
              <span>{{ isId ? 'Freezer' : 'Freezer' }}</span>
            </button>
            <button
              type="button"
              class="zone-btn"
              :class="{ active: itemForm.location === 'pantry' }"
              :aria-pressed="itemForm.location === 'pantry'"
              @click="itemForm.location = 'pantry'"
            >
              <i class="bi bi-box-seam-fill text-warning" aria-hidden="true"></i>
              <span>{{ isId ? 'Lemari Kering' : 'Pantry' }}</span>
            </button>
          </div>

          <!-- Item Name & Quick Suggestions -->
          <div class="mb-3">
            <label for="pantry-item-name" class="form-label small fw-bold">
              {{ isId ? 'Nama Bahan / Makanan' : 'Item Name' }} <span class="text-danger">*</span>
            </label>
            <input
              id="pantry-item-name"
              v-model="itemForm.name"
              type="text"
              class="form-control"
              :placeholder="isId ? 'Telur Ayam, Daging Sapi, Brokoli...' : 'Eggs, Beef, Broccoli...'"
              required
            />
            <!-- Quick Suggestion Chips -->
            <div class="quick-chips mt-2 d-flex flex-wrap gap-1">
              <button
                v-for="chip in quickChips"
                :key="chip.name"
                type="button"
                class="badge rounded-pill border quick-chip-btn"
                @click="applyQuickChip(chip)"
              >
                {{ chip.name }}
              </button>
            </div>
          </div>

          <!-- Category & Quantity Row -->
          <div class="row g-2 mb-3">
            <div class="col-12 col-md-6">
              <label for="pantry-item-category" class="form-label small fw-bold">
                {{ isId ? 'Kategori' : 'Category' }}
              </label>
              <select id="pantry-item-category" v-model="itemForm.category" class="form-select">
                <option value="produce">{{ isId ? 'Sayur & Buah' : 'Produce' }}</option>
                <option value="meat">{{ isId ? 'Daging & Ikan' : 'Meat & Fish' }}</option>
                <option value="dairy">{{ isId ? 'Susu & Telur' : 'Dairy & Eggs' }}</option>
                <option value="carbs">{{ isId ? 'Beras & Karbo' : 'Grains & Carbs' }}</option>
                <option value="condiment">{{ isId ? 'Bumbu & Saus' : 'Condiments' }}</option>
                <option value="frozen">{{ isId ? 'Makanan Beku' : 'Frozen Food' }}</option>
                <option value="beverage">{{ isId ? 'Minuman' : 'Beverages' }}</option>
                <option value="snack">{{ isId ? 'Camilan' : 'Snacks' }}</option>
                <option value="other">{{ isId ? 'Lainnya' : 'Other' }}</option>
              </select>
            </div>
            <div class="col-12 col-md-6">
              <label for="pantry-item-qty" class="form-label small fw-bold">
                {{ isId ? 'Jumlah & Satuan' : 'Quantity & Unit' }}
              </label>
              <div class="input-group">
                <input
                  id="pantry-item-qty"
                  v-model.number="itemForm.quantity"
                  type="number"
                  step="any"
                  min="0"
                  class="form-control text-center fw-bold tabular-nums"
                  placeholder="1"
                  required
                />
                <select
                  v-model="itemForm.unit"
                  class="form-select"
                  style="max-width: 110px;"
                  :aria-label="isId ? 'Satuan bahan' : 'Quantity unit'"
                >
                  <option value="pcs">pcs / butir</option>
                  <option value="kg">kg</option>
                  <option value="gr">gram</option>
                  <option value="liter">liter</option>
                  <option value="ml">ml</option>
                  <option value="pack">pack</option>
                  <option value="ikat">ikat</option>
                  <option value="kaleng">kaleng</option>
                  <option value="botol">botol</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Expiration Date & Presets -->
          <div class="mb-3">
            <div class="d-flex justify-content-between align-items-center mb-1">
              <label for="pantry-item-expiry" class="form-label small fw-bold mb-0">
                <i class="bi bi-clock-history me-1 text-warning" aria-hidden="true"></i>
                {{ isId ? 'Tanggal Kedaluwarsa' : 'Expiration Date' }}
              </label>
              <span v-if="itemForm.expiration_date" class="badge tabular-nums" :class="expiryBadgeClass">
                {{ expiryDaysText }}
              </span>
            </div>
            <input
              id="pantry-item-expiry"
              v-model="itemForm.expiration_date"
              type="date"
              class="form-control"
            />
            <!-- Expiration Quick Buttons -->
            <div class="d-flex flex-wrap gap-1 mt-2">
              <button
                type="button"
                class="btn btn-sm btn-outline-secondary py-1 px-2 small"
                @click="setExpiryDays(3)"
              >
                +3 {{ isId ? 'hari' : 'days' }}
              </button>
              <button
                type="button"
                class="btn btn-sm btn-outline-secondary py-1 px-2 small"
                @click="setExpiryDays(7)"
              >
                +1 {{ isId ? 'minggu' : 'week' }}
              </button>
              <button
                type="button"
                class="btn btn-sm btn-outline-secondary py-1 px-2 small"
                @click="setExpiryDays(14)"
              >
                +2 {{ isId ? 'minggu' : 'weeks' }}
              </button>
              <button
                type="button"
                class="btn btn-sm btn-outline-secondary py-1 px-2 small"
                @click="setExpiryDays(30)"
              >
                +1 {{ isId ? 'bulan' : 'month' }}
              </button>
              <button
                v-if="itemForm.expiration_date"
                type="button"
                class="btn btn-sm btn-outline-danger py-1 px-2 small ms-auto"
                :aria-label="isId ? 'Hapus tanggal kedaluwarsa' : 'Clear expiration date'"
                @click="itemForm.expiration_date = null"
              >
                <i class="bi bi-x" aria-hidden="true"></i>
              </button>
            </div>
          </div>

          <!-- Notes -->
          <div class="mb-2">
            <label for="pantry-item-notes" class="form-label small fw-bold">
              {{ isId ? 'Catatan Tambahan (Opsional)' : 'Notes (Optional)' }}
            </label>
            <input
              id="pantry-item-notes"
              v-model="itemForm.notes"
              type="text"
              class="form-control"
              :placeholder="isId ? 'Disimpan di rak bawah, beli di pasar' : 'Bottom shelf, bought at fresh market'"
            />
          </div>
        </div>

        <div class="modal-footer border-0 pt-0">
          <button type="button" class="btn btn-outline-secondary px-3" @click="close">
            {{ isId ? 'Batal' : 'Cancel' }}
          </button>
          <button type="submit" class="btn btn-primary px-4 d-flex align-items-center gap-2" :disabled="saving">
            <span v-if="saving" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
            <i v-else class="bi bi-check2-circle" aria-hidden="true"></i>
            <span>{{ isId ? 'Simpan' : 'Save' }}</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { useLocaleStore } from '../../stores/locale';
import { useAuthStore } from '../../stores/auth';

const props = defineProps({
  show: { type: Boolean, default: false },
  itemData: { type: Object, default: null }
});

const emit = defineEmits(['close', 'save']);

const localeStore = useLocaleStore();
const authStore = useAuthStore();
const isId = computed(() => localeStore.currentLocale === 'id');

const saving = ref(false);
const isEditing = computed(() => !!props.itemData?.id);

const defaultForm = {
  name: '',
  location: 'fridge',
  category: 'produce',
  quantity: 1,
  unit: 'pcs',
  expiration_date: '',
  notes: '',
  status: 'in_stock'
};

const itemForm = ref({ ...defaultForm });

const quickChips = [
  { name: 'Telur Ayam', category: 'dairy', location: 'fridge', unit: 'butir', emoji: '🥚' },
  { name: 'Daging Ayam', category: 'meat', location: 'freezer', unit: 'gr', emoji: '🍗' },
  { name: 'Susu UHT', category: 'dairy', location: 'fridge', unit: 'liter', emoji: '🥛' },
  { name: 'Brokoli', category: 'produce', location: 'fridge', unit: 'bonggol', emoji: '🥦' },
  { name: 'Wortel', category: 'produce', location: 'fridge', unit: 'buah', emoji: '🥕' },
  { name: 'Bawang Merah', category: 'condiment', location: 'pantry', unit: 'gr', emoji: '🧅' },
  { name: 'Beras', category: 'carbs', location: 'pantry', unit: 'kg', emoji: '🍚' },
  { name: 'Minyak Goreng', category: 'condiment', location: 'pantry', unit: 'liter', emoji: '🍳' }
];

watch(
  () => props.show,
  (val) => {
    if (val) {
      saving.value = false;
      if (props.itemData) {
        itemForm.value = {
          ...props.itemData,
          expiration_date: props.itemData.expiration_date || ''
        };
      } else {
        itemForm.value = { ...defaultForm };
      }
    }
  },
  { immediate: true }
);

function applyQuickChip(chip) {
  itemForm.value.name = chip.name;
  itemForm.value.category = chip.category;
  itemForm.value.location = chip.location;
  itemForm.value.unit = chip.unit;
}

function setExpiryDays(days) {
  const d = new Date();
  d.setDate(d.getDate() + days);
  itemForm.value.expiration_date = d.toISOString().split('T')[0];
}

const expiryDaysText = computed(() => {
  if (!itemForm.value.expiration_date) return '';
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const exp = new Date(itemForm.value.expiration_date);
  exp.setHours(0, 0, 0, 0);
  const diffDays = Math.ceil((exp - today) / (1000 * 60 * 60 * 24));
  if (diffDays < 0) return isId.value ? `Lewat ${Math.abs(diffDays)} hari!` : `Expired ${Math.abs(diffDays)}d ago!`;
  if (diffDays === 0) return isId.value ? 'Hari ini!' : 'Today!';
  if (diffDays === 1) return isId.value ? 'Besok' : 'Tomorrow';
  return isId.value ? `${diffDays} hari lagi` : `In ${diffDays} days`;
});

const expiryBadgeClass = computed(() => {
  if (!itemForm.value.expiration_date) return 'bg-secondary';
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const exp = new Date(itemForm.value.expiration_date);
  exp.setHours(0, 0, 0, 0);
  const diffDays = Math.ceil((exp - today) / (1000 * 60 * 60 * 24));
  if (diffDays < 0) return 'bg-danger text-white';
  if (diffDays <= 3) return 'bg-warning text-dark';
  return 'bg-success text-white';
});

function getLocationIcon(loc) {
  switch (loc) {
    case 'fridge': return 'bi-snow2';
    case 'freezer': return 'bi-badge-vr-fill';
    case 'pantry': return 'bi-box-seam-fill';
    default: return 'bi-archive';
  }
}

function close() {
  saving.value = false;
  emit('close');
}

async function handleSubmit() {
  if (saving.value) return;
  saving.value = true;
  try {
    const payload = {
      family_id: authStore.familyId,
      name: itemForm.value.name,
      category: itemForm.value.category,
      location: itemForm.value.location,
      quantity: itemForm.value.quantity,
      unit: itemForm.value.unit,
      expiration_date: itemForm.value.expiration_date || null,
      notes: itemForm.value.notes || null,
      status: itemForm.value.quantity > 0 ? (itemForm.value.status || 'in_stock') : 'consumed'
    };

    emit('save', { id: props.itemData?.id, data: payload });
  } catch (e) {
    saving.value = false;
  }
}
</script>

<style scoped>
.meal-modal-container {
  max-width: 520px;
}

.modal-icon-badge {
  width: 42px;
  height: 42px;
  border-radius: var(--radius-control);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
}

.modal-icon-badge.fridge,
.modal-icon-badge.freezer {
  background: var(--brand-soft);
  color: var(--brand);
}

.modal-icon-badge.pantry {
  background: var(--warning-soft);
  color: var(--warning);
}

.zone-chips-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.zone-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60px;
  padding: 10px 6px;
  border-radius: var(--radius-control);
  border: 1px solid var(--line);
  background: var(--surface-2);
  color: var(--ink);
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease;
  gap: 4px;
}

.zone-btn i {
  font-size: 1.2rem;
}

.zone-btn:hover {
  border-color: var(--brand);
}

.zone-btn.active {
  border-color: var(--brand);
  background: var(--brand-soft);
  color: var(--brand);
}

.quick-chip-btn {
  background: var(--surface-2);
  color: var(--ink-2);
  font-size: 0.75rem;
  padding: 5px 10px;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}

.quick-chip-btn:hover {
  background: var(--brand);
  color: var(--surface);
  border-color: var(--brand) !important;
}
</style>
