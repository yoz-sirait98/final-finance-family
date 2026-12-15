<template>
  <div
    v-if="show"
    class="vue-modal-backdrop"
    role="dialog"
    aria-modal="true"
    aria-labelledby="meal-plan-modal-title"
    @mousedown.self="close"
  >
    <div class="vue-modal meal-modal-container">
      <div class="modal-header border-bottom pb-3">
        <div class="d-flex align-items-center gap-2">
          <div class="modal-icon-badge" :class="planForm.meal_type" aria-hidden="true">
            <i class="bi" :class="getSlotIcon(planForm.meal_type)"></i>
          </div>
          <div>
            <h2 id="meal-plan-modal-title" class="h5 modal-title fw-bold mb-0">
              {{ isEditing ? (isId ? 'Edit Menu Makan' : 'Edit Meal Plan') : (isId ? 'Rencanakan Menu Makan' : 'Plan a Meal') }}
            </h2>
            <span class="text-muted small">
              {{ isId ? 'Jadwalkan masakan & tentukan siapa koki hari ini' : 'Schedule dishes and assign the family cook' }}
            </span>
          </div>
        </div>
        <button type="button" class="btn-close" aria-label="Close dialog" @click="close"></button>
      </div>

      <form @submit.prevent="handleSubmit">
        <div class="modal-body py-3">
          <!-- Meal Slot Picker -->
          <span class="form-label small fw-bold text-muted mb-2 d-block">
            {{ isId ? 'Waktu Makan' : 'Meal Slot' }}
          </span>
          <div class="slot-chips-grid mb-3" role="group" aria-label="Meal slot">
            <button
              type="button"
              class="slot-btn"
              :class="{ active: planForm.meal_type === 'breakfast' }"
              :aria-pressed="planForm.meal_type === 'breakfast'"
              @click="planForm.meal_type = 'breakfast'"
            >
              <i class="bi bi-cup-hot text-warning" aria-hidden="true"></i>
              <span>{{ isId ? 'Sarapan' : 'Breakfast' }}</span>
            </button>
            <button
              type="button"
              class="slot-btn"
              :class="{ active: planForm.meal_type === 'lunch' }"
              :aria-pressed="planForm.meal_type === 'lunch'"
              @click="planForm.meal_type = 'lunch'"
            >
              <i class="bi bi-sun text-success" aria-hidden="true"></i>
              <span>{{ isId ? 'Siang' : 'Lunch' }}</span>
            </button>
            <button
              type="button"
              class="slot-btn"
              :class="{ active: planForm.meal_type === 'dinner' }"
              :aria-pressed="planForm.meal_type === 'dinner'"
              @click="planForm.meal_type = 'dinner'"
            >
              <i class="bi bi-moon-stars text-primary" aria-hidden="true"></i>
              <span>{{ isId ? 'Malam' : 'Dinner' }}</span>
            </button>
            <button
              type="button"
              class="slot-btn"
              :class="{ active: planForm.meal_type === 'snack' }"
              :aria-pressed="planForm.meal_type === 'snack'"
              @click="planForm.meal_type = 'snack'"
            >
              <i class="bi bi-egg-fried text-info" aria-hidden="true"></i>
              <span>{{ isId ? 'Camilan' : 'Snack' }}</span>
            </button>
          </div>

          <!-- Date & Assigned Cook -->
          <div class="row g-2 mb-3">
            <div class="col-12 col-md-6">
              <label for="meal-plan-date" class="form-label small fw-bold">
                {{ isId ? 'Tanggal Masak' : 'Plan Date' }} <span class="text-danger">*</span>
              </label>
              <input
                id="meal-plan-date"
                v-model="planForm.plan_date"
                type="date"
                class="form-control"
                required
              />
            </div>
            <div class="col-12 col-md-6">
              <label for="meal-plan-cook" class="form-label small fw-bold">
                <i class="bi bi-person text-primary me-1" aria-hidden="true"></i>
                {{ isId ? 'Koki / Penanggung Jawab' : 'Assigned Cook' }}
              </label>
              <select id="meal-plan-cook" v-model="planForm.assigned_member_id" class="form-select">
                <option :value="null">{{ isId ? 'Bersama / siapa saja' : 'Anyone / shared' }}</option>
                <option v-for="m in memberStore.members" :key="m.id" :value="m.id">
                  {{ m.name }} ({{ m.role || 'Member' }})
                </option>
              </select>
            </div>
          </div>

          <!-- Recipe Title -->
          <div class="mb-3">
            <label for="meal-plan-dish" class="form-label small fw-bold">
              {{ isId ? 'Menu Masakan / Hidangan' : 'Meal / Dish Title' }} <span class="text-danger">*</span>
            </label>
            <input
              id="meal-plan-dish"
              v-model="planForm.recipe_title"
              type="text"
              class="form-control"
              :placeholder="isId ? 'Soto Ayam Lamongan, Spaghetti Carbonara...' : 'Chicken Noodle Soup, Salmon Salad...'"
              required
            />
          </div>

          <!-- Description / Cooking Instructions -->
          <div class="mb-3">
            <label for="meal-plan-desc" class="form-label small fw-bold">
              {{ isId ? 'Catatan / Deskripsi' : 'Notes / Description' }}
            </label>
            <textarea
              id="meal-plan-desc"
              v-model="planForm.description"
              class="form-control"
              rows="2"
              :placeholder="isId ? 'Porsi untuk 4 orang, kurangi pedas untuk si kecil...' : 'Serves 4, mild spicy for the kids...'"
            ></textarea>
          </div>

          <!-- Ingredients Checklist / Shopping Plan integration -->
          <div class="mb-3">
            <div class="d-flex justify-content-between align-items-center mb-1">
              <span class="form-label small fw-bold mb-0">
                <i class="bi bi-basket3 me-1 text-primary" aria-hidden="true"></i>
                {{ isId ? 'Daftar Bahan / Belanja' : 'Ingredients Needed' }}
              </span>
              <button
                type="button"
                class="btn btn-sm btn-outline-primary py-1 px-2 small"
                @click="addIngredientRow"
              >
                <i class="bi bi-plus" aria-hidden="true"></i> {{ isId ? 'Tambah Bahan' : 'Add Item' }}
              </button>
            </div>

            <div v-if="planForm.ingredients.length === 0" class="text-center py-2 border rounded text-muted small">
              {{ isId ? 'Belum ada bahan dicatat. Klik Tambah Bahan di atas.' : 'No ingredients added yet. Click Add Item above.' }}
            </div>

            <div v-else class="ingredients-list-container d-flex flex-column gap-2 mt-2">
              <div
                v-for="(ing, idx) in planForm.ingredients"
                :key="idx"
                class="d-flex align-items-center gap-2 ingredient-row p-1 rounded"
              >
                <input
                  v-model="ing.name"
                  type="text"
                  class="form-control form-control-sm"
                  :aria-label="isId ? `Nama bahan ${idx + 1}` : `Ingredient ${idx + 1} name`"
                  :placeholder="isId ? 'Nama bahan' : 'Ingredient'"
                />
                <input
                  v-model="ing.quantity"
                  type="text"
                  class="form-control form-control-sm"
                  style="max-width: 70px;"
                  :aria-label="isId ? `Jumlah bahan ${idx + 1}` : `Ingredient ${idx + 1} quantity`"
                  placeholder="Qty"
                />
                <input
                  v-model="ing.unit"
                  type="text"
                  class="form-control form-control-sm"
                  style="max-width: 70px;"
                  :aria-label="isId ? `Satuan bahan ${idx + 1}` : `Ingredient ${idx + 1} unit`"
                  :placeholder="isId ? 'Satuan' : 'Unit'"
                />
                <button
                  type="button"
                  class="btn btn-sm btn-outline-danger p-1 line-btn"
                  :aria-label="isId ? `Hapus bahan ${idx + 1}` : `Remove ingredient ${idx + 1}`"
                  @click="removeIngredientRow(idx)"
                >
                  <i class="bi bi-trash" aria-hidden="true"></i>
                </button>
              </div>
            </div>
          </div>

          <!-- Completed Status Toggle if editing -->
          <div v-if="isEditing" class="form-check form-switch mb-2 p-2 bg-body-tertiary rounded border">
            <input
              v-model="planForm.is_completed"
              class="form-check-input ms-0 me-2"
              type="checkbox"
              id="mealCompletedSwitch"
            />
            <label class="form-check-label small fw-bold" for="mealCompletedSwitch">
              {{ isId ? 'Sudah dimasak / selesai dinikmati' : 'Mark as cooked / completed' }}
            </label>
          </div>
        </div>

        <div class="modal-footer border-0 pt-0">
          <button type="button" class="btn btn-outline-secondary px-3" @click="close">
            {{ isId ? 'Batal' : 'Cancel' }}
          </button>
          <button type="submit" class="btn btn-primary px-4 d-flex align-items-center gap-2" :disabled="saving">
            <span v-if="saving" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
            <i v-else class="bi bi-check2-circle" aria-hidden="true"></i>
            <span>{{ isId ? 'Simpan Menu' : 'Save Meal' }}</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { useLocaleStore } from '../../stores/locale';
