<template>
  <div class="calendar-page fade-in">
    <!-- Header -->
    <div id="tour-calendar-header" class="page-header d-flex justify-content-between align-items-center flex-wrap gap-2">
      <div>
        <h4>{{ localeStore.currentLocale === 'id' ? 'Kalender Keuangan' : 'Financial Calendar' }}</h4>
        <p>{{ localeStore.currentLocale === 'id' ? 'Arus kas harian, tagihan berulang, dan tenggat target tabungan' : 'Daily cash flow, recurring bills, and saving goal deadlines' }}</p>
      </div>
      <!-- Month navigator -->
      <div class="d-flex align-items-center gap-2">
        <button
          type="button"
          class="btn btn-outline-secondary btn-sm"
          :aria-label="localeStore.currentLocale === 'id' ? 'Bulan sebelumnya' : 'Previous month'"
          @click="prevMonth"
        >
          <i class="bi bi-chevron-left" aria-hidden="true"></i>
        </button>
        <span class="fw-semibold px-2 fs-6">{{ currentMonthLabel }}</span>
        <button
          type="button"
          class="btn btn-outline-secondary btn-sm"
          :aria-label="localeStore.currentLocale === 'id' ? 'Bulan berikutnya' : 'Next month'"
          @click="nextMonth"
        >
          <i class="bi bi-chevron-right" aria-hidden="true"></i>
        </button>
        <button type="button" class="btn btn-sm btn-outline-primary ms-1" @click="goToToday">
          {{ localeStore.currentLocale === 'id' ? 'Hari Ini' : 'Today' }}
        </button>
      </div>
    </div>

    <!-- Summary Strip: Month Net is the focal figure on the ledger double rule -->
    <div class="row g-3 mb-3">
      <div class="col-6 col-md-3">
        <div class="stat-card py-3 h-100">
          <div class="text-muted small mb-1">{{ localeStore.currentLocale === 'id' ? 'Selisih Bulan Ini' : 'Month Net' }}</div>
          <div class="fw-bold fs-6" :class="monthStats.income - monthStats.expense >= 0 ? 'text-success' : 'text-danger'">
            <span class="ledger-total">{{ formatCurrency(monthStats.income - monthStats.expense) }}</span>
          </div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="stat-card py-3 h-100">
          <div class="text-muted small mb-1">{{ localeStore.currentLocale === 'id' ? 'Pemasukan Bulan Ini' : 'Month Income' }}</div>
          <div class="fw-bold text-success fs-6">+{{ formatCurrency(monthStats.income) }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="stat-card py-3 h-100">
          <div class="text-muted small mb-1">{{ localeStore.currentLocale === 'id' ? 'Pengeluaran Bulan Ini' : 'Month Expense' }}</div>
          <div class="fw-bold text-danger fs-6">-{{ formatCurrency(monthStats.expense) }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="stat-card py-3 h-100">
          <div class="text-muted small mb-1">{{ localeStore.currentLocale === 'id' ? 'Tagihan Jatuh Tempo' : 'Bills Due' }}</div>
          <div class="fw-bold text-warning fs-6">{{ monthStats.recurringCount }} ({{ monthStats.count }} tx)</div>
        </div>
      </div>
    </div>

    <!-- Legend -->
    <div class="d-flex flex-wrap gap-3 mb-3 align-items-center">
      <span class="badge-legend"><span class="dot dot-income" aria-hidden="true"></span> {{ localeStore.currentLocale === 'id' ? 'Pemasukan' : 'Income' }}</span>
      <span class="badge-legend"><span class="dot dot-expense" aria-hidden="true"></span> {{ localeStore.currentLocale === 'id' ? 'Pengeluaran' : 'Expense' }}</span>
      <span class="badge-legend"><span class="dot dot-recurring" aria-hidden="true"></span> {{ localeStore.currentLocale === 'id' ? 'Tagihan Berulang' : 'Recurring Bill' }}</span>
      <span class="badge-legend"><span class="dot dot-goal" aria-hidden="true"></span> {{ localeStore.currentLocale === 'id' ? 'Tenggat Target' : 'Goal Deadline' }}</span>
    </div>

    <!-- Loading / Error States -->
    <div v-if="loading" class="table-card state-block py-5">
      <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
      <span>{{ $t('common.loading') }}</span>
    </div>

    <div v-else-if="loadError" class="table-card state-block state-error py-5" role="alert">
      <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
      <span>{{ loadError }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="fetchData">
        {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
      </button>
    </div>

    <!-- Desktop Calendar Grid -->
    <div v-else class="d-none d-md-block">
      <div class="calendar-grid">
        <div v-for="dayName in dayHeaders" :key="dayName" class="calendar-dow-header">
          {{ dayName }}
        </div>

        <div v-for="n in firstDayOffset" :key="'blank-' + n" class="calendar-cell calendar-cell--empty" aria-hidden="true"></div>

        <button
          v-for="day in daysInMonth"
          :key="day"
          type="button"
          class="calendar-cell text-start"
          :class="{
            'calendar-cell--today': isToday(day),
            'calendar-cell--selected': selectedDay === day,
            'calendar-cell--has-events': hasDayEvents(day),
          }"
          :aria-pressed="selectedDay === day"
          :aria-label="`${day} ${currentMonthLabel}`"
          @click="selectDay(day)"
        >
          <span class="calendar-day-number" :class="{ 'calendar-day-number--today': isToday(day) }">{{ day }}</span>

          <span class="calendar-dots">
            <span v-if="getDayIncome(day) > 0" class="dot dot-income" :title="'+' + formatCurrency(getDayIncome(day))"></span>
            <span v-if="getDayExpense(day) > 0" class="dot dot-expense" :title="'-' + formatCurrency(getDayExpense(day))"></span>
            <span v-if="getDayRecurring(day).length > 0" class="dot dot-recurring" :title="getDayRecurring(day).map(r => r.description).join(', ')"></span>
            <span v-if="getDayGoals(day).length > 0" class="dot dot-goal" :title="getDayGoals(day).map(g => g.name).join(', ')"></span>
          </span>

          <span v-if="getDayNet(day) !== 0" class="calendar-net" :class="getDayNet(day) > 0 ? 'calendar-net--positive' : 'calendar-net--negative'">
            {{ getDayNet(day) > 0 ? '+' : '' }}{{ formatCompact(getDayNet(day)) }}
          </span>
        </button>
      </div>

      <!-- Day Detail Panel -->
      <div v-if="selectedDay" class="table-card mt-3">
        <div class="card-header d-flex justify-content-between align-items-center">
          <h6 class="mb-0">
            <i class="bi bi-calendar-day me-2" aria-hidden="true"></i>
            {{ selectedDayLabel }}
          </h6>
          <button
            type="button"
            class="btn btn-sm btn-outline-secondary"
            :aria-label="$t('common.close')"
            @click="selectedDay = null"
          >
            <i class="bi bi-x-lg" aria-hidden="true"></i>
          </button>
        </div>
        <div class="p-3">
          <div v-if="getDayRecurring(selectedDay).length > 0" class="mb-3">
            <div class="small fw-semibold text-muted mb-2">
              <i class="bi bi-arrow-repeat me-1 text-primary" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Tagihan Jatuh Tempo' : 'Bills Due' }}
            </div>
            <div v-for="r in getDayRecurring(selectedDay)" :key="'r-' + r.id" class="d-flex justify-content-between align-items-center py-1 border-bottom">
              <span class="small">{{ r.description }}</span>
              <span class="badge badge-recurring small">{{ formatCurrency(r.amount) }}</span>
            </div>
          </div>

          <div v-if="getDayGoals(selectedDay).length > 0" class="mb-3">
            <div class="small fw-semibold text-muted mb-2">
              <i class="bi bi-trophy me-1 text-warning" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Tenggat Target Tabungan' : 'Saving Goal Deadlines' }}
            </div>
            <div v-for="g in getDayGoals(selectedDay)" :key="'g-' + g.id" class="d-flex justify-content-between align-items-center py-1 border-bottom">
              <span class="small">{{ g.name }}</span>
              <span class="badge badge-goal small">{{ formatCurrency(g.target_amount) }}</span>
            </div>
          </div>

          <div v-if="getDayTransactions(selectedDay).length > 0">
            <div class="small fw-semibold text-muted mb-2">
              <i class="bi bi-arrow-left-right me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Transaksi' : 'Transactions' }}
            </div>
            <div v-for="tx in getDayTransactions(selectedDay)" :key="tx.id" class="d-flex justify-content-between align-items-center py-1 border-bottom">
              <div>
                <span class="badge me-1" :class="'badge-' + tx.type">{{ $t('common.' + tx.type) }}</span>
                <span class="small">{{ tx.description || (tx.category?.name ?? '-') }}</span>
              </div>
              <span class="small fw-semibold" :class="tx.type === 'income' ? 'text-success' : 'text-danger'">
                {{ tx.type === 'income' ? '+' : '-' }}{{ formatCurrency(Math.abs(tx.amount)) }}
              </span>
            </div>
          </div>

          <div v-if="!getDayTransactions(selectedDay).length && !getDayRecurring(selectedDay).length && !getDayGoals(selectedDay).length" class="text-muted small text-center py-3">
            {{ localeStore.currentLocale === 'id' ? 'Tidak ada aktivitas pada hari ini.' : 'No activity on this day.' }}
          </div>
        </div>
      </div>
    </div>

    <!-- Mobile List View -->
    <div v-if="!loading && !loadError" class="d-md-none">
      <div v-for="day in daysWithEvents" :key="'m-' + day" class="table-card mb-2">
        <button
          type="button"
          class="card-header w-100 py-2 d-flex justify-content-between align-items-center border-0 bg-transparent text-start"
          :aria-expanded="mobileDayOpen === day"
          @click="toggleMobileDay(day)"
        >
          <span class="fw-semibold">{{ formatMobileDay(day) }}</span>
          <span class="d-flex align-items-center gap-2">
            <span v-if="getDayIncome(day) > 0" class="badge badge-income small">+{{ formatCompact(getDayIncome(day)) }}</span>
            <span v-if="getDayExpense(day) > 0" class="badge badge-expense small">-{{ formatCompact(getDayExpense(day)) }}</span>
            <i class="bi small" :class="mobileDayOpen === day ? 'bi-chevron-up' : 'bi-chevron-down'" aria-hidden="true"></i>
          </span>
        </button>
        <div v-if="mobileDayOpen === day" class="p-3 border-top">
          <div v-if="getDayRecurring(day).length > 0" class="mb-3">
            <div class="small fw-semibold text-muted mb-2">
              <i class="bi bi-arrow-repeat me-1 text-primary" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Tagihan Jatuh Tempo' : 'Bills Due' }}
            </div>
            <div v-for="r in getDayRecurring(day)" :key="'r-' + r.id" class="d-flex justify-content-between align-items-center py-1 border-bottom">
              <span class="small">{{ r.description }}</span>
              <span class="badge badge-recurring small">{{ formatCurrency(r.amount) }}</span>
            </div>
          </div>

          <div v-if="getDayGoals(day).length > 0" class="mb-3">
            <div class="small fw-semibold text-muted mb-2">
              <i class="bi bi-trophy me-1 text-warning" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Tenggat Target Tabungan' : 'Saving Goal Deadlines' }}
            </div>
            <div v-for="g in getDayGoals(day)" :key="'g-' + g.id" class="d-flex justify-content-between align-items-center py-1 border-bottom">
              <span class="small">{{ g.name }}</span>
              <span class="badge badge-goal small">{{ formatCurrency(g.target_amount) }}</span>
            </div>
          </div>

          <div v-if="getDayTransactions(day).length > 0">
            <div class="small fw-semibold text-muted mb-2">
              <i class="bi bi-arrow-left-right me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Transaksi' : 'Transactions' }}
            </div>
            <div v-for="tx in getDayTransactions(day)" :key="tx.id" class="d-flex justify-content-between align-items-center py-1 border-bottom">
              <div>
                <span class="badge me-1" :class="'badge-' + tx.type">{{ $t('common.' + tx.type) }}</span>
                <span class="small">{{ tx.description || (tx.category?.name ?? '-') }}</span>
              </div>
              <span class="small fw-semibold" :class="tx.type === 'income' ? 'text-success' : 'text-danger'">
                {{ tx.type === 'income' ? '+' : '-' }}{{ formatCurrency(Math.abs(tx.amount)) }}
              </span>
            </div>
          </div>
        </div>
      </div>
      <div v-if="!daysWithEvents.length" class="table-card state-block py-5">
        <i class="bi bi-calendar3" aria-hidden="true"></i>
        <span>{{ localeStore.currentLocale === 'id' ? 'Belum ada transaksi bulan ini.' : 'No transactions this month.' }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';
import { useTour } from '../composables/useTour';
import { calendarTourSteps } from '../tours/calendarTour';
import { formatCurrency } from '../utils/format';
import { transactionService } from '../services/transactionService';
import { recurringService } from '../services/recurringService';
import { goalService } from '../services/goalService';
import { useLocaleStore } from '../stores/locale';

const { startAutoTour, startTour } = useTour('calendar');
const handleTour = () => startTour(calendarTourSteps);

const localeStore = useLocaleStore();

const loading = ref(false);
const loadError = ref('');
const today = new Date();
const viewYear = ref(today.getFullYear());
const viewMonth = ref(today.getMonth() + 1);

const transactions = ref([]);
const recurringItems = ref([]);
const goals = ref([]);

const selectedDay = ref(null);
const mobileDayOpen = ref(null);

const dayHeaders = computed(() => {
  if (localeStore.currentLocale === 'id') {
    return ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'];
  }
  return ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
});

const currentMonthLabel = computed(() => {
  const monthNames = localeStore.currentLocale === 'id'
    ? ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
    : ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  return `${monthNames[viewMonth.value - 1]} ${viewYear.value}`;
});

const daysInMonth = computed(() => new Date(viewYear.value, viewMonth.value, 0).getDate());

const firstDayOffset = computed(() => {
  const jsDay = new Date(viewYear.value, viewMonth.value - 1, 1).getDay();
  return jsDay === 0 ? 6 : jsDay - 1;
});

function prevMonth() {
  if (viewMonth.value === 1) { viewMonth.value = 12; viewYear.value--; }
  else viewMonth.value--;
  selectedDay.value = null;
}
function nextMonth() {
  if (viewMonth.value === 12) { viewMonth.value = 1; viewYear.value++; }
  else viewMonth.value++;
  selectedDay.value = null;
}
function goToToday() {
  viewYear.value = today.getFullYear();
  viewMonth.value = today.getMonth() + 1;
  selectedDay.value = today.getDate();
}

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  selectedDay.value = null;
  mobileDayOpen.value = null;
  try {
    const dateFrom = `${viewYear.value}-${String(viewMonth.value).padStart(2, '0')}-01`;
    const dateTo = `${viewYear.value}-${String(viewMonth.value).padStart(2, '0')}-${String(daysInMonth.value).padStart(2, '0')}`;

    const [txRes, recRes, goalRes] = await Promise.all([
      transactionService.list({ date_from: dateFrom, date_to: dateTo, per_page: 500, page: 1 }),
      recurringService.list(),
      goalService.list(),
    ]);

    transactions.value = txRes.data.data || [];
    recurringItems.value = (recRes.data.data || []).filter(r => r.is_active);
    goals.value = (goalRes.data.data || []).filter(g => g.status === 'active' && g.deadline);
  } catch (e) {
    loadError.value = e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

watch([viewMonth, viewYear], fetchData);

function dateStr(day) {
  return `${viewYear.value}-${String(viewMonth.value).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
}

function isToday(day) {
  return day === today.getDate()
    && viewMonth.value === today.getMonth() + 1
    && viewYear.value === today.getFullYear();
}

function getDayTransactions(day) {
  const d = dateStr(day);
  return transactions.value.filter(tx => tx.transaction_date === d || tx.transaction_date?.startsWith(d));
}

function getDayIncome(day) {
  return getDayTransactions(day)
    .filter(tx => tx.type === 'income')
    .reduce((s, tx) => s + Number(tx.amount), 0);
}

function getDayExpense(day) {
  return getDayTransactions(day)
    .filter(tx => tx.type === 'expense' || (tx.type === 'transfer' && tx.amount < 0))
    .reduce((s, tx) => s + Math.abs(Number(tx.amount)), 0);
}

function getDayNet(day) {
  return getDayTransactions(day).reduce((s, tx) => {
    if (tx.type === 'income') return s + Number(tx.amount);
    if (tx.type === 'expense') return s - Math.abs(Number(tx.amount));
    return s;
  }, 0);
}

function getDayRecurring(day) {
  const d = dateStr(day);
  return recurringItems.value.filter(r => {
    const rawDate = r.next_due_date_raw || r.next_due_date;
    return rawDate && rawDate.startsWith(d.slice(0, 10));
  });
}

function getDayGoals(day) {
  const d = dateStr(day);
  return goals.value.filter(g => g.deadline && g.deadline.startsWith(d.slice(0, 10)));
}

function hasDayEvents(day) {
  return getDayTransactions(day).length > 0
    || getDayRecurring(day).length > 0
    || getDayGoals(day).length > 0;
}

const daysWithEvents = computed(() => {
  const days = [];
  for (let d = 1; d <= daysInMonth.value; d++) {
    if (hasDayEvents(d)) days.push(d);
  }
  return days;
});

const monthStats = computed(() => {
  const income = transactions.value.filter(t => t.type === 'income').reduce((s, t) => s + Number(t.amount), 0);
  const expense = transactions.value.filter(t => t.type === 'expense').reduce((s, t) => s + Number(t.amount), 0);
  const count = transactions.value.length;
  const recurringCount = recurringItems.value.filter(r => {
    const rawDate = r.next_due_date_raw || r.next_due_date;
    if (!rawDate) return false;
    const d = new Date(rawDate);
    return d.getFullYear() === viewYear.value && d.getMonth() + 1 === viewMonth.value;
  }).length;
  return { income, expense, count, recurringCount };
});

function selectDay(day) {
  selectedDay.value = selectedDay.value === day ? null : day;
}

function toggleMobileDay(day) {
  mobileDayOpen.value = mobileDayOpen.value === day ? null : day;
}

const selectedDayLabel = computed(() => {
  if (!selectedDay.value) return '';
  const d = new Date(viewYear.value, viewMonth.value - 1, selectedDay.value);
  return d.toLocaleDateString(localeStore.currentLocale === 'id' ? 'id-ID' : 'en-US', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
  });
});

function formatMobileDay(day) {
  const d = new Date(viewYear.value, viewMonth.value - 1, day);
  return d.toLocaleDateString(localeStore.currentLocale === 'id' ? 'id-ID' : 'en-US', {
    weekday: 'short', month: 'short', day: 'numeric'
  });
}

function formatCompact(val) {
  const n = Math.abs(val);
  const sign = val < 0 ? '-' : '';
  if (n >= 1_000_000) return sign + (n / 1_000_000).toFixed(1).replace('.0', '') + 'jt';
  if (n >= 1_000) return sign + (n / 1_000).toFixed(0) + 'rb';
  return sign + 'Rp' + n;
}

onMounted(async () => {
  await fetchData();
  startAutoTour(calendarTourSteps);
  window.addEventListener('start-calendar-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('start-calendar-tour', handleTour);
});
</script>

<style scoped>
.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 6px;
}

.calendar-dow-header {
  text-align: center;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--ink-muted);
  padding: 6px 0;
}

.calendar-cell {
  min-height: 92px;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--surface);
  color: var(--ink);
  padding: 8px;
  position: relative;
  transition: border-color 0.15s ease, background-color 0.15s ease;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.calendar-cell:hover {
  border-color: var(--brand);
  background: var(--surface-2);
}

.calendar-cell--empty {
  border: none;
  background: transparent;
  pointer-events: none;
}

.calendar-cell--today {
  border-color: var(--accent);
}

.calendar-cell--selected {
  border-color: var(--brand) !important;
  background: var(--brand-soft) !important;
}

.calendar-day-number {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-muted);
  line-height: 1;
  align-self: flex-start;
}

.calendar-day-number--today {
  background: var(--brand);
  color: var(--on-brand);
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 0.74rem;
}

.calendar-dots {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
  margin-top: 2px;
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}

.dot-income { background: var(--income); }
.dot-expense { background: var(--expense); }
.dot-recurring { background: var(--brand); }
.dot-goal { background: var(--accent); }

.calendar-net {
  font-size: 0.68rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  border-radius: var(--radius-sm);
  padding: 1px 6px;
  margin-top: auto;
  align-self: flex-start;
  white-space: nowrap;
}

.calendar-net--positive { background: var(--income-soft); color: var(--income); }
.calendar-net--negative { background: var(--expense-soft); color: var(--expense); }

.badge-legend {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.8rem;
  color: var(--ink-muted);
}

@media (max-width: 900px) {
  .calendar-cell { min-height: 68px; padding: 5px; }
  .calendar-net { display: none; }
}
</style>
