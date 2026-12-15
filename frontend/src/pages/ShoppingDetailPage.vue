<template>
  <div class="shopping-detail-page fade-in">
    <!-- ===== Desktop View ===== -->
    <div class="d-none d-md-block">
      <!-- Header with Back Button -->
      <div id="tour-sd-header" class="page-header d-flex justify-content-between align-items-center mb-4">
        <div class="d-flex align-items-center gap-3">
          <button
            type="button"
            class="btn btn-outline-secondary btn-sm"
            :aria-label="localeStore.currentLocale === 'id' ? 'Kembali ke daftar belanja' : 'Back to shopping plans'"
            @click="router.push('/shopping')"
          >
            <i class="bi bi-arrow-left" aria-hidden="true"></i>
          </button>
          <div>
            <h4 class="mb-0">{{ plan?.location || $t('common.loading') }}</h4>
            <p class="text-muted small mb-0" v-if="plan">
              Created by {{ plan.created_by_member?.name }} on {{ new Date(plan.created_at).toLocaleDateString() }}
            </p>
          </div>
        </div>
        <div class="d-flex align-items-center gap-2" v-if="plan">
          <button v-if="plan.receipt_url" type="button" class="btn btn-outline-info btn-sm" title="View Scanned Receipt" @click="openReceiptModal">
            <i class="bi bi-receipt me-1" aria-hidden="true"></i><span>{{ localeStore.currentLocale === 'id' ? 'Lihat Struk' : 'View Receipt' }}</span>
          </button>
          <span class="badge" :class="plan.status === 'locked' ? 'bg-secondary' : plan.status === 'done' ? 'bg-success' : 'bg-warning'">
            <i v-if="plan.status === 'locked'" class="bi bi-lock-fill me-1" aria-hidden="true"></i>
            {{ plan.status === 'locked' ? (localeStore.currentLocale === 'id' ? 'Terkunci' : 'Locked') : plan.status === 'done' ? ($t('shopping.done') || 'Done') : ($t('shopping.onProgress') || 'On Progress') }}
          </span>
        </div>
      </div>

      <div v-if="loadError" class="stat-card state-block state-error mb-4" role="alert">
        <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
        <span>{{ loadError }}</span>
        <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="reloadAll">
          {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
        </button>
      </div>

      <!-- Items Section -->
      <div v-else class="card mb-4">
        <div class="card-header d-flex justify-content-between align-items-center py-3">
          <h6 class="mb-0 fw-semibold">Shopping Items</h6>
          <button v-if="plan?.status !== 'locked' && plan?.status !== 'done'" type="button" class="btn btn-sm btn-primary" :aria-label="$t('common.add')" @click="openAddItem">
            <i class="bi bi-plus-lg" aria-hidden="true"></i><span class="d-none d-sm-inline">Add Item</span>
          </button>
        </div>
        <div class="card-body p-0">
          <div v-if="loadingItems" class="state-block py-5">
            <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
            <span>{{ $t('common.loading') }}</span>
          </div>
          <div v-else-if="items.length === 0" class="state-block py-5">
            <i class="bi bi-basket" aria-hidden="true"></i>
            <span>No items added to this plan yet.</span>
          </div>
          <div v-else class="list-group list-group-flush">
            <div v-for="item in items" :key="item.id" class="list-group-item d-flex justify-content-between align-items-center py-3" :class="{'bg-light': item.is_checked}">
              <div class="d-flex align-items-center gap-3">
                <input
                  type="checkbox"
                  class="form-check-input mt-0"
                  style="width: 1.4em; height: 1.4em;"
                  v-model="item.is_checked"
                  :aria-label="`Mark ${item.name} as checked`"
                  :disabled="plan?.status === 'locked' || plan?.status === 'done'"
                  @change="toggleCheck(item)"
                />
                <div>
                  <div class="d-flex align-items-center gap-2">
                    <h6 class="mb-0 fw-semibold" :class="{'text-decoration-line-through text-muted': plan?.status === 'locked' || item.is_checked}">{{ item.name }}</h6>
                    <span class="badge bg-primary-subtle text-primary border border-primary-subtle" style="font-size: 0.72rem;">
                      {{ (item.qty !== undefined && item.qty !== null ? item.qty : 1) }} {{ item.unit || 'pcs' }}
                    </span>
                  </div>
                  <div class="d-flex align-items-center gap-2 text-muted" style="font-size: 0.75rem;">
                    <span>Added by {{ item.added_by_member?.name || 'Unknown' }}</span>
                    <span v-if="item.price > 0 && parseFloat(item.qty) > 1">&bull; @ Rp {{ Math.round(item.price / item.qty).toLocaleString('id-ID') }} / {{ item.unit || 'pcs' }}</span>
                  </div>
                </div>
              </div>
              <div class="d-flex align-items-center gap-2">
                <template v-if="plan?.status === 'progress' || !plan?.status">
                  <div class="input-group input-group-sm" style="width: 140px;">
                    <span class="input-group-text">Rp</span>
                    <input
                      type="number"
                      class="form-control"
                      v-model="item.price"
                      :aria-label="`Estimated price for ${item.name}`"
                      placeholder="Est. Price"
                      @change="updateItemPrice(item)"
                    />
                  </div>
                </template>
                <template v-else>
                  <span class="fw-semibold" :class="Number(item.price) < 0 ? 'text-danger' : 'text-muted'">
                    {{ Number(item.price) < 0 ? `-Rp ${Math.abs(Number(item.price)).toLocaleString('id-ID')}` : `Rp ${Number(item.price || 0).toLocaleString('id-ID')}` }}
                  </span>
                </template>

                <template v-if="plan?.status !== 'locked'">
                  <button
                    type="button"
                    class="btn btn-sm btn-outline-primary ms-1"
                    :aria-label="`Edit ${item.name}`"
                    @click="openEditItem(item)"
                  >
                    <i class="bi bi-pencil" aria-hidden="true"></i>
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm btn-outline-danger"
                    :aria-label="`Delete ${item.name}`"
                    @click="confirmDeleteItem(item)"
                  >
                    <i class="bi bi-trash" aria-hidden="true"></i>
                  </button>
                </template>
              </div>
            </div>
          </div>
        </div>
        <div class="card-footer d-flex justify-content-between align-items-center py-3" v-if="items.length > 0">
          <span class="text-muted">Total ({{ items.length }} items)</span>
          <h5 class="mb-0 fw-bold text-primary"><span class="ledger-total">Rp {{ totalAmount.toLocaleString('id-ID') }}</span></h5>
        </div>
      </div>

      <!-- Desktop Actions -->
      <div v-if="plan?.status === 'progress' && items.length > 0" class="d-flex justify-content-end">
        <button type="button" class="btn btn-success px-4" @click="openChoiceModal">
          <i class="bi bi-cart-check me-2" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Selesaikan' : 'Complete Plan' }}
        </button>
      </div>
      <div v-else-if="plan?.status === 'done' || plan?.status === 'locked'" class="d-flex justify-content-end gap-2">
        <button type="button" class="btn btn-outline-primary px-4" :disabled="isRestocking" @click="restockAllToPantry">
          <span v-if="isRestocking" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
          <i v-else class="bi bi-box-arrow-in-down me-2" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Masukkan ke Dapur/Kulkas' : 'Restock to Pantry' }}
        </button>
        <button v-if="plan?.status === 'done'" type="button" class="btn btn-dark px-4" :disabled="isLocking" @click="lockPlan">
          <span v-if="isLocking" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
          <i v-else class="bi bi-lock me-2" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Kunci Rencana' : 'Lock Plan' }}
        </button>
      </div>
    </div>

    <!-- ===== Mobile View ===== -->
    <div class="mobile-shopping-detail-container d-md-none">
      <!-- Mobile Detail Header -->
      <div class="d-flex justify-content-between align-items-center mb-3">
        <div class="d-flex align-items-center gap-2">
          <button
            type="button"
            class="toggle-btn border"
            :aria-label="localeStore.currentLocale === 'id' ? 'Kembali ke daftar belanja' : 'Back to shopping plans'"
            @click="router.push('/shopping')"
          >
            <i class="bi bi-arrow-left" aria-hidden="true"></i>
          </button>
          <div>
            <h5 class="font-display fw-semibold mb-0 text-truncate" style="max-width: 180px;">{{ plan?.location || $t('common.loading') }}</h5>
            <small class="text-muted d-block extra-small">
              {{ plan?.created_by_member?.name || 'Unknown' }} &bull; {{ plan ? new Date(plan.created_at).toLocaleDateString() : '' }}
            </small>
          </div>
        </div>
        <div class="d-flex align-items-center gap-2" v-if="plan">
          <button v-if="plan.receipt_url" type="button" class="btn btn-xs btn-outline-info" @click="openReceiptModal">
            <i class="bi bi-receipt me-1" aria-hidden="true"></i>Struk
          </button>
          <span class="badge" :class="plan.status === 'locked' ? 'bg-secondary' : plan.status === 'done' ? 'bg-success' : 'bg-warning'">
            <i v-if="plan.status === 'locked'" class="bi bi-lock-fill me-1" aria-hidden="true"></i>
            {{ plan.status === 'locked' ? (localeStore.currentLocale === 'id' ? 'Terkunci' : 'Locked') : plan.status === 'done' ? ($t('shopping.done') || 'Done') : ($t('shopping.onProgress') || 'On Progress') }}
          </span>
        </div>
      </div>

      <!-- Progress & Summary Card -->
      <div class="mobile-detail-progress-card">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <span class="small fw-bold text-muted">
            <i class="bi bi-check2-square text-success me-1"></i>
            {{ checkedCount }} / {{ items.length }} {{ localeStore.currentLocale === 'id' ? 'Barang Selesai' : 'Items Checked' }}
          </span>
          <span class="badge bg-success bg-opacity-25 text-success fw-bold">{{ checkedPercent }}%</span>
        </div>
        
        <div class="progress mb-3" style="height: 6px;">
          <div class="progress-bar bg-success" :style="{ width: checkedPercent + '%' }"></div>
        </div>

        <!-- Mobile Item Filter Chips -->
        <div class="d-flex gap-1">
          <button class="btn filter-chip-btn flex-fill" :class="mobileItemFilter === 'all' ? 'btn-primary' : 'btn-outline-secondary'" @click="mobileItemFilter = 'all'">
            {{ localeStore.currentLocale === 'id' ? 'Semua' : 'All' }} ({{ items.length }})
          </button>
          <button class="btn filter-chip-btn flex-fill" :class="mobileItemFilter === 'pending' ? 'btn-primary' : 'btn-outline-secondary'" @click="mobileItemFilter = 'pending'">
            {{ localeStore.currentLocale === 'id' ? 'Belum' : 'Pending' }} ({{ pendingCount }})
          </button>
          <button class="btn filter-chip-btn flex-fill" :class="mobileItemFilter === 'checked' ? 'btn-primary' : 'btn-outline-secondary'" @click="mobileItemFilter = 'checked'">
            {{ localeStore.currentLocale === 'id' ? 'Selesai' : 'Done' }} ({{ checkedCount }})
          </button>
        </div>
      </div>

      <!-- Mobile Checklist Items Feed -->
      <div v-if="loadingItems" class="stat-card state-block py-5">
        <span class="spinner-border spinner-border-sm text-primary" aria-hidden="true"></span>
        <span>{{ $t('common.loading') }}</span>
      </div>

      <div v-else-if="loadError" class="stat-card state-block state-error py-5" role="alert">
        <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
        <span>{{ loadError }}</span>
        <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="reloadAll">
          {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
        </button>
      </div>

      <div v-else-if="filteredMobileItems.length === 0" class="stat-card state-block py-5">
        <i class="bi bi-basket" aria-hidden="true"></i>
        <span class="small">{{ localeStore.currentLocale === 'id' ? 'Belum ada barang di daftar ini.' : 'No items match your filter.' }}</span>
      </div>

      <div v-else>
        <div v-for="item in filteredMobileItems" :key="'mob-item-'+item.id" class="mobile-item-card" :class="{'item-checked': item.is_checked}">
          <div class="d-flex align-items-center justify-content-between">
            <div class="d-flex align-items-center gap-3 flex-grow-1 min-w-0 me-2">
              <input
                type="checkbox"
                class="mobile-item-checkbox"
                v-model="item.is_checked"
                :aria-label="`Mark ${item.name} as checked`"
                :disabled="plan?.status === 'locked' || plan?.status === 'done'"
                @change="toggleCheck(item)"
              />
              <div class="text-truncate">
                <div class="d-flex align-items-center gap-1 text-truncate">
                  <h6 class="mb-0 fw-semibold text-truncate" :class="{'text-decoration-line-through text-muted': plan?.status === 'locked' || item.is_checked}">
                    {{ item.name }}
                  </h6>
                  <span class="badge bg-primary-subtle text-primary border border-primary-subtle px-1 py-0 flex-shrink-0" style="font-size: 0.68rem;">
                    {{ (item.qty !== undefined && item.qty !== null ? item.qty : 1) }} {{ item.unit || 'pcs' }}
                  </span>
                </div>
                <small class="text-muted d-block extra-small">
                  {{ item.added_by_member?.name || 'Unknown' }}
                  <span v-if="item.price > 0 && parseFloat(item.qty) > 1"> &bull; @ Rp {{ Math.round(item.price / item.qty).toLocaleString('id-ID') }}</span>
                </small>
              </div>
            </div>

            <div class="d-flex align-items-center gap-1 flex-shrink-0">
              <template v-if="plan?.status === 'progress' || !plan?.status">
                <div class="input-group input-group-sm" style="width: 110px;">
                  <span class="input-group-text p-1 border-0 bg-transparent text-muted extra-small">Rp</span>
                  <input
                    type="number"
                    class="form-control form-control-sm px-1 text-end rounded"
                    v-model="item.price"
                    :aria-label="`Price for ${item.name}`"
                    placeholder="0"
                    @change="updateItemPrice(item)"
                  />
                </div>
              </template>
              <template v-else>
                <span class="fw-bold small" :class="Number(item.price) < 0 ? 'text-danger' : 'text-success'">
                  Rp {{ Number(item.price || 0).toLocaleString('id-ID') }}
                </span>
              </template>

              <template v-if="plan?.status !== 'locked'">
                <button type="button" class="btn btn-sm btn-outline-primary" :aria-label="`Edit ${item.name}`" @click="openEditItem(item)">
                  <i class="bi bi-pencil" aria-hidden="true"></i>
                </button>
                <button type="button" class="btn btn-sm btn-outline-danger" :aria-label="`Delete ${item.name}`" @click="confirmDeleteItem(item)">
                  <i class="bi bi-trash" aria-hidden="true"></i>
                </button>
              </template>
            </div>
          </div>
        </div>
      </div>

      <!-- Mobile Sticky Bottom Bar -->
      <div class="mobile-sticky-bottom-bar d-flex justify-content-between align-items-center">
        <div>
          <small class="text-muted d-block extra-small">Total ({{ items.length }} {{ localeStore.currentLocale === 'id' ? 'barang' : 'items' }})</small>
          <span class="fw-bold text-primary fs-6"><span class="ledger-total">Rp {{ totalAmount.toLocaleString('id-ID') }}</span></span>
        </div>

        <div class="d-flex align-items-center gap-2">
          <button v-if="plan?.status !== 'locked' && plan?.status !== 'done'" type="button" class="btn btn-sm btn-outline-primary" @click="openAddItem">
            <i class="bi bi-plus-lg me-1" aria-hidden="true"></i>Add
          </button>

          <button v-if="plan?.status === 'progress' && items.length > 0" type="button" class="btn btn-sm btn-success" @click="openChoiceModal">
            <i class="bi bi-cart-check me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Selesaikan' : 'Complete' }}
          </button>

          <button
            v-else-if="plan?.status === 'done' || plan?.status === 'locked'"
            type="button"
            class="btn btn-sm btn-outline-primary"
            :disabled="isRestocking"
            :aria-label="localeStore.currentLocale === 'id' ? 'Masukkan ke Dapur' : 'Restock to Pantry'"
            title="Restock to Pantry"
            @click="restockAllToPantry"
          >
            <span v-if="isRestocking" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
            <i v-else class="bi bi-box-arrow-in-down" aria-hidden="true"></i>
          </button>

          <button v-if="plan?.status === 'done'" type="button" class="btn btn-sm btn-dark" :disabled="isLocking" @click="lockPlan">
            <span v-if="isLocking" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
            <i v-else class="bi bi-lock me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Kunci' : 'Lock' }}
          </button>
        </div>
      </div>
    </div>


    <!-- Choice Modal (Mark as Done vs. Checkout) -->
    <div v-if="showChoiceModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showChoiceModal = false">
      <div class="vue-modal" style="max-width: 480px;">
        <div class="modal-header">
          <h5 class="modal-title"><i class="bi bi-check2-square me-2 text-success" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Selesaikan Belanja' : 'Complete Shopping Plan' }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showChoiceModal = false"></button>
        </div>
        <div class="modal-body">
          <p class="text-muted mb-3">{{ localeStore.currentLocale === 'id' ? 'Bagaimana Anda ingin menyelesaikan rencana belanja ini?' : 'How would you like to finalize this plan?' }}</p>

          <button
            type="button"
            class="choice-card w-100 text-start p-3 mb-3 rounded border"
            :class="{ 'choice-card-selected': selectedChoice === 'done' }"
            :aria-pressed="selectedChoice === 'done'"
            @click="selectedChoice = 'done'"
          >
            <span class="d-flex align-items-start gap-3">
              <span class="choice-icon flex-shrink-0" style="background: var(--income-soft); color: var(--income);" aria-hidden="true">
                <i class="bi bi-check-lg fs-5"></i>
              </span>
              <span>
                <span class="fw-semibold d-block mb-1">{{ localeStore.currentLocale === 'id' ? 'Tandai Selesai Saja' : 'Mark as Done' }}</span>
                <small class="text-muted">{{ localeStore.currentLocale === 'id' ? 'Selesaikan rencana tanpa mencatat ke transaksi. Daftar belanja disimpan sebagai referensi.' : 'Complete the plan without recording a transaction. Items are kept as reference.' }}</small>
              </span>
            </span>
          </button>

          <button
            type="button"
            class="choice-card w-100 text-start p-3 rounded border"
            :class="{ 'choice-card-selected': selectedChoice === 'checkout' }"
            :aria-pressed="selectedChoice === 'checkout'"
            @click="selectedChoice = 'checkout'"
          >
            <span class="d-flex align-items-start gap-3">
              <span class="choice-icon flex-shrink-0" style="background: var(--brand-soft); color: var(--brand);" aria-hidden="true">
                <i class="bi bi-credit-card fs-5"></i>
              </span>
              <span>
                <span class="fw-semibold d-block mb-1">{{ localeStore.currentLocale === 'id' ? 'Checkout & Catat Transaksi' : 'Checkout & Record Transaction' }}</span>
                <small class="text-muted">{{ localeStore.currentLocale === 'id' ? 'Selesaikan dan otomatis buat transaksi pengeluaran sebesar total belanja.' : 'Complete the plan and create an expense transaction for the total amount.' }}</small>
              </span>
            </span>
          </button>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" @click="showChoiceModal = false">{{ $t('common.cancel') }}</button>
          <button type="button" class="btn btn-primary" :disabled="!selectedChoice || isMarkingDone" @click="proceedWithChoice">
            <span v-if="isMarkingDone" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
            {{ localeStore.currentLocale === 'id' ? 'Lanjutkan' : 'Continue' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Item Modal (Add/Edit) -->
    <div v-if="showItemModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showItemModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ isEditingItem ? 'Edit Item' : 'Add Item' }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showItemModal = false"></button>
        </div>
        <form @submit.prevent="saveItem">
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label" for="sdMemberSelect">Member Requesting</label>
              <select id="sdMemberSelect" v-model="itemForm.added_by" class="form-select" required>
                <option value="" disabled>- Select Member -</option>
                <option v-for="m in members" :key="m.id" :value="m.id">{{ m.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="sdItemNameInput">Item Name</label>
              <input id="sdItemNameInput" v-model="itemForm.name" @blur="onNameInput" class="form-control" placeholder="e.g. Tomato, Milk, Eggs" required autofocus />
              <small class="text-muted extra-small">
                <i class="bi bi-info-circle me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Ketik contoh "Tomat 1kg" untuk deteksi jumlah otomatis' : 'Type e.g. "Tomato 1kg" to auto-detect quantity' }}
              </small>
            </div>

            <div class="row g-2 mb-3">
              <div class="col-6">
                <label class="form-label" for="sdItemQtyInput">{{ localeStore.currentLocale === 'id' ? 'Jumlah (Qty)' : 'Quantity (Qty)' }}</label>
                <div class="input-group">
                  <button type="button" class="btn btn-outline-secondary px-2" aria-label="Decrease quantity" @click="itemForm.qty = Math.max(1, (parseFloat(itemForm.qty) || 1) - 1)">
                    <i class="bi bi-dash" aria-hidden="true"></i>
                  </button>
                  <input id="sdItemQtyInput" type="number" step="any" min="0.01" v-model.number="itemForm.qty" class="form-control text-center fw-bold" placeholder="1" required />
                  <button type="button" class="btn btn-outline-secondary px-2" aria-label="Increase quantity" @click="itemForm.qty = (parseFloat(itemForm.qty) || 0) + 1">
                    <i class="bi bi-plus" aria-hidden="true"></i>
                  </button>
                </div>
              </div>
              <div class="col-6">
                <label class="form-label" for="sdItemUnitInput">{{ localeStore.currentLocale === 'id' ? 'Satuan (Unit)' : 'Unit' }}</label>
                <input id="sdItemUnitInput" v-model="itemForm.unit" list="unit-suggestions" class="form-control" placeholder="e.g. kg, pcs, pack" />
                <datalist id="unit-suggestions">
                  <option v-for="u in commonUnits" :key="u" :value="u"></option>
                </datalist>
              </div>
              <div class="col-12 mt-1">
                <div class="d-flex flex-wrap gap-1">
                  <button
                    type="button"
                    v-for="u in ['kg', 'gr', 'pcs', 'pack', 'ikat', 'liter', 'botol']"
                    :key="u"
                    class="btn btn-xs"
                    :class="itemForm.unit === u ? 'btn-primary' : 'btn-outline-secondary'"
                    @click="itemForm.unit = u"
                  >
                    {{ u }}
                  </button>
                </div>
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label" for="sdItemPriceInput">{{ localeStore.currentLocale === 'id' ? 'Perkiraan / Total Harga' : 'Estimated / Total Price' }}</label>
              <div class="input-group">
                <span class="input-group-text">Rp</span>
                <input id="sdItemPriceInput" type="number" v-model.number="itemForm.price" class="form-control" placeholder="0" />
              </div>
              <small v-if="itemForm.price > 0 && parseFloat(itemForm.qty) > 1" class="text-muted mt-1 d-block extra-small">
                <i class="bi bi-calculator me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Setara' : 'Approx.' }} Rp {{ Math.round(itemForm.price / itemForm.qty).toLocaleString('id-ID') }} / {{ itemForm.unit || 'pcs' }}
              </small>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showItemModal = false">{{ $t('common.cancel') || 'Cancel' }}</button>
            <button type="submit" id="tour-shoppingDetail-add-btn" class="btn btn-primary" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
              {{ isEditingItem ? ($t('common.save') || 'Save') : ($t('common.add') || 'Add Item') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Checkout Modal -->
    <div v-if="showCheckoutModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showCheckoutModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">Checkout Shopping Plan</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showCheckoutModal = false"></button>
        </div>
        <form @submit.prevent="processCheckout">
          <div class="modal-body">
            <div class="alert alert-info py-2 mb-3">
              <i class="bi bi-info-circle me-2" aria-hidden="true"></i>Verify all actual prices are entered. Total: <strong>Rp {{ totalAmount.toLocaleString('id-ID') }}</strong>.
            </div>

            <div class="mb-3">
              <label class="form-label" for="coMemberSelect">Who paid? (Member)</label>
              <select id="coMemberSelect" v-model="checkoutForm.member_id" class="form-select" required>
                <option value="" disabled>- Select Member -</option>
                <option v-for="m in members" :key="m.id" :value="m.id">{{ m.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="coDateInput">Transaction Date</label>
              <input id="coDateInput" type="date" v-model="checkoutForm.transaction_date" class="form-control" required />
            </div>
            <div class="row g-2 mb-3">
              <div class="col-6">
                <label class="form-label" for="coAccountSelect">Payment Account</label>
                <select id="coAccountSelect" v-model="checkoutForm.account_id" class="form-select" required>
                  <option value="" disabled>- Select Account -</option>
                  <option v-for="a in accounts" :key="a.id" :value="a.id">{{ a.name }}</option>
                </select>
              </div>
              <div class="col-6">
                <label class="form-label" for="coCatSelect">Category</label>
                <select id="coCatSelect" v-model="checkoutForm.category_id" class="form-select" required>
                  <option value="" disabled>- Select Category -</option>
                  <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showCheckoutModal = false">Cancel</button>
            <button type="submit" class="btn btn-success" :disabled="isCheckingOut">
              <span v-if="isCheckingOut" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
              Confirm Checkout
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
          <button type="button" class="btn btn-danger" :disabled="deleting" @click="doDeleteItem">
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
import { useTour } from '../composables/useTour';
import { shoppingDetailTourSteps } from '../tours/shoppingDetailTour';

const { startAutoTour, startTour } = useTour('shoppingDetail');
const handleTour = () => startTour(shoppingDetailTourSteps);

import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { shoppingPlanService } from '../services/shoppingPlanService';
import { memberService } from '../services/memberService';
import { accountService } from '../services/accountService';
import { categoryService } from '../services/categoryService';
import { shoppingService } from '../services/shoppingService';
import { useLocaleStore } from '../stores/locale';
import { useToastStore } from '../stores/toast';
import { useAuthStore } from '../stores/auth';
import { pushDispatcherService } from '../services/pushDispatcherService';
import { whatsappService } from '../services/whatsappService';
import { supabase } from '../lib/supabase';
import { formatCurrency } from '../utils/format';
import { getReceiptSignedUrl } from '../services/storageService';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const toast = useToastStore();
const localeStore = useLocaleStore();

const planId = route.params.id;
const plan = ref(null);
const items = ref([]);
const loadingItems = ref(true);
const loadError = ref('');
const members = ref([]);
const accounts = ref([]);
const categories = ref([]);

const showItemModal = ref(false);
const isEditingItem = ref(false);
const showDeleteModal = ref(false);
const itemToDelete = ref(null);
const deleting = ref(false);
const commonUnits = ['kg', 'gr', 'g', 'pcs', 'pack', 'ikat', 'liter', 'botol', 'dus', 'butir', 'buah'];
const itemForm = ref({ id: null, name: '', qty: 1, unit: 'pcs', price: '', added_by: '' });
const saving = ref(false);

const showCheckoutModal = ref(false);
const checkoutForm = ref({ transaction_date: new Date().toISOString().split('T')[0], account_id: '', category_id: '', member_id: '' });
const isCheckingOut = ref(false);

// Choice modal & lock state
const showChoiceModal = ref(false);
const selectedChoice = ref('');
const isMarkingDone = ref(false);
const isLocking = ref(false);
const isRestocking = ref(false);

// Receipt Lightbox state
const showReceiptLightbox = ref(false);
const receiptLightboxUrl = ref('');
const loadingReceiptUrl = ref(false);

async function openReceiptModal() {
  if (!plan.value?.receipt_url) return;
  loadingReceiptUrl.value = true;
  try {
    const url = await getReceiptSignedUrl(plan.value.receipt_url);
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

const totalAmount = computed(() => {
  return items.value.reduce((sum, item) => sum + (parseFloat(item.price) || 0), 0);
});

// Mobile Detail Item Filter & Progress Stats
const mobileItemFilter = ref('all'); // 'all' | 'pending' | 'checked'

const pendingCount = computed(() => items.value.filter(i => !i.is_checked).length);
const checkedCount = computed(() => items.value.filter(i => i.is_checked).length);
const checkedPercent = computed(() => {
  if (!items.value.length) return 0;
  return Math.round((checkedCount.value / items.value.length) * 100);
});

const filteredMobileItems = computed(() => {
  if (mobileItemFilter.value === 'pending') {
    return items.value.filter(i => !i.is_checked);
  }
  if (mobileItemFilter.value === 'checked') {
    return items.value.filter(i => i.is_checked);
  }
  return items.value;
});


let subscriptionPlans;
let subscriptionItems;

async function fetchPlan() {
  try {
    const { data } = await shoppingPlanService.list();
    plan.value = data.data.find(p => p.id === planId);
  } catch (e) {
    loadError.value = e.message || 'Failed to load shopping plan';
  }
}

async function fetchItems() {
  loadingItems.value = true;
  try {
    const { data } = await shoppingService.list({ shopping_plan_id: planId });
    items.value = data.data || [];
  } catch (e) {
    loadError.value = e.message || 'Failed to load shopping items';
  } finally {
    loadingItems.value = false;
  }
}

function reloadAll() {
  loadError.value = '';
  fetchPlan();
  fetchItems();
}

async function fetchDropdowns() {
  try {
    const [memRes, accRes, catRes] = await Promise.all([
      memberService.list(),
      accountService.list({ is_active: true }),
      categoryService.list({ type: 'expense' })
    ]);
    members.value = memRes.data.data;
    accounts.value = accRes.data.data;
    categories.value = catRes.data.data;
  } catch (e) {}
}

function openAddItem() {
  isEditingItem.value = false;
  itemForm.value = {
    id: null,
    name: '',
    qty: 1,
    unit: 'pcs',
    price: '',
    added_by: authStore.user?.id || ''
  };
  showItemModal.value = true;
}

function openEditItem(item) {
  isEditingItem.value = true;
  itemForm.value = {
    id: item.id,
    name: item.name,
    qty: (item.qty !== undefined && item.qty !== null) ? item.qty : 1,
    unit: item.unit || 'pcs',
    price: item.price || '',
    added_by: item.added_by || ''
  };
  showItemModal.value = true;
}

function onNameInput() {
  if (!itemForm.value.name) return;
  // Match e.g. "Tomato 1kg" or "Susu 2 pcs" or "Tomat 500gr" or "Gula 0.5 kg"
  const regex = /^(.*?)\s+(\d+(?:[.,]\d+)?)\s*([a-zA-Z]+)$/;
  const match = itemForm.value.name.match(regex);
  if (match) {
    const rawName = match[1].trim();
    const rawQty = parseFloat(match[2].replace(',', '.'));
    const rawUnit = match[3].toLowerCase();

    if (rawName && !isNaN(rawQty) && rawQty > 0 && (commonUnits.includes(rawUnit) || rawUnit.length <= 6)) {
      if (Number(itemForm.value.qty) === 1 && (itemForm.value.unit === 'pcs' || !itemForm.value.unit)) {
        itemForm.value.name = rawName;
        itemForm.value.qty = rawQty;
        itemForm.value.unit = rawUnit;
      }
    }
  }
}

async function saveItem() {
  if (saving.value) return;
  saving.value = true;
  try {
    const payload = {
      shopping_plan_id: planId,
      name: itemForm.value.name.trim(),
      qty: (itemForm.value.qty !== undefined && itemForm.value.qty !== null && !isNaN(parseFloat(itemForm.value.qty))) ? parseFloat(itemForm.value.qty) : 1,
      unit: itemForm.value.unit ? itemForm.value.unit.trim() : 'pcs',
      price: itemForm.value.price || 0,
      added_by: itemForm.value.added_by
    };

    if (isEditingItem.value) {
      await shoppingService.update(itemForm.value.id, payload);
      toast.success(localeStore.currentLocale === 'id' ? 'Barang berhasil diperbarui' : 'Item updated');
      showItemModal.value = false;
    } else {
      await shoppingService.create(payload);
      toast.success(localeStore.currentLocale === 'id' ? 'Barang berhasil ditambahkan' : 'Item added');
      // Keep modal open to add more items, just reset fields
      itemForm.value.name = '';
      itemForm.value.qty = 1;
      itemForm.value.unit = 'pcs';
      itemForm.value.price = '';
    }
    
    fetchItems();
  } catch (e) {
    toast.error(localeStore.currentLocale === 'id' ? 'Gagal menyimpan barang' : 'Failed to save item');
  } finally {
    saving.value = false;
  }
}

async function updateItemPrice(item) {
  try {
    await shoppingService.update(item.id, { price: item.price || 0 });
    // toast.success('Price updated');
    // The trigger will automatically update the transaction if status is done!
  } catch (e) {
    toast.error('Failed to update price');
    fetchItems();
  }
}

async function toggleCheck(item) {
  try {
    await shoppingService.update(item.id, { is_checked: item.is_checked });
  } catch (e) {
    toast.error('Failed to update status');
  }
}

function confirmDeleteItem(item) {
  itemToDelete.value = item;
  showDeleteModal.value = true;
}

async function doDeleteItem() {
  if (deleting.value) return;
  if (!itemToDelete.value) return;
  deleting.value = true;
  try {
    await shoppingService.delete(itemToDelete.value.id);
    fetchItems();
    showDeleteModal.value = false;
  } catch (e) {
    toast.error('Failed to delete item');
  } finally {
    deleting.value = false;
  }
}

// ===== Choice Modal Logic =====

function openChoiceModal() {
  selectedChoice.value = '';
  showChoiceModal.value = true;
}

async function proceedWithChoice() {
  if (selectedChoice.value === 'done') {
    await markAsDoneOnly();
  } else if (selectedChoice.value === 'checkout') {
    // Validate prices for checkout transaction
    const missingPrices = items.value.some(i => !i.price || parseFloat(i.price) <= 0);
    if (missingPrices) {
      toast.warning(localeStore.t('shopping.zeroPriceWarning') || 'All items must have a price before recording a transaction. Please fill prices or delete unpriced items.');
      return;
    }
    showChoiceModal.value = false;
    openCheckoutModal();
  }
}

async function markAsDoneOnly() {
  if (isMarkingDone.value) return;
  isMarkingDone.value = true;
  try {
    await shoppingPlanService.markAsDone(planId);
    sendCheckoutNotification().catch(err => console.warn('WA checkout notice failed:', err));
    pushDispatcherService.dispatchPushNotification({
      templateKey: 'SHOPPING_PLAN_DONE',
      params: { location: plan.value?.location || 'Store' },
      url: `/shopping/${planId}`
    }).catch(() => {});
    toast.success(localeStore.currentLocale === 'id' ? 'Rencana belanja ditandai selesai!' : 'Shopping plan marked as done!');
    showChoiceModal.value = false;
    fetchPlan();
  } catch (e) {
    toast.error(localeStore.currentLocale === 'id' ? 'Gagal menandai selesai' : 'Failed to mark as done');
  } finally {
    isMarkingDone.value = false;
  }
}

async function lockPlan() {
  if (isLocking.value) return;
  isLocking.value = true;
  try {
    await shoppingPlanService.lock(planId);
    pushDispatcherService.dispatchPushNotification({
      templateKey: 'SHOPPING_PLAN_LOCKED',
      params: { location: plan.value?.location || 'Store', amount: totalAmount.value.toLocaleString('id-ID') },
      url: `/shopping/${planId}`
    }).catch(() => {});
    toast.success(localeStore.currentLocale === 'id' ? 'Rencana belanja dikunci!' : 'Shopping plan locked!');
    fetchPlan();
  } catch (e) {
    console.error('Lock error:', e);
    toast.error(localeStore.currentLocale === 'id' ? 'Gagal mengunci rencana: ' + (e.message || '') : 'Failed to lock plan: ' + (e.message || ''));
  } finally {
    isLocking.value = false;
  }
}

async function restockAllToPantry() {
  if (isRestocking.value) return;
  if (items.value.length === 0) return;
  isRestocking.value = true;
  try {
    const { usePantryStore } = await import('../stores/pantry');
    const pantryStore = usePantryStore();
    for (const item of items.value) {
      await pantryStore.restockFromShopping({
        name: item.name,
        category: 'other',
        qty: 1,
        unit: 'pcs',
        notes: `Restocked from ${plan.value?.location || 'Shopping'}`
      }, 'fridge');
    }
    toast.success(localeStore.currentLocale === 'id' ? 'Semua barang berhasil dimasukkan ke stok kulkas & dapur!' : 'All items added to pantry!');
  } catch (err) {
    console.error('Restock error:', err);
    toast.error(localeStore.currentLocale === 'id' ? 'Gagal memasukkan barang ke dapur' : 'Failed to restock items');
  } finally {
    isRestocking.value = false;
  }
}

function openCheckoutModal() {
  if (plan.value?.created_by) {
    checkoutForm.value.member_id = plan.value.created_by;
  }
  showCheckoutModal.value = true;
}

async function processCheckout() {
  if (isCheckingOut.value) return;
  isCheckingOut.value = true;
  try {
    await shoppingPlanService.checkout(planId, {
      member_id: checkoutForm.value.member_id,
      account_id: checkoutForm.value.account_id,
      category_id: checkoutForm.value.category_id,
      transaction_date: checkoutForm.value.transaction_date
    });
    
    sendCheckoutNotification().catch(err => console.warn('WA checkout notice failed:', err));

    toast.success('Checkout successful!');
    showCheckoutModal.value = false;
    fetchPlan();
  } catch (e) {
    console.error('Checkout error:', e);
    toast.error('Checkout failed: ' + (e.message || 'Unknown error'));
  } finally {
    isCheckingOut.value = false;
  }
}

async function sendCheckoutNotification() {
  try {
    const { data: family } = await supabase.from('families').select('whatsapp_group_id').eq('id', authStore.familyId).single();
    if (!family || !family.whatsapp_group_id) return;
    
    const buyer = members.value.find(m => m.id === checkoutForm.value.member_id) || members.value.find(m => m.id === plan.value?.created_by);
    const buyerName = buyer ? buyer.name : 'Unknown';
    const loc = plan.value?.location || 'Unknown';
    const isId = localeStore.currentLocale === 'id';
    const dateStr = new Date().toLocaleDateString(isId ? 'id-ID' : 'en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
    
    let message = '';
    if (isId) {
      message = "*========================*\n🛍️  *BELANJA SELESAI*  🛍️\n*========================*\n\nHore! 👋 Daftar belanja telah selesai dan dicatat.\n\n📍 *Lokasi:* " + loc + "\n👤 *Dibeli oleh:* " + buyerName + "\n\n*Daftar Belanjaan:*\n";
    } else {
      message = "*========================*\n🛍️  *SHOPPING COMPLETED*  🛍️\n*========================*\n\nGreat news! A shopping trip has just been completed and logged.\n\n📍 *Location:* " + loc + "\n👤 *Bought by:* " + buyerName + "\n\n*Items Purchased:*\n";
    }

    items.value.forEach(item => {
      const priceStr = formatCurrency(parseFloat(item.price) || 0);
      const qtyStr = (item.qty !== undefined && item.qty !== null) ? ` (${item.qty} ${item.unit || 'pcs'})` : '';
      message += "✅ " + item.name + qtyStr + " - " + priceStr + "\n";
    });

    const totalStr = formatCurrency(totalAmount.value);
    
    if (isId) {
      message += "\n*------------------------*\n💵 *Total Keseluruhan:* " + totalStr + "\n*------------------------*";
    } else {
      message += "\n*------------------------*\n💵 *Grand Total:* " + totalStr + "\n*------------------------*";
    }

    await whatsappService.queueMessage({
      eventType: 'shopping_checkout',
      groupId: family.whatsapp_group_id,
      message,
      idempotencyKey: `shopping_checkout:${planId}`
    });
  } catch (err) {
    console.error('Failed to queue WA checkout notif', err);
  }
}


function setupRealtime() {
  subscriptionPlans = supabase
    .channel('public:shopping_plans_detail')
    .on('postgres_changes', { event: '*', schema: 'public', table: 'shopping_plans', filter: `id=eq.${planId}` }, () => {
      fetchPlan();
    }).subscribe();
    
  subscriptionItems = supabase
    .channel('public:shopping_items_detail')
    .on('postgres_changes', { event: '*', schema: 'public', table: 'shopping_items', filter: `shopping_plan_id=eq.${planId}` }, () => {
      fetchItems();
    }).subscribe();
}

onMounted(() => {
  startAutoTour(shoppingDetailTourSteps);
  window.addEventListener('start-shoppingDetail-tour', handleTour);

  fetchPlan();
  fetchItems();
  fetchDropdowns();
  setupRealtime();
});

onUnmounted(() => {
  window.removeEventListener('start-shoppingDetail-tour', handleTour);

  if (subscriptionPlans) supabase.removeChannel(subscriptionPlans);
  if (subscriptionItems) supabase.removeChannel(subscriptionItems);
});
</script>

<style scoped>
.choice-card {
  background: var(--surface);
  color: var(--ink);
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.choice-card:hover {
  border-color: var(--brand) !important;
  background-color: var(--surface-2);
}

.choice-card-selected {
  border-color: var(--brand) !important;
  background-color: var(--brand-soft);
}

.choice-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--radius);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
</style>
