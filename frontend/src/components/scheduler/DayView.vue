<template>
  <div class="day-view-wrapper">
    <!-- All Day Section -->
    <div v-if="allDayTasks.length > 0" class="all-day-banner p-3 mb-3">
      <div class="d-flex align-items-center gap-2 mb-2 text-primary fw-semibold small">
        <i class="bi bi-sun" aria-hidden="true"></i>
        <span>All-day tasks ({{ allDayTasks.length }})</span>
      </div>
      <div class="d-flex flex-column gap-2">
        <button
          v-for="task in allDayTasks"
          :key="task.id"
          type="button"
          class="all-day-item text-start"
          @click="$emit('select-task', task)"
        >
          <span class="d-flex align-items-center gap-2">
            <span
              v-if="task.category"
              class="cat-indicator"
              :style="{ backgroundColor: task.category.color }"
              aria-hidden="true"
            ></span>
            <span :class="{ 'text-decoration-line-through text-muted': task.status === 'completed' }">
              {{ task.title }}
            </span>
          </span>
          <span class="badge bg-secondary-subtle text-secondary small">All day</span>
        </button>
      </div>
    </div>

    <!-- 24-Hour Timeline -->
    <div class="timeline-container">
      <!-- Live current-time line (marks real live time) -->
      <div
        v-if="isViewingToday && currentTimeTopPercent >= 0 && currentTimeTopPercent <= 100"
        class="now-indicator"
        :style="{ top: `${currentTimeTopPercent}%` }"
        aria-hidden="true"
      >
        <span class="now-dot"></span>
        <span class="now-line"></span>
        <span class="now-badge">Now</span>
      </div>

      <div
        v-for="slot in hourlySlots"
        :key="slot.hour"
        class="timeline-slot"
      >
        <div class="slot-time-label tabular-nums">
          {{ slot.timeString }}
        </div>

        <div class="slot-content">
          <!-- Tasks in this slot -->
          <button
            v-for="task in slot.tasks"
            :key="task.id"
            type="button"
            class="slot-task-pill text-start"
            :class="{ 'is-done': task.status === 'completed' }"
            @click="$emit('select-task', task)"
          >
            <span
              v-if="task.category"
              class="cat-indicator me-1"
              :style="{ backgroundColor: task.category.color }"
              aria-hidden="true"
            ></span>
            <span class="slot-task-title fw-semibold">{{ task.title }}</span>
            <span v-if="task.end_time" class="text-muted small ms-1 tabular-nums">({{ task.start_time }} - {{ task.end_time }})</span>
          </button>

          <!-- Accessible add-event slot action -->
          <button
            type="button"
            class="slot-add-btn"
            :class="{ 'has-tasks': slot.tasks.length > 0 }"
            :aria-label="'Add task at ' + slot.timeString"
            @click="handleSlotClick(slot.timeString)"
          >
            <i class="bi bi-plus-circle me-1" aria-hidden="true"></i>
            <span>Add task</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue';
import { isToday } from '../../utils/schedulerDate';

const props = defineProps({
  tasks: {
    type: Array,
    default: () => [],
  },
  selectedDate: {
    type: String,
    required: true,
  },
});

const emit = defineEmits(['select-task', 'click-slot']);

const isViewingToday = computed(() => isToday(props.selectedDate));

const allDayTasks = computed(() => {
  return props.tasks.filter((t) => t.is_all_day);
});

const timedTasks = computed(() => {
  return props.tasks.filter((t) => !t.is_all_day);
});

const hourlySlots = computed(() => {
  const slots = [];
  for (let hour = 0; hour < 24; hour++) {
    const hourStr = String(hour).padStart(2, '0');
    const timeString = `${hourStr}:00`;

    const slotTasks = timedTasks.value.filter((task) => {
      if (!task.start_time) return false;
      const taskHour = parseInt(task.start_time.split(':')[0], 10);
      return taskHour === hour;
    });

    slots.push({
      hour,
      timeString,
      tasks: slotTasks,
    });
  }
  return slots;
});

// Live current time calculation
const currentTimeTopPercent = ref(0);
let timerId = null;

function updateNowPercent() {
  const now = new Date();
  const minutesSinceMidnight = now.getHours() * 60 + now.getMinutes();
  currentTimeTopPercent.value = (minutesSinceMidnight / 1440) * 100;
}

onMounted(() => {
  updateNowPercent();
  timerId = setInterval(updateNowPercent, 30000);
});

onUnmounted(() => {
  if (timerId) clearInterval(timerId);
});

function handleSlotClick(timeString) {
  emit('click-slot', timeString);
}
</script>

<style scoped>
.day-view-wrapper {
  position: relative;
}

.all-day-banner {
  background: var(--brand-soft);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
}

.all-day-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 44px;
  padding: 0.55rem 0.85rem;
  background: var(--surface);
  color: var(--ink);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
  font-size: 0.9rem;
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.all-day-item:hover {
  border-color: var(--brand);
  background: var(--surface-2);
}

.cat-indicator {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.timeline-container {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  overflow: hidden;
}

.now-indicator {
  position: absolute;
  left: 0;
  right: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  pointer-events: none;
}

.now-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--expense);
  margin-left: -4px;
}

.now-line {
  flex: 1;
  height: 1.5px;
  background: var(--expense);
}

.now-badge {
  background: var(--expense);
  color: #ffffff;
  font-size: 0.68rem;
  font-weight: 600;
  padding: 0.12rem 0.45rem;
  border-radius: var(--radius-pill);
  margin-right: 0.5rem;
}

.timeline-slot {
  display: flex;
  min-height: 52px;
  border-bottom: 1px solid var(--line);
}

.timeline-slot:last-child {
  border-bottom: none;
}

.slot-time-label {
  width: 68px;
  padding: 0.55rem 0.75rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--muted);
  border-right: 1px solid var(--line);
  text-align: right;
  user-select: none;
  flex-shrink: 0;
}

.slot-content {
  flex: 1;
  padding: 0.35rem 0.6rem;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.35rem;
  position: relative;
}

.slot-add-btn {
  width: 100%;
  min-height: 38px;
  display: inline-flex;
  align-items: center;
  background: transparent;
  border: 1px dashed transparent;
  border-radius: var(--radius-control);
  font-size: 0.78rem;
  color: var(--muted);
  padding: 0.25rem 0.5rem;
  opacity: 0;
  transition: opacity 0.15s ease, background-color 0.15s ease, border-color 0.15s ease;
}

.slot-add-btn.has-tasks {
  width: auto;
  min-height: 30px;
}

.timeline-slot:hover .slot-add-btn,
.slot-add-btn:focus-visible {
  opacity: 1;
  border-color: var(--line-strong);
  background: var(--surface-2);
}

@media (hover: none) {
  .slot-add-btn:not(.has-tasks) {
    opacity: 0.75;
  }
}

.slot-task-pill {
  display: inline-flex;
  align-items: center;
  min-height: 36px;
  padding: 0.35rem 0.65rem;
  background: var(--brand-soft);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-control);
  font-size: 0.84rem;
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease;
  color: var(--ink);
  max-width: 100%;
}

.slot-task-pill:hover {
  border-color: var(--brand);
}

.slot-task-pill.is-done {
  opacity: 0.65;
  text-decoration: line-through;
}

.slot-task-title {
  max-width: 260px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 576px) {
  .slot-task-title {
    max-width: 160px;
  }
}
</style>