import { useAuthStore } from '../../stores/auth';
import { useMemberStore } from '../../stores/members';

const props = defineProps({
  show: { type: Boolean, default: false },
  planData: { type: Object, default: null },
  defaultDate: { type: String, default: '' },
  defaultSlot: { type: String, default: 'dinner' }
});

const emit = defineEmits(['close', 'save']);

const localeStore = useLocaleStore();
const authStore = useAuthStore();
const memberStore = useMemberStore();
const isId = computed(() => localeStore.currentLocale === 'id');

const saving = ref(false);
const isEditing = computed(() => !!props.planData?.id);

const defaultForm = {
  plan_date: '',
  meal_type: 'dinner',
  recipe_title: '',
  description: '',
  assigned_member_id: null,
  ingredients: [],
  is_completed: false
};

const planForm = ref({ ...defaultForm });

onMounted(async () => {
  if (memberStore.members.length === 0) {
    await memberStore.fetchMembers();
  }
});

watch(
  () => props.show,
  (val) => {
    if (val) {
      saving.value = false;
      if (props.planData) {
        planForm.value = {
          ...props.planData,
          ingredients: Array.isArray(props.planData.ingredients)
            ? JSON.parse(JSON.stringify(props.planData.ingredients))
            : []
        };
      } else {
        const todayStr = new Date().toISOString().split('T')[0];
        planForm.value = {
          ...defaultForm,
          plan_date: props.defaultDate || todayStr,
          meal_type: props.defaultSlot || 'dinner',
          ingredients: []
        };
      }
    }
  },
  { immediate: true }
);

