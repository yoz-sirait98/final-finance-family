<template>
  <div class="dashboard-wrapper" @keydown.esc="closeAllMenus">
    <a href="#main-content" class="visually-hidden-focusable">{{ localeStore.currentLocale === 'id' ? 'Lewati ke konten' : 'Skip to content' }}</a>

    <!-- Sidebar Overlay (Mobile) -->
    <button
      type="button"
      class="sidebar-overlay"
      :class="{ active: mobileOpen }"
      :aria-hidden="!mobileOpen"
      tabindex="-1"
      :aria-label="localeStore.currentLocale === 'id' ? 'Tutup menu' : 'Close menu'"
      @click="mobileOpen = false"
    ></button>

    <!-- Sidebar -->
    <aside id="app-sidebar" class="sidebar" :class="{ collapsed: sidebarCollapsed, 'mobile-open': mobileOpen }">
      <router-link to="/" class="sidebar-brand" @click="closeMobile" @dblclick="router.push('/gem')">
        <svg class="brand-icon" width="28" height="28" viewBox="0 0 64 64" aria-hidden="true">
          <rect x="1" y="1" width="62" height="62" rx="13.5" fill="#22405E" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
          <path d="M32 11 L54 30 Q55 31 53.5 31 L48 31 L48 50 Q48 52 46 52 L18 52 Q16 52 16 50 L16 31 L10.5 31 Q9 31 10 30 Z" fill="#F6F4EE"/>
          <rect x="23" y="34" width="18" height="2.8" rx="1.4" fill="#22405E"/>
          <rect x="23" y="40.5" width="18" height="2.8" rx="1.4" fill="#D49A1F"/>
          <rect x="23" y="45.5" width="18" height="2.8" rx="1.4" fill="#D49A1F"/>
        </svg>
        <span class="brand-text">{{ $t('nav.brand') }}</span>
      </router-link>

      <nav class="sidebar-nav" :aria-label="localeStore.currentLocale === 'id' ? 'Navigasi utama' : 'Main navigation'">
        <span class="sidebar-section-title">{{ $t('nav.main') }}</span>
        <div class="nav-item">
          <router-link to="/" class="nav-link" @click="closeMobile">
            <i class="bi bi-grid-1x2"></i>
            <span class="nav-text">{{ $t('nav.dashboard') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/transactions" class="nav-link" @click="closeMobile">
            <i class="bi bi-arrow-left-right"></i>
            <span class="nav-text">{{ $t('nav.transactions') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/calendar" class="nav-link" @click="closeMobile">
            <i class="bi bi-calendar3"></i>
            <span class="nav-text">{{ $t('nav.calendar') || 'Calendar' }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/scheduler" class="nav-link" @click="closeMobile">
            <i class="bi bi-calendar-check"></i>
            <span class="nav-text">{{ $t('nav.scheduler') || 'Scheduler & Chores' }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/accounts" class="nav-link" @click="closeMobile">
            <i class="bi bi-bank"></i>
            <span class="nav-text">{{ $t('nav.accounts') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/shopping" class="nav-link" @click="closeMobile">
            <i class="bi bi-cart"></i>
            <span class="nav-text">{{ $t('shopping.title') }}</span>
            <span v-if="pendingShoppingCount > 0" class="nav-count">{{ pendingShoppingCount }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/meals" class="nav-link" @click="closeMobile">
            <i class="bi bi-egg-fried"></i>
            <span class="nav-text">{{ $t('nav.meals') || 'Meals & Pantry' }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/assets" class="nav-link" @click="closeMobile">
            <i class="bi bi-house-gear"></i>
            <span class="nav-text">{{ $t('nav.assets') || 'Assets & Maintenance' }}</span>
            <span v-if="overdueAssetsCount > 0" class="nav-count">{{ overdueAssetsCount }}</span>
          </router-link>
        </div>

        <span class="sidebar-section-title">{{ $t('nav.management') }}</span>
        <div class="nav-item">
          <router-link to="/categories" class="nav-link" @click="closeMobile">
            <i class="bi bi-tags"></i>
            <span class="nav-text">{{ $t('nav.categories') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/budgets" class="nav-link" @click="closeMobile">
            <i class="bi bi-pie-chart"></i>
            <span class="nav-text">{{ $t('nav.budgets') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/goals" class="nav-link" @click="closeMobile">
            <i class="bi bi-trophy"></i>
            <span class="nav-text">{{ $t('nav.goals') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/projects" class="nav-link" @click="closeMobile">
            <i class="bi bi-briefcase"></i>
            <span class="nav-text">{{ $t('nav.projectPockets') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/recurring" class="nav-link" @click="closeMobile">
            <i class="bi bi-arrow-repeat"></i>
            <span class="nav-text">{{ $t('nav.recurring') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/members" class="nav-link" @click="closeMobile">
            <i class="bi bi-people"></i>
            <span class="nav-text">{{ $t('nav.members') }}</span>
          </router-link>
        </div>

        <span class="sidebar-section-title">{{ $t('nav.analytics') }}</span>
        <div class="nav-item">
          <router-link to="/reports" class="nav-link" @click="closeMobile">
            <i class="bi bi-bar-chart-line"></i>
            <span class="nav-text">{{ $t('nav.reports') }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/ai" class="nav-link" @click="closeMobile">
            <i class="bi bi-chat-square-text"></i>
            <span class="nav-text">{{ $t('nav.aiadvisor') || 'AI Advisor' }}</span>
          </router-link>
        </div>
        <div class="nav-item">
          <router-link to="/settings" class="nav-link" @click="closeMobile">
            <i class="bi bi-gear"></i>
            <span class="nav-text">{{ $t('nav.settings') }}</span>
          </router-link>
        </div>
      </nav>
    </aside>

    <!-- Top Navbar -->
    <header class="top-navbar" :class="{ 'sidebar-collapsed': sidebarCollapsed }">
      <div class="d-flex align-items-center gap-2">
        <button
          type="button"
          class="toggle-btn"
          aria-controls="app-sidebar"
          :aria-expanded="isMobileViewport ? mobileOpen : !sidebarCollapsed"
          :aria-label="localeStore.currentLocale === 'id' ? 'Buka atau tutup menu' : 'Toggle menu'"
          @click="toggleSidebar"
        >
          <i class="bi bi-list" aria-hidden="true"></i>
        </button>
        <span class="top-navbar-title d-none d-md-block">{{ currentPageTitle }}</span>
      </div>

      <div class="d-flex align-items-center gap-1 gap-sm-2">

        <!-- Install PWA Button -->
        <InstallPwa />

        <!-- Theme Toggle Button -->
        <button
          type="button"
          class="toggle-btn"
          @click="toggleTheme"
          :aria-label="themeToggleLabel"
          :title="themeToggleLabel"
        >
          <i class="bi" :class="theme === 'dark' ? 'bi-sun' : 'bi-moon'" aria-hidden="true"></i>
        </button>

        <!-- Tour Help Button -->
        <button
          v-if="hasTourForRoute"
          id="tour-help-btn"
          type="button"
          class="toggle-btn tour-help-btn d-none d-sm-inline-flex"
          @click="triggerTour"
          :aria-label="$t('nav.replayTour')"
          :title="$t('nav.replayTour')"
        >
          <i class="bi bi-question-circle" aria-hidden="true"></i>
        </button>

        <!-- Language Dropdown -->
        <div class="vue-dropdown" ref="langDropdownRef">
          <button
            type="button"
            class="toggle-btn"
            aria-haspopup="true"
            :aria-expanded="langOpen"
            :aria-label="localeStore.currentLocale === 'id' ? 'Ganti bahasa' : 'Change language'"
            :title="localeStore.currentLocale === 'id' ? 'Ganti bahasa' : 'Change language'"
            @click.stop="toggleLang"
          >
            <i class="bi bi-translate" aria-hidden="true"></i>
          </button>
          <div v-show="langOpen" class="vue-dropdown-menu" style="min-width: 160px; right: 0">
            <div class="vue-dropdown-header">
              {{ localeStore.currentLocale === 'id' ? 'Bahasa' : 'Language' }}
            </div>
            <button
              type="button"
              class="vue-dropdown-item d-flex align-items-center justify-content-between w-100 border-0 bg-transparent text-start"
              @click="changeLang('en')"
            >
              <span lang="en">English</span>
              <i v-if="localeStore.currentLocale === 'en'" class="bi bi-check-lg text-primary" aria-hidden="true"></i>
            </button>
            <button
              type="button"
              class="vue-dropdown-item d-flex align-items-center justify-content-between w-100 border-0 bg-transparent text-start"
              @click="changeLang('id')"
            >
              <span lang="id">Bahasa Indonesia</span>
              <i v-if="localeStore.currentLocale === 'id'" class="bi bi-check-lg text-primary" aria-hidden="true"></i>
            </button>
          </div>
        </div>

        <!-- Alerts Hub Bell -->
        <div class="vue-dropdown" ref="bellDropdownRef">
          <button
            id="tour-bell-icon"
            type="button"
            class="toggle-btn position-relative"
            aria-haspopup="true"
            :aria-expanded="bellOpen"
            :aria-label="totalAlertsCount > 0 ? `${$t('nav.alertsHub')} (${totalAlertsCount})` : $t('nav.alertsHub')"
            :title="$t('nav.alertsHub')"
            @click.stop="toggleBell"
          >
            <i class="bi bi-bell" aria-hidden="true"></i>
            <span v-if="totalAlertsCount > 0" class="alert-dot" aria-hidden="true">{{ totalAlertsCount > 99 ? '99+' : totalAlertsCount }}</span>
          </button>
          <div v-show="bellOpen" class="vue-dropdown-menu alerts-menu">
            <div class="vue-dropdown-header d-flex align-items-center justify-content-between">
              <span class="fw-semibold" style="color: var(--ink)">{{ $t('nav.alertsHub') }}</span>
              <span v-if="totalAlertsCount > 0" class="small">{{ totalAlertsCount }}</span>
            </div>

            <!-- Category filter: real tabs that filter the feed below -->
            <div class="alerts-tabs" role="tablist" :aria-label="$t('nav.alertsHub')">
              <button
                v-for="tab in alertTabs"
                :key="tab.key"
                type="button"
                role="tab"
                class="alerts-tab"
                :class="{ active: alertTab === tab.key }"
                :aria-selected="alertTab === tab.key"
                @click.stop="alertTab = tab.key"
              >
                {{ tab.label }} <span class="alerts-tab-count">{{ tab.count }}</span>
              </button>
            </div>

            <!-- Alerts Feed -->
            <div class="alerts-feed" role="tabpanel">
              <div v-if="!filteredAlerts.length" class="state-block small">
                <i class="bi bi-bell-slash" aria-hidden="true"></i>
                {{ $t('nav.noAlertsFound') }}
              </div>
              <button
                v-for="(item, idx) in filteredAlerts"
                :key="idx"
                type="button"
                class="vue-dropdown-item alerts-item"
                @click="handleAlertClick(item)"
              >
                <i class="bi mt-1" :class="item.iconClass" style="font-size: 1.05rem;" aria-hidden="true"></i>
                <span class="flex-grow-1 min-w-0 d-block">
                  <span class="d-flex align-items-center justify-content-between gap-2">
                    <span class="fw-semibold text-truncate small" :class="item.titleClass">{{ item.title }}</span>
                    <span class="badge flex-shrink-0" :class="item.badgeClass" style="font-size: 0.68rem;">{{ item.categoryLabel }}</span>
                  </span>
                  <span class="d-block text-muted line-clamp-2" style="font-size: 0.78rem;">{{ item.message }}</span>
                </span>
              </button>
            </div>
          </div>
        </div>

        <!-- User Dropdown -->
        <div class="vue-dropdown" ref="userDropdownRef">
          <button
            type="button"
            class="user-btn"
            aria-haspopup="true"
            :aria-expanded="userOpen"
            :aria-label="authStore.userName || (localeStore.currentLocale === 'id' ? 'Akun' : 'Account')"
            @click.stop="toggleUser"
          >
            <span class="user-initial" aria-hidden="true">{{ userInitial }}</span>
            <span class="d-none d-md-inline text-truncate" style="max-width: 140px">{{ authStore.userName }}</span>
            <i class="bi bi-chevron-down small d-none d-md-inline" aria-hidden="true"></i>
          </button>
          <div v-show="userOpen" class="vue-dropdown-menu" style="right:0; min-width:180px">
            <div class="vue-dropdown-header small text-muted">
              {{ authStore.userName }}
            </div>
            <router-link to="/settings" class="vue-dropdown-item" @click="userOpen = false">
              <i class="bi bi-gear me-2" aria-hidden="true"></i>{{ $t('nav.settings') }}
            </router-link>
            <div class="vue-dropdown-divider"></div>
            <button type="button" class="vue-dropdown-item text-danger" @click="handleLogout">
              <i class="bi bi-box-arrow-right me-2" aria-hidden="true"></i>{{ $t('nav.logout') }}
            </button>
          </div>
        </div>

      </div>
    </header>

    <!-- Main Content -->
    <main id="main-content" class="main-content" tabindex="-1" :class="{ 'sidebar-collapsed': sidebarCollapsed }">
      <router-view />
    </main>

    <GoalNotificationModal />
    <AlarmModal />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '../stores/auth';
import { useBudgetStore } from '../stores/budgets';
import { useTourStore } from '../stores/tour';
import { useLocaleStore } from '../stores/locale';
import GoalNotificationModal from '../components/GoalNotificationModal.vue';
import AlarmModal from '../components/scheduler/AlarmModal.vue';
import InstallPwa from '../components/InstallPwa.vue';
import { goalService } from '../services/goalService';
import { supabase } from '../lib/supabase';
import { useSchedulerAlarmStore } from '../stores/schedulerAlarm';
import { reminderService } from '../services/scheduler/reminderService';
import { schedulerSyncService } from '../services/scheduler/schedulerSyncService';
import { useAssetStore } from '../stores/assets';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const budgetStore = useBudgetStore();
const tourStore = useTourStore();
const localeStore = useLocaleStore();
const assetStore = useAssetStore();

// Map route names to the eventBus key used by each page
const PAGE_TOUR_EVENTS = {
  Dashboard: 'start-dashboard-tour',
  Transactions: 'start-transactions-tour',
  Budgets: 'start-budgets-tour',
  Goals: 'start-goals-tour',
  Accounts: 'start-accounts-tour',
  Reports: 'start-reports-tour',
  Recurring: 'start-recurring-tour',
  Calendar: 'start-calendar-tour',
  Shopping: 'start-shopping-tour',
  ShoppingDetail: 'start-shoppingdetail-tour',
  Categories: 'start-categories-tour',
  ProjectPockets: 'start-projects-tour',
  Members: 'start-members-tour',
  Settings: 'start-settings-tour',
  Ai: 'start-ai-tour',
};

function triggerTour() {
  const eventName = PAGE_TOUR_EVENTS[route.name];
  if (eventName) {
    // Reset seen so the tour will re-run
    tourStore.resetPage(route.name?.toLowerCase());
    window.dispatchEvent(new CustomEvent(eventName));
  }
}

const POLL_INTERVAL_MS = 120000; // 2 minutes
const routeNamesToPollAlerts = ['Dashboard', 'Budgets', 'Transactions', 'Recurring'];

import { useThemeStore } from '../stores/theme';
import { storeToRefs } from 'pinia';

const themeStore = useThemeStore();
const { currentTheme: theme } = storeToRefs(themeStore);

const sidebarCollapsed = ref(false);
const mobileOpen = ref(false);
const bellOpen = ref(false);
const userOpen = ref(false);
const langOpen = ref(false);

function closeAllMenus() {
  bellOpen.value = false;
  userOpen.value = false;
  langOpen.value = false;
  mobileOpen.value = false;
}

const isMobileViewport = ref(typeof window !== 'undefined' && window.innerWidth < 992);
function handleResize() {
  isMobileViewport.value = window.innerWidth < 992;
}

const hasTourForRoute = computed(() => Boolean(PAGE_TOUR_EVENTS[route.name]));

const themeToggleLabel = computed(() => {
  const isId = localeStore.currentLocale === 'id';
  if (theme.value === 'dark') return isId ? 'Ganti ke mode terang' : 'Switch to light mode';
  return isId ? 'Ganti ke mode gelap' : 'Switch to dark mode';
});

const userInitial = computed(() => (authStore.userName || '?').trim().charAt(0).toUpperCase() || '?');

function toggleTheme() {
  themeStore.toggleTheme();
  window.dispatchEvent(new CustomEvent('theme-changed', { detail: theme.value }));
}

const bellDropdownRef = ref(null);
const userDropdownRef = ref(null);
const langDropdownRef = ref(null);

let pollTimer = null;
const pendingShoppingCount = ref(0);
let shoppingSub = null;

// Alerts Hub state
const alertTab = ref('all');
const goalAlertsList = ref([]);
const shoppingAlertsList = ref([]);

const budgetAlertsList = computed(() => {
  const isId = localeStore.currentLocale === 'id';
  return (budgetStore.alerts || []).map(a => ({
    category: 'budget',
    categoryLabel: isId ? 'Anggaran' : 'Budget',
    title: a.category?.name || (isId ? 'Peringatan Anggaran' : 'Budget Warning'),
    message: isId 
      ? `Terpakai ${a.percentage?.toFixed(1)}% (Rp ${Number(a.spent || 0).toLocaleString('id-ID')} dari Rp ${Number(a.amount || 0).toLocaleString('id-ID')})`
      : `Used ${a.percentage?.toFixed(1)}% (Rp ${Number(a.spent || 0).toLocaleString()} of Rp ${Number(a.amount || 0).toLocaleString()})`,
    iconClass: 'bi-exclamation-triangle-fill text-danger',
    titleClass: 'text-danger',
    badgeClass: 'bg-danger-subtle text-danger border border-danger-subtle',
    route: '/budgets'
  }));
});

const overdueAssetsCount = computed(() => {
  return assetStore.overdueSchedulesCount || 0;
});

const maintenanceAlertsList = computed(() => {
  const isId = localeStore.currentLocale === 'id';
  const today = new Date().toISOString().split('T')[0];
  const nextWeek = new Date(Date.now() + 7 * 86400000).toISOString().split('T')[0];
  const nextMonth = new Date(Date.now() + 30 * 86400000).toISOString().split('T')[0];
  const list = [];

  (assetStore.schedules || []).forEach(s => {
    if (!s.is_active || !s.next_due_date) return;
    if (s.next_due_date < today) {
      list.push({
        category: 'maintenance',
        categoryLabel: isId ? 'Servis Terlambat' : 'Overdue Service',
        title: s.title,
        message: `${s.asset?.name || 'Aset'}: ${isId ? 'jatuh tempo' : 'due'} ${s.next_due_date}`,
        iconClass: 'bi-exclamation-triangle-fill text-danger',
        titleClass: 'text-danger',
        badgeClass: 'bg-danger-subtle text-danger border border-danger-subtle',
        route: '/assets'
      });
    } else if (s.next_due_date <= nextWeek) {
      list.push({
        category: 'maintenance',
        categoryLabel: isId ? 'Jadwal Servis' : 'Service Due Soon',
        title: s.title,
        message: `${s.asset?.name || 'Aset'}: ${isId ? 'segera jatuh tempo' : 'due soon'} ${s.next_due_date}`,
        iconClass: 'bi-clock-history text-warning',
        titleClass: 'text-warning-emphasis',
        badgeClass: 'bg-warning-subtle text-warning-emphasis border border-warning-subtle',
        route: '/assets'
      });
    }
  });

  (assetStore.warranties || []).forEach(w => {
    if (!w.end_date || w.status === 'expired') return;
    if (w.end_date <= nextMonth) {
      list.push({
        category: 'maintenance',
        categoryLabel: isId ? 'Garansi Segera Habis' : 'Expiring Warranty',
        title: w.provider_name || 'Garansi',
        message: `${w.asset?.name || 'Aset'}: ${isId ? 'berakhir' : 'expires'} ${w.end_date}`,
        iconClass: 'bi-shield-exclamation text-warning',
        titleClass: 'text-warning-emphasis',
        badgeClass: 'bg-warning-subtle text-warning border border-warning-subtle',
        route: '/assets'
      });
    }
  });

  return list;
});

const totalAlertsCount = computed(() => {
  return budgetAlertsList.value.length + goalAlertsList.value.length + shoppingAlertsList.value.length + maintenanceAlertsList.value.length;
});

const alertTabs = computed(() => [
  { key: 'all', label: localeStore.t('nav.allAlerts'), count: totalAlertsCount.value },
  { key: 'budget', label: localeStore.t('nav.budgetAlerts'), count: budgetAlertsList.value.length },
  { key: 'goal', label: localeStore.t('nav.goalAlerts'), count: goalAlertsList.value.length },
  { key: 'shopping', label: localeStore.t('nav.shoppingAlerts'), count: shoppingAlertsList.value.length },
  { key: 'maintenance', label: localeStore.t('nav.maintenanceAlerts') || 'Servis', count: maintenanceAlertsList.value.length },
]);

const filteredAlerts = computed(() => {
  const all = [
    ...budgetAlertsList.value,
    ...goalAlertsList.value,
    ...shoppingAlertsList.value,
    ...maintenanceAlertsList.value
  ];
  if (alertTab.value === 'all') return all;
  return all.filter(item => item.category === alertTab.value);
});

const currentPageTitle = computed(() => {
  if (!route.name) return localeStore.t('nav.dashboard');
  const key = `nav.${route.name.toLowerCase()}`;
  return localeStore.t(key);
});

async function fetchGoalAlerts() {
  try {
    const { data } = await goalService.list();
    if (!data) return;
    const isId = localeStore.currentLocale === 'id';
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const list = [];
    (data || []).forEach(g => {
      if (g.status !== 'active') return;
      const isMet = Number(g.current_amount || 0) >= Number(g.target_amount || 0);
      if (isMet) {
        list.push({
          category: 'goal',
          categoryLabel: isId ? 'Target' : 'Goal',
          title: g.name,
          message: isId 
            ? `Target Rp ${Number(g.target_amount || 0).toLocaleString('id-ID')} telah tercapai!` 
            : `Target Rp ${Number(g.target_amount || 0).toLocaleString()} reached!`,
          iconClass: 'bi-trophy-fill text-warning',
          titleClass: '',
          badgeClass: 'bg-warning-subtle text-warning-emphasis border border-warning-subtle',
          route: '/goals'
        });
      } else if (g.deadline_raw) {
        const dl = new Date(g.deadline_raw);
        dl.setHours(0, 0, 0, 0);
        const diffDays = Math.ceil((dl - today) / (1000 * 60 * 60 * 24));
        if (diffDays >= -3 && diffDays <= 7) {
          const timeStr = diffDays > 0 
            ? (isId ? `Jatuh tempo dalam ${diffDays} hari` : `Due in ${diffDays} days`)
            : (diffDays === 0 ? (isId ? 'Jatuh tempo hari ini' : 'Due today') : (isId ? `Lewat jatuh tempo ${Math.abs(diffDays)} hari` : `Overdue ${Math.abs(diffDays)} days`));
          list.push({
            category: 'goal',
            categoryLabel: isId ? 'Target' : 'Goal',
            title: g.name,
            message: `${timeStr}. ${isId ? 'Terkumpul' : 'Saved'}: Rp ${Number(g.current_amount || 0).toLocaleString('id-ID')} / Rp ${Number(g.target_amount || 0).toLocaleString('id-ID')}`,
            iconClass: diffDays < 0 ? 'bi-exclamation-circle-fill text-danger' : 'bi-flag text-primary',
            titleClass: diffDays < 0 ? 'text-danger' : 'text-primary',
            badgeClass: diffDays < 0 ? 'bg-danger-subtle text-danger' : 'bg-primary-subtle text-primary',
            route: '/goals'
          });
        }
      }
    });
    goalAlertsList.value = list;
  } catch (err) {
    console.warn('Failed to fetch goal alerts:', err);
  }
}

async function fetchPendingShopping() {
  if (!authStore.familyId) return;
  const { data, count } = await supabase.from('shopping_plans')
    .select('id, location, title, created_at', { count: 'exact' })
    .eq('status', 'progress')
    .eq('family_id', authStore.familyId)
    .order('created_at', { ascending: false });

  pendingShoppingCount.value = count || 0;
  const isId = localeStore.currentLocale === 'id';

  shoppingAlertsList.value = (data || []).map(p => ({
    category: 'shopping',
    categoryLabel: isId ? 'Belanja' : 'Shopping',
    title: p.location || p.title || (isId ? 'Rencana Belanja' : 'Shopping Plan'),
    message: isId ? 'Daftar belanja aktif masih dalam proses' : 'Active shopping list in progress',
    iconClass: 'bi-cart-fill text-info',
    titleClass: 'text-info-emphasis',
    badgeClass: 'bg-info-subtle text-info border border-info-subtle',
    route: '/shopping'
  }));
}

async function refreshAlerts() {
  try {
    await Promise.all([
      budgetStore.fetchAlerts(),
      fetchGoalAlerts(),
      fetchPendingShopping(),
      assetStore.fetchSchedules(),
      assetStore.fetchWarranties()
    ]);
  } catch {}
}

function handleAlertClick(item) {
  bellOpen.value = false;
  if (item.route) {
    router.push(item.route);
  }
}

function setupShoppingRealtime() {
  if (!authStore.familyId) return;
  shoppingSub = supabase.channel('dashboard_shopping')
    .on('postgres_changes', { event: '*', schema: 'public', table: 'shopping_plans', filter: `family_id=eq.${authStore.familyId}` }, () => {
      fetchPendingShopping();
    }).subscribe();
}

function handleShoppingUpdated() {
  fetchPendingShopping();
}

function toggleBell() {
  bellOpen.value = !bellOpen.value;
  userOpen.value = false;
  langOpen.value = false;
}

function toggleUser() {
  userOpen.value = !userOpen.value;
  bellOpen.value = false;
  langOpen.value = false;
}

function toggleLang() {
  langOpen.value = !langOpen.value;
  bellOpen.value = false;
  userOpen.value = false;
}

function changeLang(lang) {
  localeStore.setLocale(lang);
  langOpen.value = false;
}

// Close dropdowns when clicking outside
function handleOutsideClick(e) {
  if (bellDropdownRef.value && !bellDropdownRef.value.contains(e.target)) {
    bellOpen.value = false;
  }
  if (userDropdownRef.value && !userDropdownRef.value.contains(e.target)) {
    userOpen.value = false;
  }
  if (langDropdownRef.value && !langDropdownRef.value.contains(e.target)) {
    langOpen.value = false;
  }
}

function toggleSidebar() {
  if (window.innerWidth < 992) {
    mobileOpen.value = !mobileOpen.value;
  } else {
    sidebarCollapsed.value = !sidebarCollapsed.value;
  }
}

function closeMobile() {
  mobileOpen.value = false;
}

watch(mobileOpen, (newVal) => {
  if (newVal) {
    document.body.style.overflow = 'hidden';
  } else {
    document.body.style.overflow = '';
  }
});

async function handleLogout() {
  userOpen.value = false;
  await authStore.logout();
  router.push('/login');
}

function startAlertsPolling() {
  clearInterval(pollTimer);

  if (routeNamesToPollAlerts.includes(route.name)) {
    pollTimer = setInterval(refreshAlerts, POLL_INTERVAL_MS);
  }
}

function stopAlertsPolling() {
  clearInterval(pollTimer);
  pollTimer = null;
}

watch(() => route.name, async (newRoute) => {
  if (routeNamesToPollAlerts.includes(newRoute)) {
    await refreshAlerts();
    startAlertsPolling();
  } else {
    stopAlertsPolling();
  }
});

onMounted(async () => {
  themeStore.initTheme();
  document.addEventListener('mousedown', handleOutsideClick);
  window.addEventListener('resize', handleResize);
  window.addEventListener('shopping-plans-updated', handleShoppingUpdated);
  await refreshAlerts();
  startAlertsPolling();
  fetchPendingShopping();
  setupShoppingRealtime();

  // Initialize Scheduler reminders and background sync
  useSchedulerAlarmStore().init();
  reminderService.start();
  if (authStore.familyId) {
    schedulerSyncService.triggerSync(authStore.familyId);
  }
});

onUnmounted(() => {
  document.removeEventListener('mousedown', handleOutsideClick);
  window.removeEventListener('resize', handleResize);
  window.removeEventListener('shopping-plans-updated', handleShoppingUpdated);
  stopAlertsPolling();
  reminderService.stop();
  if (shoppingSub) supabase.removeChannel(shoppingSub);
});
</script>
