<template>
  <div class="accounts-page fade-in">
    <div id="tour-accounts-header" class="page-header d-flex justify-content-between align-items-center">
      <div>
        <h4>{{ $t('accounts.title') }}</h4>
        <p>{{ $t('accounts.subtitle') }}</p>
      </div>
      <button
        id="tour-accounts-add-btn"
        type="button"
        class="btn btn-primary"
        :aria-label="$t('accounts.addAccount')"
        @click="openCreate"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
        <span class="d-none d-sm-inline">{{ $t('accounts.addAccount') }}</span>
      </button>
    </div>

    <!-- Combined balance focal summary -->
    <div v-if="!loading && !loadError && accounts.length > 0" class="stat-card stat-card-hero mb-4">
      <div class="stat-label mb-1">{{ $t('dashboard.totalBalance') }} ({{ accounts.length }})</div>
      <div class="stat-value">
        <span class="ledger-total">{{ formatCurrency(totalBalance) }}</span>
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

    <div v-else-if="accounts.length === 0" class="stat-card state-block">
      <i class="bi bi-bank" aria-hidden="true"></i>
      <span>{{ localeStore.currentLocale === 'id' ? 'Belum ada akun atau dompet tercatat.' : 'No accounts or wallets recorded yet.' }}</span>
      <button type="button" class="btn btn-sm btn-primary mt-1" @click="openCreate">
        {{ $t('accounts.addAccount') }}
      </button>
    </div>

    <div v-else id="tour-accounts-list" class="row g-3">
      <div v-for="acc in accounts" :key="acc.id" class="col-md-6 col-lg-4">
        <div class="stat-card h-100 d-flex flex-column justify-content-between">
          <div>
            <div class="d-flex align-items-center gap-2 mb-3">
              <div class="stat-icon" style="background: var(--brand-soft); color: var(--brand);" aria-hidden="true">
                <i :class="acc.icon || 'bi bi-bank'"></i>
              </div>
              <div>
                <h6 class="mb-0 fw-semibold">{{ acc.name }}</h6>
                <small class="text-muted">
                  {{ $t('accounts.type.' + (acc.type === 'ewallet' ? 'e_wallet' : acc.type)) }}
                </small>
              </div>
            </div>
            <div class="stat-value mb-2" :title="formatCurrency(acc.balance)">{{ formatCurrency(acc.balance) }}</div>
            <div v-if="acc.initial_balance" class="small text-muted mb-3">
              {{ $t('accounts.balancePlaceholder') }}: {{ formatCurrency(acc.initial_balance) }}
            </div>
          </div>
          <div class="d-flex gap-2">
            <button
              type="button"
              class="btn btn-sm btn-outline-primary"
              :aria-label="`${$t('common.edit')} ${acc.name}`"
              @click="openEdit(acc)"
            >
              <i class="bi bi-pencil" aria-hidden="true"></i>
              <span>{{ $t('common.edit') }}</span>
            </button>
            <button
              type="button"
              class="btn btn-sm btn-outline-danger"
              :aria-label="`${$t('common.delete')} ${acc.name}`"
              @click="confirmDelete(acc)"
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
          <h5 class="modal-title">{{ editingId ? $t('accounts.editAccount') : $t('accounts.addAccount') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showModal = false"></button>
        </div>
        <form @submit.prevent="save">
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger small" role="alert">{{ formError }}</div>
            <div class="mb-3">
              <label class="form-label" for="accNameInput">{{ $t('common.name') }}</label>
              <input id="accNameInput" v-model="form.name" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="accTypeSelect">{{ $t('common.type') }}</label>
              <select id="accTypeSelect" v-model="form.type" class="form-select" required>
                <option value="" disabled>- {{ $t('common.type') }} -</option>
                <option value="bank">{{ $t('accounts.type.bank') }}</option>
                <option value="cash">{{ $t('accounts.type.cash') }}</option>
                <option value="ewallet">{{ $t('accounts.type.e_wallet') }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="accBalanceInput">{{ $t('accounts.balancePlaceholder') }} (Rp)</label>
              <input id="accBalanceInput" v-model.number="form.initial_balance" type="number" class="form-control" min="0" />
              <div v-if="editingId" class="form-text">
                {{ localeStore.currentLocale === 'id' ? 'Mengubah ini akan menghitung ulang saldo saat ini.' : 'Changing this will recalculate the current balance.' }}
              </div>
            </div>
            <div class="mb-3">
              <label class="form-label" for="accIconInput">Icon (Bootstrap Icon class)</label>
              <input id="accIconInput" v-model="form.icon" class="form-control" placeholder="bi-bank" />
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
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }} {{ $t('common.account') }}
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
import { accountsTourSteps } from '../tours/accountsTour';
import { formatCurrency } from '../utils/format';
import { accountService } from '../services/accountService';
import { useToastStore } from '../stores/toast';
import { useLocaleStore } from '../stores/locale';

const accounts = ref([]);
const loading = ref(true);
const loadError = ref('');
const editingId = ref(null);
const form = ref({ name: '', type: '', initial_balance: 0, icon: 'bi-bank' });
const formError = ref('');
let originalInitialBalance = 0;
let originalBalance = 0;
const localeStore = useLocaleStore();

const showModal = ref(false);
const showDeleteModal = ref(false);
const deletingItem = ref(null);
const toast = useToastStore();
const saving = ref(false);
const deleting = ref(false);

const totalBalance = computed(() => accounts.value.reduce((sum, a) => sum + Number(a.balance || 0), 0));

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  try {
    const { data } = await accountService.list();
    accounts.value = data.data || [];
  } catch (e) {
    loadError.value = e.response?.data?.message || e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingId.value = null;
  form.value = { name: '', type: '', initial_balance: 0, icon: 'bi-bank' };
  formError.value = '';
  showModal.value = true;
}

function openEdit(a) {
  editingId.value = a.id;
  form.value = { name: a.name, type: a.type, icon: a.icon || '', initial_balance: a.initial_balance ?? 0 };
  originalInitialBalance = a.initial_balance ?? 0;
  originalBalance = a.balance ?? 0;
  formError.value = '';
  showModal.value = true;
}

async function save() {
  if (saving.value) return;
  saving.value = true;
  formError.value = '';
  try {
    const payload = { ...form.value };
    payload.initial_balance = payload.initial_balance || 0;

    if (editingId.value) {
      if (payload.initial_balance !== originalInitialBalance) {
        payload.balance = originalBalance + (payload.initial_balance - originalInitialBalance);
      }
      await accountService.update(editingId.value, payload);
      toast.success(localeStore.t('common.success'));
    } else {
      payload.balance = payload.initial_balance;
      await accountService.create(payload);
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

function confirmDelete(a) {
  deletingItem.value = a;
  showDeleteModal.value = true;
}

async function doDelete() {
  if (deleting.value || !deletingItem.value) return;
  deleting.value = true;
  try {
    await accountService.delete(deletingItem.value.id);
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

const { startTour, startAutoTour } = useTour('accounts');
const handleTour = () => startTour(accountsTourSteps);

onMounted(async () => {
  window.addEventListener('keydown', handleKeydown);
  await fetchData();
  startAutoTour(accountsTourSteps);
  window.addEventListener('start-accounts-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown);
  window.removeEventListener('start-accounts-tour', handleTour);
});
</script>
