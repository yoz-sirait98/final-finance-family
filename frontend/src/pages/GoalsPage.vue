<template>
  <div class="goals-page fade-in">
    <div id="tour-goals-header" class="page-header d-flex justify-content-between align-items-center">
      <div>
        <h4>{{ $t('goals.title') }}</h4>
        <p>{{ $t('goals.subtitle') }}</p>
      </div>
      <button
        id="tour-goals-add-btn"
        type="button"
        class="btn btn-primary"
        :aria-label="$t('goals.addGoal')"
        @click="openCreate"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
        <span class="d-none d-sm-inline">{{ $t('goals.addGoal') }}</span>
      </button>
    </div>

    <!-- Total savings focal bar -->
    <div v-if="!loading && !loadError && goals.length > 0" class="stat-card stat-card-hero mb-4">
      <div class="d-flex flex-wrap align-items-end justify-content-between gap-3">
        <div>
          <div class="stat-label mb-1">{{ $t('goals.currentAmount') }}</div>
          <div class="stat-value">
            <span class="ledger-total">{{ formatCurrency(totalSaved) }}</span>
          </div>
        </div>
        <div class="text-muted small">
          {{ $t('goals.targetAmount') }}: <strong class="text-body">{{ formatCurrency(totalTarget) }}</strong>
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

    <div v-else-if="goals.length === 0" class="stat-card state-block">
      <i class="bi bi-trophy" aria-hidden="true"></i>
      <span>{{ $t('goals.noGoals') }}</span>
      <button type="button" class="btn btn-sm btn-primary mt-1" @click="openCreate">
        {{ $t('goals.addGoal') }}
      </button>
    </div>

    <div v-else id="tour-goals-list" class="row g-3">
      <div v-for="g in goals" :key="g.id" class="col-md-6 col-lg-4">
        <div class="stat-card h-100 d-flex flex-column justify-content-between" :class="{ 'goal-completed-card': g.progress_percentage >= 100 || g.status === 'completed' }">
          <div>
            <div class="d-flex justify-content-between align-items-start mb-2 gap-2">
              <div>
                <h6 class="fw-semibold mb-0">
                  <i v-if="g.progress_percentage >= 100 || g.status === 'completed'" class="bi bi-check-circle-fill text-success me-1" aria-hidden="true"></i>
                  {{ g.name }}
                </h6>
                <div v-if="g.account_id" class="badge bg-info-subtle text-info-emphasis border border-info-subtle mt-1 mb-1 me-1">
                  <i class="bi bi-link-45deg" aria-hidden="true"></i> {{ g.account_name }}
                </div>
                <small class="text-muted d-block">{{ g.deadline || (localeStore.currentLocale === 'id' ? 'Tanpa tenggat' : 'No deadline') }}</small>
              </div>
              <span class="badge flex-shrink-0" :class="g.status === 'active' ? 'bg-primary' : g.status === 'completed' ? 'bg-success' : g.status === 'inactive' ? 'bg-warning' : 'bg-secondary'">
                {{ $t('common.' + g.status) }}
              </span>
            </div>
            <div class="d-flex justify-content-between small text-muted mb-1">
              <span>{{ formatCurrency(g.current_amount) }}</span>
              <span>{{ formatCurrency(g.target_amount) }}</span>
            </div>
            <div
              class="progress mb-2"
              style="height:10px"
              role="progressbar"
              :aria-label="g.name"
              :aria-valuenow="Math.round(g.progress_percentage || 0)"
              aria-valuemin="0"
              aria-valuemax="100"
            >
              <div class="progress-bar bg-primary" :style="{ width: Math.min(100, g.progress_percentage || 0) + '%' }"></div>
            </div>
            <div class="small text-muted mb-3">
              {{ localeStore.currentLocale === 'id' ? g.progress_percentage + '% selesai' : g.progress_percentage + '% complete' }}
            </div>
          </div>
          <div class="d-flex gap-1 flex-wrap">
            <button v-if="g.status === 'active' && !g.account_id" type="button" class="btn btn-sm btn-primary" @click="openContribute(g)">
              <i class="bi bi-plus-circle me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Tabung' : 'Contribute' }}
            </button>
            <button
              v-if="g.status !== 'done'"
              type="button"
              class="btn btn-sm btn-outline-primary"
              :aria-label="`${$t('common.edit')} ${g.name}`"
              @click="openEdit(g)"
            >
              <i class="bi bi-pencil" aria-hidden="true"></i>
            </button>
            <button
              v-if="g.status !== 'done'"
              type="button"
              class="btn btn-sm btn-outline-danger"
              :aria-label="`${$t('common.delete')} ${g.name}`"
              :disabled="g.status !== 'inactive'"
              @click="confirmDelete(g)"
            >
              <i class="bi bi-trash" aria-hidden="true"></i>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ editingId ? $t('goals.editGoal') : $t('goals.addGoal') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showModal = false"></button>
        </div>
        <form @submit.prevent="save">
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger small" role="alert">{{ formError }}</div>
            <div class="mb-3">
              <label class="form-label" for="goalNameInput">{{ $t('common.name') }}</label>
              <input id="goalNameInput" v-model="form.name" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="goalTargetInput">{{ $t('goals.targetAmount') }} (Rp)</label>
              <input id="goalTargetInput" v-model.number="form.target_amount" type="number" class="form-control" min="1" required />
            </div>
            <div class="mb-3" v-if="editingId">
              <label class="form-label" for="goalCurrentInput">{{ $t('goals.currentAmount') }}</label>
              <input id="goalCurrentInput" type="text" class="form-control" :value="formatCurrency(editingGoal?.current_amount || 0)" disabled readonly />
            </div>
            <div class="mb-3">
              <label class="form-label" for="goalAccountSelect">{{ $t('goals.linkedAccount') }}</label>
              <select id="goalAccountSelect" v-model="form.account_id" class="form-select">
                <option value="">-- {{ localeStore.currentLocale === 'id' ? 'Tanpa Akun Terhubung' : 'No Account Linked' }} --</option>
                <option v-for="a in accounts" :key="a.id" :value="a.id">{{ a.name }}</option>
              </select>
              <div class="form-text small">{{ $t('goals.linkedAccountInfo') }}</div>
            </div>
            <div class="mb-3">
              <label class="form-label" for="goalDeadlineInput">{{ $t('goals.deadline') }}</label>
              <input id="goalDeadlineInput" v-model="form.deadline" type="date" class="form-control" />
            </div>
            <div class="mb-3" v-if="editingId">
              <label class="form-label" for="goalStatusSelect">{{ $t('common.status') }}</label>
              <select id="goalStatusSelect" v-model="form.status" class="form-select">
                <option value="active">{{ $t('common.active') }}</option>
                <option value="completed" :disabled="editingGoal && editingGoal.current_amount < form.target_amount">{{ $t('common.completed') }}</option>
                <option value="inactive">{{ $t('common.inactive') }}</option>
              </select>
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

    <!-- Contribute Modal -->
    <div v-if="showContributeModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showContributeModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">
            {{ localeStore.currentLocale === 'id' ? 'Tabung untuk' : 'Contribute to' }} {{ contributingGoal?.name }}
          </h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showContributeModal = false"></button>
        </div>
        <form @submit.prevent="doContribute">
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label" for="contribAmountInput">{{ $t('common.amount') }} (Rp)</label>
              <input id="contribAmountInput" v-model.number="contributeForm.amount" type="number" class="form-control" min="1" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="contribNoteInput">{{ localeStore.currentLocale === 'id' ? 'Catatan' : 'Note' }}</label>
              <input id="contribNoteInput" v-model="contributeForm.note" class="form-control" />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" :disabled="saving" @click="showContributeModal = false">{{ $t('common.cancel') }}</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
              {{ localeStore.currentLocale === 'id' ? 'Tabung' : 'Contribute' }}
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
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }} {{ $t('goals.title') }}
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

    <!-- Warning Modal for Goals with Transactions -->
    <div v-if="showWarningModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showWarningModal = false">
      <div class="vue-modal" style="max-width:420px">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title text-warning">
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Tidak Dapat Menghapus' : 'Cannot Delete' }}
          </h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showWarningModal = false"></button>
        </div>
        <div class="modal-body">
          <p class="mb-0">{{ localeStore.currentLocale === 'id' ? 'Anda tidak dapat menghapus target menabung ini karena masih memiliki transaksi pengeluaran (Kantong Proyek). Harap hapus semua transaksi yang terkait dengan target ini di halaman Transaksi terlebih dahulu.' : 'You cannot delete this saving goal because it has logged expense transactions (Project Pockets). Please delete all related transactions in the Transactions page first.' }}</p>
        </div>
        <div class="modal-footer border-0 pt-0">
          <button type="button" class="btn btn-primary" @click="showWarningModal = false">{{ $t('common.close') }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useTour } from '../composables/useTour';
