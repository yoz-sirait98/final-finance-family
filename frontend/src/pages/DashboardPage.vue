<template>
  <div class="dashboard-page fade-in">
    <!-- Filter Bar -->
    <div id="tour-period-filter" class="d-flex align-items-center gap-2 mb-4 flex-wrap">
      <label for="dashboardMonthSelect" class="fw-semibold text-muted small me-1">{{ $t('dashboard.period') }}</label>
      <select
        id="dashboardMonthSelect"
        v-model.number="selectedMonth"
        class="form-select form-select-sm"
        style="width:auto"
        :aria-label="localeStore.currentLocale === 'id' ? 'Pilih bulan' : 'Select month'"
      >
        <option v-for="m in months" :key="m.value" :value="m.value">{{ m.label }}</option>
      </select>
      <label for="dashboardYearSelect" class="visually-hidden">{{ localeStore.currentLocale === 'id' ? 'Pilih tahun' : 'Select year' }}</label>
      <select
        id="dashboardYearSelect"
        v-model.number="selectedYear"
        class="form-select form-select-sm"
        style="width:auto"
      >
        <option v-for="y in years" :key="y" :value="y">{{ y }}</option>
      </select>
      <span class="text-muted small ms-1">{{ $t('dashboard.periodSub') }}</span>
    </div>

    <!-- Error state -->
    <div v-if="isError" class="stat-card state-block state-error mb-4" role="alert">
      <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
      <span>{{ localeStore.currentLocale === 'id' ? 'Gagal memuat ringkasan dasbor.' : 'Unable to load dashboard summary.' }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="refetchDashboard">
        {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
      </button>
    </div>

    <!-- Financial Notes / Insights -->
    <div v-if="insights.length" id="tour-insights" class="mb-4">
      <button
        type="button"
        class="btn btn-sm btn-outline-secondary mb-2"
        :aria-expanded="showInsights"
        aria-controls="dashboard-insights-panel"
        @click="showInsights = !showInsights"
      >
        <i class="bi bi-journal-text" aria-hidden="true"></i>
        <span>{{ $t('dashboard.insights') }}</span>
        <span class="badge bg-primary-subtle text-primary rounded-pill">{{ insights.length }}</span>
        <i class="bi" :class="showInsights ? 'bi-chevron-up' : 'bi-chevron-down'" aria-hidden="true"></i>
      </button>

      <div v-show="showInsights" id="dashboard-insights-panel" class="row g-2">
        <div v-for="(insight, index) in insights" :key="index" class="col-md-4">
          <div class="stat-card p-3 h-100">
            <p class="mb-0 small">{{ insight }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Summary Cards: Total Balance is the single focal point on the ledger double rule -->
    <div class="row g-3 mb-4">
      <div class="col-xl-3 col-md-6">
        <div id="tour-stat-balance" class="stat-card stat-card-hero h-100">
          <div class="d-flex align-items-start justify-content-between gap-2">
            <div class="min-w-0">
              <div class="stat-label mb-1">{{ $t('dashboard.totalBalance') }}</div>
              <SkeletonLoader v-if="isLoading" height="36px" class="mt-1" style="width: 160px" />
              <div v-else class="stat-value" :title="formatRupiah(summary.total_balance)">
                <span class="ledger-total">{{ formatRupiah(displayTotalBalance) }}</span>
              </div>
            </div>
            <div class="stat-icon" aria-hidden="true">
              <i class="bi bi-wallet2"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-xl-3 col-md-6">
        <div id="tour-stat-income" class="stat-card h-100">
          <div class="d-flex align-items-start justify-content-between gap-2">
            <div class="min-w-0">
              <div class="stat-label mb-1">{{ $t('dashboard.monthlyIncome', { period: currentMonthLabel }) }}</div>
              <SkeletonLoader v-if="isLoading" height="32px" class="mt-1" style="width: 120px" />
              <div v-else class="stat-value text-success" :title="formatRupiah(summary.monthly_income)">{{ formatRupiah(displayMonthlyIncome) }}</div>
            </div>
            <div class="stat-icon" style="background: var(--income-soft); color: var(--income);" aria-hidden="true">
              <i class="bi bi-arrow-down-left"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-xl-3 col-md-6">
        <div id="tour-stat-expense" class="stat-card h-100">
          <div class="d-flex align-items-start justify-content-between gap-2">
            <div class="min-w-0">
              <div class="stat-label mb-1">{{ $t('dashboard.monthlyExpense', { period: currentMonthLabel }) }}</div>
              <SkeletonLoader v-if="isLoading" height="32px" class="mt-1" style="width: 120px" />
              <div v-else class="stat-value text-danger" :title="formatRupiah(summary.monthly_expense)">{{ formatRupiah(displayMonthlyExpense) }}</div>
            </div>
            <div class="stat-icon" style="background: var(--expense-soft); color: var(--expense);" aria-hidden="true">
              <i class="bi bi-arrow-up-right"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-xl-3 col-md-6">
        <div id="tour-stat-net" class="stat-card h-100">
          <div class="d-flex align-items-start justify-content-between gap-2">
            <div class="min-w-0">
              <div class="stat-label mb-1">{{ $t('dashboard.netIncome') }}</div>
              <SkeletonLoader v-if="isLoading" height="32px" class="mt-1" style="width: 120px" />
              <div v-else class="stat-value" :class="summary.monthly_net >= 0 ? 'text-success' : 'text-danger'" :title="formatRupiah(summary.monthly_net)">{{ formatRupiah(displayMonthlyNet) }}</div>
            </div>
            <div class="stat-icon" aria-hidden="true">
              <i class="bi bi-graph-up"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Today's Family Tasks & Meal Planner Dual Widgets -->
    <div class="row g-3 mb-4">
      <!-- Col 1: Today's Schedule & Chores -->
      <div class="col-12 col-lg-6">
        <div class="stat-card p-3 h-100 d-flex flex-column justify-content-between">
          <div>
            <div class="d-flex align-items-center justify-content-between mb-2 flex-wrap gap-2">
              <div class="d-flex align-items-center gap-2">
                <i class="bi bi-calendar-check text-primary fs-5" aria-hidden="true"></i>
                <h6 class="fw-semibold mb-0">{{ localeStore.currentLocale === 'id' ? 'Jadwal & Tugas Hari Ini' : "Today's Schedule & Chores" }}</h6>
                <span class="badge bg-primary-subtle text-primary rounded-pill">
                  {{ todayTasks.length }}
                </span>
              </div>
              <router-link to="/scheduler" class="btn btn-sm btn-outline-primary">
                {{ localeStore.currentLocale === 'id' ? 'Buka Jadwal' : 'Open Scheduler' }}
              </router-link>
            </div>

            <div v-if="todayTasks.length === 0" class="text-muted small py-2">
              <i class="bi bi-check2-circle text-success me-1" aria-hidden="true"></i>
              {{ localeStore.currentLocale === 'id' ? 'Tidak ada tugas terjadwal hari ini.' : 'No tasks scheduled for today.' }}
            </div>

            <div v-else class="d-flex flex-column gap-2 mt-2">
              <div
                v-for="task in todayTasks.slice(0, 3)"
                :key="task.id"
                class="d-flex align-items-center justify-content-between p-2 rounded border"
              >
                <label class="d-flex align-items-center gap-2 text-truncate mb-0 flex-grow-1" :for="`today-task-${task.id}`">
                  <input
                    :id="`today-task-${task.id}`"
                    type="checkbox"
                    class="form-check-input mt-0"
                    :checked="task.status === 'completed'"
                    @change="toggleTodayTask(task)"
                  />
                  <span
                    class="small fw-semibold text-truncate"
                    :class="{ 'text-decoration-line-through text-muted': task.status === 'completed' }"
                  >
                    {{ task.title }}
                  </span>
                </label>
                <div class="d-flex align-items-center gap-1 flex-shrink-0 ms-2">
                  <span v-if="task.start_time" class="badge bg-secondary-subtle text-secondary small">
                    {{ task.start_time }}
                  </span>
                  <span
                    v-if="task.category"
                    class="badge small text-white"
                    :style="{ backgroundColor: task.category.color }"
                  >
                    {{ task.category.name }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Col 2: Today's Menu & Expiring Groceries -->
      <div class="col-12 col-lg-6">
        <div class="stat-card p-3 h-100 d-flex flex-column justify-content-between">
          <div>
            <div class="d-flex align-items-center justify-content-between mb-2 flex-wrap gap-2">
              <div class="d-flex align-items-center gap-2">
                <i class="bi bi-egg-fried text-warning fs-5" aria-hidden="true"></i>
                <h6 class="fw-semibold mb-0">{{ localeStore.currentLocale === 'id' ? 'Menu Hari Ini & Dapur' : "Today's Menu & Pantry" }}</h6>
                <span class="badge bg-warning-subtle text-warning-emphasis rounded-pill">
                  {{ mealPlanStore.todayMeals.length }} {{ localeStore.currentLocale === 'id' ? 'menu' : 'meals' }}
                </span>
              </div>
              <router-link to="/meals" class="btn btn-sm btn-outline-primary">
                {{ localeStore.currentLocale === 'id' ? 'Buka Menu & Dapur' : 'Open Meals' }}
              </router-link>
            </div>

            <!-- Expiring Alert Bar -->
            <div v-if="pantryStore.expiringCount > 0" class="alert alert-warning py-1 px-2 mb-2 d-flex align-items-center justify-content-between gap-2 small">
              <span class="text-truncate">
                <i class="bi bi-alarm me-1" aria-hidden="true"></i>
                <strong>{{ pantryStore.expiringCount }}</strong> {{ localeStore.currentLocale === 'id' ? 'bahan perlu segera dimasak' : 'pantry items expiring soon' }}
              </span>
              <router-link to="/meals" class="btn btn-xs btn-outline-warning flex-shrink-0">
                {{ localeStore.currentLocale === 'id' ? 'Cek Stok' : 'Review Pantry' }}
              </router-link>
            </div>

            <!-- Today's Planned Meals List -->
            <div v-if="mealPlanStore.todayMeals.length === 0" class="text-muted small py-2">
              <i class="bi bi-cup-hot text-muted me-1" aria-hidden="true"></i>
              {{ localeStore.currentLocale === 'id' ? 'Belum ada menu makan yang dijadwalkan hari ini.' : 'No meals planned for today.' }}
              <router-link to="/meals" class="fw-semibold ms-1">
                {{ localeStore.currentLocale === 'id' ? 'Jadwalkan Menu' : 'Plan a Meal' }}
              </router-link>
            </div>

            <div v-else class="d-flex flex-column gap-2 mt-2">
              <div
                v-for="meal in mealPlanStore.todayMeals.slice(0, 3)"
                :key="meal.id"
                class="d-flex align-items-center justify-content-between p-2 rounded border"
              >
                <label class="d-flex align-items-center gap-2 text-truncate mb-0 flex-grow-1" :for="`today-meal-${meal.id}`">
                  <input
                    :id="`today-meal-${meal.id}`"
                    type="checkbox"
                    class="form-check-input mt-0"
                    :checked="meal.is_completed"
                    @change="toggleTodayMeal(meal)"
                  />
                  <span
                    class="small fw-semibold text-truncate"
                    :class="{ 'text-decoration-line-through text-muted': meal.is_completed }"
                  >
                    {{ meal.recipe_title }}
                  </span>
                </label>
                <div class="d-flex align-items-center gap-1 flex-shrink-0 ms-2">
                  <span class="badge bg-body-secondary text-body-secondary small text-capitalize">
                    {{ meal.meal_type }}
                  </span>
                  <span v-if="meal.assigned_member" class="badge bg-primary-subtle text-primary small">
                    {{ meal.assigned_member.name }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Maintenance & Warranty Alert Ribbon -->
    <div v-if="assetStore.overdueSchedulesCount > 0 || assetStore.dueSoonSchedulesCount > 0 || assetStore.expiringWarrantiesCount > 0" class="stat-card mb-4 p-3">
      <div class="d-flex align-items-center justify-content-between flex-wrap gap-2">
        <div class="d-flex align-items-center gap-3">
          <div class="stat-icon" style="background: var(--warning-soft); color: var(--warning-ink);" aria-hidden="true">
            <i class="bi bi-house-gear"></i>
          </div>
          <div>
            <h6 class="fw-semibold mb-1">
              {{ localeStore.currentLocale === 'id' ? 'Pemeliharaan & Garansi Aset' : 'Asset Maintenance & Warranties' }}
            </h6>
            <div class="d-flex flex-wrap gap-1">
              <span v-if="assetStore.overdueSchedulesCount > 0" class="badge bg-danger-subtle text-danger border border-danger-subtle">
                <i class="bi bi-exclamation-triangle me-1" aria-hidden="true"></i>{{ assetStore.overdueSchedulesCount }} {{ localeStore.currentLocale === 'id' ? 'servis terlambat' : 'overdue service' }}
              </span>
              <span v-if="assetStore.dueSoonSchedulesCount > 0" class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">
                <i class="bi bi-clock-history me-1" aria-hidden="true"></i>{{ assetStore.dueSoonSchedulesCount }} {{ localeStore.currentLocale === 'id' ? 'jatuh tempo minggu ini' : 'due this week' }}
              </span>
              <span v-if="assetStore.expiringWarrantiesCount > 0" class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">
                <i class="bi bi-shield-exclamation me-1" aria-hidden="true"></i>{{ assetStore.expiringWarrantiesCount }} {{ localeStore.currentLocale === 'id' ? 'garansi habis <30 hari' : 'warranties expiring <30d' }}
              </span>
            </div>
          </div>
        </div>
        <router-link to="/assets" class="btn btn-sm btn-outline-primary">
          {{ localeStore.currentLocale === 'id' ? 'Buka Aset & Servis' : 'Open Assets' }}
        </router-link>
      </div>
    </div>

    <!-- Charts Row -->
    <div id="tour-charts" class="row g-3 mb-4">
      <div class="col-lg-4">
        <div class="chart-card h-100">
          <h6><i class="bi bi-pie-chart me-2" aria-hidden="true"></i>{{ $t('dashboard.expenseByCategory') }}</h6>
          <div v-if="isLoading" class="state-block" style="height: 300px;">
            <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
            <span class="small">{{ $t('common.loading') }}</span>
          </div>
          <div v-else-if="hasPieData" style="position: relative; height: 300px;">
            <canvas ref="pieChart"></canvas>
          </div>
          <div v-else class="state-block" style="height: 300px;">
            <i class="bi bi-pie-chart" aria-hidden="true"></i>
            <span class="small">{{ $t('dashboard.noTransactions') }}</span>
          </div>
        </div>
      </div>
      <div class="col-lg-8">
        <div class="chart-card h-100">
          <h6><i class="bi bi-bar-chart me-2" aria-hidden="true"></i>{{ $t('dashboard.incomeVsExpense', { year: selectedYear }) }}</h6>
          <div v-if="isLoading" class="state-block" style="height: 300px;">
            <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
            <span class="small">{{ $t('common.loading') }}</span>
          </div>
          <div v-else-if="hasBarData" style="position: relative; height: 300px;">
            <canvas ref="barChart"></canvas>
          </div>
          <div v-else class="state-block" style="height: 300px;">
            <i class="bi bi-bar-chart" aria-hidden="true"></i>
            <span class="small">{{ $t('dashboard.noTransactions') }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="row g-3">
      <div class="col-lg-6">
        <div class="chart-card">
          <h6><i class="bi bi-graph-up me-2" aria-hidden="true"></i>{{ $t('dashboard.expenseTrend') }}</h6>
          <div v-if="isLoading" class="state-block" style="height: 300px;">
            <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
            <span class="small">{{ $t('common.loading') }}</span>
          </div>
          <div v-else-if="hasLineData" style="position: relative; height: 300px;">
            <canvas ref="lineChart"></canvas>
          </div>
          <div v-else class="state-block" style="height: 300px;">
            <i class="bi bi-graph-up" aria-hidden="true"></i>
            <span class="small">{{ $t('dashboard.noTransactions') }}</span>
          </div>
        </div>
      </div>
      <div class="col-lg-6">
        <div class="chart-card">
          <h6><i class="bi bi-cash-stack me-2" aria-hidden="true"></i>{{ $t('dashboard.netWorthGrowth') }}</h6>
          <div v-if="isLoading" class="state-block" style="height: 300px;">
            <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
            <span class="small">{{ $t('common.loading') }}</span>
          </div>
          <div v-else-if="hasNetWorthData" style="position: relative; height: 300px;">
            <canvas ref="netWorthChart"></canvas>
          </div>
          <div v-else class="state-block" style="height: 300px;">
            <i class="bi bi-cash-stack" aria-hidden="true"></i>
            <span class="small">{{ $t('dashboard.noNetWorth') }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue';
import Chart from 'chart.js/auto';
import { useDashboard } from '../composables/useDashboard';
import { formatRupiah } from '../utils/currency';
import SkeletonLoader from '../components/SkeletonLoader.vue';
import { useCountUp } from '../composables/useCountUp';
import { useTour } from '../composables/useTour';
import { dashboardTourSteps } from '../tours/dashboardTour';
import { useLocaleStore } from '../stores/locale';
import { useSchedulerTaskStore } from '../stores/schedulerTask';
import { useAuthStore } from '../stores/auth';
import { useMealPlanStore } from '../stores/mealPlan';
import { usePantryStore } from '../stores/pantry';
import { useAssetStore } from '../stores/assets';
import { getTodayDateString } from '../utils/schedulerDate';

const now = new Date();
const showInsights = ref(false);
const localeStore = useLocaleStore();
const schedulerTaskStore = useSchedulerTaskStore();
const mealPlanStore = useMealPlanStore();
const pantryStore = usePantryStore();
const assetStore = useAssetStore();
const authStore = useAuthStore();

const todayTasks = computed(() => {
  const today = getTodayDateString();
  return (schedulerTaskStore.tasks || []).filter((t) => t.task_date === today && !t.is_deleted);
});

async function toggleTodayTask(task) {
  await schedulerTaskStore.toggleStatus(task.id);
}

async function toggleTodayMeal(meal) {
  await mealPlanStore.toggleCompleted(meal.id, !meal.is_completed);
}

const selectedMonth = ref(now.getMonth() + 1);
const selectedYear = ref(now.getFullYear());

const { data: dashboardData, isLoading, isError, refetch: refetchDashboard } = useDashboard(selectedMonth, selectedYear);

const months = computed(() => [
  { value: 1, label: localeStore.t('dashboard.months.1') },
  { value: 2, label: localeStore.t('dashboard.months.2') },
  { value: 3, label: localeStore.t('dashboard.months.3') },
  { value: 4, label: localeStore.t('dashboard.months.4') },
  { value: 5, label: localeStore.t('dashboard.months.5') },
  { value: 6, label: localeStore.t('dashboard.months.6') },
  { value: 7, label: localeStore.t('dashboard.months.7') },
  { value: 8, label: localeStore.t('dashboard.months.8') },
  { value: 9, label: localeStore.t('dashboard.months.9') },
  { value: 10, label: localeStore.t('dashboard.months.10') },
  { value: 11, label: localeStore.t('dashboard.months.11') },
  { value: 12, label: localeStore.t('dashboard.months.12') },
]);
const years = Array.from({ length: 5 }, (_, i) => now.getFullYear() - 2 + i);

const currentMonthLabel = computed(() => {
  const m = months.value.find(m => m.value === selectedMonth.value);
  return `${m?.label ?? ''} ${selectedYear.value}`;
});

const summary = ref({ total_balance: 0, monthly_income: 0, monthly_expense: 0, monthly_net: 0 });

const displayTotalBalance = useCountUp(computed(() => summary.value.total_balance));
const displayMonthlyIncome = useCountUp(computed(() => summary.value.monthly_income));
const displayMonthlyExpense = useCountUp(computed(() => summary.value.monthly_expense));
const displayMonthlyNet = useCountUp(computed(() => summary.value.monthly_net));

const insights = ref([]);
const pieChart = ref(null);
const barChart = ref(null);
const lineChart = ref(null);
const netWorthChart = ref(null);

const hasPieData = ref(false);
const hasBarData = ref(false);
const hasLineData = ref(false);
const hasNetWorthData = ref(false);

let pieInstance, barInstance, lineInstance, netWorthInstance;

function getChartColors() {
  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  return {
    textColor: isDark ? '#a7adb4' : '#59615b',
    gridColor: isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(29, 36, 32, 0.08)',
    brandColor: isDark ? '#8fb3d9' : '#22405e',
    brandFill: isDark ? 'rgba(143, 179, 217, 0.2)' : 'rgba(34, 64, 94, 0.14)',
    incomeColor: isDark ? '#5cc08a' : '#1e7a4c',
    expenseColor: isDark ? '#f08a78' : '#b23a2a',
    expenseFill: isDark ? 'rgba(240, 138, 120, 0.2)' : 'rgba(178, 58, 42, 0.14)',
  };
}

async function updateCharts(d) {
  if (!d) return;

  if (pieInstance) { pieInstance.destroy(); pieInstance = null; }
  if (barInstance) { barInstance.destroy(); barInstance = null; }
  if (lineInstance) { lineInstance.destroy(); lineInstance = null; }
  if (netWorthInstance) { netWorthInstance.destroy(); netWorthInstance = null; }

  summary.value = {
    total_balance: d.total_balance || 0,
    monthly_income: d.monthly_income || 0,
    monthly_expense: d.monthly_expense || 0,
    monthly_net: d.monthly_net || 0
  };

  insights.value = d.insights || [];

  const monthNames = [
    localeStore.t('dashboard.monthsAbbr.1'),
    localeStore.t('dashboard.monthsAbbr.2'),
    localeStore.t('dashboard.monthsAbbr.3'),
    localeStore.t('dashboard.monthsAbbr.4'),
    localeStore.t('dashboard.monthsAbbr.5'),
    localeStore.t('dashboard.monthsAbbr.6'),
    localeStore.t('dashboard.monthsAbbr.7'),
    localeStore.t('dashboard.monthsAbbr.8'),
    localeStore.t('dashboard.monthsAbbr.9'),
    localeStore.t('dashboard.monthsAbbr.10'),
    localeStore.t('dashboard.monthsAbbr.11'),
    localeStore.t('dashboard.monthsAbbr.12')
  ];

  const fallbackPalette = ['#22405e', '#d49a1f', '#1e7a4c', '#b23a2a', '#59615b', '#3f6d8f'];
  const pieData = (d.category_breakdown || []).map((x, i) => ({
    category: x.category_name,
    total: x.total,
    color: x.color || fallbackPalette[i % fallbackPalette.length]
  }));

  const barData = (d.six_month_trend || []).map(x => ({
    month: `${monthNames[x.month - 1]} ${x.year}`,
    income: x.income,
    expense: x.expense
  }));
  const lineData = barData;

  let currentBalance = summary.value.total_balance;
  const netWorthData = [];

  for (let i = barData.length - 1; i >= 0; i--) {
    const monthData = barData[i];
    netWorthData.unshift({
      month: monthData.month,
      balance: currentBalance
    });
    const netIncome = monthData.income - monthData.expense;
    currentBalance = currentBalance - netIncome;
  }

  hasPieData.value = pieData.length > 0;
  hasBarData.value = barData.some(x => x.income > 0 || x.expense > 0);
  hasLineData.value = lineData.some(x => x.expense > 0);
  hasNetWorthData.value = netWorthData.length > 0;

  await nextTick();

  const colors = getChartColors();
  const prefersReducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const animDuration = prefersReducedMotion ? 0 : 400;

  requestAnimationFrame(() => {
    if (hasPieData.value && pieChart.value) {
      pieInstance = new Chart(pieChart.value, {
        type: 'pie',
        data: {
          labels: pieData.map(d => d.category),
          datasets: [{
            data: pieData.map(d => d.total),
            backgroundColor: pieData.map(d => d.color),
            borderColor: pieData.map(d => d.color),
            borderWidth: 1
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          animation: { duration: animDuration },
          plugins: {
            legend: {
              position: 'bottom',
              labels: { padding: 16, color: colors.textColor }
            }
          }
        },
      });
    }

    if (hasBarData.value && barChart.value) {
      barInstance = new Chart(barChart.value, {
        type: 'bar',
        data: {
          labels: barData.map(d => d.month),
          datasets: [
            { label: localeStore.t('common.income'), data: barData.map(d => d.income), backgroundColor: colors.incomeColor, borderColor: colors.incomeColor, borderWidth: 1, borderRadius: 4 },
            { label: localeStore.t('common.expense'), data: barData.map(d => d.expense), backgroundColor: colors.expenseColor, borderColor: colors.expenseColor, borderWidth: 1, borderRadius: 4 },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          animation: { duration: animDuration },
          plugins: {
            legend: { position: 'top', labels: { color: colors.textColor } }
          },
          scales: {
            x: { ticks: { color: colors.textColor }, grid: { color: colors.gridColor } },
            y: { beginAtZero: true, ticks: { color: colors.textColor }, grid: { color: colors.gridColor } }
          }
        },
      });
    }

    if (hasLineData.value && lineChart.value) {
      lineInstance = new Chart(lineChart.value, {
        type: 'line',
        data: {
          labels: lineData.map(d => d.month),
          datasets: [{
            label: localeStore.t('common.expense'),
            data: lineData.map(d => d.expense),
            borderColor: colors.expenseColor,
            backgroundColor: colors.expenseFill,
            fill: true,
            tension: 0.3,
            pointRadius: 4,
            pointBackgroundColor: colors.expenseColor,
            pointBorderColor: colors.expenseColor,
            pointBorderWidth: 1
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          animation: { duration: animDuration },
          plugins: { legend: { display: false } },
          scales: {
            x: { ticks: { color: colors.textColor }, grid: { color: colors.gridColor } },
            y: { beginAtZero: true, ticks: { color: colors.textColor }, grid: { color: colors.gridColor } }
          }
        },
      });
    }

    if (hasNetWorthData.value && netWorthChart.value) {
      netWorthInstance = new Chart(netWorthChart.value, {
        type: 'line',
        data: {
          labels: netWorthData.map(d => d.month),
          datasets: [{
            label: localeStore.t('dashboard.netWorthGrowth'),
            data: netWorthData.map(d => d.balance),
            borderColor: colors.brandColor,
            backgroundColor: colors.brandFill,
            fill: true,
            tension: 0.3,
            pointRadius: 4,
            pointBackgroundColor: colors.brandColor,
            pointBorderColor: colors.brandColor,
            pointBorderWidth: 1
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          animation: { duration: animDuration },
          plugins: { legend: { display: false } },
          scales: {
            x: { ticks: { color: colors.textColor }, grid: { color: colors.gridColor } },
            y: { beginAtZero: false, ticks: { color: colors.textColor }, grid: { color: colors.gridColor } }
          }
        },
      });
    }
  });
}

const { startTour, startAutoTour } = useTour('dashboard');
const handleStartTour = () => startTour(dashboardTourSteps);

watch(dashboardData, (newData) => {
  if (newData) {
    updateCharts(newData);
  }
});

watch(() => localeStore.currentLocale, () => {
  if (dashboardData.value) {
    updateCharts(dashboardData.value);
  }
});

function handleThemeChanged() {
  if (dashboardData.value) {
    updateCharts(dashboardData.value);
  }
}

onMounted(() => {
  if (dashboardData.value) {
    updateCharts(dashboardData.value);
  }
  startAutoTour(dashboardTourSteps);
  window.addEventListener('start-dashboard-tour', handleStartTour);
  window.addEventListener('theme-changed', handleThemeChanged);

  schedulerTaskStore.fetchTasks(authStore.familyId);
  mealPlanStore.fetchCurrentWeek();
  pantryStore.fetchItems();
  assetStore.fetchSchedules();
  assetStore.fetchWarranties();
});

onUnmounted(() => {
  window.removeEventListener('start-dashboard-tour', handleStartTour);
  window.removeEventListener('theme-changed', handleThemeChanged);
  if (pieInstance) pieInstance.destroy();
  if (barInstance) barInstance.destroy();
  if (lineInstance) lineInstance.destroy();
  if (netWorthInstance) netWorthInstance.destroy();
});
</script>
