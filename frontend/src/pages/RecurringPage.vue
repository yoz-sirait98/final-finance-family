<template>
  <div class="recurring-page fade-in">
    <div id="tour-recurring-header" class="page-header d-flex justify-content-between align-items-center">
      <div>
        <h4>{{ $t('recurring.title') }}</h4>
        <p>{{ $t('recurring.subtitle') }}</p>
      </div>
      <button
        id="tour-recurring-add-btn"
        type="button"
        class="btn btn-primary"
        :aria-label="$t('recurring.addRecurring')"
        @click="openCreate"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
        <span class="d-none d-sm-inline">{{ $t('recurring.addRecurring') }}</span>
      </button>
    </div>

    <!-- Desktop focal total -->
    <div v-if="!loading && !loadError && items.length > 0" class="stat-card stat-card-hero mb-4 d-none d-md-block">
      <div class="d-flex flex-wrap align-items-end justify-content-between gap-3">
        <div>
          <div class="stat-label mb-1">{{ localeStore.currentLocale === 'id' ? 'Estimasi Komitmen Bulanan' : 'Estimated Monthly Commitment' }}</div>
          <div class="stat-value">
            <span class="ledger-total">{{ formatCurrency(mobileKpi.totalMonthly) }}</span>
          </div>
        </div>
        <div class="text-muted small">
          {{ mobileKpi.activeCount }} {{ localeStore.currentLocale === 'id' ? 'tagihan aktif' : 'active bills' }}
          <span v-if="mobileKpi.dueSoonCount > 0" class="text-warning fw-semibold ms-2">
            &middot; {{ mobileKpi.dueSoonCount }} {{ localeStore.currentLocale === 'id' ? 'segera jatuh tempo' : 'due soon' }}
          </span>
        </div>
      </div>
    </div>

    <!-- Error state -->
    <div v-if="loadError" class="stat-card state-block state-error mb-3" role="alert">
      <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
      <span>{{ loadError }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="fetchData">
        {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
      </button>
    </div>

    <!-- ===== DESKTOP VIEW TABLE (d-none d-md-block) ===== -->
    <div v-if="!loadError" id="tour-recurring-list" class="table-card d-none d-md-block">
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead>
            <tr>
              <th>{{ $t('common.description') }}</th>
              <th>{{ $t('common.amount') }}</th>
              <th>{{ $t('recurring.interval') }}</th>
              <th>{{ $t('recurring.nextDue') }}</th>
              <th>{{ $t('common.status') }}</th>
              <th>{{ $t('common.actions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="6" class="text-center py-4">
                <span class="spinner-border spinner-border-sm text-primary me-2" aria-hidden="true"></span>{{ $t('common.loading') }}
              </td>
            </tr>
            <tr v-else-if="!items.length">
              <td colspan="6" class="text-center py-4 text-muted">
                {{ localeStore.currentLocale === 'id' ? 'Tidak ada transaksi berulang' : 'No recurring transactions' }}
              </td>
            </tr>
            <template v-else>
              <tr v-for="r in items" :key="r.id">
                <td>{{ r.description || r.category?.name || '-' }}</td>
                <td class="fw-semibold">{{ formatCurrency(r.amount) }}</td>
                <td><span class="badge badge-recurring">{{ $t('recurring.intervals.' + r.frequency) }}</span></td>
                <td>{{ r.next_due_date }}</td>
                <td>
                  <span class="badge" :class="r.is_active ? 'bg-success' : 'bg-secondary'">
                    {{ r.is_active ? $t('common.active') : $t('common.inactive') }}
                  </span>
                </td>
                <td>
                  <div class="d-flex gap-1">
                    <button
                      type="button"
                      class="btn btn-sm btn-outline-primary"
                      :aria-label="`${$t('common.edit')} ${r.description || ''}`"
                      @click="openEdit(r)"
                    >
                      <i class="bi bi-pencil" aria-hidden="true"></i>
                    </button>
                    <button
                      type="button"
                      class="btn btn-sm btn-outline-warning"
                      :aria-label="`${r.is_active ? 'Pause' : 'Resume'} ${r.description || ''}`"
                      @click="toggleActive(r)"
                    >
                      <i class="bi" :class="r.is_active ? 'bi-toggle-on' : 'bi-toggle-off'" aria-hidden="true"></i>
                    </button>
                    <button
                      type="button"
                      class="btn btn-sm btn-outline-danger"
                      :aria-label="`${$t('common.delete')} ${r.description || ''}`"
                      @click="confirmDelete(r)"
                    >
                      <i class="bi bi-trash" aria-hidden="true"></i>
                    </button>
                  </div>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ===== MOBILE VIEW CONTAINER (d-md-none) ===== -->
    <div v-if="!loadError" class="mobile-recurring-container d-md-none mb-3">
      <!-- Mobile KPI Summary Banner -->
      <div class="mobile-recurring-kpi mb-3">
        <div class="row g-2 text-center">
          <div class="col-4 border-end">
            <div class="kpi-label text-muted small">
              {{ localeStore.currentLocale === 'id' ? 'Komitmen/bln' : 'Monthly' }}
            </div>
            <div class="kpi-val fw-bold text-primary">
              <span class="ledger-total">{{ formatCurrency(mobileKpi.totalMonthly) }}</span>
            </div>
          </div>
          <div class="col-4 border-end">
            <div class="kpi-label text-muted small">
              {{ localeStore.currentLocale === 'id' ? 'Aktif' : 'Active' }}
            </div>
            <div class="kpi-val fw-bold text-success">
              {{ mobileKpi.activeCount }}
            </div>
          </div>
          <div class="col-4">
            <div class="kpi-label text-muted small">
              {{ localeStore.currentLocale === 'id' ? 'Jatuh Tempo' : 'Due Soon' }}
            </div>
            <div class="kpi-val fw-bold" :class="mobileKpi.dueSoonCount > 0 ? 'text-warning' : 'text-muted'">
              {{ mobileKpi.dueSoonCount }}
            </div>
          </div>
        </div>
      </div>

      <!-- Mobile Toolbar: Search & Filter Chips -->
      <div class="mobile-toolbar mb-3">
        <div class="input-group mb-2">
          <span class="input-group-text" aria-hidden="true"><i class="bi bi-search"></i></span>
          <label for="mobileRecurringSearch" class="visually-hidden">Search recurring bills</label>
          <input
            id="mobileRecurringSearch"
            v-model="mobileSearch"
            type="search"
            class="form-control"
            :placeholder="localeStore.currentLocale === 'id' ? 'Cari tagihan, kategori, anggota...' : 'Search bills, categories...'"
          />
          <button
            v-if="mobileSearch"
            type="button"
            class="btn btn-outline-secondary"
            :aria-label="localeStore.currentLocale === 'id' ? 'Hapus pencarian' : 'Clear search'"
            @click="mobileSearch = ''"
          >
            <i class="bi bi-x-lg" aria-hidden="true"></i>
          </button>
        </div>

        <!-- Frequency Filter Chips -->
        <div class="d-flex align-items-center gap-1 overflow-auto py-1 mb-1">
          <span class="small text-muted me-1 fw-semibold ms-1">Interval:</span>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileFreqFilter === 'all' ? 'btn-primary' : 'btn-outline-secondary'"
            @click="mobileFreqFilter = 'all'"
          >
            {{ localeStore.currentLocale === 'id' ? 'Semua' : 'All' }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileFreqFilter === 'monthly' ? 'btn-primary' : 'btn-outline-secondary'"
            @click="mobileFreqFilter = 'monthly'"
          >
            {{ $t('recurring.intervals.monthly') }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileFreqFilter === 'weekly' ? 'btn-primary' : 'btn-outline-secondary'"
            @click="mobileFreqFilter = 'weekly'"
          >
            {{ $t('recurring.intervals.weekly') }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileFreqFilter === 'yearly' ? 'btn-primary' : 'btn-outline-secondary'"
            @click="mobileFreqFilter = 'yearly'"
          >
            {{ $t('recurring.intervals.yearly') }}
          </button>
        </div>

        <!-- Status Filter Chips -->
        <div class="d-flex align-items-center gap-1 overflow-auto py-1">
          <span class="small text-muted me-1 fw-semibold ms-1">Status:</span>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'all' ? 'btn-secondary' : 'btn-outline-secondary'"
            @click="mobileStatusFilter = 'all'"
          >
            {{ localeStore.currentLocale === 'id' ? 'Semua' : 'All' }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'active' ? 'btn-success' : 'btn-outline-success'"
            @click="mobileStatusFilter = 'active'"
          >
            {{ $t('common.active') }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'due' ? 'btn-warning' : 'btn-outline-warning'"
            @click="mobileStatusFilter = 'due'"
          >
            {{ localeStore.currentLocale === 'id' ? 'Segera Jatuh Tempo' : 'Near Due' }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'inactive' ? 'btn-danger' : 'btn-outline-danger'"
            @click="mobileStatusFilter = 'inactive'"
          >
            {{ $t('common.inactive') }}
          </button>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="stat-card state-block">
        <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
        <span>{{ $t('common.loading') }}</span>
      </div>

      <!-- Empty State -->
      <div v-else-if="!filteredMobileItems.length" class="table-card state-block py-5">
        <i class="bi bi-arrow-repeat" aria-hidden="true"></i>
        <span>{{ localeStore.currentLocale === 'id' ? 'Tidak ada transaksi berulang' : 'No recurring transactions' }}</span>
      </div>

      <!-- Mobile Recurring Cards List -->
      <div v-else class="mobile-card-feed">
        <div
          v-for="r in filteredMobileItems"
          :key="r.id"
          class="mobile-recurring-card"
          :class="{ 'inactive-item': !r.is_active }"
        >
          <div class="d-flex align-items-start gap-3">
            <div class="recurring-icon-avatar" :class="'freq-' + r.frequency" aria-hidden="true">
              <i class="bi bi-arrow-repeat"></i>
            </div>

            <div class="flex-grow-1 min-w-0">
              <div class="d-flex justify-content-between align-items-center mb-1 gap-2">
                <button
                  type="button"
                  class="btn btn-link p-0 text-start text-decoration-none fw-semibold text-truncate text-body"
                  :aria-expanded="expandedCardId === r.id"
                  @click="toggleCardDrawer(r.id)"
                >
                  {{ r.description || r.category?.name || '-' }}
                </button>
                <div class="form-check form-switch m-0">
                  <input
                    class="form-check-input ms-0"
                    type="checkbox"
                    role="switch"
                    :checked="r.is_active"
                    :aria-label="`${r.is_active ? 'Deactivate' : 'Activate'} ${r.description || ''}`"
                    @change="toggleActive(r)"
                  />
                </div>
              </div>

              <div class="d-flex justify-content-between align-items-center mb-2">
                <span class="fw-bold text-primary">
                  {{ formatCurrency(r.amount) }}
                </span>
                <span class="due-badge" :class="getDueUrgency(r).class">
                  <i :class="'bi ' + getDueUrgency(r).icon" aria-hidden="true"></i>
                  {{ getDueUrgency(r).text }}
                </span>
              </div>

              <div class="d-flex flex-wrap gap-1 align-items-center">
                <span class="badge badge-recurring small">
                  {{ $t('recurring.intervals.' + r.frequency) }}
                </span>
                <span v-if="r.account_id" class="badge bg-secondary-subtle text-secondary small">
                  <i class="bi bi-wallet2 me-1" aria-hidden="true"></i>{{ getAccountName(r.account_id) }}
                </span>
                <span v-if="r.member_id" class="badge bg-secondary-subtle text-secondary small">
                  <i class="bi bi-person me-1" aria-hidden="true"></i>{{ getMemberName(r.member_id) }}
                </span>
              </div>

              <div v-if="expandedCardId === r.id" class="card-action-drawer d-flex justify-content-end gap-2">
                <button type="button" class="btn btn-sm btn-outline-primary" @click="openEdit(r)">
                  <i class="bi bi-pencil me-1" aria-hidden="true"></i>{{ $t('common.edit') }}
                </button>
                <button type="button" class="btn btn-sm btn-outline-danger" @click="confirmDelete(r)">
                  <i class="bi bi-trash me-1" aria-hidden="true"></i>{{ $t('common.delete') }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Mobile Floating Action Button -->
      <button
        type="button"
        class="mobile-fab-btn d-md-none"
        :aria-label="$t('recurring.addRecurring')"
        :title="$t('recurring.addRecurring')"
        @click="openCreate"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
      </button>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ editingId ? $t('recurring.editRecurring') : $t('recurring.addRecurring') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showModal = false"></button>
        </div>
        <form @submit.prevent="save">
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger small" role="alert">{{ formError }}</div>
            <div class="mb-3">
              <label class="form-label" for="recMember">{{ $t('common.member') }}</label>
              <select id="recMember" name="member_id" v-model="form.member_id" class="form-select">
                <option value="" disabled>- {{ $t('common.member') }} -</option>
                <template v-for="m in members" :key="m.id">
                  <option v-if="m.is_active || m.id === form.member_id" :value="m.id">{{ m.name }}{{ !m.is_active ? ' (' + $t('common.inactive') + ')' : '' }}</option>
                </template>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="recAccount">{{ $t('common.account') }}</label>
              <select id="recAccount" name="account_id" v-model="form.account_id" class="form-select">
                <option value="" disabled>- {{ $t('common.account') }} -</option>
                <option v-for="a in accounts" :key="a.id" :value="a.id">{{ a.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="recCategory">{{ $t('common.category') }}</label>
              <select id="recCategory" name="category_id" v-model="form.category_id" class="form-select">
                <option value="" disabled>- {{ $t('common.category') }} -</option>
                <option v-for="c in groupedCategories.expense" :key="c.id" :value="c.id">{{ c.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="recAmount">{{ $t('common.amount') }} (Rp)</label>
              <input id="recAmount" name="amount" v-model.number="form.amount" type="number" class="form-control" min="1" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="recDesc">{{ $t('common.description') }}</label>
              <input id="recDesc" name="description" v-model="form.description" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="recFreq">{{ $t('recurring.interval') }}</label>
              <select id="recFreq" name="frequency" v-model="form.frequency" class="form-select" required>
                <option value="" disabled>- {{ $t('recurring.interval') }} -</option>
                <option value="weekly">{{ $t('recurring.intervals.weekly') }}</option>
                <option value="monthly">{{ $t('recurring.intervals.monthly') }}</option>
                <option value="yearly">{{ $t('recurring.intervals.yearly') }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="recNextDate">{{ $t('recurring.nextDue') }}</label>
              <input id="recNextDate" name="next_due_date" v-model="form.next_due_date" type="date" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="recEndDate">
                {{ localeStore.currentLocale === 'id' ? 'Tanggal Berakhir (opsional)' : 'End Date (optional)' }}
              </label>
              <input id="recEndDate" name="end_date" v-model="form.end_date" type="date" class="form-control" />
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
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }} {{ $t('recurring.title') }}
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
import { recurringTourSteps } from '../tours/recurringTour';
import { formatCurrency } from '../utils/format';
import { recurringService } from '../services/recurringService';
import { memberService } from '../services/memberService';
import { accountService } from '../services/accountService';
import { categoryService } from '../services/categoryService';
import { useToastStore } from '../stores/toast';
import { useLocaleStore } from '../stores/locale';

const items = ref([]);
const members = ref([]);
const accounts = ref([]);
const categories = ref([]);
const localeStore = useLocaleStore();

const mobileSearch = ref('');
const mobileFreqFilter = ref('all');
const mobileStatusFilter = ref('all');
const expandedCardId = ref(null);

function toggleCardDrawer(id) {
  expandedCardId.value = expandedCardId.value === id ? null : id;
}

function getAccountName(accountId) {
  if (!accountId) return '-';
  const acc = accounts.value.find(a => a.id === accountId);
  return acc ? acc.name : '-';
}

function getMemberName(memberId) {
  if (!memberId) return '-';
  const mem = members.value.find(m => m.id === memberId);
  return mem ? mem.name : '-';
}

function getDueUrgency(r) {
  const dateStr = r.next_due_date_raw || r.next_due_date;
  if (!dateStr) {
    return { text: r.next_due_date || '-', class: 'due-badge-normal', icon: 'bi-calendar3' };
  }

  const today = new Date();
  today.setHours(0, 0, 0, 0);

  const due = new Date(dateStr);
  due.setHours(0, 0, 0, 0);

  const diffTime = due.getTime() - today.getTime();
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  const isId = localeStore.currentLocale === 'id';

  if (diffDays < 0) {
    return { text: isId ? 'Lewat Jatuh Tempo' : 'Overdue', class: 'due-badge-overdue', icon: 'bi-exclamation-triangle' };
  } else if (diffDays === 0) {
    return { text: isId ? 'Hari Ini' : 'Due Today', class: 'due-badge-today', icon: 'bi-exclamation-circle' };
  } else if (diffDays <= 7) {
    return { text: isId ? `H-${diffDays}` : `In ${diffDays}d`, class: 'due-badge-soon', icon: 'bi-clock-history' };
  } else {
    return { text: r.next_due_date || `${diffDays}d`, class: 'due-badge-normal', icon: 'bi-calendar3' };
  }
}

const mobileKpi = computed(() => {
  let totalMonthly = 0;
  let activeCount = 0;
  let dueSoonCount = 0;

  items.value.forEach(r => {
    if (r.is_active) {
      activeCount++;

      const amt = Number(r.amount) || 0;
      if (r.frequency === 'weekly') {
        totalMonthly += amt * 4.33;
      } else if (r.frequency === 'yearly') {
        totalMonthly += amt / 12;
      } else {
        totalMonthly += amt;
      }

      const urgency = getDueUrgency(r);
      if (urgency.class === 'due-badge-overdue' || urgency.class === 'due-badge-today' || urgency.class === 'due-badge-soon') {
        dueSoonCount++;
      }
    }
  });

  return { totalMonthly: Math.round(totalMonthly), activeCount, dueSoonCount };
});

const filteredMobileItems = computed(() => {
  return items.value.filter(r => {
    if (mobileFreqFilter.value !== 'all' && r.frequency !== mobileFreqFilter.value) {
      return false;
    }

    if (mobileStatusFilter.value === 'active' && !r.is_active) return false;
    if (mobileStatusFilter.value === 'inactive' && r.is_active) return false;
    if (mobileStatusFilter.value === 'due') {
      if (!r.is_active) return false;
      const urgency = getDueUrgency(r);
      if (urgency.class === 'due-badge-normal') return false;
    }

    if (mobileSearch.value.trim()) {
      const q = mobileSearch.value.toLowerCase().trim();
      const desc = (r.description || '').toLowerCase();
      const catName = (r.category?.name || '').toLowerCase();
      const accName = getAccountName(r.account_id).toLowerCase();
      const memName = getMemberName(r.member_id).toLowerCase();

      return desc.includes(q) || catName.includes(q) || accName.includes(q) || memName.includes(q);
    }

    return true;
  });
});

const groupedCategories = computed(() => {
  const groups = { income: [], expense: [] };
  categories.value.forEach(c => {
    if (groups[c.type]) groups[c.type].push(c);
  });
  return groups;
});

const loading = ref(true);
const loadError = ref('');
const editingId = ref(null);
const form = ref({ type: '', member_id: '', account_id: '', category_id: '', amount: '', description: '', frequency: '', next_due_date: '', end_date: '' });
const formError = ref('');

const showModal = ref(false);
const showDeleteModal = ref(false);
const deletingItem = ref(null);
const saving = ref(false);
const deleting = ref(false);
const updatingId = ref(null);
const toast = useToastStore();

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  try {
    const { data } = await recurringService.list();
    items.value = data.data || [];
  } catch (e) {
    loadError.value = e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingId.value = null;
  form.value = { type: 'expense', member_id: '', account_id: '', category_id: '', amount: '', description: '', frequency: '', next_due_date: '', end_date: '' };
  formError.value = '';
  showModal.value = true;
}

function openEdit(r) {
  editingId.value = r.id;
  form.value = { type: 'expense', member_id: r.member_id || '', account_id: r.account_id || '', category_id: r.category_id || '', amount: r.amount, description: r.description || '', frequency: r.frequency, next_due_date: r.next_due_date_raw, end_date: r.end_date || '' };
  formError.value = '';
  showModal.value = true;
}

async function save() {
  if (saving.value) return;
  saving.value = true;
  formError.value = '';
  try {
    const payload = { ...form.value };
    if (!payload.end_date) {
      payload.end_date = null;
    }

    if (editingId.value) {
      await recurringService.update(editingId.value, payload);
      toast.success(localeStore.t('common.success'));
    } else {
      await recurringService.create(payload);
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

async function toggleActive(r) {
  if (updatingId.value === r.id) return;
  updatingId.value = r.id;
  try {
    await recurringService.update(r.id, { is_active: !r.is_active });
    toast.success(localeStore.t('common.success'));
    fetchData();
  } catch (e) {
    toast.error(e.message || localeStore.t('common.error'));
  } finally {
    updatingId.value = null;
  }
}

function confirmDelete(r) {
  deletingItem.value = r;
  showDeleteModal.value = true;
}

async function doDelete() {
  if (deleting.value || !deletingItem.value) return;
  deleting.value = true;
  try {
    await recurringService.delete(deletingItem.value.id);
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

const { startTour, startAutoTour } = useTour('recurring');
const handleTour = () => startTour(recurringTourSteps);

onMounted(async () => {
  const fetchPromise = fetchData();

  const [memRes, accRes, catRes] = await Promise.all([
    memberService.list().catch(() => ({ data: { data: [] } })),
    accountService.list().catch(() => ({ data: { data: [] } })),
    categoryService.list().catch(() => ({ data: { data: [] } }))
  ]);

  members.value = memRes.data.data || [];
  accounts.value = accRes.data.data || [];
  categories.value = catRes.data.data || [];

  await fetchPromise;
  startAutoTour(recurringTourSteps);
  window.addEventListener('start-recurring-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('start-recurring-tour', handleTour);
});
</script>
