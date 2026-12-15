<template>
  <div
    class="task-card"
    :class="{ 'is-completed': task.status === 'completed', 'is-urgent': task.priority === 'urgent' }"
  >
    <!-- Left Checkbox Button -->
    <button
      type="button"
      class="checkbox-wrapper"
      :aria-pressed="task.status === 'completed'"
      :aria-label="task.status === 'completed' ? `Mark ${task.title} incomplete` : `Mark ${task.title} completed`"
      @click.stop="$emit('toggle', task)"
    >
      <span
        class="custom-check"
        :class="{ checked: task.status === 'completed' }"
        aria-hidden="true"
      >
        <i v-if="task.status === 'completed'" class="bi bi-check-lg"></i>
      </span>
    </button>

    <!-- Center & Right Task Open Button -->
    <button
      type="button"
      class="task-open-btn flex-grow-1 min-w-0 text-start"
      @click="$emit('click', task)"
    >
      <span class="task-info flex-grow-1 min-w-0 d-block">
        <span class="d-flex align-items-center gap-2 flex-wrap mb-1">
          <span
            class="task-title"
            :class="{ 'text-decoration-line-through text-muted': task.status === 'completed' }"
          >
            {{ task.title }}
          </span>

          <!-- Priority Badge -->
          <span class="badge priority-badge text-capitalize" :class="priorityClass">
            {{ task.priority }}
          </span>
        </span>

        <span v-if="task.description" class="task-desc text-muted mb-2 text-truncate d-block">
          {{ task.description }}
        </span>

        <!-- Metadata Badges -->
        <span class="task-meta d-flex align-items-center gap-2 flex-wrap">
          <!-- Time Badge -->
          <span class="meta-pill tabular-nums">
            <i class="bi bi-clock me-1" aria-hidden="true"></i>
            <template v-if="task.is_all_day">All day</template>
            <template v-else-if="task.start_time">
              {{ task.start_time }}{{ task.end_time ? ` - ${task.end_time}` : '' }}
            </template>
            <template v-else>Anytime</template>
          </span>

          <!-- Category Badge -->
          <span
            v-if="task.category"
            class="meta-pill category-pill"
          >
            <span class="cat-dot" :style="{ backgroundColor: task.category.color }" aria-hidden="true"></span>
            {{ task.category.name }}
          </span>

          <!-- Assigned Member Badge -->
          <span v-if="assignedMember" class="meta-pill member-pill">
            <i class="bi bi-person-fill me-1" aria-hidden="true"></i>
            {{ assignedMember.name }} ({{ assignedMember.role }})
          </span>

          <!-- Reminder indicator -->
          <span v-if="task.reminders && task.reminders.length > 0" class="meta-pill text-warning" title="Has active reminder">
            <i class="bi bi-bell-fill" aria-hidden="true"></i>
            <span class="visually-hidden">Has active reminder</span>
          </span>
        </span>
      </span>

      <span class="action-arrow text-muted ms-2" aria-hidden="true">
        <i class="bi bi-chevron-right"></i>
      </span>
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  task: {
    type: Object,
    required: true,
  },
  members: {
    type: Array,
    default: () => [],
  },
});

defineEmits(['click', 'toggle']);

const assignedMember = computed(() => {
  if (!props.task.assigned_member_id || !props.members.length) return null;
  return props.members.find((m) => String(m.id) === String(props.task.assigned_member_id));
});

const priorityClass = computed(() => {
  switch (props.task.priority) {
    case 'urgent':
      return 'bg-danger text-white';
    case 'high':
      return 'bg-warning text-dark';
    case 'medium':
      return 'bg-primary text-white';
    case 'low':
    default:
      return 'bg-secondary text-white';
  }
});
</script>

<style scoped>
.task-card {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.55rem 0.75rem;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  margin-bottom: 0.6rem;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.task-card:hover {
  border-color: var(--brand);
}

.task-card.is-completed {
  opacity: 0.72;
  background: var(--surface-2);
}

/* Left stripe marks real urgent priority state (R-01 / R-31) */
.task-card.is-urgent {
  border-left: 3px solid var(--expense);
}

.checkbox-wrapper {
  padding: 0.4rem;
  min-width: 44px;
  min-height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: none;
  border-radius: var(--radius-control);
  cursor: pointer;
  flex-shrink: 0;
}

.checkbox-wrapper:hover .custom-check:not(.checked) {
  border-color: var(--brand);
}

.custom-check {
  width: 22px;
  height: 22px;
  border: 1.5px solid var(--line-strong);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.15s ease, border-color 0.15s ease;
  background: var(--surface);
}

.custom-check.checked {
  background: var(--income);
  border-color: var(--income);
  color: #ffffff;
}

.task-open-btn {
  display: flex;
  align-items: center;
  background: transparent;
  border: none;
  padding: 0.35rem 0.25rem;
  border-radius: var(--radius-control);
  color: var(--ink);
  cursor: pointer;
}

.task-title {
  font-weight: 600;
  font-size: 0.95rem;
  color: var(--ink);
}

.task-desc {
  font-size: 0.82rem;
  line-height: 1.35;
}

.priority-badge {
  font-size: 0.7rem;
  font-weight: 600;
  padding: 0.25em 0.55em;
  border-radius: 6px;
}

.meta-pill {
  display: inline-flex;
  align-items: center;
  font-size: 0.75rem;
  color: var(--muted);
  background: var(--surface-2);
  border: 1px solid var(--line);
  padding: 0.18rem 0.55rem;
  border-radius: var(--radius-pill);
  font-weight: 500;
}

.category-pill {
  color: var(--ink);
}

.cat-dot {
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  margin-right: 5px;
}

.member-pill {
  background: var(--brand-soft);
  color: var(--brand);
  border-color: transparent;
}

.action-arrow {
  opacity: 0.55;
  transition: opacity 0.15s ease;
}

.task-card:hover .action-arrow {
  opacity: 1;
}
</style>
