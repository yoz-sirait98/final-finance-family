<template>
  <div class="scheduler-page">
    <!-- Page Header -->
    <div class="page-header d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
      <div>
        <h1 class="h3 mb-1 d-flex align-items-center gap-2">
          <i class="bi bi-calendar-check text-primary" aria-hidden="true"></i>
          {{ $t('scheduler.title') || 'Family Scheduler & Chores' }}
        </h1>
        <p class="text-muted small mb-0">
          {{ $t('scheduler.subtitle') || 'Coordinate daily schedules, household chores, and reminders for your family' }}
        </p>
      </div>

      <div class="d-flex align-items-center gap-2 flex-wrap">
        <!-- Google Calendar Button -->
        <button
          type="button"
          class="btn btn-outline-secondary btn-sm d-flex align-items-center gap-2"
          @click="isGoogleModalOpen = true"
          :aria-label="googleStore.isConnected ? 'Google Calendar connected' : 'Connect Google Calendar'"
        >
          <svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true">
            <path fill="#EA4335" d="M12 5c1.54 0 2.93.57 4.02 1.5l3.01-3.01C17.2 1.77 14.77 1 12 1 7.42 1 3.53 3.59 1.63 7.36l3.66 2.84C6.18 7.35 8.84 5 12 5z" />
            <path fill="#4285F4" d="M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58l3.71 2.88c2.16-2 3.71-4.94 3.71-8.7z" />
            <path fill="#FBBC05" d="M5.29 14.8c-.24-.72-.38-1.49-.38-2.3s.14-1.58.38-2.3L1.63 7.36C.59 9.44 0 11.66 0 14s.59 4.56 1.63 6.64l3.66-2.84z" />
            <path fill="#34A853" d="M12 23c3.24 0 5.95-1.08 7.93-2.91l-3.71-2.88c-1.07.72-2.45 1.16-4.22 1.16-3.16 0-5.82-2.35-6.71-5.2L1.63 15.99C3.53 19.41 7.42 23 12 23z" />
          </svg>
          <span class="d-none d-sm-inline">Google Cal</span>
          <span v-if="googleStore.isConnected" class="badge bg-success-subtle text-success px-2 py-1">On</span>
        </button>

        <!-- Manage Categories Button -->
        <button type="button" class="btn btn-outline-secondary btn-sm" @click="isCategoryModalOpen = true">
          <i class="bi bi-tags me-1" aria-hidden="true"></i>
          {{ $t('scheduler.categories') || 'Categories' }}
        </button>

        <!-- Sync Now Button -->
        <button
          type="button"
          class="btn btn-outline-primary btn-sm"
          :disabled="syncStatus.state === 'syncing'"
          @click="triggerManualSync"
          :aria-label="syncStatus.state === 'syncing' ? 'Syncing cloud tasks' : 'Sync tasks with cloud'"
        >
          <i class="bi bi-arrow-repeat me-1" :class="{ 'spin-animation': syncStatus.state === 'syncing' }" aria-hidden="true"></i>
          <span class="d-none d-sm-inline">{{ syncStatus.state === 'syncing' ? 'Syncing...' : 'Sync Cloud' }}</span>
        </button>

        <!-- New Task Button -->
        <button type="button" class="btn btn-primary btn-sm fw-semibold" @click="openNewTaskModal()">
          <i class="bi bi-plus-lg me-1" aria-hidden="true"></i>
          {{ $t('scheduler.newTask') || 'New Task' }}
        </button>
      </div>
    </div>

    <!-- Permission Banner -->
    <NotificationBanner />

    <!--KPI Summary Strip -->
    <div class="row g-3 mb-3">
      <div class="col-6 col-md-3">
        <div class="stat-card p-3">
          <div class="text-muted small mb-1">Today's Tasks</div>
          <div class="fw-bold fs-4 font-display tabular-nums ledger-total d-inline-block">
            {{ taskStore.todayTaskCount }}
          </div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="stat-card p-3">
          <div class="text-muted small mb-1">Completed Today</div>
          <div class="fw-bold fs-4 tabular-nums text-success">{{ taskStore.todayCompletedCount }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="stat-card p-3">
          <div class="text-muted small mb-1">Remaining</div>
          <div class="fw-bold fs-4 tabular-nums text-warning">
            {{ Math.max(0, taskStore.todayTaskCount - taskStore.todayCompletedCount) }}
          </div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="stat-card p-3">
          <div class="text-muted small mb-1">Cloud Sync</div>
          <div class="fw-semibold fs-6 pt-1" :class="syncStatusClass">
            <i class="bi" :class="syncStatusIcon" aria-hidden="true"></i>
            {{ syncStatusLabel }}
          </div>
        </div>
      </div>
    </div>

    <!-- View Mode Selector & Date Navigator -->
    <div class="card mb-3 control-panel-card">
      <div class="card-body p-2 d-flex flex-wrap justify-content-between align-items-center gap-2">
        <!-- View Switcher Tabs -->
        <div class="btn-group btn-group-sm view-switcher-group" role="group" aria-label="Calendar view mode">
          <button
            type="button"
            class="btn"
            :class="taskStore.viewMode === 'day' ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-pressed="taskStore.viewMode === 'day'"
            @click="taskStore.setViewMode('day')"
          >
            <i class="bi bi-clock me-1" aria-hidden="true"></i> Day
          </button>
          <button
            type="button"
            class="btn"
            :class="taskStore.viewMode === 'week' ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-pressed="taskStore.viewMode === 'week'"
            @click="taskStore.setViewMode('week')"
          >
            <i class="bi bi-calendar-week me-1" aria-hidden="true"></i> Week
          </button>
          <button
            type="button"
            class="btn"
            :class="taskStore.viewMode === 'month' ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-pressed="taskStore.viewMode === 'month'"
            @click="taskStore.setViewMode('month')"
          >
            <i class="bi bi-calendar3 me-1" aria-hidden="true"></i> Month
          </button>
          <button
            type="button"
            class="btn"
            :class="taskStore.viewMode === 'agenda' ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-pressed="taskStore.viewMode === 'agenda'"
            @click="taskStore.setViewMode('agenda')"
          >
            <i class="bi bi-view-list me-1" aria-hidden="true"></i> Agenda
          </button>
          <button
            type="button"
            class="btn"
            :class="taskStore.viewMode === 'list' ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-pressed="taskStore.viewMode === 'list'"
            @click="taskStore.setViewMode('list')"
          >
            <i class="bi bi-check2-all me-1" aria-hidden="true"></i> Filtered List
          </button>
        </div>

        <!-- Date Controls (For Day/Week mode) -->
        <div class="d-flex align-items-center gap-1">
          <button
            type="button"
            class="btn btn-outline-secondary btn-sm"
            aria-label="Previous day"
            @click="changeDateBy(-1)"
          >
            <i class="bi bi-chevron-left" aria-hidden="true"></i>
          </button>
          <span class="fw-semibold px-2 small tabular-nums">{{ currentDateDisplay }}</span>
          <button
            type="button"
            class="btn btn-outline-secondary btn-sm"
            aria-label="Next day"
            @click="changeDateBy(1)"
          >
            <i class="bi bi-chevron-right" aria-hidden="true"></i>
          </button>
          <button type="button" class="btn btn-sm btn-outline-primary ms-1" @click="goToToday">
            Today
          </button>
        </div>
      </div>
    </div>

    <!-- Filter Bar -->
    <div class="card mb-3 filter-card">
      <div class="card-body p-3">
        <div class="row g-2 align-items-center">
          <!-- Search -->
          <div class="col-12 col-md-4">
            <label for="scheduler-search" class="visually-hidden">Search tasks and chores</label>
            <div class="input-group input-group-sm">
              <span class="input-group-text bg-transparent border-end-0">
                <i class="bi bi-search text-muted" aria-hidden="true"></i>
              </span>
              <input
                id="scheduler-search"
                v-model="searchQuery"
                type="text"
                class="form-control border-start-0"
                placeholder="Search tasks & chores..."
                @input="handleSearch"
              />
            </div>
          </div>

          <!-- Category Filter -->
          <div class="col-6 col-md-4">
            <label for="scheduler-category-filter" class="visually-hidden">Filter by category</label>
            <select
              id="scheduler-category-filter"
              v-model="selectedCategoryId"
              class="form-select form-select-sm"
              @change="handleCategoryFilter"
            >
              <option :value="null">All Categories</option>
              <option
                v-for="cat in categoryStore.categories"
                :key="cat.id"
                :value="cat.id"
              >
                {{ cat.name }}
              </option>
            </select>
          </div>

          <!-- Member Filter -->
          <div class="col-6 col-md-4">
            <label for="scheduler-member-filter" class="visually-hidden">Filter by family member</label>
            <select
              id="scheduler-member-filter"
              v-model="selectedMemberId"
              class="form-select form-select-sm"
              @change="handleMemberFilter"
            >
              <option :value="null">All Family Members</option>
              <option
                v-for="m in memberStore.members"
                :key="m.id"
                :value="m.id"
              >
                {{ m.name }} ({{ m.role }})
              </option>
            </select>
          </div>

          <!-- Status Filter Tabs (For list mode) -->
          <div v-if="taskStore.viewMode === 'list'" class="col-12 mt-2">
            <div class="d-flex gap-1 flex-wrap" role="group" aria-label="Filter tasks by status">
              <button
                v-for="st in ['all', 'today', 'upcoming', 'overdue', 'completed']"
                :key="st"
                type="button"
                class="btn btn-sm text-capitalize filter-pill-btn"
                :class="taskStore.activeFilter === st ? 'btn-primary' : 'btn-outline-secondary'"
                :aria-pressed="taskStore.activeFilter === st"
                @click="taskStore.setActiveFilter(st)"
              >
                {{ st }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Error State -->
    <div v-if="taskStore.error" class="state-block mb-3" role="alert">
      <i class="bi bi-exclamation-triangle fs-3 text-danger d-block mb-2" aria-hidden="true"></i>
      <p class="fw-semibold mb-1">Could not load family schedule</p>
      <p class="text-muted small mb-3">{{ taskStore.error }}</p>
      <button type="button" class="btn btn-outline-primary btn-sm" @click="taskStore.fetchTasks(authStore.familyId)">
        Retry loading tasks
      </button>
    </div>

    <!-- Loading State -->
    <div v-else-if="taskStore.isLoading && taskStore.tasks.length === 0" class="state-block mb-3" role="status">
      <div class="spinner-border spinner-border-sm text-primary mb-2" aria-hidden="true"></div>
      <p class="text-muted small mb-0">Loading family tasks and chores...</p>
    </div>

    <!-- Active View Display -->
    <div v-else class="view-content-wrapper">
      <!-- 1. Day View -->
      <DayView
        v-if="taskStore.viewMode === 'day'"
        :tasks="taskStore.tasksForSelectedDate"
        :selected-date="taskStore.selectedDate"
        @select-task="handleSelectTask"
        @click-slot="handleSlotClick"
      />

      <!-- 2. Week View -->
      <WeekView
        v-else-if="taskStore.viewMode === 'week'"
        :tasks="taskStore.tasks"
        :selected-date="taskStore.selectedDate"
        :members="memberStore.members"
        @select-task="handleSelectTask"
        @toggle-task="handleToggleStatus"
        @update:selected-date="taskStore.setSelectedDate"
      />

      <!-- 3. Month View -->
      <MonthView
        v-else-if="taskStore.viewMode === 'month'"
        :tasks="taskStore.tasks"
        :selected-date="taskStore.selectedDate"
        :members="memberStore.members"
        @select-task="handleSelectTask"
        @toggle-task="handleToggleStatus"
        @update:selected-date="taskStore.setSelectedDate"
      />

      <!-- 4. Agenda View -->
      <AgendaView
        v-else-if="taskStore.viewMode === 'agenda'"
        :tasks="taskStore.filteredTasks"
        :members="memberStore.members"
        @select-task="handleSelectTask"
        @toggle-task="handleToggleStatus"
      />

      <!-- 5. Filtered List View -->
      <div v-else-if="taskStore.viewMode === 'list'" class="list-view-container">
        <div v-if="taskStore.filteredTasks.length === 0" class="empty-card text-center p-5">
          <i class="bi bi-clipboard2-x fs-2 text-muted mb-2 d-block" aria-hidden="true"></i>
          <h2 class="h6 fw-bold mb-1">No matching tasks</h2>
          <p class="text-muted small mb-3">Clear your search or filters, or schedule a new family task.</p>
          <button type="button" class="btn btn-primary btn-sm" @click="openNewTaskModal()">
            <i class="bi bi-plus-lg me-1" aria-hidden="true"></i> New Task
          </button>
        </div>
        <div v-else class="task-list">
          <TaskCard
            v-for="task in taskStore.filteredTasks"
            :key="task.id"
            :task="task"
            :members="memberStore.members"
            @click="handleSelectTask(task)"
            @toggle="handleToggleStatus(task)"
          />
        </div>
      </div>
    </div>

    <!-- Modals -->
    <TaskFormModal
      :is-open="isFormModalOpen"
      :initial-task="selectedTaskToEdit"
      :default-date="taskStore.selectedDate"
      :default-time="defaultSlotTime"
      :categories="categoryStore.categories"
      :members="memberStore.members"
      @close="closeFormModal"
      @submit="handleSaveTask"
    />

    <TaskDetailModal
      :is-open="isDetailModalOpen"
      :task="selectedTask"
      :members="memberStore.members"
      @close="isDetailModalOpen = false"
      @edit="openEditTaskModal"
      @delete="handleDeleteTask"
      @toggle-status="handleToggleFromDetail"
    />

    <CategoryManageModal
      :is-open="isCategoryModalOpen"
      :categories="categoryStore.categories"
      @close="isCategoryModalOpen = false"
      @create="handleCreateCategory"
      @delete="handleDeleteCategory"
    />

    <GoogleCalendarModal
      :is-open="isGoogleModalOpen"
      @close="isGoogleModalOpen = false"
    />

    <!-- Mobile Floating Action Button (FAB) -->
    <button
      type="button"
      class="scheduler-fab d-md-none"
      aria-label="Create new task"
      @click="openNewTaskModal()"
    >
      <i class="bi bi-plus-lg" aria-hidden="true"></i>
    </button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { format, addDays, subDays } from 'date-fns';
import { useSchedulerTaskStore } from '../stores/schedulerTask';
import { useSchedulerCategoryStore } from '../stores/schedulerCategory';
import { useMemberStore } from '../stores/members';
import { useAuthStore } from '../stores/auth';
import { schedulerSyncService } from '../services/scheduler/schedulerSyncService';
import { getTodayDateString, parseLocalDate, formatDateKey } from '../utils/schedulerDate';

import DayView from '../components/scheduler/DayView.vue';
import WeekView from '../components/scheduler/WeekView.vue';
import MonthView from '../components/scheduler/MonthView.vue';
import AgendaView from '../components/scheduler/AgendaView.vue';
import TaskCard from '../components/scheduler/TaskCard.vue';
import TaskFormModal from '../components/scheduler/TaskFormModal.vue';
import TaskDetailModal from '../components/scheduler/TaskDetailModal.vue';
import CategoryManageModal from '../components/scheduler/CategoryManageModal.vue';
import GoogleCalendarModal from '../components/scheduler/GoogleCalendarModal.vue';
import NotificationBanner from '../components/scheduler/NotificationBanner.vue';
import { useGoogleCalendarStore } from '../stores/googleCalendar';

const taskStore = useSchedulerTaskStore();
const categoryStore = useSchedulerCategoryStore();
const memberStore = useMemberStore();
const authStore = useAuthStore();
const googleStore = useGoogleCalendarStore();

// Modals State
const isFormModalOpen = ref(false);
const isDetailModalOpen = ref(false);
const isCategoryModalOpen = ref(false);
const isGoogleModalOpen = ref(false);
const selectedTask = ref(null);
const selectedTaskToEdit = ref(null);
const defaultSlotTime = ref(null);
const isSavingTask = ref(false);
const isDeletingTask = ref(false);
const isProcessingCategory = ref(false);

// Filter Form State
const searchQuery = ref('');
const selectedCategoryId = ref(null);
const selectedMemberId = ref(null);

// Cloud Sync State
const syncStatus = ref(schedulerSyncService.getStatus());
let unsubscribeSync = null;

onMounted(async () => {
  const familyId = authStore.familyId;

  // Subscribe to sync status updates
  unsubscribeSync = schedulerSyncService.onStatusChange((status) => {
    syncStatus.value = status;
  });

  // Load categories and tasks from Dexie
  await categoryStore.fetchCategories(familyId);
  await taskStore.fetchTasks(familyId);

  // Load family members
  if (!memberStore.members.length) {
    await memberStore.fetchMembers();
  }

  // Init Google Calendar
  await googleStore.init();

  // Trigger background cloud sync
  if (familyId) {
    schedulerSyncService.triggerSync(familyId);
    if (googleStore.isConnected && googleStore.autoSyncEnabled) {
      googleStore.sync(familyId, authStore.user?.id).catch((e) => console.warn('GCal auto-sync error:', e));
    }
  }
});

const currentDateDisplay = computed(() => {
  const d = parseLocalDate(taskStore.selectedDate);
  return format(d, 'EEE, d MMM yyyy');
});

const syncStatusClass = computed(() => {
  switch (syncStatus.value.state) {
    case 'synced':
      return 'text-success';
    case 'syncing':
      return 'text-primary';
    case 'offline':
      return 'text-secondary';
    case 'error':
      return 'text-danger';
    default:
      return 'text-muted';
  }
});

const syncStatusIcon = computed(() => {
  switch (syncStatus.value.state) {
    case 'synced':
      return 'bi-cloud-check-fill me-1';
    case 'syncing':
      return 'bi-cloud-arrow-up-fill me-1 spin-animation';
    case 'offline':
      return 'bi-cloud-slash me-1';
    case 'error':
      return 'bi-cloud-exclamation-fill me-1';
    default:
      return 'bi-cloud me-1';
  }
});

const syncStatusLabel = computed(() => {
  switch (syncStatus.value.state) {
    case 'synced':
      return 'Synced';
    case 'syncing':
      return 'Syncing...';
    case 'offline':
      return 'Offline';
    case 'error':
      return 'Sync Error';
    default:
      return 'Ready';
  }
});

function changeDateBy(delta) {
  const current = parseLocalDate(taskStore.selectedDate);
  const newDate = delta > 0 ? addDays(current, delta) : subDays(current, Math.abs(delta));
  taskStore.setSelectedDate(formatDateKey(newDate));
}

function goToToday() {
  taskStore.setSelectedDate(getTodayDateString());
}

function handleSearch() {
  taskStore.setSearchQuery(searchQuery.value);
}

function handleCategoryFilter() {
  taskStore.setCategoryId(selectedCategoryId.value);
}

function handleMemberFilter() {
  taskStore.setMemberId(selectedMemberId.value);
}

function openNewTaskModal(timeString = null) {
  selectedTaskToEdit.value = null;
  defaultSlotTime.value = timeString;
  isFormModalOpen.value = true;
}

function handleSlotClick(timeString) {
  openNewTaskModal(timeString);
}

function handleSelectTask(task) {
  selectedTask.value = task;
  isDetailModalOpen.value = true;
}

function openEditTaskModal(task) {
  isDetailModalOpen.value = false;
  selectedTaskToEdit.value = task;
  isFormModalOpen.value = true;
}

function closeFormModal() {
  isFormModalOpen.value = false;
  selectedTaskToEdit.value = null;
  defaultSlotTime.value = null;
}

async function handleSaveTask(payload) {
  if (isSavingTask.value) return;
  isSavingTask.value = true;
  try {
    const familyId = authStore.familyId;
    const userId = authStore.user?.id;

    if (selectedTaskToEdit.value) {
      await taskStore.editTask(selectedTaskToEdit.value.id, payload);
    } else {
      await taskStore.addTask(payload, familyId, userId);
    }

    closeFormModal();

    // Background sync
    if (familyId) {
      schedulerSyncService.triggerSync(familyId);
      if (googleStore.isConnected && (googleStore.autoSyncEnabled || payload.external_provider === 'google')) {
        googleStore.sync(familyId, userId).catch((e) => console.warn('GCal sync error:', e));
      }
    }
  } finally {
    isSavingTask.value = false;
  }
}

async function handleToggleStatus(task) {
  await taskStore.toggleStatus(task.id);
  if (authStore.familyId) {
    schedulerSyncService.triggerSync(authStore.familyId);
  }
}

async function handleToggleFromDetail(task) {
  const updated = await taskStore.toggleStatus(task.id);
  if (updated) {
    selectedTask.value = updated;
  }
  if (authStore.familyId) {
    schedulerSyncService.triggerSync(authStore.familyId);
  }
}

async function handleDeleteTask(taskId) {
  if (isDeletingTask.value) return;
  isDeletingTask.value = true;
  try {
    await taskStore.removeTask(taskId);
    isDetailModalOpen.value = false;
    selectedTask.value = null;
    if (authStore.familyId) {
      schedulerSyncService.triggerSync(authStore.familyId);
    }
  } finally {
    isDeletingTask.value = false;
  }
}

async function handleCreateCategory(categoryInput) {
  if (isProcessingCategory.value) return;
  isProcessingCategory.value = true;
  try {
    await categoryStore.addCategory(categoryInput, authStore.familyId, authStore.user?.id);
    if (authStore.familyId) {
      schedulerSyncService.triggerSync(authStore.familyId);
    }
  } finally {
    isProcessingCategory.value = false;
  }
}

async function handleDeleteCategory(categoryId) {
  if (isProcessingCategory.value) return;
  isProcessingCategory.value = true;
  try {
    await categoryStore.removeCategory(categoryId);
    if (authStore.familyId) {
      schedulerSyncService.triggerSync(authStore.familyId);
    }
  } finally {
    isProcessingCategory.value = false;
  }
}

function triggerManualSync() {
  if (authStore.familyId) {
    schedulerSyncService.triggerSync(authStore.familyId);
  }
}
</script>

<style scoped>
.scheduler-page {
  max-width: 1200px;
  margin: 0 auto;
  padding-bottom: 5rem;
}

.control-panel-card,
.filter-card,
.stat-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
}

.filter-pill-btn {
  font-size: 0.78rem;
  font-weight: 600;
  border-radius: var(--radius-pill);
  padding: 0.35rem 0.85rem;
}

.empty-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
}

