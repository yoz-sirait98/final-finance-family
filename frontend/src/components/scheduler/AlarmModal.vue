<template>
  <div
    v-if="alarmStore.isOpen && alarmStore.activeAlarm"
    class="alarm-overlay"
    role="alertdialog"
    aria-modal="true"
    aria-labelledby="alarm-modal-title"
  >
    <div class="alarm-card">
      <div class="alarm-icon-wrapper" aria-hidden="true">
        <i class="bi bi-bell-fill"></i>
      </div>

      <div class="alarm-content text-center">
        <span class="badge bg-danger px-3 py-1 mb-2">
          <i class="bi bi-alarm me-1" aria-hidden="true"></i>
          {{ alarmStore.activeAlarm.isSnoozed ? 'Snoozed alarm' : 'Task reminder' }}
        </span>

        <h2 id="alarm-modal-title" class="alarm-title">{{ alarmStore.activeAlarm.task?.title }}</h2>

        <p v-if="alarmStore.activeAlarm.task?.description" class="alarm-desc text-muted mb-2">
          {{ alarmStore.activeAlarm.task.description }}
        </p>

        <div class="alarm-meta d-flex justify-content-center align-items-center gap-3 text-muted small my-3">
          <span v-if="alarmStore.activeAlarm.task?.start_time" class="tabular-nums">
            <i class="bi bi-clock me-1" aria-hidden="true"></i>{{ alarmStore.activeAlarm.task.start_time }}
          </span>
          <span v-if="alarmStore.activeAlarm.task?.category">
            <span
              class="category-dot me-1"
              :style="{ backgroundColor: alarmStore.activeAlarm.task.category.color }"
              aria-hidden="true"
            ></span>
            {{ alarmStore.activeAlarm.task.category.name }}
          </span>
        </div>
      </div>

      <!-- Action Controls -->
      <div class="alarm-actions d-grid gap-2 mt-4">
        <button
          type="button"
          class="btn btn-danger btn-lg fw-semibold"
          data-modal-dismiss
          @click="handleDismiss"
        >
          <i class="bi bi-stop-circle me-1" aria-hidden="true"></i> Stop Alarm
        </button>

        <div class="d-flex gap-2">
          <button type="button" class="btn btn-outline-secondary flex-fill" @click="handleSnooze(5)">
            <i class="bi bi-clock-history me-1" aria-hidden="true"></i> Snooze 5m
          </button>
          <button type="button" class="btn btn-outline-secondary flex-fill" @click="handleSnooze(10)">
            <i class="bi bi-clock-history me-1" aria-hidden="true"></i> Snooze 10m
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useSchedulerAlarmStore } from '../../stores/schedulerAlarm';

const alarmStore = useSchedulerAlarmStore();

function handleDismiss() {
  alarmStore.dismiss();
}

function handleSnooze(minutes) {
  alarmStore.snooze(minutes);
}
</script>

<style scoped>
.alarm-overlay {
  position: fixed;
  inset: 0;
  z-index: 1060;
  background: var(--overlay);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}

.alarm-card {
  width: 100%;
  max-width: 420px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  padding: 1.75rem 1.5rem;
  box-shadow: var(--shadow-pop);
}

.alarm-icon-wrapper {
  width: 64px;
  height: 64px;
  margin: 0 auto 1rem;
  border-radius: 50%;
  background: var(--expense-soft);
  color: var(--expense);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.85rem;
}

.alarm-title {
  font-size: 1.3rem;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 0.5rem;
}

.alarm-desc {
  font-size: 0.9rem;
  line-height: 1.45;
}

.category-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
}
</style>
