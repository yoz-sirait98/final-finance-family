<template>
  <div class="project-pockets-page fade-in">
    <!-- Desktop View (d-none d-md-block) -->
    <div class="d-none d-md-block">
      <div id="tour-projects-header" class="page-header d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4>{{ localeStore.currentLocale === 'id' ? 'Kantong Proyek' : 'Project Pockets' }}</h4>
          <p class="text-muted">{{ localeStore.currentLocale === 'id' ? 'Kelola pengeluaran acara besar tanpa mengganggu anggaran bulanan' : 'Manage event and project spending separately from monthly budgets' }}</p>
        </div>
        <button type="button" class="btn btn-outline-primary" @click="router.push('/goals')">
          <i class="bi bi-trophy me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Kelola Target' : 'Manage Goals' }}
        </button>
      </div>

      <!-- Focal summary -->
      <div v-if="!loading && !loadError && pockets.length > 0" class="stat-card stat-card-hero mb-4">
        <div class="d-flex flex-wrap align-items-end justify-content-between gap-3">
          <div>
            <div class="stat-label mb-1">{{ localeStore.currentLocale === 'id' ? 'Saldo Proyek Siap Pakai' : 'Available Project Balance' }}</div>
            <div class="stat-value">
              <span class="ledger-total">{{ formatCurrency(mobileKpi.availableTotal) }}</span>
            </div>
          </div>
          <div class="text-muted small">
            {{ localeStore.currentLocale === 'id' ? 'Terpakai' : 'Spent' }}: <strong class="text-body">{{ formatCurrency(mobileKpi.totalSpent) }}</strong>
            &middot; {{ mobileKpi.activeCount }} {{ localeStore.currentLocale === 'id' ? 'siap pakai' : 'ready' }}
          </div>
        </div>
      </div>

      <div v-if="loading" class="stat-card state-block">
        <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
        <span>{{ $t('common.loading') }}</span>
      </div>

      <div v-else-if="loadError" class="stat-card state-block state-error" role="alert">
        <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
        <span>{{ loadError }}</span>
        <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="loadData">
          {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
        </button>
      </div>

      <!-- Pockets Grid -->
      <div v-else class="row g-4 mb-5">
        <div v-for="pocket in pockets" :key="pocket.id" class="col-md-6 col-lg-4">
          <div class="stat-card h-100 d-flex flex-column justify-content-between" :class="{ 'active-pocket-card': pocket.isActive }">
            <div>
              <div class="d-flex justify-content-between align-items-start mb-3 gap-2">
                <div>
                  <h5 class="fw-semibold mb-1 h6">
                    <i :class="pocket.isActive ? 'bi bi-briefcase-fill text-primary me-2' : 'bi bi-briefcase text-muted me-2'" aria-hidden="true"></i>
                    {{ pocket.name }}
                  </h5>
                  <div v-if="pocket.account_name" class="badge bg-info-subtle text-info-emphasis border border-info-subtle mt-1">
                    <i class="bi bi-link-45deg" aria-hidden="true"></i> {{ pocket.account_name }}
                  </div>
                </div>
                <span class="badge flex-shrink-0" :class="pocket.status === 'completed' ? 'bg-success' : pocket.status === 'done' ? 'bg-secondary' : 'bg-warning'">
                  {{ pocket.status === 'completed'
                      ? (localeStore.currentLocale === 'id' ? 'Siap Pakai' : 'Ready')
                      : pocket.status === 'done'
                        ? (localeStore.currentLocale === 'id' ? 'Selesai' : 'Done')
                        : (localeStore.currentLocale === 'id' ? 'Pendanaan' : 'Funding') }}
                </span>
              </div>

              <div class="mb-3">
                <div class="d-flex justify-content-between small text-muted mb-1">
                  <span>{{ localeStore.currentLocale === 'id' ? 'Tersedia' : 'Available' }}: <strong class="text-body">{{ formatCurrency(pocket.remaining) }}</strong></span>
                  <span>{{ localeStore.currentLocale === 'id' ? 'Target' : 'Target' }}: {{ formatCurrency(pocket.target_amount) }}</span>
                </div>
                <div class="progress" style="height:8px">
                  <div
                    class="progress-bar"
                    :class="pocket.isActive ? 'bg-success' : 'bg-primary'"
                    :style="{ width: Math.min(100, pocket.progress_percentage || 0) + '%' }"
                  ></div>
                </div>
              </div>
            </div>

            <div class="mt-auto d-flex flex-column gap-2">
              <div class="d-flex gap-2" v-if="pocket.status === 'completed'">
                <button
                  type="button"
                  class="btn w-50"
                  :class="pocket.isActive ? 'btn-primary' : 'btn-outline-secondary'"
                  :disabled="!pocket.isActive"
                  @click="openLogExpense(pocket)"
                >
                  <i class="bi bi-receipt me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Catat' : 'Log Expense' }}
                </button>
                <button
                  type="button"
                  class="btn btn-outline-success w-50"
                  :disabled="saving"
                  @click="markPocketAsDone(pocket)"
                >
                  <i class="bi bi-check-circle me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Selesai' : 'Mark Done' }}
                </button>
              </div>
              <button
                type="button"
                class="btn btn-outline-secondary w-100"
                @click="openViewExpenses(pocket)"
              >
                <i class="bi bi-list-ul me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Rincian Pengeluaran' : 'View Expenses' }}
              </button>
            </div>
          </div>
        </div>

        <div v-if="pockets.length === 0" class="col-12">
          <div class="stat-card state-block py-5">
            <i class="bi bi-inboxes" aria-hidden="true"></i>
            <h6 class="fw-semibold mb-1">{{ localeStore.currentLocale === 'id' ? 'Belum ada Kantong Proyek' : 'No Project Pockets yet' }}</h6>
            <p class="small mb-2">{{ localeStore.currentLocale === 'id' ? 'Kantong Proyek berasal dari Target Menabung yang telah terkumpul.' : 'Project Pockets come from funded Saving Goals.' }}</p>
            <button type="button" class="btn btn-sm btn-primary" @click="router.push('/goals')">
              {{ localeStore.currentLocale === 'id' ? 'Buka Target Menabung' : 'Open Saving Goals' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Mobile View (d-md-none) -->
    <div class="mobile-pocket-container d-md-none">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <div>
          <h5 class="font-display fw-semibold mb-0">
            {{ localeStore.currentLocale === 'id' ? 'Kantong Proyek' : 'Project Pockets' }}
          </h5>
          <small class="text-muted">
            {{ localeStore.currentLocale === 'id' ? 'Pengeluaran acara & proyek khusus' : 'Special project & event expenses' }}
          </small>
        </div>
        <button type="button" class="btn btn-sm btn-outline-primary" @click="router.push('/goals')">
          <i class="bi bi-plus-lg me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Target' : 'Goals' }}
        </button>
      </div>

      <!-- Mobile KPI Banner -->
      <div class="mobile-pocket-kpi mb-3">
        <div class="row g-2 text-center">
          <div class="col-6 border-end">
            <div class="kpi-label text-muted small">
              {{ localeStore.currentLocale === 'id' ? 'Saldo Tersedia' : 'Available Balance' }}
            </div>
            <div class="fs-6 fw-bold text-success mt-1">
              <span class="ledger-total">{{ formatCurrency(mobileKpi.availableTotal) }}</span>
            </div>
          </div>
          <div class="col-6">
            <div class="kpi-label text-muted small">
              {{ localeStore.currentLocale === 'id' ? 'Total Terpakai' : 'Total Spent' }}
            </div>
            <div class="fs-6 fw-bold text-danger mt-1">
              {{ formatCurrency(mobileKpi.totalSpent) }}
            </div>
          </div>
        </div>
        <hr class="my-2" />
        <div class="d-flex justify-content-around text-center pt-1 small">
          <div>
            <span class="text-muted me-1">{{ localeStore.currentLocale === 'id' ? 'Siap Pakai:' : 'Ready:' }}</span>
            <span class="badge bg-success-subtle text-success rounded-pill px-2">{{ mobileKpi.activeCount }}</span>
          </div>
          <div>
            <span class="text-muted me-1">{{ localeStore.currentLocale === 'id' ? 'Pendanaan:' : 'Funding:' }}</span>
            <span class="badge bg-warning-subtle text-warning-emphasis rounded-pill px-2">{{ mobileKpi.fundingCount }}</span>
          </div>
        </div>
      </div>

      <!-- Mobile Search & Filter Chips -->
      <div class="mb-3">
        <div class="input-group mb-2">
          <span class="input-group-text" aria-hidden="true">
            <i class="bi bi-search"></i>
          </span>
          <label for="mobilePocketSearch" class="visually-hidden">Search project pockets</label>
          <input
            id="mobilePocketSearch"
            v-model="mobileSearchQuery"
            type="search"
            class="form-control"
            :placeholder="localeStore.currentLocale === 'id' ? 'Cari proyek atau rekening...' : 'Search project or account...'"
          />
          <button
            v-if="mobileSearchQuery"
            type="button"
            class="btn btn-outline-secondary"
            :aria-label="localeStore.currentLocale === 'id' ? 'Hapus pencarian' : 'Clear search'"
            @click="mobileSearchQuery = ''"
          >
            <i class="bi bi-x-lg" aria-hidden="true"></i>
          </button>
        </div>

        <div class="d-flex gap-1 overflow-x-auto pb-1">
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'all' ? 'btn-primary' : 'btn-outline-secondary'"
            @click="mobileStatusFilter = 'all'"
          >
            {{ localeStore.currentLocale === 'id' ? 'Semua' : 'All' }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'active' ? 'btn-success' : 'btn-outline-secondary'"
            @click="mobileStatusFilter = 'active'"
          >
            {{ localeStore.currentLocale === 'id' ? 'Siap Pakai' : 'Ready' }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'funding' ? 'btn-warning' : 'btn-outline-secondary'"
            @click="mobileStatusFilter = 'funding'"
          >
            {{ localeStore.currentLocale === 'id' ? 'Pendanaan' : 'Funding' }}
          </button>
          <button
            type="button"
            class="btn filter-chip-btn"
            :class="mobileStatusFilter === 'done' ? 'btn-secondary' : 'btn-outline-secondary'"
            @click="mobileStatusFilter = 'done'"
          >
            {{ localeStore.currentLocale === 'id' ? 'Selesai' : 'Done' }}
          </button>
        </div>
      </div>

      <div v-if="loading" class="stat-card state-block">
        <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
        <span>{{ $t('common.loading') }}</span>
      </div>

      <div v-else-if="loadError" class="stat-card state-block state-error" role="alert">
        <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
        <span>{{ loadError }}</span>
        <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="loadData">
          {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
        </button>
      </div>

      <!-- Mobile Pocket Cards List -->
      <div v-else-if="filteredPockets.length > 0">
        <div
          v-for="pocket in filteredPockets"
          :key="pocket.id"
          class="mobile-pocket-card"
          :class="{ 'done-pocket': pocket.status === 'done' }"
        >
          <div class="d-flex align-items-center gap-3 mb-2">
            <div
              class="pocket-icon-avatar"
              :class="{
                'status-funding': pocket.status === 'active',
                'status-done': pocket.status === 'done'
              }"
              aria-hidden="true"
            >
              <i v-if="pocket.status === 'completed'" class="bi bi-briefcase-fill"></i>
              <i v-else-if="pocket.status === 'active'" class="bi bi-piggy-bank"></i>
              <i v-else class="bi bi-check2-circle"></i>
            </div>
            <div class="flex-grow-1 overflow-hidden">
              <div class="d-flex align-items-center justify-content-between gap-2">
                <h6 class="fw-semibold mb-0 text-truncate">{{ pocket.name }}</h6>
                <span
                  class="pocket-status-badge flex-shrink-0"
                  :class="{
                    'badge-active': pocket.status === 'completed',
                    'badge-funding': pocket.status === 'active',
                    'badge-done': pocket.status === 'done'
                  }"
                >
                  <i v-if="pocket.status === 'completed'" class="bi bi-check-circle" aria-hidden="true"></i>
                  <i v-else-if="pocket.status === 'active'" class="bi bi-hourglass-split" aria-hidden="true"></i>
                  <i v-else class="bi bi-archive" aria-hidden="true"></i>
                  {{ pocket.status === 'completed'
                      ? (localeStore.currentLocale === 'id' ? 'Siap Pakai' : 'Ready')
                      : (pocket.status === 'active'
                          ? (localeStore.currentLocale === 'id' ? 'Pendanaan' : 'Funding')
                          : (localeStore.currentLocale === 'id' ? 'Selesai' : 'Done')) }}
                </span>
              </div>
              <div v-if="pocket.account_name" class="small text-muted text-truncate mt-1">
                <i class="bi bi-link-45deg me-1" aria-hidden="true"></i>{{ pocket.account_name }}
              </div>
            </div>
          </div>

          <div class="bg-light rounded p-2 mb-2 border">
            <div class="d-flex justify-content-between align-items-center mb-1 small">
              <span class="text-muted">{{ localeStore.currentLocale === 'id' ? 'Tersedia' : 'Available' }}:</span>
              <span class="fw-bold text-success">{{ formatCurrency(pocket.remaining) }}</span>
            </div>
            <div class="progress mb-1" style="height: 6px;">
              <div
                class="progress-bar"
                :class="pocket.status === 'completed' ? 'bg-success' : 'bg-warning'"
                :style="{ width: Math.min(100, pocket.progress_percentage || 0) + '%' }"
              ></div>
            </div>
            <div class="d-flex justify-content-between text-muted extra-small">
              <span>{{ localeStore.currentLocale === 'id' ? 'Target' : 'Target' }}: {{ formatCurrency(pocket.target_amount) }}</span>
              <span>{{ localeStore.currentLocale === 'id' ? 'Terpakai' : 'Spent' }}: {{ formatCurrency(pocket.spent) }}</span>
            </div>
          </div>

          <div class="d-flex gap-2 pt-2 border-top">
            <button
              v-if="pocket.status === 'completed'"
              type="button"
              class="btn btn-sm btn-primary flex-grow-1"
              @click="openLogExpense(pocket)"
            >
              <i class="bi bi-receipt me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Catat' : 'Log' }}
            </button>
            <button
              type="button"
              class="btn btn-sm btn-outline-secondary flex-grow-1"
              @click="openViewExpenses(pocket)"
            >
              <i class="bi bi-list-ul me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Pengeluaran' : 'Expenses' }}
            </button>
            <button
              v-if="pocket.status === 'completed'"
              type="button"
              class="btn btn-sm btn-outline-success"
              style="min-width: 44px; min-height: 38px;"
              :aria-label="localeStore.currentLocale === 'id' ? 'Tandai Selesai' : 'Mark as Done'"
              :title="localeStore.currentLocale === 'id' ? 'Tandai Selesai' : 'Mark as Done'"
              :disabled="saving"
              @click="markPocketAsDone(pocket)"
            >
              <i class="bi bi-check-lg" aria-hidden="true"></i>
            </button>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="stat-card state-block py-5">
        <i class="bi bi-inboxes" aria-hidden="true"></i>
        <h6 class="fw-semibold mb-1">{{ localeStore.currentLocale === 'id' ? 'Tidak ada kantong proyek' : 'No project pockets found' }}</h6>
        <p class="small mb-2">
          {{ localeStore.currentLocale === 'id'
              ? 'Ubah kata kunci pencarian atau buat target menabung terlebih dahulu.'
              : 'Adjust your filter or create a saving goal first.' }}
        </p>
        <button type="button" class="btn btn-sm btn-outline-primary" @click="router.push('/goals')">
          {{ localeStore.currentLocale === 'id' ? 'Buka Target Menabung' : 'Open Saving Goals' }}
        </button>
      </div>
    </div>

    <!-- Log Expense Modal -->
    <div v-if="showModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">
            <i class="bi bi-receipt me-2 text-primary" aria-hidden="true"></i>
            {{ localeStore.currentLocale === 'id' ? 'Catat Pengeluaran' : 'Log Expense' }}: {{ activePocket?.name }}
          </h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showModal = false"></button>
        </div>
        <form @submit.prevent="saveExpense">
          <div class="modal-body">
            <div class="alert alert-info py-2 small mb-3">
              <i class="bi bi-info-circle me-1" aria-hidden="true"></i>
              {{ localeStore.currentLocale === 'id'
                  ? 'Pengeluaran ini memotong saldo kantong proyek dan tidak dihitung ke anggaran bulanan.'
                  : 'This expense deducts from the pocket balance and is excluded from monthly budgets.' }}
            </div>

            <div v-if="formError" class="alert alert-danger py-2 small" role="alert">{{ formError }}</div>

            <div class="mb-3">
              <label class="form-label" for="pocketAmountInput">{{ $t('common.amount') }} (Rp)</label>
              <input id="pocketAmountInput" v-model.number="form.amount" type="number" class="form-control form-control-lg fw-bold text-danger" min="1" required />
              <div class="form-text small text-muted">
                {{ localeStore.currentLocale === 'id' ? 'Sisa Saldo' : 'Remaining Balance' }}: {{ formatCurrency(activePocket?.remaining) }}
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label" for="pocketAccountSelect">{{ localeStore.currentLocale === 'id' ? 'Bayar dari Rekening' : 'Paid from Account' }}</label>
              <select id="pocketAccountSelect" v-model="form.account_id" class="form-select" required :disabled="Boolean(activePocket?.account_id)">
                <option value="" disabled>-- {{ $t('transactions.selectAccount') }} --</option>
                <optgroup v-for="(accs, t) in groupedAccounts" :key="t" :label="t">
                  <option v-for="a in accs" :key="a.id" :value="a.id">{{ a.name }} ({{ formatCurrency(a.balance) }})</option>
                </optgroup>
              </select>
              <div v-if="activePocket?.account_id" class="form-text text-success small">
                {{ localeStore.currentLocale === 'id' ? 'Rekening dikunci karena proyek terhubung langsung ke rekening ini.' : 'Account locked because this project is linked directly to this account.' }}
              </div>
            </div>

            <div class="row">
              <div class="col-6 mb-3">
                <label class="form-label" for="pocketCatSelect">{{ $t('common.category') }}</label>
                <select id="pocketCatSelect" v-model="form.category_id" class="form-select" required>
                  <option value="" disabled>-- {{ $t('transactions.selectCategory') }} --</option>
                  <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
              </div>
              <div class="col-6 mb-3">
                <label class="form-label" for="pocketMemberSelect">{{ $t('common.member') }}</label>
                <select id="pocketMemberSelect" v-model="form.member_id" class="form-select" required>
                  <option value="" disabled>-- {{ $t('transactions.selectMember') }} --</option>
                  <option v-for="m in members" :key="m.id" :value="m.id">{{ m.name }}</option>
                </select>
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label" for="pocketDateInput">{{ $t('common.date') }}</label>
              <input id="pocketDateInput" v-model="form.transaction_date" type="date" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label" for="pocketDescInput">{{ $t('common.description') }}</label>
              <input id="pocketDescInput" v-model="form.description" type="text" class="form-control" placeholder="e.g. Flight tickets" required />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" :disabled="saving" @click="showModal = false">{{ $t('common.cancel') }}</button>
            <button type="submit" id="tour-projects-add-btn" class="btn btn-primary" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
              {{ $t('common.save') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- View Expenses Modal -->
    <div v-if="showExpensesModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showExpensesModal = false">
      <div class="vue-modal" style="max-width: 600px;">
        <div class="modal-header">
          <h5 class="modal-title">
            <i class="bi bi-list-ul me-2 text-primary" aria-hidden="true"></i>
            {{ localeStore.currentLocale === 'id' ? 'Daftar Pengeluaran' : 'Expense List' }}: {{ activePocket?.name }}
          </h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showExpensesModal = false"></button>
        </div>
        <div class="modal-body">
          <div v-if="activePocketTransactions.length === 0" class="state-block py-4">
            <i class="bi bi-inboxes" aria-hidden="true"></i>
            <span>{{ localeStore.currentLocale === 'id' ? 'Belum ada pengeluaran dicatat.' : 'No expenses logged yet.' }}</span>
          </div>
          <div v-else class="list-group list-group-flush">
            <div v-for="tx in activePocketTransactions" :key="tx.id" class="list-group-item d-flex justify-content-between align-items-center py-3 px-0">
              <div>
                <h6 class="mb-0 fw-semibold">{{ tx.description }}</h6>
                <small class="text-muted">{{ tx.transaction_date }} &bull; {{ tx.account?.name }} &bull; {{ tx.member?.name }}</small>
              </div>
              <div class="d-flex align-items-center gap-2">
                <span class="fw-bold text-danger">-{{ formatCurrency(tx.amount) }}</span>
                <button
                  type="button"
                  class="btn btn-sm btn-outline-danger"
                  :aria-label="`${$t('common.delete')} ${tx.description}`"
                  :disabled="deletingTx"
                  @click="deleteExpense(tx)"
                >
                  <i class="bi bi-trash" aria-hidden="true"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" @click="showExpensesModal = false">{{ $t('common.close') }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { useTour } from '../composables/useTour';
import { projectsTourSteps } from '../tours/projectsTour';
import { useLocaleStore } from '../stores/locale';
import { useToastStore } from '../stores/toast';
import { goalService } from '../services/goalService';
import { accountService } from '../services/accountService';
import { memberService } from '../services/memberService';
import { categoryService } from '../services/categoryService';
import { transactionService } from '../services/transactionService';
import { formatCurrency } from '../utils/format';
import { supabase } from '../lib/supabase';

const { startAutoTour, startTour } = useTour('projects');
const handleTour = () => startTour(projectsTourSteps);

const router = useRouter();
const localeStore = useLocaleStore();
const toast = useToastStore();

const pockets = ref([]);
const accounts = ref([]);
const members = ref([]);
const categories = ref([]);
const loading = ref(true);
const loadError = ref('');

const mobileSearchQuery = ref('');
const mobileStatusFilter = ref('all');

const showModal = ref(false);
const showExpensesModal = ref(false);
const saving = ref(false);
const deletingTx = ref(false);
const activePocket = ref(null);
const activePocketTransactions = ref([]);
const allTransactions = ref([]);
const formError = ref('');

const form = ref({
  amount: '',
  account_id: '',
  category_id: '',
  member_id: '',
  transaction_date: '',
  description: ''
});

const mobileKpi = computed(() => {
  let availableTotal = 0;
  let activeCount = 0;
  let fundingCount = 0;
  let totalSpent = 0;

  pockets.value.forEach(p => {
    if (p.status === 'completed') {
      activeCount++;
      availableTotal += (p.remaining || 0);
      totalSpent += (p.spent || 0);
    } else if (p.status === 'active') {
      fundingCount++;
    }
  });

  return { availableTotal, activeCount, fundingCount, totalSpent };
});

const filteredPockets = computed(() => {
  let result = pockets.value;

  if (mobileSearchQuery.value.trim()) {
    const q = mobileSearchQuery.value.toLowerCase().trim();
    result = result.filter(p =>
      (p.name && p.name.toLowerCase().includes(q)) ||
      (p.account_name && p.account_name.toLowerCase().includes(q))
    );
  }

  if (mobileStatusFilter.value !== 'all') {
    if (mobileStatusFilter.value === 'active') {
      result = result.filter(p => p.status === 'completed');
    } else if (mobileStatusFilter.value === 'funding') {
      result = result.filter(p => p.status === 'active');
    } else if (mobileStatusFilter.value === 'done') {
      result = result.filter(p => p.status === 'done');
    }
  }

  return result;
});

const groupedAccounts = computed(() => {
  const groups = {};
  accounts.value.forEach(a => {
    const t = a.type || 'other';
    let typeLabel = t;
    if (t === 'ewallet') typeLabel = 'e-Wallet';
    else typeLabel = t.charAt(0).toUpperCase() + t.slice(1);
    if (!groups[typeLabel]) groups[typeLabel] = [];
    groups[typeLabel].push(a);
  });
  return groups;
});

async function loadData() {
  loading.value = true;
  loadError.value = '';
  try {
    const [goalsRes, accRes, memRes, catRes] = await Promise.all([
      goalService.list(),
      accountService.list(),
      memberService.list(),
      categoryService.list()
    ]);

    const { data: txRes, error: txErr } = await supabase.from('transactions').select('*, account:accounts(name), member:members(name)').not('goal_id', 'is', null);
    if (txErr) console.error('Error fetching transactions:', txErr);
    allTransactions.value = txRes || [];

    pockets.value = (goalsRes.data?.data || [])
      .filter(g => g.status !== 'inactive')
      .map(g => {
        const pocketTxs = allTransactions.value.filter(tx => Number(tx.goal_id) === Number(g.id));
        const spent = pocketTxs.reduce((sum, tx) => sum + Number(tx.amount), 0);
        const remaining = Number(g.current_amount || 0) - spent;
        return {
          ...g,
          spent,
          remaining,
          isActive: g.status === 'completed'
        };
      });

    accounts.value = accRes.data?.data || [];
    members.value = memRes.data?.data || [];
    categories.value = (catRes.data?.data || []).filter(c => c.type === 'expense');
  } catch (e) {
    loadError.value = e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

function openLogExpense(pocket) {
  activePocket.value = pocket;
  formError.value = '';
  form.value = {
    amount: '',
    account_id: pocket.account_id || '',
    category_id: '',
    member_id: '',
    transaction_date: new Date().toISOString().split('T')[0],
    description: ''
  };
  showModal.value = true;
}

async function saveExpense() {
  if (saving.value) return;
  if (form.value.amount > activePocket.value.remaining) {
    formError.value = localeStore.currentLocale === 'id'
      ? 'Jumlah pengeluaran tidak boleh melebihi sisa saldo kantong.'
      : 'Expense amount cannot exceed the remaining pocket balance.';
    return;
  }

  formError.value = '';
  saving.value = true;

  try {
    const payload = {
      type: 'expense',
      amount: form.value.amount,
      account_id: form.value.account_id,
      category_id: form.value.category_id,
      member_id: form.value.member_id,
      transaction_date: form.value.transaction_date,
      description: form.value.description,
      goal_id: activePocket.value.id
    };

    await transactionService.create(payload);

    toast.success(localeStore.t('common.success'));
    showModal.value = false;
    await loadData();
  } catch (err) {
    formError.value = err.message || localeStore.t('common.error');
  } finally {
    saving.value = false;
  }
}

function openViewExpenses(pocket) {
  activePocket.value = pocket;
  activePocketTransactions.value = allTransactions.value
    .filter(tx => tx.goal_id === pocket.id)
    .sort((a, b) => new Date(b.transaction_date) - new Date(a.transaction_date));
  showExpensesModal.value = true;
}

async function deleteExpense(tx) {
  if (deletingTx.value) return;
  if (!confirm(localeStore.t('common.confirmDelete'))) return;
  deletingTx.value = true;
  try {
    await transactionService.delete(tx.id);
    toast.success(localeStore.t('common.success'));

    if (activePocket.value.status === 'done') {
      await goalService.update(activePocket.value.id, { status: 'completed' });
    }

    await loadData();
    activePocketTransactions.value = allTransactions.value
      .filter(t => t.goal_id === activePocket.value.id)
      .sort((a, b) => new Date(b.transaction_date) - new Date(a.transaction_date));
  } catch (err) {
    toast.error(err.message || localeStore.t('common.error'));
  } finally {
    deletingTx.value = false;
  }
}

async function markPocketAsDone(pocket) {
  if (saving.value) return;
  if (pocket.spent <= 0) {
    toast.error(localeStore.currentLocale === 'id'
      ? 'Tidak dapat menyelesaikan kantong proyek ini karena belum ada pengeluaran yang dicatat.'
      : 'Cannot mark this project pocket as done because no expenses have been logged yet.');
    return;
  }

  const msgId = 'Tandai kantong proyek ini sebagai selesai? Pastikan semua pengeluaran sudah dicatat karena kantong proyek yang sudah selesai tidak dapat diedit atau dihapus lagi.';
  const msgEn = 'Mark this project pocket as done? Make sure all expenses are logged because a finished project pocket cannot be edited or deleted.';

  if (!confirm(localeStore.currentLocale === 'id' ? msgId : msgEn)) return;

  saving.value = true;
  try {
    await goalService.update(pocket.id, { status: 'done' });
    toast.success(localeStore.t('common.success'));
    await loadData();
  } catch (err) {
    toast.error(err.message || localeStore.t('common.error'));
  } finally {
    saving.value = false;
  }
}

onMounted(async () => {
  await loadData();
  startAutoTour(projectsTourSteps);
  window.addEventListener('start-projects-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('start-projects-tour', handleTour);
});
</script>

<style scoped>
.active-pocket-card {
  border-color: var(--brand);
}
</style>