function addIngredientRow() {
  planForm.value.ingredients.push({
    name: '',
    quantity: '1',
    unit: 'pcs',
    in_pantry: false
  });
}

function removeIngredientRow(idx) {
  planForm.value.ingredients.splice(idx, 1);
}

function getSlotIcon(type) {
  switch (type) {
    case 'breakfast': return 'bi-cup-hot';
    case 'lunch': return 'bi-sun';
    case 'dinner': return 'bi-moon-stars';
    case 'snack': return 'bi-egg-fried';
    default: return 'bi-calendar-check';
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
      plan_date: planForm.value.plan_date,
      meal_type: planForm.value.meal_type,
      recipe_title: planForm.value.recipe_title,
      description: planForm.value.description || null,
      assigned_member_id: planForm.value.assigned_member_id || null,
      ingredients: planForm.value.ingredients.filter(i => i.name && i.name.trim()),
      is_completed: planForm.value.is_completed || false,
    };

    emit('save', { id: props.planData?.id, data: payload });
  } catch (e) {
    saving.value = false;
  }
}
</script>

<style scoped>
.meal-modal-container {
  max-width: 540px;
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

.modal-icon-badge.breakfast {
  background: var(--warning-soft);
  color: var(--warning);
}

.modal-icon-badge.lunch {
  background: var(--income-soft);
  color: var(--income);
}

.modal-icon-badge.dinner,
.modal-icon-badge.snack {
  background: var(--brand-soft);
  color: var(--brand);
}

.slot-chips-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}

.slot-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 56px;
  padding: 8px 4px;
  border-radius: var(--radius-control);
  border: 1px solid var(--line);
  background: var(--surface-2);
  color: var(--ink);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease;
  gap: 4px;
}

.slot-btn:hover {
  border-color: var(--brand);
}

.slot-btn.active {
  border-color: var(--brand);
  background: var(--brand-soft);
  color: var(--brand);
}

.ingredient-row {
  background: var(--surface-2);
  border: 1px solid var(--line);
}

.line-btn {
  min-width: 34px;
  min-height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
}

@media (max-width: 420px) {
  .slot-chips-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
