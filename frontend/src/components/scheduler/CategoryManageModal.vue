<template>
  <div
    v-if="isOpen"
    class="modal-backdrop-custom"
    role="dialog"
    aria-modal="true"
    aria-labelledby="cat-manage-title"
    @click.self="$emit('close')"
  >
    <div class="modal-dialog-custom">
      <div class="modal-content-custom">
        <!-- Header -->
        <div class="modal-header-custom d-flex justify-content-between align-items-center">
          <h2 id="cat-manage-title" class="h5 mb-0 fw-bold">
            <i class="bi bi-tags-fill me-2 text-primary" aria-hidden="true"></i>Manage Chore & Task Categories
          </h2>
          <button type="button" class="btn-close-custom" aria-label="Close dialog" @click="$emit('close')">
            <i class="bi bi-x-lg" aria-hidden="true"></i>
          </button>
        </div>

        <!-- Body -->
        <div class="modal-body-custom">
          <!-- Add Category Form -->
          <form @submit.prevent="handleAddCategory" class="p-3 mb-4 add-category-card">
            <h3 class="h6 fw-semibold mb-2 small text-muted">Add new category</h3>
            <div class="row g-2">
              <div class="col-7">
                <label for="new-sched-cat-name" class="visually-hidden">Category name</label>
                <input
                  id="new-sched-cat-name"
                  v-model="newCategoryName"
                  type="text"
                  class="form-control form-control-sm"
                  placeholder="Category name (e.g. Garden, Homework)"
                  required
                />
              </div>
              <div class="col-3">
                <label for="new-sched-cat-color" class="visually-hidden">Category color</label>
                <input
                  id="new-sched-cat-color"
                  v-model="newCategoryColor"
                  type="color"
                  class="form-control form-control-sm form-control-color w-100"
                  title="Choose category color"
                />
              </div>
              <div class="col-2">
                <button
                  type="submit"
                  class="btn btn-primary btn-sm w-100"
                  aria-label="Add category"
                  :disabled="!newCategoryName.trim() || isSubmitting"
                >
                  <span v-if="isSubmitting" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
                  <i v-else class="bi bi-plus-lg" aria-hidden="true"></i>
                </button>
              </div>
            </div>
          </form>

          <!-- Existing Categories List -->
          <h3 class="h6 fw-semibold mb-2 small text-muted">Current categories</h3>
          <div class="list-group list-group-flush rounded-3 border">
            <div
              v-for="cat in categories"
              :key="cat.id"
              class="list-group-item d-flex align-items-center justify-content-between py-2"
            >
              <div class="d-flex align-items-center gap-2">
                <span class="cat-dot" :style="{ backgroundColor: cat.color }" aria-hidden="true"></span>
                <span class="fw-semibold small">{{ cat.name }}</span>
                <span v-if="cat.is_default" class="badge bg-secondary-subtle text-muted extra-small">Default</span>
              </div>

              <div class="d-flex align-items-center gap-1">
                <button
                  v-if="!cat.is_default"
                  type="button"
                  class="btn btn-sm btn-link text-danger p-2"
                  :disabled="isDeleting"
                  :aria-label="'Delete category ' + cat.name"
                  @click="handleDelete(cat)"
                >
                  <i class="bi bi-trash" aria-hidden="true"></i>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Footer -->
        <div class="modal-footer-custom d-flex justify-content-end p-3 border-top">
          <button type="button" class="btn btn-outline-secondary" @click="$emit('close')">
            Close
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false,
  },
  categories: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(['close', 'create', 'delete']);

const newCategoryName = ref('');
const newCategoryColor = ref('#22405e');
const isSubmitting = ref(false);
const isDeleting = ref(false);

function handleAddCategory() {
  if (isSubmitting.value) return;
  if (!newCategoryName.value.trim()) return;
  isSubmitting.value = true;

  emit('create', {
    name: newCategoryName.value.trim(),
    color: newCategoryColor.value,
    icon: 'Folder',
  });

  newCategoryName.value = '';
  setTimeout(() => { isSubmitting.value = false; }, 600);
}

function handleDelete(cat) {
  if (isDeleting.value) return;
  if (confirm(`Delete category "${cat.name}"?`)) {
    isDeleting.value = true;
    emit('delete', cat.id);
    setTimeout(() => { isDeleting.value = false; }, 600);
  }
}
</script>

<style scoped>
.modal-backdrop-custom {
  position: fixed;
  inset: 0;
  z-index: 1050;
  background: var(--overlay);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}

.modal-dialog-custom {
  width: 100%;
  max-width: 480px;
}

.modal-content-custom {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  overflow: hidden;
  box-shadow: var(--shadow-pop);
}

.modal-header-custom {
  padding: 1.15rem 1.5rem;
  border-bottom: 1px solid var(--line);
}

.btn-close-custom {
  background: transparent;
  border: none;
  font-size: 1.1rem;
  color: var(--muted);
  cursor: pointer;
  min-width: 36px;
  min-height: 36px;
  border-radius: var(--radius-control);
}

.btn-close-custom:hover {
  color: var(--ink);
  background: var(--surface-2);
}

.modal-body-custom {
  padding: 1.5rem;
}

.add-category-card {
  background: var(--surface-2);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
}

.cat-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.extra-small {
  font-size: 0.7rem;
}
</style>
