<template>
  <div class="budgets-page fade-in">
    <div id="tour-budgets-header" class="page-header d-flex justify-content-between align-items-center">
      <div>
        <h4>{{ $t('budgets.title') }}</h4>
        <p>{{ $t('budgets.subtitle') }}</p>
      </div>
      <button
        id="tour-budgets-add-btn"
        type="button"
        class="btn btn-primary"
        :aria-label="$t('budgets.addBudget')"
        @click="openCreate"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
        <span class="d-none d-sm-inline">{{ $t('budgets.addBudget') }}</span>
      </button>
    </div>

    <!-- Total budget focal bar -->
    <div v-if="!loading && !loadError && budgets.length > 0" class="stat-card stat-card-hero mb-4">
      <div class="d-flex flex-wrap align-items-end justify-content-between gap-3">
        <div>
          <div class="stat-label mb-1">{{ $t('budgets.remaining') }}</div>
          <div class="stat-value">
            <span class="ledger-total">Rp {{ Number(totalRemaining).toLocaleString('id-ID') }}</span>
          </div>
        </div>
        <div class="text-muted small">
          {{ $t('budgets.spent') }}: <strong class="text-body">Rp {{ Number(totalSpent).toLocaleString('id-ID') }}</strong>
          / Rp {{ Number(totalLimit).toLocaleString('id-ID') }}
        </div>
      </div>
    </div>

    <!-- Loading / Error / Empty states -->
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

    <div v-else-if="budgets.length === 0" class="stat-card state-block">
      <i class="bi bi-pie-chart" aria-hidden="true"></i>
      <span>{{ $t('budgets.noBudgets') }}</span>
      <button type="button" class="btn btn-sm btn-primary mt-1" @click="openCreate">
        {{ $t('budgets.addBudget') }}
      </button>
    </div>

    <div v-else id="tour-budgets-list" class="row g-3">
      <div v-for="b in budgets" :key="b.id || b.category_id" class="col-md-6 col-lg-4">
        <div class="stat-card h-100">
          <div class="d-flex justify-content-between align-items-center mb-2 gap-2">
            <h6 class="mb-0 fw-semibold text-truncate">{{ b.category?.name || 'Unknown' }}</h6>
            <div class="d-flex gap-1 flex-shrink-0">
              <button
                type="button"
                class="btn btn-sm btn-outline-primary"
                :aria-label="`${$t('common.edit')} ${b.category?.name || ''}`"
                @click="openEdit(b)"
              >
                <i class="bi bi-pencil" aria-hidden="true"></i>
              </button>
              <button
                type="button"
                class="btn btn-sm btn-outline-danger"
                :aria-label="`${$t('common.delete')} ${b.category?.name || ''}`"
                @click="confirmDelete(b)"
              >
                <i class="bi bi-trash" aria-hidden="true"></i>
              </button>
            </div>
          </div>
          <div class="d-flex justify-content-between small text-muted mb-1">
            <span>{{ $t('budgets.spent') }}: Rp {{ Number(b.spent || 0).toLocaleString('id-ID') }}</span>
            <span>{{ $t('budgets.limit') }}: Rp {{ Number(b.amount || 0).toLocaleString('id-ID') }}</span>
          </div>
          <div
            class="progress mb-2"
            role="progressbar"
            :aria-label="b.category?.name || $t('budgets.title')"
            :aria-valuenow="Math.round(b.percentage || 0)"
            aria-valuemin="0"
            aria-valuemax="100"
          >
            <div
              class="progress-bar"
              :class="b.percentage >= 80 ? 'bg-danger' : b.percentage >= 50 ? 'bg-warning' : 'bg-success'"
              :style="{ width: Math.min(100, b.percentage || 0) + '%' }"
            ></div>
          </div>
          <div class="d-flex justify-content-between small">
            <span :class="b.percentage >= 80 ? 'text-danger fw-semibold' : 'text-muted'">
              {{ $t('budgets.used', { percentage: (b.percentage || 0).toFixed(1) }) }}
            </span>
            <span class="text-muted">{{ $t('budgets.remaining') }}: Rp {{ Number(b.remaining || 0).toLocaleString('id-ID') }}</span>
          </div>
          <div v-if="b.is_over_threshold" class="alert alert-danger small mt-2 mb-0 py-1 px-2">
            <i class="bi bi-exclamation-triangle me-1" aria-hidden="true"></i>
            {{ localeStore.currentLocale === 'id' ? 'Batas anggaran terlampaui' : 'Budget limit exceeded' }}
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ editingId ? $t('budgets.editBudget') : $t('budgets.addBudget') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showModal = false"></button>
        </div>
        <form @submit.prevent="save">
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger small" role="alert">{{ formError }}</div>

            <div class="mb-3">
              <label class="form-label" for="budgetCategorySelect">{{ $t('common.category') }}</label>
              <select id="budgetCategorySelect" v-model="form.category_id" class="form-select" required>
                <option value="" disabled>- {{ $t('common.category') }} -</option>
                <option v-for="c in expenseCategories" :key="'cat-'+c.id" :value="c.id">{{ c.name }}</option>
              </select>
            </div>

            <div class="mb-3">
              <label class="form-label" for="budgetAmountInput">{{ $t('common.amount') }} (Rp)</label>
              <input id="budgetAmountInput" v-model.number="form.amount" type="number" class="form-control" min="1" required />
            </div>

            <div class="row">
              <div class="col-6 mb-3">
                <label class="form-label" for="budgetMonthSelect">{{ localeStore.currentLocale === 'id' ? 'Bulan' : 'Month' }}</label>
                <select id="budgetMonthSelect" v-model="form.month" class="form-select" required>
                  <option v-for="m in 12" :key="'m-'+m" :value="m">{{ m }}</option>
                </select>
              </div>
              <div class="col-6 mb-3">
                <label class="form-label" for="budgetYearInput">{{ localeStore.currentLocale === 'id' ? 'Tahun' : 'Year' }}</label>
                <input id="budgetYearInput" v-model.number="form.year" type="number" class="form-control" required />
              </div>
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
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }} {{ $t('budgets.title') }}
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
import { budgetsTourSteps } from '../tours/budgetsTour';
import { budgetService } from '../services/budgetService';
import { categoryService } from '../services/categoryService';
import { useToastStore } from '../stores/toast';
import { useBudgetStore } from '../stores/budgets';
import { useLocaleStore } from '../stores/locale';

