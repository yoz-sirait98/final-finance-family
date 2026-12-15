<template>
  <div
    v-if="show"
    class="vue-modal-backdrop"
    role="dialog"
    aria-modal="true"
    aria-labelledby="recipe-detail-modal-title"
    @mousedown.self="close"
  >
    <div class="vue-modal recipe-detail-container">
      <div v-if="recipe" class="p-0">
        <!-- Recipe Header -->
        <div class="recipe-hero p-4 position-relative border-bottom">
          <button
            type="button"
            class="btn-close position-absolute top-0 end-0 m-3"
            aria-label="Close dialog"
            @click="close"
          ></button>

          <div class="d-flex align-items-center gap-2 mb-2 pe-4">
            <span class="badge rounded-pill bg-primary-subtle text-primary fw-semibold">
              {{ getCategoryLabel(recipe.category) }}
            </span>
            <span class="badge rounded-pill bg-secondary-subtle text-muted text-capitalize">
              {{ recipe.difficulty || 'Easy' }}
            </span>
          </div>

          <h2 id="recipe-detail-modal-title" class="h4 fw-bold mb-2 pe-4">{{ recipe.name }}</h2>
          <p class="text-muted small mb-0">{{ recipe.description }}</p>

          <!-- Quick stats chips -->
          <div class="d-flex flex-wrap gap-2 mt-3 align-items-center">
            <div class="stat-pill tabular-nums">
              <i class="bi bi-clock me-1 text-warning" aria-hidden="true"></i>
              <span>{{ (recipe.prep_time_minutes || 10) + (recipe.cook_time_minutes || 15) }} {{ isId ? 'menit' : 'mins' }}</span>
            </div>
            <div class="stat-pill tabular-nums">
              <i class="bi bi-people me-1 text-primary" aria-hidden="true"></i>
              <span>{{ recipe.servings || 4 }} {{ isId ? 'porsi' : 'servings' }}</span>
            </div>
            <div v-if="recipe.calories" class="stat-pill tabular-nums">
              <i class="bi bi-fire me-1 text-danger" aria-hidden="true"></i>
              <span>{{ recipe.calories }} kcal</span>
            </div>
            <button
              type="button"
              class="btn btn-sm btn-outline-secondary ms-auto d-inline-flex align-items-center gap-1"
              :aria-pressed="!!recipe.is_favorite"
              @click="toggleFav"
            >
              <i class="bi" :class="recipe.is_favorite ? 'bi-star-fill text-warning' : 'bi-star'" aria-hidden="true"></i>
              <span>{{ recipe.is_favorite ? (isId ? 'Favorit' : 'Favorited') : (isId ? 'Jadikan Favorit' : 'Favorite') }}</span>
            </button>
          </div>
        </div>

        <!-- Recipe Content Body -->
        <div class="modal-body p-4">
          <!-- Ingredients Section -->
          <div class="mb-4">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <h3 class="h6 fw-bold mb-0">
                <i class="bi bi-card-checklist text-primary me-2" aria-hidden="true"></i>
                {{ isId ? 'Bahan-Bahan Diperlukan' : 'Ingredients Needed' }}
              </h3>
              <button
                v-if="recipe.ingredients && recipe.ingredients.length > 0"
                type="button"
                class="btn btn-sm btn-outline-warning py-1 px-2 small"
                @click="emitExportShopping"
              >
                <i class="bi bi-cart-plus me-1" aria-hidden="true"></i>
                {{ isId ? 'Beli Bahan ke Belanja' : 'Export to Shopping' }}
              </button>
            </div>

            <div class="ingredients-box p-3 border">
              <div v-if="!recipe.ingredients || recipe.ingredients.length === 0" class="text-muted small">
                {{ isId ? 'Tidak ada catatan bahan' : 'No ingredients listed' }}
              </div>
              <ul v-else class="list-unstyled mb-0 d-flex flex-column gap-2">
                <li
                  v-for="(ing, idx) in formattedIngredients"
                  :key="idx"
                  class="d-flex align-items-center justify-content-between py-1 border-bottom"
                >
                  <div class="form-check mb-0">
                    <input
                      class="form-check-input"
                      type="checkbox"
                      :id="'ing-' + idx"
                      v-model="ing._checked"
                    />
                    <label
                      class="form-check-label small"
                      :class="{ 'text-decoration-line-through text-muted': ing._checked }"
                      :for="'ing-' + idx"
                    >
                      <strong>{{ ing.name }}</strong>
                    </label>
                  </div>
                  <span class="badge bg-secondary-subtle text-body fw-normal small tabular-nums">
                    {{ ing.quantity }} {{ ing.unit }}
                  </span>
                </li>
              </ul>
            </div>
          </div>

          <!-- Cooking Steps Checklist -->
          <div class="mb-2">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <h3 class="h6 fw-bold mb-0">
                <i class="bi bi-list-ol text-primary me-2" aria-hidden="true"></i>
                {{ isId ? 'Langkah Memasak' : 'Cooking Instructions' }}
              </h3>
              <span class="small text-muted tabular-nums">
                {{ completedStepsCount }}/{{ formattedInstructions.length }} {{ isId ? 'selesai' : 'done' }}
              </span>
            </div>

            <div class="instructions-box p-3 border">
              <div v-if="!recipe.instructions || recipe.instructions.length === 0" class="text-muted small">
                {{ isId ? 'Tidak ada catatan cara memasak' : 'No instructions listed' }}
              </div>
              <div v-else class="d-flex flex-column gap-2">
                <button
                  v-for="(step, sIdx) in formattedInstructions"
                  :key="sIdx"
                  type="button"
                  class="step-item d-flex gap-3 align-items-start text-start w-100"
                  :aria-pressed="!!step._checked"
                  @click="step._checked = !step._checked"
                >
                  <span class="step-badge tabular-nums" :class="{ 'step-completed': step._checked }" aria-hidden="true">
                    <i v-if="step._checked" class="bi bi-check-lg"></i>
                    <span v-else>{{ sIdx + 1 }}</span>
                  </span>
                  <span class="step-text small flex-grow-1" :class="{ 'text-muted text-decoration-line-through': step._checked }">
                    {{ step.text }}
                  </span>
                </button>
              </div>
            </div>

            <!-- Chef Tips if available -->
            <div v-if="recipe.tips" class="mt-3 p-3 recipe-tips-box small">
              <i class="bi bi-lightbulb-fill text-warning me-2" aria-hidden="true"></i>
              <strong>{{ isId ? 'Tips Masak:' : 'Cooking Tips:' }}</strong> {{ recipe.tips }}
            </div>
          </div>
        </div>

        <!-- Modal Footer Actions -->
        <div class="modal-footer border-top p-3 d-flex justify-content-between">
          <button type="button" class="btn btn-outline-secondary" @click="close">
            {{ isId ? 'Tutup' : 'Close' }}
          </button>

          <div class="d-flex gap-2">
            <button
              type="button"
              class="btn btn-primary d-flex align-items-center gap-1"
              @click="emitSchedule"
            >
              <i class="bi bi-calendar-plus" aria-hidden="true"></i>
              <span>{{ isId ? 'Jadwalkan Menu Ini' : 'Add to Meal Plan' }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { useLocaleStore } from '../../stores/locale';

const props = defineProps({
  show: { type: Boolean, default: false },
  recipe: { type: Object, default: null }
});

const emit = defineEmits(['close', 'toggle-fav', 'schedule', 'export-shopping']);

const localeStore = useLocaleStore();
const isId = computed(() => localeStore.currentLocale === 'id');

const formattedIngredients = ref([]);
const formattedInstructions = ref([]);

watch(
  () => props.recipe,
  (r) => {
    if (!r) return;
    // Format ingredients
    if (Array.isArray(r.ingredients)) {
      formattedIngredients.value = r.ingredients.map(ing => {
        if (typeof ing === 'string') {
          return { name: ing, quantity: '', unit: '', _checked: false };
        }
        return { ...ing, _checked: false };
      });
    } else {
      formattedIngredients.value = [];
    }

    // Format instructions
    if (Array.isArray(r.instructions)) {
      formattedInstructions.value = r.instructions.map(step => {
        if (typeof step === 'string') {
          return { text: step, _checked: false };
        }
        return { text: step.text || JSON.stringify(step), _checked: false };
      });
    } else {
      formattedInstructions.value = [];
    }
  },
  { immediate: true }
);

const completedStepsCount = computed(() => {
  return formattedInstructions.value.filter(s => s._checked).length;
});

function getCategoryLabel(cat) {
  if (isId.value) {
    switch (cat) {
      case 'breakfast': return 'Sarapan';
      case 'lunch': return 'Makan Siang';
      case 'dinner': return 'Makan Malam';
      case 'snack': return 'Camilan';
      default: return 'Hidangan Rumah';
    }
  }
  return cat ? cat.charAt(0).toUpperCase() + cat.slice(1) : 'Homestyle';
}

function toggleFav() {
  if (props.recipe) {
    props.recipe.is_favorite = !props.recipe.is_favorite;
    emit('toggle-fav', { id: props.recipe.id, isFavorite: props.recipe.is_favorite });
  }
}

function emitSchedule() {
  emit('schedule', props.recipe);
}

function emitExportShopping() {
  emit('export-shopping', props.recipe.ingredients || []);
}

function close() {
  emit('close');
}
</script>

<style scoped>
.recipe-detail-container {
  max-width: 650px;
  max-height: 90vh;
  overflow-y: auto !important;
  -webkit-overflow-scrolling: touch;
}

.recipe-hero {
  background: var(--surface-2);
}

.stat-pill {
  background: var(--surface);
  border: 1px solid var(--line);
  color: var(--ink);
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  font-size: 0.8rem;
  font-weight: 500;
}

.ingredients-box,
.instructions-box {
  background: var(--surface-2);
  border-color: var(--line) !important;
  border-radius: var(--radius-control);
  color: var(--ink);
}

.step-item {
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--radius-control);
  padding: 0.45rem;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.step-item:hover {
  background: var(--surface);
  border-color: var(--line);
}

.step-text {
  color: var(--ink);
  font-size: 0.875rem;
  line-height: 1.5;
}

.step-badge {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--brand);
  color: var(--surface);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.8rem;
  font-weight: 700;
  flex-shrink: 0;
}

.step-badge.step-completed {
  background: var(--income);
  color: #ffffff;
}

.recipe-tips-box {
  background: var(--brand-soft);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
  color: var(--ink);
}
</style>
