<template>
  <div class="members-page fade-in">
    <div id="tour-members-header" class="page-header d-flex justify-content-between align-items-center">
      <div>
        <h4>{{ $t('members.title') }}</h4>
        <p>{{ $t('members.subtitle') }}</p>
      </div>
      <button
        id="tour-members-add-btn"
        type="button"
        class="btn btn-primary"
        :aria-label="$t('members.addMember')"
        @click="openCreate"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
        <span class="d-none d-sm-inline">{{ $t('members.addMember') }}</span>
      </button>
    </div>

    <div v-if="loading" class="stat-card state-block">
      <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
      <span>{{ $t('common.loading') }}</span>
    </div>

    <div v-else-if="loadError" class="stat-card state-block state-error" role="alert">
      <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
      <span>{{ loadError }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="fetchData">
        {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
      </button>
    </div>

    <div v-else-if="members.length === 0" class="stat-card state-block">
      <i class="bi bi-people" aria-hidden="true"></i>
      <span>{{ $t('members.noMembers') }}</span>
      <button type="button" class="btn btn-sm btn-primary mt-1" @click="openCreate">
        {{ $t('members.addMember') }}
      </button>
    </div>

    <div v-else class="row g-3">
      <div v-for="member in members" :key="member.id" class="col-md-4 col-lg-3">
        <div class="stat-card text-center h-100 d-flex flex-column justify-content-between">
          <div>
            <!-- Initial-based avatar placeholder (R-23: honest initial avatar, never generated face) -->
            <div class="member-initial mx-auto mb-2" aria-hidden="true">
              {{ (member.name || '?').trim().charAt(0).toUpperCase() }}
            </div>
            <h6 class="fw-semibold mb-1">{{ member.name }}</h6>
            <div class="d-flex justify-content-center gap-1 flex-wrap mb-2">
              <span class="badge bg-secondary-subtle text-secondary-emphasis border">{{ $t('members.roles.' + member.role) }}</span>
              <span class="badge" :class="member.is_active ? 'bg-success' : 'bg-danger'">
                {{ member.is_active ? $t('common.active') : $t('common.inactive') }}
              </span>
            </div>
            <div v-if="member.whatsapp_number" class="mt-2 text-muted small">
              <i class="bi bi-whatsapp text-success me-1" aria-hidden="true"></i>+{{ member.whatsapp_number }}
              <i
                class="bi ms-1"
                :class="member.notifications_enabled ? 'bi-bell text-primary' : 'bi-bell-slash text-muted'"
                :title="member.notifications_enabled ? 'Notifications enabled' : 'Notifications disabled'"
                aria-hidden="true"
              ></i>
            </div>
          </div>
          <div class="mt-3 d-flex gap-1 justify-content-center">
            <button
              type="button"
              class="btn btn-sm btn-outline-primary"
              :aria-label="`${$t('common.edit')} ${member.name}`"
              @click="openEdit(member)"
            >
              <i class="bi bi-pencil" aria-hidden="true"></i>
            </button>
            <button
              type="button"
              class="btn btn-sm btn-outline-warning"
              :aria-label="`${member.is_active ? 'Deactivate' : 'Activate'} ${member.name}`"
              @click="toggleActive(member)"
            >
              <i class="bi" :class="member.is_active ? 'bi-toggle-on' : 'bi-toggle-off'" aria-hidden="true"></i>
            </button>
            <button
              type="button"
              class="btn btn-sm btn-outline-danger"
              :aria-label="`${$t('common.delete')} ${member.name}`"
              @click="confirmDelete(member)"
            >
              <i class="bi bi-trash" aria-hidden="true"></i>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ editingId ? $t('members.editMember') : $t('members.addMember') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showModal = false"></button>
        </div>
        <form @submit.prevent="save">
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger small" role="alert">{{ formError }}</div>
            <div class="mb-3">
              <label class="form-label" for="memberNameInput">{{ $t('common.name') }}</label>
              <input id="memberNameInput" v-model="form.name" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="memberRoleSelect">{{ $t('common.role') }}</label>
              <select id="memberRoleSelect" v-model="form.role" class="form-select" required>
                <option value="" disabled>- {{ $t('common.role') }} -</option>
                <option value="father">{{ $t('members.roles.father') }}</option>
                <option value="mother">{{ $t('members.roles.mother') }}</option>
                <option value="child">{{ $t('members.roles.child') }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="memberWaInput">
                <i class="bi bi-whatsapp text-success me-1" aria-hidden="true"></i>WhatsApp Number (Optional)
              </label>
              <input id="memberWaInput" v-model="form.whatsapp_number" type="tel" class="form-control" placeholder="e.g. 628123456789 (no leading + or 0)" />
              <div class="form-text small">Enter country code and number. Used for shopping list alerts.</div>
            </div>
            <div class="mb-3 form-check form-switch">
              <input v-model="form.notifications_enabled" type="checkbox" class="form-check-input" id="notifSwitch" />
              <label class="form-check-label" for="notifSwitch">Enable WhatsApp Notifications</label>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" :disabled="saving" @click="showModal = false">{{ $t('common.cancel') }}</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
              {{ $t('common.save') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Delete Confirm Modal -->
    <div v-if="showDeleteModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showDeleteModal = false">
      <div class="vue-modal" style="max-width:420px">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title text-danger">
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }} {{ $t('common.member') }}
          </h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showDeleteModal = false"></button>
        </div>
        <div class="modal-body">
          <p class="mb-0">{{ $t('common.confirmDelete') }}</p>
        </div>
        <div class="modal-footer border-0 pt-0">
          <button type="button" class="btn btn-secondary" :disabled="deleting" @click="showDeleteModal = false">{{ $t('common.cancel') }}</button>
          <button type="button" class="btn btn-danger" :disabled="deleting" @click="doDelete">
            <span v-if="deleting" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
            {{ $t('common.delete') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { useTour } from '../composables/useTour';
import { membersTourSteps } from '../tours/membersTour';
import { memberService } from '../services/memberService';
import { useToastStore } from '../stores/toast';
import { useLocaleStore } from '../stores/locale';

const { startAutoTour, startTour } = useTour('members');
const handleTour = () => startTour(membersTourSteps);

const members = ref([]);
const loading = ref(true);
const loadError = ref('');
const editingId = ref(null);
const form = ref({ name: '', role: '', whatsapp_number: '', notifications_enabled: true });
const formError = ref('');
const localeStore = useLocaleStore();

const showModal = ref(false);
const showDeleteModal = ref(false);
const deletingItem = ref(null);
const saving = ref(false);
const deleting = ref(false);
const updatingId = ref(null);
const toast = useToastStore();

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  try {
    const { data } = await memberService.list();
    members.value = data.data || [];
  } catch (e) {
    loadError.value = e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingId.value = null;
  form.value = { name: '', role: '', whatsapp_number: '', notifications_enabled: true };
  formError.value = '';
  showModal.value = true;
}

function openEdit(m) {
  editingId.value = m.id;
  form.value = {
    name: m.name,
    role: m.role,
    whatsapp_number: m.whatsapp_number || '',
    notifications_enabled: m.notifications_enabled !== false
  };
  formError.value = '';
  showModal.value = true;
}

async function save() {
  if (saving.value) return;
  saving.value = true;
  formError.value = '';
  try {
    if (editingId.value) {
      await memberService.update(editingId.value, form.value);
      toast.success(localeStore.t('common.success'));
    } else {
      await memberService.create(form.value);
      toast.success(localeStore.t('common.success'));
    }
    showModal.value = false;
    fetchData();
  } catch (e) {
    formError.value = e.message || localeStore.t('common.error');
    toast.error(formError.value);
  } finally {
    saving.value = false;
  }
}

async function toggleActive(m) {
  if (updatingId.value === m.id) return;
  updatingId.value = m.id;
  try {
    await memberService.update(m.id, { is_active: !m.is_active });
    toast.success(localeStore.t('common.success'));
    fetchData();
  } catch (e) {
    toast.error(e.message || localeStore.t('common.error'));
  } finally {
    updatingId.value = null;
  }
}

function confirmDelete(m) {
  deletingItem.value = m;
  showDeleteModal.value = true;
}

async function doDelete() {
  if (deleting.value || !deletingItem.value) return;
  deleting.value = true;
  try {
    await memberService.delete(deletingItem.value.id);
    toast.success(localeStore.t('common.success'));
    showDeleteModal.value = false;
    deletingItem.value = null;
    fetchData();
  } catch (e) {
    toast.error(e.message || localeStore.t('common.error'));
  } finally {
    deleting.value = false;
  }
}

function handleKeydown(e) {
  if (e.key !== 'Escape') return;
  if (showDeleteModal.value) showDeleteModal.value = false;
  else if (showModal.value) showModal.value = false;
}

onMounted(async () => {
  window.addEventListener('keydown', handleKeydown);
  await fetchData();
  startAutoTour(membersTourSteps);
  window.addEventListener('start-members-tour', handleTour);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown);
  window.removeEventListener('start-members-tour', handleTour);
});
</script>

<style scoped>
.member-initial {
  width: 48px;
  height: 48px;
  border-radius: var(--radius);
  background: var(--brand-soft);
  color: var(--brand);
  font-family: var(--font-display);
  font-size: 1.25rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