const budgets = ref([]);
const loading = ref(true);
const loadError = ref('');
const expenseCategories = ref([]);
const editingId = ref(null);
const formError = ref('');
const showModal = ref(false);
const showDeleteModal = ref(false);
const deletingItem = ref(null);
const saving = ref(false);
const deleting = ref(false);

const toast = useToastStore();
const budgetStore = useBudgetStore();
const localeStore = useLocaleStore();

const totalLimit = computed(() => budgets.value.reduce((s, b) => s + Number(b.amount || 0), 0));
const totalSpent = computed(() => budgets.value.reduce((s, b) => s + Number(b.spent || 0), 0));
const totalRemaining = computed(() => totalLimit.value - totalSpent.value);

const initialFormState = () => {
  const d = new Date();
  return {
    category_id: '',
    amount: 0,
    month: d.getMonth() + 1,
    year: d.getFullYear()
  };
};

const form = ref(initialFormState());

async function fetchData() {
  const d = new Date();
  loading.value = true;
  loadError.value = '';
  try {
    const { data } = await budgetService.list({ month: d.getMonth() + 1, year: d.getFullYear() });
    budgets.value = data.data || [];
  } catch (error) {
    loadError.value = error.response?.data?.message || error.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

async function fetchCategories() {
  try {
    const { data } = await categoryService.list({ type: 'expense' });
    expenseCategories.value = data.data || [];
  } catch (error) {
    console.error('Failed to fetch categories', error);
  }
}

function openCreate() {
  editingId.value = null;
  formError.value = '';
  form.value = initialFormState();
  showModal.value = true;
}

function openEdit(b) {
  editingId.value = b.id;
  formError.value = '';
  form.value = {
    category_id: b.category_id || b.category?.id || '',
    amount: Number(b.amount) || 0,
    month: Number(b.month) || 1,
    year: Number(b.year) || new Date().getFullYear()
  };
  showModal.value = true;
}

async function save() {
  if (saving.value) return;
  saving.value = true;
  formError.value = '';

  const payload = {
    category_id: form.value.category_id,
    amount: Number(form.value.amount),
    month: Number(form.value.month),
    year: Number(form.value.year)
  };

  try {
    if (editingId.value) {
      await budgetService.update(editingId.value, payload);
      toast.success(localeStore.t('common.success'));
    } else {
      await budgetService.create(payload);
      toast.success(localeStore.t('common.success'));
    }
    showModal.value = false;
    fetchData();
    budgetStore.fetchAlerts();
  } catch (e) {
    formError.value = e.response?.data?.message || localeStore.t('common.error');
    toast.error(formError.value);
  } finally {
    saving.value = false;
  }
}

function confirmDelete(b) {
  deletingItem.value = b;
  showDeleteModal.value = true;
}

async function doDelete() {
  if (deleting.value || !deletingItem.value) return;
  deleting.value = true;
  try {
    await budgetService.delete(deletingItem.value.id);
    toast.success(localeStore.t('common.success'));
    showDeleteModal.value = false;
    deletingItem.value = null;
    fetchData();
    budgetStore.fetchAlerts();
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

const { startTour, startAutoTour } = useTour('budgets');
const handleTour = () => startTour(budgetsTourSteps);

onMounted(async () => {
  window.addEventListener('keydown', handleKeydown);
  await Promise.all([fetchCategories(), fetchData()]);
  startAutoTour(budgetsTourSteps);
  window.addEventListener('start-budgets-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown);
  window.removeEventListener('start-budgets-tour', handleTour);
});
</script>