import { goalsTourSteps } from '../tours/goalsTour';
import { formatCurrency } from '../utils/format';
import { goalService } from '../services/goalService';
import { accountService } from '../services/accountService';
import { useToastStore } from '../stores/toast';
import { useLocaleStore } from '../stores/locale';

const goals = ref([]);
const accounts = ref([]);
const loading = ref(true);
const loadError = ref('');
const editingId = ref(null);
const editingGoal = ref(null);
const form = ref({ name: '', target_amount: 0, deadline: '', status: 'active' });
const formError = ref('');
const localeStore = useLocaleStore();

const showModal = ref(false);
const showContributeModal = ref(false);
const showDeleteModal = ref(false);
const showWarningModal = ref(false);

const contributingGoal = ref(null);
const contributeForm = ref({ amount: 0, note: '' });
const deletingItem = ref(null);
const toast = useToastStore();

const saving = ref(false);
const deleting = ref(false);

const totalSaved = computed(() => goals.value.reduce((s, g) => s + Number(g.current_amount || 0), 0));
const totalTarget = computed(() => goals.value.reduce((s, g) => s + Number(g.target_amount || 0), 0));

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  try {
    const [goalsRes, accRes] = await Promise.all([
      goalService.list(),
      accountService.list().catch(() => ({ data: { data: [] } }))
    ]);
    goals.value = goalsRes.data.data || [];
    accounts.value = accRes.data.data || [];
  } catch (e) {
    loadError.value = e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingId.value = null;
  editingGoal.value = null;
  form.value = { name: '', target_amount: 0, deadline: '', account_id: '', status: 'active' };
  formError.value = '';
  showModal.value = true;
}