.spin-animation {
  animation: spin 1s linear infinite;
  display: inline-block;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.scheduler-fab {
  position: fixed;
  bottom: max(1.5rem, env(safe-area-inset-bottom, 1.5rem));
  right: 1.25rem;
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: var(--brand);
  color: var(--surface);
  border: 1px solid var(--brand-hover);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.35rem;
  z-index: 1040;
  cursor: pointer;
  box-shadow: var(--shadow-pop);
  transition: background-color 0.15s ease;
}

.scheduler-fab:hover {
  background: var(--brand-hover);
}

@media (prefers-reduced-motion: reduce) {
  .spin-animation {
    animation: none;
  }
}

@media (max-width: 768px) {
  .view-switcher-group {
    display: flex !important;
    width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    padding-bottom: 2px;
  }

  .view-switcher-group::-webkit-scrollbar {
    display: none;
  }

  .view-switcher-group .btn {
    flex-shrink: 0;
    border-radius: var(--radius-control) !important;
    margin-right: 4px;
    font-size: 0.8rem;
    min-height: 44px;
    padding: 0.45rem 0.75rem;
    white-space: nowrap;
  }

  .control-panel-card .card-body {
    flex-direction: column;
    align-items: stretch !important;
    gap: 0.75rem !important;
  }
}
</style>
