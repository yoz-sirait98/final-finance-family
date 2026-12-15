<template>
  <div class="shopping-page fade-in">
    <!-- ===== Desktop View ===== -->
    <div class="d-none d-md-block">
      <div id="tour-shopping-header" class="page-header d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4>{{ $t('shopping.title') }}</h4>
          <p class="text-muted mb-0">{{ $t('shopping.subtitle') }}</p>
        </div>
        <div class="d-flex gap-2">
          <button
            id="tour-shopping-add-btn"
            type="button"
            class="btn btn-primary"
            :aria-label="$t('shopping.createPlan') || 'Create Plan'"
            @click="openAddPlan"
          >
            <i class="bi bi-plus-lg" aria-hidden="true"></i>
            <span class="d-none d-sm-inline">{{ $t('shopping.createPlan') || 'Create Plan' }}</span>
          </button>
        </div>
      </div>

      <!-- Focal summary -->
      <div v-if="!loading && !loadError && plans.length > 0" class="stat-card stat-card-hero mb-4">
        <div class="d-flex flex-wrap align-items-end justify-content-between gap-3">
          <div>
            <div class="stat-label mb-1">
              {{ activeTab === 'progress'
                  ? (localeStore.currentLocale === 'id' ? 'Estimasi Daftar Aktif' : 'Active Plans Estimate')
                  : (localeStore.currentLocale === 'id' ? 'Total Belanja Selesai' : 'Completed Plans Spent') }}
            </div>
            <div class="stat-value">
              <span class="ledger-total">
                Rp {{ (activeTab === 'progress' ? activePlansEstTotal : donePlansSpentTotal).toLocaleString('id-ID') }}
              </span>
            </div>
          </div>
          <div class="text-muted small">
            {{ activePlansCount }} {{ localeStore.currentLocale === 'id' ? 'aktif' : 'active' }}
            &middot; {{ donePlansCount }} {{ localeStore.currentLocale === 'id' ? 'selesai' : 'done' }}
          </div>
        </div>
      </div>

      <!-- Tabs for Plans -->
      <ul class="nav nav-pills mb-4" role="tablist">
        <li class="nav-item" role="presentation">
          <button
            type="button"
            role="tab"
            class="nav-link"
            :class="{ active: activeTab === 'progress' }"
            :aria-selected="activeTab === 'progress'"
            @click="activeTab = 'progress'"
          >
            <i class="bi bi-list-task me-1" aria-hidden="true"></i>{{ $t('shopping.onProgress') || 'On Progress' }}
            <span v-if="progressPlans.length" class="badge bg-danger ms-1">{{ progressPlans.length }}</span>
          </button>
        </li>
        <li class="nav-item" role="presentation">
          <button
            type="button"
            role="tab"
            class="nav-link"
            :class="{ active: activeTab === 'done' }"
            :aria-selected="activeTab === 'done'"
            @click="activeTab = 'done'"
          >
            <i class="bi bi-check2-circle me-1" aria-hidden="true"></i>{{ $t('shopping.done') || 'Done' }}
          </button>
        </li>
      </ul>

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

      <!-- Plans List -->
      <div v-else class="row g-3">
        <div v-if="filteredPlans.length === 0" class="col-12">
          <div class="stat-card state-block py-5">
            <i class="bi bi-card-checklist" aria-hidden="true"></i>
            <span>{{ $t('shopping.noPlans') || 'No shopping plans found.' }}</span>
          </div>
        </div>
        <div v-for="plan in filteredPlans" :key="plan.id" class="col-md-6 col-lg-4">
          <div class="card h-100 plan-card" @click="goToDetail(plan.id)">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-start mb-2 gap-2">
                <h5 class="card-title fw-semibold mb-0 h6">
                  <router-link :to="`/shopping/${plan.id}`" class="text-decoration-none text-primary" @click.stop>
                    {{ plan.location }}
                  </router-link>
                </h5>
                <span class="badge flex-shrink-0" :class="plan.status === 'locked' ? 'bg-secondary' : plan.status === 'done' ? 'bg-success' : 'bg-warning'">
                  <i v-if="plan.status === 'locked'" class="bi bi-lock-fill me-1" aria-hidden="true"></i>
                  {{ plan.status === 'locked' ? (localeStore.currentLocale === 'id' ? 'Terkunci' : 'Locked') : plan.status === 'done' ? ($t('shopping.done') || 'Done') : ($t('shopping.onProgress') || 'On Progress') }}
                </span>
              </div>
              <p class="text-muted small mb-1">
                <i class="bi bi-calendar3 me-1" aria-hidden="true"></i>{{ new Date(plan.created_at).toLocaleDateString() }}
              </p>
              <p class="text-muted small mb-0">
                <i class="bi bi-person me-1" aria-hidden="true"></i>{{ plan.created_by_member?.name || 'Unknown' }}
              </p>
            </div>
            <div class="card-footer d-flex justify-content-between align-items-center">
              <div class="d-flex align-items-center gap-2">
                <span v-if="plan.status === 'done' || plan.status === 'locked'" class="fw-bold text-danger">
                  Rp {{ (plan.transaction ? parseFloat(plan.transaction.amount || 0) : (plan.shopping_items?.reduce((sum, item) => sum + (parseFloat(item.price) || 0), 0) || 0)).toLocaleString('id-ID') }}
                </span>
                <span v-else class="text-muted small">
                  <i class="bi bi-people me-1" aria-hidden="true"></i>{{ plan.assigned_members?.length || 0 }} assigned
                </span>
                <button
                  v-if="plan.receipt_url"
                  type="button"
                  class="btn btn-sm btn-outline-info py-1 px-2"
                  title="View Receipt Photo"
                  @click.stop="openReceiptModal(plan)"
                >
                  <i class="bi bi-receipt me-1" aria-hidden="true"></i><span class="small">Struk</span>
                </button>
              </div>
              <button
                type="button"
                class="btn btn-sm btn-outline-danger"
                :aria-label="`${$t('common.delete')} ${plan.location}`"
                title="Delete Plan"
                @click.stop="confirmDeletePlan(plan)"
              >
                <i class="bi bi-trash" aria-hidden="true"></i>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ===== Mobile View ===== -->
    <div class="mobile-shopping-container d-md-none">
      <div class="page-header d-flex justify-content-between align-items-center mb-3">
        <div>
          <h4 class="mb-0">{{ $t('shopping.title') }}</h4>
          <p class="text-muted small mb-0">{{ $t('shopping.subtitle') }}</p>
        </div>
        <div class="d-flex align-items-center gap-2">
          <button
            type="button"
            class="toggle-btn border"
            aria-label="Start shopping tour"
            title="Start Tour"
            @click="handleTour"
          >
            <i class="bi bi-question-circle" aria-hidden="true"></i>
          </button>
          <button
            type="button"
            class="btn btn-primary btn-sm"
            :aria-label="$t('shopping.createPlan') || 'Create Plan'"
            @click="openAddPlan"
          >
            <i class="bi bi-plus-lg me-1" aria-hidden="true"></i>{{ $t('common.add') || 'Buat' }}
          </button>
        </div>
      </div>

      <!-- Mobile KPI Banner -->
      <div class="mobile-shopping-kpi mb-3">
        <div class="row g-2 text-center">
          <div class="col-6">
            <div class="mobile-kpi-item p-2">
              <span class="kpi-label d-block text-muted mb-1">{{ localeStore.currentLocale === 'id' ? 'Aktif' : 'Active Plans' }}</span>
              <span class="kpi-val text-warning fs-6 d-block">{{ activePlansCount }}</span>
              <small class="text-muted d-block extra-small">Est: <span class="ledger-total">Rp {{ activePlansEstTotal.toLocaleString('id-ID') }}</span></small>
            </div>
          </div>
          <div class="col-6 border-start">
            <div class="mobile-kpi-item p-2">
              <span class="kpi-label d-block text-muted mb-1">{{ localeStore.currentLocale === 'id' ? 'Selesai / Kunci' : 'Done / Locked' }}</span>
              <span class="kpi-val text-success fs-6 d-block">{{ donePlansCount }}</span>
              <small class="text-muted d-block extra-small">Spent: Rp {{ donePlansSpentTotal.toLocaleString('id-ID') }}</small>
            </div>
          </div>
        </div>
      </div>

      <!-- Search Bar & Tab Pills -->
      <div class="mb-3">
        <div class="input-group mb-2">
          <span class="input-group-text" aria-hidden="true"><i class="bi bi-search"></i></span>
          <label for="mobileShoppingSearch" class="visually-hidden">Search store or creator</label>
          <input
            id="mobileShoppingSearch"
            v-model="mobileSearchQuery"
            type="search"
            class="form-control"
            :placeholder="localeStore.currentLocale === 'id' ? 'Cari toko atau pembuat...' : 'Search store or creator...'"
          />
          <button
            v-if="mobileSearchQuery"
            type="button"
            class="btn btn-outline-secondary"
            :aria-label="localeStore.currentLocale === 'id' ? 'Hapus pencarian' : 'Clear search'"
            @click="mobileSearchQuery = ''"
          >
            <i class="bi bi-x-lg" aria-hidden="true"></i>
          </button>
        </div>

        <div class="d-flex gap-2" role="tablist">
          <button
            type="button"
            role="tab"
            class="btn filter-chip-btn flex-fill"
            :class="activeTab === 'progress' ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-selected="activeTab === 'progress'"
            @click="activeTab = 'progress'"
          >
            <i class="bi bi-list-task me-1" aria-hidden="true"></i>{{ $t('shopping.onProgress') || 'On Progress' }}
            <span v-if="progressPlans.length" class="badge bg-danger ms-1">{{ progressPlans.length }}</span>
          </button>
          <button
            type="button"
            role="tab"
            class="btn filter-chip-btn flex-fill"
            :class="activeTab === 'done' ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-selected="activeTab === 'done'"
            @click="activeTab = 'done'"
          >
            <i class="bi bi-check2-circle me-1" aria-hidden="true"></i>{{ $t('shopping.done') || 'Done' }}
          </button>
        </div>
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

      <!-- Mobile Plan Cards Feed -->
      <div v-else-if="filteredMobilePlans.length === 0" class="stat-card state-block py-5">
        <i class="bi bi-basket" aria-hidden="true"></i>
        <span>{{ $t('shopping.noPlans') || 'No shopping plans found.' }}</span>
      </div>

      <div v-else>
        <div v-for="plan in filteredMobilePlans" :key="'mob-'+plan.id" class="mobile-plan-card" @click="goToDetail(plan.id)">
          <div class="d-flex align-items-center justify-content-between mb-2 gap-2">
            <div class="d-flex align-items-center gap-2 min-w-0">
              <div class="plan-icon-avatar" :class="{'status-done': plan.status === 'done', 'status-locked': plan.status === 'locked'}" aria-hidden="true">
                <i :class="'bi ' + getStoreIcon(plan.location)"></i>
              </div>
              <div class="min-w-0">
                <h6 class="fw-semibold mb-0 text-capitalize text-truncate">
                  <router-link :to="`/shopping/${plan.id}`" class="text-decoration-none text-body" @click.stop>
                    {{ plan.location }}
                  </router-link>
                </h6>
                <small class="text-muted extra-small">
                  <i class="bi bi-person me-1" aria-hidden="true"></i>{{ plan.created_by_member?.name || 'Unknown' }} &bull; {{ new Date(plan.created_at).toLocaleDateString() }}
                </small>
              </div>
            </div>
            <span class="badge flex-shrink-0" :class="plan.status === 'locked' ? 'bg-secondary' : plan.status === 'done' ? 'bg-success' : 'bg-warning'">
              <i v-if="plan.status === 'locked'" class="bi bi-lock-fill me-1" aria-hidden="true"></i>
              {{ plan.status === 'locked' ? (localeStore.currentLocale === 'id' ? 'Terkunci' : 'Locked') : plan.status === 'done' ? ($t('shopping.done') || 'Done') : ($t('shopping.onProgress') || 'On Progress') }}
            </span>
          </div>

          <div class="mt-2 pt-2 border-top">
            <div class="d-flex justify-content-between align-items-center mb-1">
              <small class="text-muted extra-small">
                <i class="bi bi-check2-square me-1 text-primary" aria-hidden="true"></i>
                <template v-if="plan.shopping_items && plan.shopping_items.length">
                  {{ getPlanProgressInfo(plan).checked }} / {{ getPlanProgressInfo(plan).total }} {{ localeStore.currentLocale === 'id' ? 'barang selesai' : 'items checked' }}
                </template>
                <template v-else>
                  0 {{ localeStore.currentLocale === 'id' ? 'barang' : 'items' }}
                </template>
              </small>

              <span class="fw-bold small" :class="plan.status === 'done' || plan.status === 'locked' ? 'text-success' : 'text-primary'">
                Rp {{ (plan.transaction ? parseFloat(plan.transaction.amount || 0) : (plan.shopping_items?.reduce((sum, item) => sum + (parseFloat(item.price) || 0), 0) || 0)).toLocaleString('id-ID') }}
              </span>
            </div>

            <div v-if="plan.shopping_items && plan.shopping_items.length" class="progress mb-2" style="height: 5px;">
              <div class="progress-bar bg-success" :style="{ width: getPlanProgressInfo(plan).percent + '%' }"></div>
            </div>

            <div class="d-flex justify-content-between align-items-center mt-2">
              <div class="d-flex align-items-center gap-2">
                <button v-if="plan.receipt_url" type="button" class="btn btn-xs btn-outline-info" @click.stop="openReceiptModal(plan)">
                  <i class="bi bi-receipt me-1" aria-hidden="true"></i>Struk
                </button>
                <span v-if="plan.assigned_members?.length" class="badge bg-secondary-subtle text-secondary px-2 extra-small">
                  <i class="bi bi-people me-1" aria-hidden="true"></i>{{ plan.assigned_members.length }}
                </span>
              </div>
              <div class="d-flex align-items-center gap-1">
                <button
                  type="button"
                  class="btn btn-sm btn-outline-danger"
                  :aria-label="`${$t('common.delete')} ${plan.location}`"
                  @click.stop="confirmDeletePlan(plan)"
                >
                  <i class="bi bi-trash" aria-hidden="true"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Floating Action Button (FAB) -->
      <button
        type="button"
        class="mobile-fab-btn"
        :aria-label="$t('shopping.createPlan') || 'Create Plan'"
        title="Create Plan"
        @click="openAddPlan"
      >
        <i class="bi bi-plus-lg" aria-hidden="true"></i>
      </button>
    </div>

    <!-- Create Plan Modal -->
    <div v-if="showAddModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showAddModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ $t('shopping.createPlan') || 'Create Shopping Plan' }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showAddModal = false"></button>
        </div>
        <form @submit.prevent="savePlan">
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label" for="planLocationInput">{{ $t('shopping.location') || 'Shopping Location' }}</label>
              <input id="planLocationInput" v-model="planForm.location" class="form-control" placeholder="e.g. Supermarket, Market" required autofocus />
            </div>
            <div class="mb-3">
              <label class="form-label" for="planCreatorSelect">{{ $t('common.member') }} (Created By)</label>
              <select id="planCreatorSelect" v-model="planForm.created_by" class="form-select" required @change="onCreatorChange">
                <option value="" disabled>- {{ $t('transactions.selectMember') }} -</option>
                <option v-for="m in members" :key="m.id" :value="m.id">{{ m.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <span class="form-label d-block fw-semibold"><i class="bi bi-whatsapp text-success me-1" aria-hidden="true"></i>Notification Target</span>

              <div v-if="familyGroupId" class="mb-3 d-flex gap-3">
                <div class="form-check">
                  <input class="form-check-input" type="radio" id="targetGroup" value="group" v-model="planForm.notificationTarget" />
                  <label class="form-check-label" for="targetGroup">Family Group</label>
                </div>
                <div class="form-check">
                  <input class="form-check-input" type="radio" id="targetMembers" value="members" v-model="planForm.notificationTarget" />
                  <label class="form-check-label" for="targetMembers">Specific Members</label>
                </div>
              </div>
              <div v-else class="alert alert-secondary small py-2 mb-3">
                <i class="bi bi-info-circle me-1" aria-hidden="true"></i>Group notifications are disabled. Add a Group ID in Settings.
              </div>

              <div v-if="!familyGroupId || planForm.notificationTarget === 'members'" class="border rounded p-2 bg-light" style="max-height: 150px; overflow-y: auto;">
                <div v-for="m in members" :key="'assign-'+m.id" class="form-check mb-1">
                  <input class="form-check-input" type="checkbox" :value="m.id" :id="'assign-'+m.id" v-model="planForm.assigned_members" />
                  <label class="form-check-label d-flex align-items-center" :for="'assign-'+m.id">
                    {{ m.name }}
                    <span v-if="m.whatsapp_number && m.notifications_enabled" class="badge bg-success ms-2" style="font-size:0.65rem">Ready</span>
                    <span v-else class="badge bg-secondary ms-2" style="font-size:0.65rem">No WA</span>
                  </label>
                </div>
              </div>

              <small v-if="!familyGroupId || planForm.notificationTarget === 'members'" class="text-muted mt-1 d-block">
                <i class="bi bi-info-circle me-1" aria-hidden="true"></i>Select at least one member. Only members marked Ready receive a WhatsApp alert.
              </small>
              <small v-else class="text-muted mt-1 d-block">
                <i class="bi bi-info-circle me-1" aria-hidden="true"></i>Message will be sent to the Family Group.
              </small>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showAddModal = false">{{ $t('common.cancel') }}</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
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
          <h5 class="modal-title text-danger"><i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showDeleteModal = false"></button>
        </div>
        <div class="modal-body">
          <p class="mb-0">{{ $t('common.confirmDelete') }}</p>
        </div>
        <div class="modal-footer border-0 pt-0">
          <button type="button" class="btn btn-secondary" @click="showDeleteModal = false">{{ $t('common.cancel') }}</button>
          <button type="button" class="btn btn-danger" :disabled="deleting" @click="doDeletePlan">
            <span v-if="deleting" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
            {{ $t('common.delete') }}
          </button>
        </div>
      </div>
    </div>

    <!-- Receipt Image Lightbox Modal -->
    <div v-if="showReceiptLightbox" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showReceiptLightbox = false">
      <div class="vue-modal text-center" style="max-width: 500px;">
        <div class="modal-header">
          <h5 class="modal-title"><i class="bi bi-file-image me-2 text-primary" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Foto Struk' : 'Receipt Photo' }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showReceiptLightbox = false"></button>
        </div>
        <div class="modal-body p-3">
          <img
            :src="receiptLightboxUrl"
            :alt="localeStore.currentLocale === 'id' ? 'Foto struk belanja' : 'Shopping receipt photo'"
            width="460"
            height="600"
            class="img-fluid rounded border"
            style="max-height: 70vh; width: auto; height: auto; object-fit: contain;"
          />
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary btn-sm" @click="showReceiptLightbox = false">{{ $t('common.close') }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { useTour } from '../composables/useTour';
import { shoppingTourSteps } from '../tours/shoppingTour';
import { shoppingPlanService } from '../services/shoppingPlanService';
import { memberService } from '../services/memberService';
import { useAuthStore } from '../stores/auth';
import { useToastStore } from '../stores/toast';
import { useLocaleStore } from '../stores/locale';
import { supabase } from '../lib/supabase';
import { pushDispatcherService } from '../services/pushDispatcherService';
import { whatsappService } from '../services/whatsappService';
import { getReceiptSignedUrl } from '../services/storageService';

const { startAutoTour, startTour } = useTour('shopping');
const handleTour = () => startTour(shoppingTourSteps);

const router = useRouter();
const authStore = useAuthStore();
const toast = useToastStore();
const localeStore = useLocaleStore();

const plans = ref([]);
const members = ref([]);
const loading = ref(true);
const loadError = ref('');
const activeTab = ref('progress');
const saving = ref(false);
const showAddModal = ref(false);
const planForm = ref({ location: '', created_by: '', assigned_members: [], notificationTarget: 'group' });
const familyGroupId = ref(null);
const showDeleteModal = ref(false);
const planToDelete = ref(null);
const deleting = ref(false);

const showReceiptLightbox = ref(false);
const receiptLightboxUrl = ref('');
const loadingReceiptUrl = ref(false);

async function openReceiptModal(plan) {
  if (!plan?.receipt_url) return;
  loadingReceiptUrl.value = true;
  try {
    const url = await getReceiptSignedUrl(plan.receipt_url);
    if (url) {
      receiptLightboxUrl.value = url;
      showReceiptLightbox.value = true;
    } else {
      toast.error('Receipt image not found');
    }
  } catch (err) {
    toast.error('Failed to load receipt image');
  } finally {
    loadingReceiptUrl.value = false;
  }
}

const progressPlans = computed(() => plans.value.filter(p => p.status === 'progress'));
const donePlans = computed(() => plans.value.filter(p => p.status === 'done' || p.status === 'locked'));
const filteredPlans = computed(() => activeTab.value === 'progress' ? progressPlans.value : donePlans.value);

const mobileSearchQuery = ref('');

function getStoreIcon(location) {
  if (!location) return 'bi-cart';
  const loc = location.toLowerCase();
  if (loc.includes('supermarket') || loc.includes('pasar') || loc.includes('grocer') || loc.includes('market')) return 'bi-cart';
  if (loc.includes('mall') || loc.includes('plaza') || loc.includes('outlet')) return 'bi-bag';
  if (loc.includes('apotek') || loc.includes('pharmacy') || loc.includes('kimia') || loc.includes('k-24')) return 'bi-capsule';
  if (loc.includes('minimarket') || loc.includes('indo') || loc.includes('alfa')) return 'bi-shop';
  if (loc.includes('elektronik') || loc.includes('hardware') || loc.includes('ace')) return 'bi-cpu';
  return 'bi-basket';
}

const activePlansCount = computed(() => progressPlans.value.length);
const donePlansCount = computed(() => donePlans.value.length);

const activePlansEstTotal = computed(() => {
  return progressPlans.value.reduce((sum, p) => {
    const itemsSum = p.shopping_items?.reduce((s, i) => s + (parseFloat(i.price) || 0), 0) || 0;
    return sum + itemsSum;
  }, 0);
});

const donePlansSpentTotal = computed(() => {
  return donePlans.value.reduce((sum, p) => {
    if (p.transaction) return sum + parseFloat(p.transaction.amount || 0);
    const itemsSum = p.shopping_items?.reduce((s, i) => s + (parseFloat(i.price) || 0), 0) || 0;
    return sum + itemsSum;
  }, 0);
});

function getPlanProgressInfo(plan) {
  const items = plan.shopping_items || [];
  const total = items.length;
  if (total === 0) return { checked: 0, total: 0, percent: 0 };
  const checked = items.filter(i => i.is_checked).length;
  const percent = Math.round((checked / total) * 100);
  return { checked, total, percent };
}

const filteredMobilePlans = computed(() => {
  const base = filteredPlans.value;
  if (!mobileSearchQuery.value.trim()) return base;
  const q = mobileSearchQuery.value.toLowerCase().trim();
  return base.filter(p => {
    const locMatch = p.location?.toLowerCase().includes(q);
    const creatorMatch = p.created_by_member?.name?.toLowerCase().includes(q);
    return locMatch || creatorMatch;
  });
});

let subscription;

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  try {
    const { data } = await shoppingPlanService.list();
    plans.value = data.data || [];
  } catch (e) {
    loadError.value = e.message || 'Failed to load shopping plans';
    toast.error('Failed to load shopping plans');
  } finally {
    loading.value = false;
  }
}

async function fetchMembers() {
  try {
    const { data } = await memberService.list();
    members.value = data.data || [];
  } catch (e) {}
}

async function openAddPlan() {
  if (!members.value.length) {
    await fetchMembers();
  }
  const defaultMember = members.value[0]?.id ? Number(members.value[0].id) : null;
  planForm.value = {
    location: '',
    created_by: defaultMember,
    assigned_members: defaultMember ? [defaultMember] : [],
    notificationTarget: familyGroupId.value ? 'group' : 'members'
  };
  showAddModal.value = true;
}

function onCreatorChange() {
  const creatorId = Number(planForm.value.created_by);
  if (creatorId && !planForm.value.assigned_members.includes(creatorId)) {
    planForm.value.assigned_members.push(creatorId);
  }
}

async function savePlan() {
  if (saving.value) return;
  if (!planForm.value.location || !planForm.value.location.trim()) {
    toast.error(localeStore.currentLocale === 'id' ? 'Lokasi belanja harus diisi.' : 'Shopping location is required.');
    return;
  }

  const memberId = Number(planForm.value.created_by) || Number(members.value[0]?.id);
  if (!memberId) {
    toast.error(localeStore.currentLocale === 'id' ? 'Pilih anggota pembuat yang valid.' : 'Please select a valid member.');
    return;
  }

  let assignedIds = [];
  if (!familyGroupId.value || planForm.value.notificationTarget === 'members') {
    assignedIds = (planForm.value.assigned_members || [])
      .map(id => Number(id))
      .filter(id => !isNaN(id) && id > 0);
    if (assignedIds.length === 0) {
      assignedIds = [memberId];
    }
  }

  saving.value = true;
  const payload = {
    location: planForm.value.location.trim(),
    created_by: memberId,
    assigned_members: assignedIds,
    status: 'progress'
  };

  try {
    await shoppingPlanService.create(payload);

    showAddModal.value = false;
    toast.success(localeStore.t('common.success'));
    fetchData();

    const creatorName = members.value.find(m => Number(m.id) === memberId)?.name || 'Someone';
    pushDispatcherService.dispatchPushNotification({
      templateKey: 'SHOPPING_PLAN_CREATED',
      params: { creator: creatorName, location: payload.location },
      url: '/shopping'
    }).catch(() => {});

    sendWhatsAppNotification(payload).catch(err => console.warn('WA plan notice failed:', err));
  } catch (e) {
    toast.error(e.response?.data?.message || e.message || 'Failed to save shopping plan');
  } finally {
    saving.value = false;
  }
}

function confirmDeletePlan(plan) {
  planToDelete.value = plan;
  showDeleteModal.value = true;
}

async function doDeletePlan() {
  if (deleting.value || !planToDelete.value) return;
  deleting.value = true;
  try {
    await shoppingPlanService.delete(planToDelete.value.id);
    toast.success(localeStore.t('common.success'));
    fetchData();
    window.dispatchEvent(new CustomEvent('shopping-plans-updated'));
    showDeleteModal.value = false;
  } catch (e) {
    toast.error(localeStore.t('common.error'));
  } finally {
    deleting.value = false;
  }
}

function goToDetail(planId) {
  router.push(`/shopping/${planId}`);
}

async function sendWhatsAppNotification(planPayload) {
  try {
    const isGroup = planForm.value.notificationTarget === 'group';
    let targetGroupId = null;
    let targetPhoneNumbers = null;
    let assignedNamesStr = '';

    const creator = members.value.find(m => m.id === planPayload.created_by);
    const creatorName = creator ? creator.name : 'Unknown';

    if (isGroup) {
      if (!familyGroupId.value) return;
      targetGroupId = familyGroupId.value;
    } else {
      if (!planPayload.assigned_members || planPayload.assigned_members.length === 0) return;
      const assignedMembers = members.value.filter(m => planPayload.assigned_members.includes(m.id) && m.whatsapp_number && m.notifications_enabled);
      if (assignedMembers.length === 0) {
        toast.warning('No assigned members have WhatsApp notifications enabled.');
        return;
      }
      targetPhoneNumbers = assignedMembers.map(m => m.whatsapp_number);
      assignedNamesStr = assignedMembers.map(m => m.name).join(', ');
    }

    const isId = localeStore.currentLocale === 'id';
    const dateStr = new Date().toLocaleDateString(isId ? 'id-ID' : 'en-GB', { day: '2-digit', month: 'short', year: 'numeric' });

    let message = '';
    if (isId) {
      message = `*DAFTAR BELANJA BARU*\n\nDaftar belanja baru telah dibuat.\n\n*Lokasi:* ${planPayload.location}\n*Dibuat oleh:* ${creatorName}\n`;
      if (!isGroup && assignedNamesStr) {
        message += `*Ditugaskan ke:* ${assignedNamesStr}\n`;
      }
      message += `*Tanggal:* ${dateStr}\n\nBuka aplikasi Family Finance untuk mengelola barang belanjaan.`;
    } else {
      message = `*NEW SHOPPING LIST*\n\nA new shopping list has been created.\n\n*Location:* ${planPayload.location}\n*Created by:* ${creatorName}\n`;
      if (!isGroup && assignedNamesStr) {
        message += `*Assigned to:* ${assignedNamesStr}\n`;
      }
      message += `*Date:* ${dateStr}\n\nOpen Family Finance to manage the items.`;
    }

    toast.info(isId ? 'Mengirim notifikasi WhatsApp ke antrean Hermes...' : 'Queueing WhatsApp notification via Hermes...');

    await whatsappService.queueMessage({
      eventType: 'shopping_created',
      groupId: isGroup ? targetGroupId : null,
      numbers: isGroup ? null : targetPhoneNumbers,
      message
    });

    toast.success(isId ? 'Notifikasi WhatsApp masuk antrean Hermes.' : 'WhatsApp notification queued for Hermes.');
  } catch (err) {
    console.error('WhatsApp Notification Error:', err);
    toast.error(`WhatsApp Error: ${err.message}`);
  }
}

function setupRealtime() {
  subscription = supabase
    .channel('public:shopping_plans')
    .on('postgres_changes', { event: '*', schema: 'public', table: 'shopping_plans', filter: `family_id=eq.${authStore.familyId}` }, () => {
      fetchData();
    })
    .subscribe();
}

onMounted(async () => {
  startAutoTour(shoppingTourSteps);
  window.addEventListener('start-shopping-tour', handleTour);

  fetchData();
  fetchMembers();
  setupRealtime();
  if (authStore.familyId) {
    const { data } = await supabase.from('families').select('whatsapp_group_id').eq('id', authStore.familyId).single();
    if (data?.whatsapp_group_id) {
      familyGroupId.value = data.whatsapp_group_id;
    }
  }
});

onUnmounted(() => {
  window.removeEventListener('start-shopping-tour', handleTour);

  if (subscription) {
    supabase.removeChannel(subscription);
  }
});
</script>

<style scoped>
.plan-card {
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.plan-card:hover {
  border-color: var(--brand);
  background: var(--surface-2);
}
</style>