function openEdit(g) {
  editingId.value = g.id;
  editingGoal.value = g;
  form.value = { name: g.name, target_amount: g.target_amount, deadline: g.deadline_raw || '', account_id: g.account_id || '', status: g.status || 'active' };
  formError.value = '';
  showModal.value = true;
}

function openContribute(g) {
  contributingGoal.value = g;
  contributeForm.value = { amount: 0, note: '' };
  showContributeModal.value = true;
}

async function save() {
  if (saving.value) return;
  formError.value = '';
  saving.value = true;

  if (form.value.status === 'completed' && editingGoal.value && editingGoal.value.current_amount < form.value.target_amount) {
    formError.value = localeStore.t('goals.completedManuallyError');
    saving.value = false;
    return;
  }

  try {
    const payload = {
      name: form.value.name,
      target_amount: form.value.target_amount,
      deadline: form.value.deadline || null,
      account_id: form.value.account_id || null,
      status: form.value.status,
    };
    if (editingId.value) {
      await goalService.update(editingId.value, payload);
      toast.success(localeStore.t('common.success'));
    } else {
      await goalService.create(payload);
      toast.success(localeStore.t('common.success'));
    }
    showModal.value = false;
    fetchData();
  } catch (e) {
    formError.value = e.message || localeStore.t('common.error');
    toast.error(formError.value);
  } finally {
    saving.value = false;
  }
}

async function doContribute() {
  if (saving.value) return;
  saving.value = true;
  try {
    await goalService.contribute(contributingGoal.value.id, contributeForm.value);
    toast.success(localeStore.t('common.success'));
    showContributeModal.value = false;
    fetchData();
  } catch (e) {
    toast.error(e.message || localeStore.t('common.error'));
  } finally {
    saving.value = false;
  }
}

async function confirmDelete(g) {
  deletingItem.value = g;
  try {
    const hasTx = await goalService.checkHasTransactions(g.id);
    if (hasTx) {
      showWarningModal.value = true;
      return;
    }
    showDeleteModal.value = true;
  } catch (e) {
    toast.error(e.message || localeStore.t('common.error'));
  }
}

async function doDelete() {
  if (deleting.value || !deletingItem.value) return;
  deleting.value = true;
  try {
    await goalService.delete(deletingItem.value.id);
    toast.success(localeStore.t('common.success'));
    showDeleteModal.value = false;
    deletingItem.value = null;
    fetchData();
  } catch (e) {
    toast.error(e.message || localeStore.t('common.error'));
  } finally {
    deleting.value = false;
  }
}

function handleKeydown(e) {
  if (e.key !== 'Escape') return;
  if (showWarningModal.value) showWarningModal.value = false;
  else if (showDeleteModal.value) showDeleteModal.value = false;
  else if (showContributeModal.value) showContributeModal.value = false;
  else if (showModal.value) showModal.value = false;
}

const { startTour, startAutoTour } = useTour('goals');
const handleTour = () => startTour(goalsTourSteps);

onMounted(async () => {
  window.addEventListener('keydown', handleKeydown);
  await fetchData();
  startAutoTour(goalsTourSteps);
  window.addEventListener('start-goals-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown);
  window.removeEventListener('start-goals-tour', handleTour);
});
</script>
