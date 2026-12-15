<template>
  <div
    v-if="show"
    class="vue-modal-backdrop"
    role="dialog"
    aria-modal="true"
    aria-labelledby="ai-recipe-modal-title"
    @mousedown.self="close"
  >
    <div class="vue-modal ai-modal-container">
      <!-- Modal Header -->
      <div class="modal-header border-bottom pb-3 ai-header">
        <div class="d-flex align-items-center gap-3">
          <div class="ai-chef-avatar" aria-hidden="true">
            <i class="bi bi-journal-richtext"></i>
          </div>
          <div>
            <h2 id="ai-recipe-modal-title" class="h5 modal-title fw-bold mb-0">
              {{ isId ? 'Masak Apa Dari Kulkas?' : 'Pantry Recipe Generator' }}
            </h2>
            <span class="text-muted small">
              {{ isId ? 'Susun ide masakan dari stok dapur yang tersedia' : 'Create recipes from ingredients already in your kitchen' }}
            </span>
          </div>
        </div>
        <button type="button" class="btn-close" aria-label="Close dialog" @click="close"></button>
      </div>

      <div class="modal-body py-3">
        <!-- Stock Snapshot Card -->
        <div class="pantry-summary-card p-3 mb-3">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="fw-semibold small text-muted">
              <i class="bi bi-box-seam me-1" aria-hidden="true"></i>
              {{ isId ? 'Bahan tersedia saat ini' : 'Available ingredients' }}
            </span>
            <span class="badge bg-primary-subtle text-primary tabular-nums">
              {{ pantryItems.length }} {{ isId ? 'bahan tercatat' : 'items in stock' }}
            </span>
          </div>

          <div v-if="expiringSoonCount > 0" class="alert alert-warning py-1 px-2 mb-2 d-flex align-items-center gap-2 small">
            <i class="bi bi-exclamation-triangle-fill text-warning" aria-hidden="true"></i>
            <span>
              <strong>{{ expiringSoonCount }}</strong> {{ isId ? 'bahan mendekati tanggal kedaluwarsa (< 4 hari)' : 'items expiring within 4 days' }}
            </span>
          </div>

          <div class="d-flex flex-wrap gap-1 max-chips-scroll">
            <span
              v-for="item in previewItems"
              :key="item.id"
              class="badge rounded-pill border pantry-pill"
              :class="{ 'border-warning text-warning-emphasis bg-warning-subtle': isExpiringSoon(item) }"
            >
              {{ item.name }} ({{ item.quantity }} {{ item.unit }})
            </span>
            <span v-if="pantryItems.length > 8" class="badge rounded-pill bg-secondary-subtle text-muted">
              +{{ pantryItems.length - 8 }} {{ isId ? 'lainnya' : 'more' }}
            </span>
          </div>
        </div>

        <!-- Preferences & Prompts -->
        <div class="mb-3">
          <span class="form-label small fw-bold d-block">
            {{ isId ? 'Filter Gaya Masakan' : 'Recipe Style' }}
          </span>
          <div class="d-flex flex-wrap gap-2 mb-2" role="group" aria-label="Recipe style preferences">
            <button
              v-for="opt in preferenceOptions"
              :key="opt.id"
              type="button"
              class="btn btn-sm pref-chip-btn"
              :class="selectedPref === opt.id ? 'btn-primary' : 'btn-outline-secondary'"
              :aria-pressed="selectedPref === opt.id"
              @click="selectedPref = opt.id"
            >
              {{ isId ? opt.labelId : opt.labelEn }}
            </button>
          </div>

          <!-- Expiring Soon Priority Checkbox -->
          <div class="form-check form-switch mb-2">
            <input
              v-model="prioritizeExpiring"
              class="form-check-input"
              type="checkbox"
              id="prioritizeExpiringCheck"
            />
            <label class="form-check-label small fw-medium" for="prioritizeExpiringCheck">
              <i class="bi bi-alarm text-warning me-1" aria-hidden="true"></i>
              {{ isId ? 'Utamakan bahan yang mendekati kedaluwarsa' : 'Prioritize ingredients nearing expiration date' }}
            </label>
          </div>

          <!-- Custom note -->
          <label for="ai-recipe-custom-notes" class="visually-hidden">
            {{ isId ? 'Catatan masakan khusus' : 'Special cooking requests' }}
          </label>
          <input
            id="ai-recipe-custom-notes"
            v-model="customNotes"
            type="text"
            class="form-control form-control-sm"
            :placeholder="isId ? 'Catatan khusus (misal: kurangi santan, manis gurih, untuk 4 porsi)...' : 'Special requests (kid-friendly, under 20 mins, high protein)...'"
          />
        </div>

        <!-- Action Button -->
        <div class="d-grid mb-3">
          <button
            type="button"
            class="btn btn-primary py-2 fw-semibold d-flex align-items-center justify-content-center gap-2"
            :disabled="generating"
            @click="generateRecipes"
          >
            <span v-if="generating" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
            <i v-else class="bi bi-egg-fried" aria-hidden="true"></i>
            <span>{{ generating ? (isId ? 'Menyusun ide resep...' : 'Drafting recipes...') : (isId ? 'Susun 3 Ide Resep' : 'Suggest 3 Recipes') }}</span>
          </button>
        </div>

        <!-- Generated Recipes Output -->
        <div v-if="generatedRecipes.length > 0" class="recipes-result-container d-flex flex-column gap-3 mb-2">
          <div class="d-flex justify-content-between align-items-center">
            <h3 class="h6 fw-bold mb-0 text-success">
              <i class="bi bi-check-circle-fill me-1" aria-hidden="true"></i>
              {{ isId ? 'Rekomendasi Menu dari Stok Dapur' : 'Recipes Matched to Your Pantry' }}
            </h3>
            <span class="badge bg-success-subtle text-success tabular-nums">{{ generatedRecipes.length }} {{ isId ? 'pilihan' : 'options' }}</span>
          </div>

          <div
            v-for="(recipe, rIdx) in generatedRecipes"
            :key="rIdx"
            class="recipe-card p-3"
          >
            <!-- Card Header -->
            <div class="d-flex justify-content-between align-items-start gap-2 mb-2">
              <div>
                <div class="d-flex align-items-center gap-2 mb-1">
                  <span class="badge rounded-pill" :class="getCategoryBadgeClass(recipe.category)">
                    {{ getCategoryLabel(recipe.category) }}
                  </span>
                  <span class="badge bg-secondary-subtle text-muted text-capitalize">
                    {{ recipe.difficulty || 'easy' }}
                  </span>
                </div>
                <h4 class="h6 fw-bold mb-1 recipe-title">{{ recipe.name }}</h4>
                <p class="text-muted small mb-0">{{ recipe.description }}</p>
              </div>
              <div class="text-end text-nowrap time-badge p-2 text-center tabular-nums">
                <div class="fw-bold small">
                  <i class="bi bi-stopwatch text-warning me-1" aria-hidden="true"></i>{{ (recipe.prep_time_minutes || 10) + (recipe.cook_time_minutes || 15) }}m
                </div>
                <div class="text-muted" style="font-size: 0.72rem;">
                  {{ recipe.servings || 4 }} {{ isId ? 'porsi' : 'servings' }}
                </div>
              </div>
            </div>

            <!-- Ingredients breakdown -->
            <div class="mb-2">
              <span class="fw-bold small text-muted d-block mb-1">
                {{ isId ? 'Bahan-bahan:' : 'Ingredients:' }}
              </span>
              <div class="d-flex flex-wrap gap-1">
                <span
                  v-for="(ing, iIdx) in recipe.ingredients"
                  :key="iIdx"
                  class="badge recipe-ing-pill"
                  :class="ing.in_pantry !== false ? 'bg-success-subtle text-success border border-success-subtle' : 'bg-warning-subtle text-warning-emphasis border border-warning-subtle'"
                >
                  <i class="bi me-1" :class="ing.in_pantry !== false ? 'bi-check2' : 'bi-cart-plus'" aria-hidden="true"></i>
                  {{ ing.name }} <span class="opacity-75">({{ ing.quantity }} {{ ing.unit }})</span>
                </span>
              </div>
            </div>

            <!-- Instructions Collapsible -->
            <div class="mb-3">
              <button
                type="button"
                class="btn-toggle-steps small fw-semibold d-inline-flex align-items-center gap-1"
                :aria-expanded="!!recipe._showSteps"
                @click="recipe._showSteps = !recipe._showSteps"
              >
                <i class="bi" :class="recipe._showSteps ? 'bi-chevron-up' : 'bi-chevron-down'" aria-hidden="true"></i>
                <span>{{ recipe._showSteps ? (isId ? 'Sembunyikan Cara Masak' : 'Hide Instructions') : (isId ? 'Lihat Langkah Memasak' : 'View Cooking Steps') }}</span>
              </button>

              <div v-if="recipe._showSteps" class="steps-box p-3 mt-2 small">
                <ol class="mb-0 ps-3 steps-list">
                  <li v-for="(step, sIdx) in recipe.instructions" :key="sIdx" class="mb-2 step-item-text">
                    {{ step }}
                  </li>
                </ol>
                <div v-if="recipe.tips" class="mt-3 p-2 recipe-tips-box small">
                  <i class="bi bi-lightbulb-fill me-1" aria-hidden="true"></i><strong>Tips:</strong> {{ recipe.tips }}
                </div>
              </div>
            </div>

            <!-- Action Buttons -->
            <div class="d-flex flex-wrap gap-2 pt-2 border-top">
              <button
                type="button"
                class="btn btn-sm btn-outline-primary d-flex align-items-center gap-1"
                @click="scheduleRecipe(recipe)"
              >
                <i class="bi bi-calendar-plus" aria-hidden="true"></i>
                <span>{{ isId ? 'Jadwalkan Menu' : 'Add to Plan' }}</span>
              </button>

              <button
                type="button"
                class="btn btn-sm btn-outline-secondary d-flex align-items-center gap-1"
                @click="saveToRecipeBox(recipe)"
                :disabled="recipe._saved"
              >
                <i class="bi" :class="recipe._saved ? 'bi-bookmark-check-fill text-success' : 'bi-bookmark-plus'" aria-hidden="true"></i>
                <span>{{ recipe._saved ? (isId ? 'Tersimpan' : 'Saved') : (isId ? 'Simpan Resep' : 'Save Recipe') }}</span>
              </button>

              <button
                v-if="hasMissingIngredients(recipe)"
                type="button"
                class="btn btn-sm btn-outline-warning d-flex align-items-center gap-1 ms-auto"
                @click="openExportToShopping(recipe)"
              >
                <i class="bi bi-cart-plus" aria-hidden="true"></i>
                <span>{{ isId ? 'Beli Bahan Kurang' : 'Shop Missing' }}</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="modal-footer border-0 pt-0">
        <button type="button" class="btn btn-outline-secondary px-3" @click="close">
          {{ isId ? 'Tutup' : 'Close' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { useLocaleStore } from '../../stores/locale';
import { recipeService } from '../../services/recipeService';
import { useToastStore } from '../../stores/toast';

const props = defineProps({
  show: { type: Boolean, default: false },
  pantryItems: { type: Array, default: () => [] }
});

const emit = defineEmits(['close', 'schedule', 'save-recipe', 'export-shopping']);

const localeStore = useLocaleStore();
const toastStore = useToastStore();
const isId = computed(() => localeStore.currentLocale === 'id');

const generating = ref(false);
const prioritizeExpiring = ref(true);
const customNotes = ref('');
const selectedPref = ref('all');
const generatedRecipes = ref([]);

const preferenceOptions = [
  { id: 'all', labelId: 'Semua Selera', labelEn: 'All-Round' },
  { id: 'quick', labelId: 'Cepat (< 20m)', labelEn: 'Under 20m' },
  { id: 'healthy', labelId: 'Sayur & Segar', labelEn: 'Vegetable Focus' },
  { id: 'kids', labelId: 'Ramah Anak', labelEn: 'Kid-Friendly' },
  { id: 'budget', labelId: 'Hemat Biaya', labelEn: 'Low Cost' }
];

const previewItems = computed(() => props.pantryItems.slice(0, 8));

const expiringSoonCount = computed(() => {
  const today = new Date();
  return props.pantryItems.filter((i) => {
    if (!i.expiration_date) return false;
    const exp = new Date(i.expiration_date);
    const diff = Math.ceil((exp - today) / (1000 * 60 * 60 * 24));
    return diff <= 4;
  }).length;
});

function isExpiringSoon(item) {
  if (!item.expiration_date) return false;
  const today = new Date();
  const exp = new Date(item.expiration_date);
  const diff = Math.ceil((exp - today) / (1000 * 60 * 60 * 24));
  return diff <= 4;
}

watch(
  () => props.show,
  (val) => {
    if (val && generatedRecipes.value.length === 0) {
      // Auto generate on first open if empty
      generateRecipes();
    }
  }
);

async function generateRecipes() {
  generating.value = true;
  try {
    const prefLabel = preferenceOptions.find(p => p.id === selectedPref.value)?.labelId || '';
    const fullNotes = [prefLabel, customNotes.value].filter(Boolean).join(', ');

    const recipes = await recipeService.generateAiRecipes(props.pantryItems, {
      locale: localeStore.currentLocale,
      expiringSoonOnly: prioritizeExpiring.value,
      notes: fullNotes
    });

    generatedRecipes.value = recipes.map(r => ({
      ...r,
      _showSteps: false,
      _saved: false
    }));

    toastStore.success(isId.value ? 'Resep berhasil diracik oleh Chef AI!' : 'Recipes successfully crafted by Chef AI!');
  } catch (err) {
    console.error('Failed to generate recipes:', err);
    toastStore.error(isId.value ? 'Gagal meracik resep: ' + (err.message || 'Error') : 'Failed to generate recipes');
  } finally {
    generating.value = false;
  }
}

function getCategoryBadgeClass(cat) {
  switch (cat) {
    case 'breakfast': return 'bg-warning-subtle text-warning-emphasis';
    case 'lunch': return 'bg-success-subtle text-success';
    case 'dinner': return 'bg-primary-subtle text-primary';
    default: return 'bg-info-subtle text-info-emphasis';
  }
}

function getCategoryLabel(cat) {
  if (isId.value) {
    switch (cat) {
      case 'breakfast': return 'Sarapan';
      case 'lunch': return 'Makan Siang';
      case 'dinner': return 'Makan Malam';
      default: return 'Camilan';
    }
  }
  return cat ? cat.charAt(0).toUpperCase() + cat.slice(1) : 'Meal';
}

function hasMissingIngredients(recipe) {
  return recipe.ingredients && recipe.ingredients.some(i => i.in_pantry === false);
}

function scheduleRecipe(recipe) {
  emit('schedule', recipe);
}

function saveToRecipeBox(recipe) {
  if (recipe._saved) return;
  recipe._saved = true;
  emit('save-recipe', recipe);
}

function openExportToShopping(recipe) {
  const missing = recipe.ingredients.filter(i => i.in_pantry === false);
  emit('export-shopping', missing.length > 0 ? missing : recipe.ingredients);
}

function close() {
  emit('close');
}
</script>

<style scoped>
.ai-modal-container {
  max-width: 620px;
}

.ai-header {
  background: var(--surface-2);
}

.ai-chef-avatar {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-control);
  background: var(--brand-soft);
  color: var(--brand);
  border: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.3rem;
}

.pantry-summary-card {
  background: var(--surface-2);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
}

.pantry-pill {
  font-size: 0.75rem;
  font-weight: 500;
  padding: 4px 8px;
}

.recipe-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  transition: border-color 0.15s ease;
}

.recipe-card:hover {
  border-color: var(--brand);
}

.recipe-title {
  color: var(--ink);
}

.time-badge {
  background: var(--surface-2);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
}

.recipe-ing-pill {
  font-size: 0.75rem;
  padding: 3px 8px;
  font-weight: 500;
}

.btn-toggle-steps {
  background: transparent;
  border: none;
  color: var(--brand);
  padding: 6px 0;
  cursor: pointer;
  font-size: 0.85rem;
}

.btn-toggle-steps:hover {
  color: var(--brand-hover);
  text-decoration: underline;
}

.steps-box {
  background: var(--surface-2);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
  color: var(--ink);
  line-height: 1.6;
}

.steps-list,
.step-item-text {
  color: var(--ink);
}

.step-item-text::marker {
  color: var(--brand);
  font-weight: 700;
}

.recipe-tips-box {
  background: var(--brand-soft);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
  color: var(--ink);
}

@media (max-width: 576px) {
  .pref-chip-btn {
    font-size: 0.78rem;
    min-height: 38px;
    padding: 0.35rem 0.7rem;
  }

  .recipe-card .btn-sm {
    font-size: 0.8rem;
    min-height: 38px;
    padding: 0.35rem 0.65rem;
  }
}
</style>
