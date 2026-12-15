<template>
  <div class="week-view-wrapper">
    <!-- Week Strip Navigator -->
    <div class="week-strip-card p-2 mb-3">
      <div class="d-flex justify-content-between align-items-center mb-2 px-2">
        <button type="button" class="btn btn-sm btn-outline-secondary" aria-label="Previous week" @click="prevWeek">
          <i class="bi bi-chevron-left" aria-hidden="true"></i>
        </button>
        <span class="fw-bold small tabular-nums">{{ weekRangeLabel }}</span>
        <button type="button" class="btn btn-sm btn-outline-secondary" aria-label="Next week" @click="nextWeek">
          <i class="bi bi-chevron-right" aria-hidden="true"></i>
        </button>
      </div>

      <!-- 7-Day Pills -->
      <div class="week-days-row" role="group" aria-label="Days of the week">
        <button
          v-for="day in weekDays"
          :key="day.dateStr"
          type="button"
          class="day-pill"
          :class="{
            'is-selected': day.dateStr === selectedDate,
            'is-today': day.isToday,
          }"
          :aria-pressed="day.dateStr === selectedDate"
          :aria-label="`${day.dayName} ${day.dayNumber}, ${day.taskCount} tasks`"
          @click="selectDay(day.dateStr)"
        >
          <span class="day-name">{{ day.dayName }}</span>
          <span class="day-number tabular-nums">{{ day.dayNumber }}</span>
          <span v-if="day.taskCount > 0" class="task-dot-badge tabular-nums">
            {{ day.taskCount }}
          </span>
        </button>
      </div>
    </div>

    <!-- Task List for Selected Day -->
    <div class="selected-day-header d-flex justify-content-between align-items-center mb-3">
      <h2 class="h6 mb-0 fw-bold">
        {{ selectedDayLabel }}
      </h2>
      <span class="text-muted small tabular-nums">
        {{ dayTasks.length }} {{ dayTasks.length === 1 ? 'task' : 'tasks' }}
      </span>
    </div>

    <div v-if="dayTasks.length === 0" class="empty-state-card text-center p-4">
      <i class="bi bi-calendar2-check fs-2 text-muted mb-2 d-block" aria-hidden="true"></i>
      <p class="text-muted small mb-0">No tasks scheduled for this day. Choose another day or create a new task above.</p>
    </div>

    <div v-else class="task-list">
      <TaskCard
        v-for="task in dayTasks"
        :key="task.id"
        :task="task"
        :members="members"
        @click="$emit('select-task', task)"
        @toggle="$emit('toggle-task', task)"
      />
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { format, addWeeks, subWeeks } from 'date-fns';
import { getDaysOfWeek, formatDateKey, parseLocalDate, isToday as checkIsToday } from '../../utils/schedulerDate';
import TaskCard from './TaskCard.vue';

const props = defineProps({
  tasks: {
    type: Array,
    default: () => [],
  },
  selectedDate: {
    type: String,
    required: true,
  },
  members: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(['select-task', 'toggle-task', 'update:selectedDate']);

const currentAnchorDate = ref(parseLocalDate(props.selectedDate));

const weekDays = computed(() => {
  const days = getDaysOfWeek(currentAnchorDate.value);
  return days.map((d) => {
    const dateStr = formatDateKey(d);
    const count = props.tasks.filter((t) => t.task_date === dateStr && !t.is_deleted).length;
    return {
      date: d,
      dateStr,
      dayName: format(d, 'EEE'),
      dayNumber: format(d, 'd'),
      isToday: checkIsToday(dateStr),
      taskCount: count,
    };
  });
});

const weekRangeLabel = computed(() => {
  const days = getDaysOfWeek(currentAnchorDate.value);
  const startStr = format(days[0], 'd MMM');
  const endStr = format(days[6], 'd MMM yyyy');
  return `${startStr} - ${endStr}`;
});

const selectedDayLabel = computed(() => {
  const d = parseLocalDate(props.selectedDate);
  return format(d, 'EEEE, d MMMM yyyy');
});

const dayTasks = computed(() => {
  return props.tasks
    .filter((t) => t.task_date === props.selectedDate && !t.is_deleted)
    .sort((a, b) => (a.start_time || '99:99').localeCompare(b.start_time || '99:99'));
});

function prevWeek() {
  currentAnchorDate.value = subWeeks(currentAnchorDate.value, 1);
}

function nextWeek() {
  currentAnchorDate.value = addWeeks(currentAnchorDate.value, 1);
}

function selectDay(dateStr) {
  emit('update:selectedDate', dateStr);
}
</script>

<style scoped>
.week-strip-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
}

.week-days-row {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 0.35rem;
}

.day-pill {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-height: 52px;
  padding: 0.55rem 0.2rem;
  border-radius: var(--radius-control);
  border: 1px solid transparent;
  background: transparent;
  color: var(--ink);
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
  position: relative;
}

.day-pill:hover {
  background: var(--surface-2);
}

.day-pill.is-today {
  border-color: var(--brand);
}

.day-pill.is-selected {
  background: var(--brand);
  border-color: var(--brand);
  color: var(--surface) !important;
}

.day-name {
  font-size: 0.72rem;
  font-weight: 600;
  color: inherit;
  opacity: 0.85;
  margin-bottom: 0.15rem;
}

.day-number {
  font-size: 1rem;
  font-weight: 700;
}

.task-dot-badge {
  font-size: 0.68rem;
  font-weight: 700;
  min-width: 18px;
  height: 18px;
  line-height: 18px;
  text-align: center;
  border-radius: var(--radius-pill);
  background: var(--brand-soft);
  color: var(--brand);
  margin-top: 0.25rem;
}

.day-pill.is-selected .task-dot-badge {
  background: var(--surface);
  color: var(--brand);
}

.empty-state-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
}
</style>
