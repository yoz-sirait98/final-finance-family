<template>
  <div class="categories-page fade-in">
    <div id="tour-categories-header" class="page-header d-flex justify-content-between align-items-center">
      <div>
        <h4>{{ $t('categories.title') }}</h4>
        <p>{{ $t('categories.subtitle') }}</p>
      </div>
      <button
        id="tour-categories-add-btn"
        type="button"
        class="btn btn-primary"
        :aria-label="$t('categories.addCategory')"
        @click="openCreate"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
        <span class="d-none d-sm-inline">{{ $t('categories.addCategory') }}</span>
      </button>
    </div>

    <div v-if="loading" class="stat-card state-block">
      <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
      <span>{{ $t('common.loading') }}</span>
    </div>

    <div v-else-if="loadError" class="stat-card state-block state-error" role="alert">
      <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
      <span>{{ loadError }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="fetchData">
        {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
      </button>
    </div>

    <div v-else class="row g-4">
      <div class="col-md-6">
        <div class="table-card">
          <div class="card-header d-flex align-items-center justify-content-between">
            <h6 class="text-success fw-semibold mb-0">
              <i class="bi bi-arrow-down-left me-2" aria-hidden="true"></i>{{ $t('common.income') }}
            </h6>
            <span class="badge bg-success-subtle text-success">{{ incomeCategories.length }}</span>
          </div>
          <div v-if="incomeCategories.length === 0" class="state-block small">
            <span>{{ $t('categories.noCategories') }}</span>
          </div>
          <div v-else class="list-group list-group-flush">
            <div v-for="c in incomeCategories" :key="c.id" class="list-group-item d-flex justify-content-between align-items-center py-2 px-3">
              <div class="d-flex align-items-center gap-2">
                <span class="rounded-circle d-inline-block flex-shrink-0" :style="{ background: c.color || '#1e7a4c', width: '12px', height: '12px' }" aria-hidden="true"></span>
                <i v-if="c.icon" :class="c.icon" class="text-muted" aria-hidden="true"></i>
                <span class="fw-medium">{{ c.name }}</span>
              </div>
              <div class="d-flex gap-1">
                <button
                  type="button"
                  class="btn btn-sm btn-outline-primary"
                  :aria-label="`${$t('common.edit')} ${c.name}`"
                  @click="openEdit(c)"
                >
                  <i class="bi bi-pencil" aria-hidden="true"></i>
                </button>
                <button
                  type="button"
                  class="btn btn-sm btn-outline-danger"
                  :aria-label="`${$t('common.delete')} ${c.name}`"
                  @click="confirmDelete(c)"
                >
                  <i class="bi bi-trash" aria-hidden="true"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-md-6">
        <div class="table-card">
          <div class="card-header d-flex align-items-center justify-content-between">
            <h6 class="text-danger fw-semibold mb-0">
              <i class="bi bi-arrow-up-right me-2" aria-hidden="true"></i>{{ $t('common.expense') }}
            </h6>
            <span class="badge bg-danger-subtle text-danger">{{ expenseCategories.length }}</span>
          </div>
          <div v-if="expenseCategories.length === 0" class="state-block small">
            <span>{{ $t('categories.noCategories') }}</span>
          </div>
          <div v-else class="list-group list-group-flush">
            <div v-for="c in expenseCategories" :key="c.id" class="list-group-item d-flex justify-content-between align-items-center py-2 px-3">
              <div class="d-flex align-items-center gap-2">
                <span class="rounded-circle d-inline-block flex-shrink-0" :style="{ background: c.color || '#b23a2a', width: '12px', height: '12px' }" aria-hidden="true"></span>
                <i v-if="c.icon" :class="c.icon" class="text-muted" aria-hidden="true"></i>
                <span class="fw-medium">{{ c.name }}</span>
              </div>
              <div class="d-flex gap-1">
                <button
                  type="button"
                  class="btn btn-sm btn-outline-primary"
                  :aria-label="`${$t('common.edit')} ${c.name}`"
                  @click="openEdit(c)"
                >
                  <i class="bi bi-pencil" aria-hidden="true"></i>
                </button>
                <button
                  type="button"
                  class="btn btn-sm btn-outline-danger"
                  :aria-label="`${$t('common.delete')} ${c.name}`"
                  @click="confirmDelete(c)"
                >
                  <i class="bi bi-trash" aria-hidden="true"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ editingId ? $t('categories.editCategory') : $t('categories.addCategory') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showModal = false"></button>
        </div>
        <form @submit.prevent="save">
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger small" role="alert">{{ formError }}</div>
            <div class="mb-3">
              <label class="form-label" for="catNameInput">{{ $t('common.name') }}</label>
              <input id="catNameInput" v-model="form.name" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="catTypeSelect">{{ $t('common.type') }}</label>
              <select id="catTypeSelect" v-model="form.type" class="form-select" required>
                <option value="" disabled>- {{ $t('common.type') }} -</option>
                <option value="income">{{ $t('common.income') }}</option>
                <option value="expense">{{ $t('common.expense') }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="catColorInput">{{ $t('categories.color') }}</label>
              <input id="catColorInput" v-model="form.color" type="color" class="form-control form-control-color" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="catIconInput">{{ $t('categories.icon') }} (Bootstrap Icon class)</label>
              <input id="catIconInput" v-model="form.icon" class="form-control" placeholder="bi-basket" />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" :disabled="saving" @click="showModal = false">{{ $t('common.cancel') }}</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
              {{ $t('common.save') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Delete Confirm Modal -->
    <div v-if="showDeleteModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showDeleteModal = false">
      <div class="vue-modal" style="max-width:420px">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title text-danger">
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }} {{ $t('common.category') }}
          </h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showDeleteModal = false"></button>
        </div>
        <div class="modal-body">
          <p class="mb-0">{{ $t('common.confirmDelete') }}</p>
        </div>
        <div class="modal-footer border-0 pt-0">
          <button type="button" class="btn btn-secondary" :disabled="deleting" @click="showDeleteModal = false">{{ $t('common.cancel') }}</button>
          <button type="button" class="btn btn-danger" :disabled="deleting" @click="doDelete">
            <span v-if="deleting" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
            {{ $t('common.delete') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useTour } from '../composables/useTour';
import { categoriesTourSteps } from '../tours/categoriesTour';
import { categoryService } from '../services/categoryService';
import { useToastStore } from '../stores/toast';
import { useLocaleStore } from '../stores/locale';

const { startAutoTour, startTour } = useTour('categories');
const handleTour = () => startTour(categoriesTourSteps);

const categories = ref([]);
const loading = ref(true);
const loadError = ref('');
const editingId = ref(null);
const form = ref({ name: '', type: '', color: '#22405e', icon: '' });
const formError = ref('');
const localeStore = useLocaleStore();

const showModal = ref(false);
const showDeleteModal = ref(false);
const deletingItem = ref(null);
const toast = useToastStore();
const saving = ref(false);
const deleting = ref(false);

const incomeCategories = computed(() => categories.value.filter(c => c.type === 'income'));
const expenseCategories = computed(() => categories.value.filter(c => c.type === 'expense'));

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  try {
    const { data } = await categoryService.list();
    categories.value = data.data || [];
  } catch (e) {
    loadError.value = e.response?.data?.message || e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingId.value = null;
  form.value = { name: '', type: '', color: '#22405e', icon: '' };
  formError.value = '';
  showModal.value = true;
}

function openEdit(c) {
  editingId.value = c.id;
  form.value = { name: c.name, type: c.type, color: c.color || '#22405e', icon: c.icon || '' };
  formError.value = '';
  showModal.value = true;
}

async function save() {
  if (saving.value) return;
  saving.value = true;
  formError.value = '';
  try {
    if (editingId.value) {
      await categoryService.update(editingId.value, form.value);
      toast.success(localeStore.t('common.success'));
    } else {
      await categoryService.create(form.value);
      toast.success(localeStore.t('common.success'));
    }
    showModal.value = false;
    fetchData();
  } catch (e) {
    formError.value = e.response?.data?.message || localeStore.t('common.error');
    toast.error(formError.value);
  } finally {
    saving.value = false;
  }
}

function confirmDelete(c) {
  deletingItem.value = c;
  showDeleteModal.value = true;
}

async function doDelete() {
  if (deleting.value || !deletingItem.value) return;
  deleting.value = true;
  try {
    await categoryService.delete(deletingItem.value.id);
    toast.success(localeStore.t('common.success'));
    showDeleteModal.value = false;
    deletingItem.value = null;
    fetchData();
  } catch (e) {
    toast.error(e.response?.data?.message || localeStore.t('common.error'));
  } finally {
    deleting.value = false;
  }
}

function handleKeydown(e) {
  if (e.key !== 'Escape') return;
  if (showDeleteModal.value) showDeleteModal.value = false;
  else if (showModal.value) showModal.value = false;
}

onMounted(async () => {
  window.addEventListener('keydown', handleKeydown);
  await fetchData();
  startAutoTour(categoriesTourSteps);
  window.addEventListener('start-categories-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown);
  window.removeEventListener('start-categories-tour', handleTour);
});
</script>
