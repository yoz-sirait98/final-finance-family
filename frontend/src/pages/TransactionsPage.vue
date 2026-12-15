<template>
  <div class="transactions-page fade-in">
    <div id="tour-tx-header" class="page-header d-flex justify-content-between align-items-center flex-wrap gap-2">
      <div>
        <h4>{{ $t('transactions.title') }}</h4>
        <p>{{ $t('transactions.subtitle') }}</p>
      </div>
      <div class="d-flex gap-2">
        <button
          id="tour-tx-scan-btn"
          type="button"
          class="btn btn-outline-info"
          :disabled="isScanning"
          :aria-label="$t('common.scanReceipt') || 'Scan Receipt'"
          @click="triggerScan"
        >
          <i class="bi bi-camera" aria-hidden="true"></i><span class="d-none d-sm-inline">{{ $t('common.scanReceipt') || 'Scan Receipt' }}</span>
        </button>
        <input type="file" ref="receiptScannerInput" accept="image/*" capture="environment" class="d-none" @change="onReceiptSelected" />
        <button
          id="tour-tx-transfer-btn"
          type="button"
          class="btn btn-outline-primary"
          :aria-label="$t('common.transfer')"
          @click="openTransfer"
        >
          <i class="bi bi-arrow-left-right" aria-hidden="true"></i><span class="d-none d-sm-inline">{{ $t('common.transfer') }}</span>
        </button>
        <button
          id="tour-tx-add-btn"
          type="button"
          class="btn btn-primary"
          :aria-label="$t('transactions.addTransaction')"
          @click="openCreate"
        >
          <i class="bi bi-plus-lg" aria-hidden="true"></i><span class="d-none d-sm-inline">{{ $t('transactions.addTransaction') }}</span>
        </button>
      </div>
    </div>

    <!-- Desktop focal summary -->
    <div v-if="!loading && !loadError && transactions.length > 0" class="stat-card stat-card-hero mb-3 d-none d-md-block">
      <div class="d-flex flex-wrap align-items-end justify-content-between gap-3">
        <div>
          <div class="stat-label mb-1">{{ localeStore.currentLocale === 'id' ? 'Selisih Halaman Ini' : 'Current View Net' }}</div>
          <div class="stat-value" :class="mobileStats.net >= 0 ? 'text-success' : 'text-danger'">
            <span class="ledger-total">{{ formatCurrency(mobileStats.net) }}</span>
          </div>
        </div>
        <div class="d-flex gap-3 small">
          <span class="text-success">{{ $t('common.income') }}: <strong>+{{ formatCurrency(mobileStats.income) }}</strong></span>
          <span class="text-danger">{{ $t('common.expense') }}: <strong>-{{ formatCurrency(mobileStats.expense) }}</strong></span>
        </div>
      </div>
    </div>

    <!-- Error state -->
    <div v-if="loadError" class="stat-card state-block state-error mb-3" role="alert">
      <i class="bi bi-exclamation-circle" aria-hidden="true"></i>
      <span>{{ loadError }}</span>
      <button type="button" class="btn btn-sm btn-outline-danger mt-1" @click="fetchData">
        {{ localeStore.currentLocale === 'id' ? 'Coba Lagi' : 'Retry' }}
      </button>
    </div>

    <!-- Scanning Overlay -->
    <div v-if="isScanning" class="vue-modal-backdrop" style="z-index: 1060; background: rgba(11, 11, 20, 0.9);">
      <div class="d-flex flex-column justify-content-center align-items-center h-100 text-white position-relative">
        <div class="ocr-scanner-box position-relative mb-4 overflow-hidden border border-primary border-opacity-25 rounded-4" style="width: 280px; height: 380px; background: rgba(255,255,255,0.02)">
          <!-- Camera icon/silhouette placeholder in the background -->
          <div class="position-absolute top-50 start-50 translate-middle text-white-50 opacity-25 text-center">
            <i class="bi bi-receipt fs-1 d-block mb-2"></i>
            <span class="small">{{ localeStore.currentLocale === 'id' ? 'Pratinjau Struk' : 'Receipt Preview' }}</span>
          </div>
          <!-- Laser Scan Line -->
          <div class="ocr-scan-line"></div>
        </div>
        <h5 class="fw-bold"><i class="bi bi-cpu text-info me-2 spinner-border-sm"></i>{{ scanStatus || $t('common.scanning') || 'Analyzing Receipt...' }}</h5>
        <p class="text-muted small mb-0">{{ scanProgress }}% processed</p>
      </div>
    </div>

    <!-- ===== MOBILE VIEW CONTAINER (d-md-none) ===== -->
    <div class="mobile-tx-container d-md-none mb-3">
      <!-- Mobile KPI Banner -->
      <div class="mobile-kpi-banner mb-3">
        <div class="row g-1 text-center">
          <div class="col-4 border-end border-secondary border-opacity-25">
            <div class="kpi-label text-success"><i class="bi bi-arrow-down-left-circle me-1"></i>{{ $t('common.income') }}</div>
            <div class="kpi-val text-success">{{ formatCurrency(mobileStats.income) }}</div>
          </div>
          <div class="col-4 border-end border-secondary border-opacity-25">
            <div class="kpi-label text-danger"><i class="bi bi-arrow-up-right-circle me-1"></i>{{ $t('common.expense') }}</div>
            <div class="kpi-val text-danger">{{ formatCurrency(mobileStats.expense) }}</div>
          </div>
          <div class="col-4">
            <div class="kpi-label text-muted"><i class="bi bi-wallet2 me-1" aria-hidden="true"></i>Net</div>
            <div class="kpi-val" :class="mobileStats.net >= 0 ? 'text-success' : 'text-danger'"><span class="ledger-total">{{ formatCurrency(mobileStats.net) }}</span></div>
          </div>
        </div>
      </div>

      <!-- Mobile Search & View Mode Controls -->
      <div class="mobile-toolbar mb-2">
        <div class="d-flex align-items-center gap-2 mb-2">
          <div class="input-group input-group-sm flex-grow-1">
            <span class="input-group-text" aria-hidden="true"><i class="bi bi-search"></i></span>
            <label for="mobileTxSearchInput" class="visually-hidden">{{ $t('transactions.searchPlaceholder') }}</label>
            <input id="mobileTxSearchInput" v-model="filters.search" type="search" class="form-control" :placeholder="$t('transactions.searchPlaceholder')" @input="debouncedFetch" />
            <button v-if="filters.search" type="button" class="btn btn-outline-secondary" aria-label="Clear search" @click="filters.search = ''; fetchData()"><i class="bi bi-x-lg" aria-hidden="true"></i></button>
          </div>
          <button
            type="button"
            class="btn btn-sm"
            :class="showMobileFilterDrawer ? 'btn-primary' : 'btn-outline-secondary'"
            :aria-expanded="showMobileFilterDrawer"
            aria-label="Filter transactions"
            @click="showMobileFilterDrawer = !showMobileFilterDrawer"
          >
            <i class="bi bi-funnel" aria-hidden="true"></i>
            <span v-if="activeFilterCount > 0" class="badge bg-danger rounded-pill ms-1">{{ activeFilterCount }}</span>
          </button>
          <div class="btn-group btn-group-sm" role="group" aria-label="View mode">
            <button type="button" class="btn" :class="mobileViewMode === 'grouped' ? 'btn-primary' : 'btn-outline-secondary'" aria-label="Group by date" title="Grouped by Date" @click="mobileViewMode = 'grouped'">
              <i class="bi bi-calendar-event" aria-hidden="true"></i>
            </button>
            <button type="button" class="btn" :class="mobileViewMode === 'cards' ? 'btn-primary' : 'btn-outline-secondary'" aria-label="Flat list" title="All Cards" @click="mobileViewMode = 'cards'">
              <i class="bi bi-grid" aria-hidden="true"></i>
            </button>
          </div>
        </div>

        <!-- Type Quick Filter Chips -->
        <div class="d-flex align-items-center gap-1 overflow-auto py-1">
          <button type="button" class="btn filter-chip-btn" :class="filters.type === '' ? 'btn-primary' : 'btn-outline-secondary'" @click="filters.type = ''; fetchData()">
            {{ $t('common.all') }}
          </button>
          <button type="button" class="btn filter-chip-btn" :class="filters.type === 'income' ? 'btn-success' : 'btn-outline-success'" @click="filters.type = 'income'; fetchData()">
            {{ $t('common.income') }}
          </button>
          <button type="button" class="btn filter-chip-btn" :class="filters.type === 'expense' ? 'btn-danger' : 'btn-outline-danger'" @click="filters.type = 'expense'; fetchData()">
            {{ $t('common.expense') }}
          </button>
        </div>
      </div>

      <!-- Expandable Mobile Filter Drawer -->
      <div v-if="showMobileFilterDrawer" class="mobile-filter-drawer mb-3">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <h6 class="fw-semibold mb-0 text-primary"><i class="bi bi-sliders me-1" aria-hidden="true"></i>Filter Transaksi</h6>
          <button type="button" class="btn btn-sm btn-outline-secondary" aria-label="Close filter drawer" @click="showMobileFilterDrawer = false"><i class="bi bi-x-lg" aria-hidden="true"></i></button>
        </div>
        <div class="row g-2">
          <div class="col-6">
            <label class="form-label small text-muted mb-1">{{ $t('common.category') }}</label>
            <select v-model="filters.category_id" class="form-select form-select-sm" @change="fetchData">
              <option value="">{{ $t('transactions.allCategories') }}</option>
              <optgroup :label="$t('common.income')" v-if="incomeCategories.length">
                <option v-for="c in incomeCategories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </optgroup>
              <optgroup :label="$t('common.expense')" v-if="expenseCategories.length">
                <option v-for="c in expenseCategories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </optgroup>
            </select>
          </div>
          <div class="col-6">
            <label class="form-label small text-muted mb-1">{{ $t('common.member') }}</label>
            <select v-model="filters.member_id" class="form-select form-select-sm" @change="fetchData">
              <option value="">{{ $t('transactions.allMembers') }}</option>
              <template v-for="m in members" :key="m.id">
                <option v-if="m.is_active || m.id === filters.member_id" :value="m.id">{{ m.name }}</option>
              </template>
            </select>
          </div>
          <div class="col-6">
            <label class="form-label small text-muted mb-1">{{ $t('common.account') }}</label>
            <select v-model="filters.account_id" class="form-select form-select-sm" @change="fetchData">
              <option value="">{{ $t('transactions.allAccounts') }}</option>
              <optgroup v-for="(group, type) in groupedAccounts" :key="type" :label="translateAccountType(type)">
                <option v-for="a in group" :key="a.id" :value="a.id">{{ a.name }}</option>
              </optgroup>
            </select>
          </div>
          <div class="col-6">
            <label class="form-label small text-muted mb-1">Per Halaman</label>
            <select v-model="filters.per_page" class="form-select form-select-sm" @change="fetchData">
              <option value="15">15 rows</option>
              <option value="25">25 rows</option>
              <option value="50">50 rows</option>
            </select>
          </div>
          <div class="col-6">
            <label class="form-label small text-muted mb-1">Dari Tanggal</label>
            <input v-model="filters.date_from" type="date" class="form-control form-control-sm" @change="fetchData" />
          </div>
          <div class="col-6">
            <label class="form-label small text-muted mb-1">Sampai Tanggal</label>
            <input v-model="filters.date_to" type="date" class="form-control form-control-sm" @change="fetchData" />
          </div>
          <div class="col-12 d-flex justify-content-end gap-2 mt-2">
            <button class="btn btn-sm btn-outline-secondary" @click="resetFilters"><i class="bi bi-x-lg me-1"></i>Reset</button>
            <button class="btn btn-sm btn-primary" @click="showMobileFilterDrawer = false">Selesai</button>
          </div>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="py-3">
        <SkeletonLoader type="table-row" v-for="i in 4" :key="i" class="mb-2" />
      </div>

      <!-- Empty State -->
      <div v-else-if="!transactions.length" class="text-center py-5 text-muted table-card">
        <i class="bi bi-receipt fs-1 d-block mb-2 text-muted opacity-50"></i>
        <p class="mb-0">{{ $t('dashboard.noTransactions') }}</p>
      </div>

      <!-- Mobile Grouped Date View -->
      <div v-else-if="mobileViewMode === 'grouped'">
        <div v-for="group in groupedTransactionsByDate" :key="group.date" class="mb-3">
          <div class="mobile-date-group-header d-flex justify-content-between align-items-center mb-1 px-1">
            <span><i class="bi bi-calendar-blank me-1"></i>{{ formatGroupDateHeader(group.date) }}</span>
            <div class="d-flex gap-2 font-monospace small">
              <span v-if="group.income > 0" class="text-success">+{{ formatCompact(group.income) }}</span>
              <span v-if="group.expense > 0" class="text-danger">-{{ formatCompact(group.expense) }}</span>
            </div>
          </div>

          <div 
            v-for="tx in group.items" 
            :key="tx.id" 
            class="mobile-tx-card" 
            @click="toggleExpandTx(tx.id)"
          >
            <div class="d-flex align-items-center gap-2">
              <div class="category-icon-avatar">
                <i :class="getCategoryIconClass(tx)"></i>
              </div>
              <div class="flex-grow-1 min-w-0">
                <div class="d-flex justify-content-between align-items-baseline">
                  <h6 class="tx-title mb-0 text-truncate">
                    <button
                      type="button"
                      class="btn btn-link p-0 text-start text-decoration-none fw-semibold text-body"
                      :aria-expanded="expandedTxId === tx.id"
                      @click.stop="toggleExpandTx(tx.id)"
                    >
                      {{ tx.category?.name || tx.description || 'Umum' }}
                    </button>
                    <button
                      v-if="tx.receipt_url"
                      type="button"
                      class="btn btn-link btn-sm p-0 ms-1 align-baseline"
                      :aria-label="localeStore.currentLocale === 'id' ? 'Lihat Struk' : 'View receipt'"
                      title="View receipt"
                      @click.stop="openReceiptLightbox(tx)"
                    >
                      <i class="bi bi-paperclip" aria-hidden="true"></i>
                    </button>
                  </h6>
                  <div class="tx-amount ms-2" :class="getAmountClass(tx)">
                    {{ formatAmountWithSign(tx) }}
                  </div>
                </div>
                <div class="d-flex justify-content-between align-items-center mt-1">
                  <div class="tx-desc text-truncate me-2">
                    {{ tx.description || tx.account?.name || '-' }}
                  </div>
                  <div class="d-flex align-items-center gap-1 flex-shrink-0">
                    <span class="badge bg-secondary-subtle text-secondary-emphasis border px-1" style="font-size:0.65rem">{{ getTransactionModule(tx) }}</span>
                    <i class="bi text-muted ms-1" :class="expandedTxId === tx.id ? 'bi-chevron-up' : 'bi-chevron-down'" style="font-size:0.75rem" aria-hidden="true"></i>
                  </div>
                </div>
                <div class="d-flex align-items-center gap-2 mt-1 text-muted" style="font-size:0.72rem">
                  <span v-if="tx.member?.name"><i class="bi bi-person me-1"></i>{{ tx.member.name }}</span>
                  <span v-if="tx.account?.name"><i class="bi bi-credit-card me-1"></i>{{ tx.account.name }}</span>
                </div>
              </div>
            </div>

            <!-- Action drawer on card tap -->
            <div v-if="expandedTxId === tx.id" class="tx-action-drawer" @click.stop>
              <div class="d-flex justify-content-end gap-1 flex-wrap">
                <button v-if="tx.shopping_plans && tx.shopping_plans.length" class="btn btn-xs btn-outline-info" @click="goToShoppingDetail(tx.shopping_plans[0].id)">
                  <i class="bi bi-cart me-1"></i>Plan
                </button>
                <button v-if="tx.receipt_url" class="btn btn-xs btn-outline-secondary" @click="openReceiptLightbox(tx)">
                  <i class="bi bi-image me-1"></i>Struk
                </button>
                <button class="btn btn-xs btn-outline-success" @click="openDuplicate(tx)" :disabled="getTransactionModule(tx) === 'Transfer' || getTransactionModule(tx) === 'Shopping List'">
                  <i class="bi bi-copy me-1"></i>Duplikat
                </button>
                <button class="btn btn-xs btn-outline-primary" @click="openEdit(tx)" :disabled="getTransactionModule(tx) === 'Transfer'">
                  <i class="bi bi-pencil me-1"></i>Edit
                </button>
                <button class="btn btn-xs btn-outline-danger" @click="confirmDelete(tx)">
                  <i class="bi bi-trash me-1"></i>Hapus
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Mobile All Cards View -->
      <div v-else-if="mobileViewMode === 'cards'">
        <div 
          v-for="tx in transactions" 
          :key="tx.id" 
          class="mobile-tx-card" 
          @click="toggleExpandTx(tx.id)"
        >
          <div class="d-flex align-items-center gap-2">
            <div class="category-icon-avatar">
              <i :class="getCategoryIconClass(tx)"></i>
            </div>
            <div class="flex-grow-1 min-w-0">
              <div class="d-flex justify-content-between align-items-baseline">
                <h6 class="tx-title mb-0 text-truncate">
                  <button
                    type="button"
                    class="btn btn-link p-0 text-start text-decoration-none fw-semibold text-body"
                    :aria-expanded="expandedTxId === tx.id"
                    @click.stop="toggleExpandTx(tx.id)"
                  >
                    {{ tx.category?.name || tx.description || 'Umum' }}
                  </button>
                  <button
                    v-if="tx.receipt_url"
                    type="button"
                    class="btn btn-link btn-sm p-0 ms-1 align-baseline"
                    :aria-label="localeStore.currentLocale === 'id' ? 'Lihat Struk' : 'View receipt'"
                    title="View receipt"
                    @click.stop="openReceiptLightbox(tx)"
                  >
                    <i class="bi bi-paperclip" aria-hidden="true"></i>
                  </button>
                </h6>
                <div class="tx-amount ms-2" :class="getAmountClass(tx)">
                  {{ formatAmountWithSign(tx) }}
                </div>
              </div>
              <div class="d-flex justify-content-between align-items-center mt-1">
                <div class="tx-desc text-truncate me-2">
                  {{ tx.description || tx.account?.name || '-' }}
                </div>
                <div class="d-flex align-items-center gap-1 flex-shrink-0">
                  <span class="badge bg-secondary-subtle text-secondary-emphasis border px-1" style="font-size:0.65rem">{{ getTransactionModule(tx) }}</span>
                  <i class="bi text-muted ms-1" :class="expandedTxId === tx.id ? 'bi-chevron-up' : 'bi-chevron-down'" style="font-size:0.75rem" aria-hidden="true"></i>
                </div>
              </div>
              <div class="d-flex align-items-center justify-content-between mt-1 text-muted" style="font-size:0.72rem">
                <div>
                  <span v-if="tx.member?.name" class="me-2"><i class="bi bi-person me-1"></i>{{ tx.member.name }}</span>
                  <span v-if="tx.account?.name"><i class="bi bi-credit-card me-1"></i>{{ tx.account.name }}</span>
                </div>
                <span><i class="bi bi-calendar me-1"></i>{{ tx.transaction_date }}</span>
              </div>
            </div>
          </div>

          <!-- Action drawer on card tap -->
          <div v-if="expandedTxId === tx.id" class="tx-action-drawer" @click.stop>
            <div class="d-flex justify-content-end gap-1 flex-wrap">
              <button v-if="tx.shopping_plans && tx.shopping_plans.length" class="btn btn-xs btn-outline-info" @click="goToShoppingDetail(tx.shopping_plans[0].id)">
                <i class="bi bi-cart me-1"></i>Plan
              </button>
              <button v-if="tx.receipt_url" class="btn btn-xs btn-outline-secondary" @click="openReceiptLightbox(tx)">
                <i class="bi bi-image me-1"></i>Struk
              </button>
              <button class="btn btn-xs btn-outline-success" @click="openDuplicate(tx)" :disabled="getTransactionModule(tx) === 'Transfer' || getTransactionModule(tx) === 'Shopping List'">
                <i class="bi bi-copy me-1"></i>Duplikat
              </button>
              <button class="btn btn-xs btn-outline-primary" @click="openEdit(tx)" :disabled="getTransactionModule(tx) === 'Transfer'">
                <i class="bi bi-pencil me-1"></i>Edit
              </button>
              <button class="btn btn-xs btn-outline-danger" @click="confirmDelete(tx)">
                <i class="bi bi-trash me-1"></i>Hapus
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Mobile Pagination -->
      <div v-if="meta.last_page > 1" class="d-flex justify-content-between align-items-center mt-3 pt-2 border-top">
        <small class="text-muted">{{ meta.from }}-{{ meta.to }} / {{ meta.total }}</small>
        <div class="btn-group btn-group-sm">
          <button class="btn btn-outline-secondary" :disabled="meta.current_page <= 1" @click="goToPage(meta.current_page - 1)">‹ Prev</button>
          <button class="btn btn-outline-secondary disabled">{{ meta.current_page }} / {{ meta.last_page }}</button>
          <button class="btn btn-outline-secondary" :disabled="meta.current_page >= meta.last_page" @click="goToPage(meta.current_page + 1)">Next ›</button>
        </div>
      </div>
    </div>

    <!-- ===== DESKTOP TABLE & FILTERS (d-none d-md-block) ===== -->
    <div id="tour-tx-filters" class="table-card mb-3 d-none d-md-block">
      <div class="card-header">
        <div class="row g-2 align-items-end">
          <div class="col-md-3">
            <input v-model="filters.search" type="search" class="form-control form-control-sm" :aria-label="$t('transactions.searchPlaceholder')" :placeholder="$t('transactions.searchPlaceholder')" @input="debouncedFetch" />
          </div>
          <div class="col-md-2">
            <select v-model="filters.type" class="form-select form-select-sm" :aria-label="$t('common.type')" @change="fetchData">
              <option value="">{{ $t('common.all') }} {{ $t('common.type') }}</option>
              <option value="income">{{ $t('common.income') }}</option>
              <option value="expense">{{ $t('common.expense') }}</option>
            </select>
          </div>
          <div class="col-md-2">
            <select v-model="filters.category_id" class="form-select form-select-sm" :aria-label="$t('common.category')" @change="fetchData">
              <option value="">{{ $t('transactions.allCategories') }}</option>
              <optgroup :label="$t('common.income')" v-if="incomeCategories.length">
                <option v-for="c in incomeCategories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </optgroup>
              <optgroup :label="$t('common.expense')" v-if="expenseCategories.length">
                <option v-for="c in expenseCategories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </optgroup>
            </select>
          </div>
          <div class="col-md-2">
            <select v-model="filters.member_id" class="form-select form-select-sm" :aria-label="$t('common.member')" @change="fetchData">
              <option value="">{{ $t('transactions.allMembers') }}</option>
              <template v-for="m in members" :key="m.id">
                <option v-if="m.is_active || m.id === filters.member_id" :value="m.id">{{ m.name }}</option>
              </template>
            </select>
          </div>
          <div class="col-md-2">
            <select v-model="filters.account_id" class="form-select form-select-sm" :aria-label="$t('common.account')" @change="fetchData">
              <option value="">{{ $t('transactions.allAccounts') }}</option>
              <optgroup v-for="(group, type) in groupedAccounts" :key="type" :label="translateAccountType(type)">
                <option v-for="a in group" :key="a.id" :value="a.id">{{ a.name }}</option>
              </optgroup>
            </select>
          </div>
          <div class="col-md-2">
            <input v-model="filters.date_from" type="date" class="form-control form-control-sm" aria-label="From date" @change="fetchData" />
          </div>
          <div class="col-md-2">
            <input v-model="filters.date_to" type="date" class="form-control form-control-sm" aria-label="To date" @change="fetchData" />
          </div>
          <div class="col-auto">
            <select v-model="filters.per_page" class="form-select form-select-sm" aria-label="Rows per page" @change="fetchData">
              <option value="15">15 {{ localeStore.currentLocale === 'id' ? 'baris' : 'rows' }}</option>
              <option value="25">25 {{ localeStore.currentLocale === 'id' ? 'baris' : 'rows' }}</option>
              <option value="50">50 {{ localeStore.currentLocale === 'id' ? 'baris' : 'rows' }}</option>
              <option value="100">100 {{ localeStore.currentLocale === 'id' ? 'baris' : 'rows' }}</option>
            </select>
          </div>
          <div class="col-auto">
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="resetFilters"><i class="bi bi-x-lg" aria-hidden="true"></i> {{ $t('transactions.clearFilters') }}</button>
          </div>
        </div>
      </div>

      <div id="tour-tx-table" class="table-responsive">
        <table class="table table-hover mb-0">
          <thead>
            <tr>
              <th>
                <button type="button" class="btn btn-link p-0 text-decoration-none fw-semibold text-muted d-inline-flex align-items-center gap-1" style="font-size: inherit;" @click="sort('transaction_date')">
                  <span>{{ $t('common.date') }}</span>
                  <i class="bi bi-arrow-down-up small" aria-hidden="true"></i>
                </button>
              </th>
              <th>{{ $t('common.member') }}</th>
              <th>{{ $t('common.account') }}</th>
              <th>{{ $t('common.category') }}</th>
              <th>{{ $t('common.type') }}</th>
              <th>{{ localeStore.currentLocale === 'id' ? 'Modul' : 'Module' }}</th>
              <th>
                <button type="button" class="btn btn-link p-0 text-decoration-none fw-semibold text-muted d-inline-flex align-items-center gap-1" style="font-size: inherit;" @click="sort('amount')">
                  <span>{{ $t('common.amount') }}</span>
                  <i class="bi bi-arrow-down-up small" aria-hidden="true"></i>
                </button>
              </th>
              <th>{{ $t('common.description') }}</th>
              <th>{{ $t('common.actions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="9" class="p-0 border-0">
                <SkeletonLoader type="table-row" v-for="i in 3" :key="i" />
              </td>
            </tr>
            <tr v-else-if="!transactions.length">
              <td colspan="9" class="text-center py-4 text-muted">{{ $t('dashboard.noTransactions') }}</td>
            </tr>
            <tr v-for="tx in transactions" :key="tx.id">
              <td>{{ tx.transaction_date }}</td>
              <td>{{ tx.member?.name || '-' }}</td>
              <td>{{ tx.account?.name || '-' }}</td>
              <td>{{ tx.category?.name || '-' }}</td>
              <td>
                <span class="badge" :class="'badge-' + tx.type">{{ $t('common.' + tx.type) }}</span>
              </td>
              <td>
                <span class="badge bg-secondary-subtle text-secondary-emphasis border">{{ getTransactionModule(tx) }}</span>
              </td>
              <td class="fw-semibold" :class="getAmountClass(tx)">
                {{ formatAmountWithSign(tx) }}
              </td>
              <td>
                {{ tx.description || '-' }}
                <button
                  v-if="tx.receipt_url"
                  type="button"
                  class="btn btn-link btn-sm p-0 ms-1 align-baseline"
                  :aria-label="localeStore.currentLocale === 'id' ? 'Lihat struk' : 'View receipt'"
                  :title="localeStore.currentLocale === 'id' ? 'Lihat struk' : 'View receipt'"
                  @click="openReceiptLightbox(tx)"
                >
                  <i class="bi bi-paperclip" aria-hidden="true"></i>
                </button>
              </td>
              <td>
                <div class="d-flex gap-1">
                  <button v-if="tx.shopping_plans && tx.shopping_plans.length" type="button" class="btn btn-sm btn-outline-info" aria-label="View Shopping Plan" title="View Shopping Plan" @click="goToShoppingDetail(tx.shopping_plans[0].id)"><i class="bi bi-cart" aria-hidden="true"></i></button>
                  <button type="button" class="btn btn-sm btn-outline-success" aria-label="Duplicate transaction" title="Duplicate" :disabled="getTransactionModule(tx) === 'Transfer' || getTransactionModule(tx) === 'Shopping List'" @click="openDuplicate(tx)"><i class="bi bi-copy" aria-hidden="true"></i></button>
                  <button type="button" class="btn btn-sm btn-outline-primary" :aria-label="$t('common.edit')" :title="$t('common.edit')" :disabled="getTransactionModule(tx) === 'Transfer'" @click="openEdit(tx)"><i class="bi bi-pencil" aria-hidden="true"></i></button>
                  <button type="button" class="btn btn-sm btn-outline-danger" :aria-label="$t('common.delete')" :title="$t('common.delete')" @click="confirmDelete(tx)"><i class="bi bi-trash" aria-hidden="true"></i></button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div v-if="meta.last_page > 1" class="card-footer d-flex justify-content-between align-items-center">
        <small class="text-muted">Showing {{ meta.from }}-{{ meta.to }} of {{ meta.total }}</small>
        <nav aria-label="Transactions pagination">
          <ul class="pagination pagination-sm mb-0">
            <li class="page-item" :class="{ disabled: meta.current_page <= 1 }">
              <button type="button" class="page-link" aria-label="Previous page" :disabled="meta.current_page <= 1" @click="goToPage(meta.current_page - 1)">‹</button>
            </li>
            <li v-for="p in meta.last_page" :key="p" class="page-item" :class="{ active: p === meta.current_page }">
              <button type="button" class="page-link" @click="goToPage(p)">{{ p }}</button>
            </li>
            <li class="page-item" :class="{ disabled: meta.current_page >= meta.last_page }">
              <button type="button" class="page-link" aria-label="Next page" :disabled="meta.current_page >= meta.last_page" @click="goToPage(meta.current_page + 1)">›</button>
            </li>
          </ul>
        </nav>
      </div>
    </div>

    <!-- ===== Vue-Native: Create/Edit Modal ===== -->
    <div v-if="showTxModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showTxModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ editingId ? $t('transactions.editTransaction') : $t('transactions.addTransaction') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showTxModal = false"></button>
        </div>
        <form @submit.prevent="saveTransaction">
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger small" role="alert">{{ formError }}</div>

            <div v-if="possibleDuplicate" class="alert alert-warning d-flex align-items-start gap-2 small py-2 mb-3">
              <i class="bi bi-exclamation-triangle mt-1 flex-shrink-0" aria-hidden="true"></i>
              <div>
                <strong>{{ localeStore.currentLocale === 'id' ? 'Kemungkinan duplikat' : 'Possible duplicate' }}</strong><br />
                {{ localeStore.currentLocale === 'id'
                  ? `Transaksi serupa sudah ada: ${possibleDuplicate.description} (${possibleDuplicate.amount}) pada ${possibleDuplicate.date}`
                  : `A similar transaction already exists: ${possibleDuplicate.description} (${possibleDuplicate.amount}) on ${possibleDuplicate.date}` }}
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label" for="txType">{{ $t('common.type') }}</label>
              <select id="txType" name="type" v-model="form.type" class="form-select" required>
                <option value="" disabled>- {{ $t('common.type') }} -</option>
                <option value="income">{{ $t('common.income') }}</option>
                <option value="expense">{{ $t('common.expense') }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label d-flex align-items-center" for="txMember">
                {{ $t('common.member') }}
                <span v-if="scanConfidence?.member" :class="confidenceBadgeClass(scanConfidence.member)" class="badge rounded-pill fw-normal ms-2">
                  {{ confidenceBadgeLabel(scanConfidence.member) }}
                </span>
              </label>
              <select id="txMember" name="member_id" v-model="form.member_id" :class="['form-select', scanConfidence?.member === 'low' ? 'border-danger' : scanConfidence?.member === 'medium' ? 'border-warning' : '']" required>
                <option value="" disabled>- {{ $t('common.member') }} -</option>
                <template v-for="m in members" :key="m.id">
                  <option v-if="m.is_active || m.id === form.member_id" :value="m.id">{{ m.name }}{{ !m.is_active ? ' (' + $t('common.inactive') + ')' : '' }}</option>
                </template>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label d-flex align-items-center" for="txAccount">
                {{ $t('common.account') }}
                <span v-if="scanConfidence?.account" :class="confidenceBadgeClass(scanConfidence.account)" class="badge rounded-pill fw-normal ms-2">
                  {{ confidenceBadgeLabel(scanConfidence.account) }}
                </span>
              </label>
              <select id="txAccount" name="account_id" v-model="form.account_id" :class="['form-select', scanConfidence?.account === 'low' ? 'border-danger' : scanConfidence?.account === 'medium' ? 'border-warning' : '']" required>
                <option value="" disabled>- {{ $t('common.account') }} -</option>
                <optgroup v-for="(group, type) in groupedAccounts" :key="type" :label="translateAccountType(type)">
                  <option v-for="a in group" :key="a.id" :value="a.id">{{ a.name }}</option>
                </optgroup>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label d-flex align-items-center" for="txCategory">
                {{ $t('common.category') }}
                <span v-if="scanConfidence?.category" :class="confidenceBadgeClass(scanConfidence.category)" class="badge rounded-pill fw-normal ms-2">
                  {{ confidenceBadgeLabel(scanConfidence.category) }}
                </span>
              </label>
              <select id="txCategory" name="category_id" v-model="form.category_id" :class="['form-select', scanConfidence?.category === 'low' ? 'border-danger' : scanConfidence?.category === 'medium' ? 'border-warning' : '']">
                <option value="">- {{ $t('common.category') }} -</option>
                <option v-for="c in filteredCategories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </select>
            </div>

            <!-- Amount + confidence badge -->
            <div class="mb-3">
              <label class="form-label d-flex align-items-center gap-2" for="txAmount">
                {{ $t('common.amount') }} (Rp)
                <span v-if="scanConfidence?.amount" :class="confidenceBadgeClass(scanConfidence.amount)" class="badge rounded-pill fw-normal">
                  {{ confidenceBadgeLabel(scanConfidence.amount) }}
                </span>
              </label>
              <input id="txAmount" name="amount" v-model.number="form.amount" type="number"
                :class="['form-control', scanConfidence?.amount === 'low' ? 'border-danger' : scanConfidence?.amount === 'medium' ? 'border-warning' : '']"
                min="1" required />
            </div>

            <!-- Date + confidence badge -->
            <div class="mb-3">
              <label class="form-label d-flex align-items-center gap-2" for="txDate">
                {{ $t('common.date') }}
                <span v-if="scanConfidence?.date" :class="confidenceBadgeClass(scanConfidence.date)" class="badge rounded-pill fw-normal">
                  {{ confidenceBadgeLabel(scanConfidence.date) }}
                </span>
              </label>
              <input id="txDate" name="transaction_date" v-model="form.transaction_date" type="date"
                :class="['form-control', scanConfidence?.date === 'low' ? 'border-danger' : scanConfidence?.date === 'medium' ? 'border-warning' : '']"
                required />
            </div>

            <!-- Description + confidence badge -->
            <div class="mb-3">
              <label class="form-label d-flex align-items-center gap-2" for="txDesc">
                {{ $t('common.description') }}
                <span v-if="scanConfidence?.merchant" :class="confidenceBadgeClass(scanConfidence.merchant)" class="badge rounded-pill fw-normal">
                  {{ confidenceBadgeLabel(scanConfidence.merchant) }}
                </span>
              </label>
              <input id="txDesc" name="description" v-model="form.description" type="text"
                :class="['form-control', scanConfidence?.merchant === 'low' ? 'border-danger' : scanConfidence?.merchant === 'medium' ? 'border-warning' : '']"
              />
            </div>

            <!-- Receipt image preview (scanned or already saved) -->
            <div v-if="pendingReceiptFile || form.receipt_url" class="mb-3">
              <span class="form-label d-block"><i class="bi bi-image me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Foto Struk' : 'Receipt Image' }}</span>
              <div class="d-flex align-items-center gap-3">
                <button
                  v-if="pendingReceiptPreview"
                  type="button"
                  class="btn p-0 border-0 bg-transparent"
                  aria-label="Enlarge receipt preview"
                  @click="receiptLightboxUrl = pendingReceiptPreview; showReceiptLightbox = true"
                >
                  <img
                    :src="pendingReceiptPreview"
                    alt="Receipt preview"
                    width="60"
                    height="80"
                    class="rounded border"
                    style="height:80px;width:60px;object-fit:cover"
                  />
                </button>
                <button
                  v-else-if="form.receipt_url && savedReceiptSignedUrl"
                  type="button"
                  class="btn p-0 border-0 bg-transparent"
                  aria-label="Enlarge saved receipt"
                  @click="receiptLightboxUrl = savedReceiptSignedUrl; showReceiptLightbox = true"
                >
                  <img
                    :src="savedReceiptSignedUrl"
                    alt="Saved receipt"
                    width="60"
                    height="80"
                    class="rounded border"
                    style="height:80px;width:60px;object-fit:cover"
                  />
                </button>
                <div v-else class="text-muted small"><span class="spinner-border spinner-border-sm" aria-hidden="true"></span> Loading...</div>
                <div>
                  <div class="small text-muted mb-1">{{ localeStore.currentLocale === 'id' ? 'Pilih gambar untuk tampilkan penuh' : 'Select image to enlarge' }}</div>
                  <button type="button" class="btn btn-sm btn-outline-danger" @click="clearReceiptImage">
                    <i class="bi bi-x-lg me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Hapus Foto' : 'Remove Photo' }}
                  </button>
                </div>
              </div>
            </div>

            <!-- Raw OCR Text panel (collapsible) -->
            <div v-if="scanRawText" class="mb-2">
              <button type="button" class="btn btn-link btn-sm text-muted px-0 py-0 text-decoration-none d-flex align-items-center gap-1"
                @click="showRawOcrPanel = !showRawOcrPanel">
                <i :class="showRawOcrPanel ? 'bi bi-chevron-down' : 'bi bi-chevron-right'"></i>
                <span class="small">{{ localeStore.currentLocale === 'id' ? 'Lihat teks OCR mentah' : 'View raw OCR text' }}</span>
              </button>
              <div v-if="showRawOcrPanel" class="mt-1 p-2 rounded border bg-black bg-opacity-25" style="max-height:160px;overflow-y:auto;">
                <pre class="mb-0 small text-muted" style="white-space:pre-wrap;font-size:0.72rem;">{{ scanRawText }}</pre>
              </div>
            </div>

            <!-- Scanned Receipt Items (Auto Shopping Plan) -->
            <div v-if="scannedItems && scannedItems.length > 0" class="mb-3 border rounded p-2 bg-light">
              <div class="d-flex justify-content-between align-items-center mb-2">
                <div class="form-check form-switch mb-0">
                  <input class="form-check-input cursor-pointer" type="checkbox" id="autoCreatePlanToggle" v-model="autoCreatePlan" role="switch">
                  <label class="form-check-label fw-bold text-primary small cursor-pointer" for="autoCreatePlanToggle">
                    <i class="bi bi-cart-check me-1"></i>
                    {{ localeStore.currentLocale === 'id' ? 'Buat Shopping Plan Otomatis' : 'Auto-create Shopping Plan' }}
                  </label>
                </div>
                <span class="badge bg-info text-dark" v-if="autoCreatePlan">{{ scannedItems.length }} {{ localeStore.currentLocale === 'id' ? 'Item' : 'Items' }}</span>
              </div>

              <div v-if="autoCreatePlan">
                <div class="alert alert-info py-1 px-2 mb-2" style="font-size:0.75rem;">
                  <i class="bi bi-info-circle me-1"></i>
                  {{ localeStore.currentLocale === 'id' ? 'Shopping Plan akan otomatis dibuat dari item-item ini setelah transaksi disimpan.' : 'A Shopping Plan will automatically be created with these items when saved.' }}
                </div>
                <div style="max-height: 220px; overflow-y: auto;">
                  <div v-for="(item, idx) in scannedItems" :key="idx" class="p-1 mb-1 bg-white rounded border shadow-sm">
                    <div class="d-flex align-items-center gap-1">
                      <span class="badge bg-secondary px-1" style="font-size:0.68rem;">{{ idx + 1 }}</span>
                      <input v-model="item.name" class="form-control form-control-sm border-0 fw-semibold" style="flex: 1; min-width: 0;" :aria-label="`Item ${idx + 1} name`" :placeholder="localeStore.currentLocale === 'id' ? 'Nama Item' : 'Item Name'" />
                      <div class="input-group input-group-sm flex-shrink-0" style="width: 60px;">
                        <input type="number" min="1" v-model.number="item.qty" class="form-control px-1 text-center" style="font-size:0.8rem;" :aria-label="`Item ${idx + 1} quantity`" title="Qty" />
                      </div>
                      <div class="input-group input-group-sm flex-shrink-0" style="width: 95px;">
                        <span class="input-group-text px-1 text-muted" style="font-size:0.68rem;">Rp</span>
                        <input type="number" v-model.number="item.price" class="form-control px-1 text-end fw-bold text-primary" style="font-size:0.8rem;" :aria-label="`Item ${idx + 1} price`" placeholder="Harga" />
                      </div>
                      <button type="button" class="btn btn-sm btn-outline-danger p-1 flex-shrink-0" :aria-label="`Remove item ${idx + 1}`" @click="scannedItems.splice(idx, 1)">
                        <i class="bi bi-x-lg" aria-hidden="true"></i>
                      </button>
                    </div>
                    <div class="d-flex justify-content-between align-items-center px-1 mt-1 text-muted" style="font-size:0.7rem;">
                      <span v-if="item.qty > 1 && item.price > 0">
                        <i class="bi bi-calculator me-1"></i>{{ item.qty }}x @ {{ formatCompactItemPrice(Math.round(item.price / item.qty)) }}
                      </span>
                      <span v-else></span>
                      <span v-if="item.price > 0" class="badge bg-light text-dark border py-0 px-1" style="font-size:0.68rem;">
                        {{ formatCompactItemPrice(item.price) }}
                      </span>
                    </div>
                  </div>
                </div>
                <button type="button" class="btn btn-sm btn-outline-primary mt-2" @click="scannedItems.push({ name: '', price: 0, qty: 1, unit: 'pcs' })">
                  <i class="bi bi-plus me-1"></i>{{ localeStore.currentLocale === 'id' ? 'Tambah Item' : 'Add Item' }}
                </button>
              </div>
              <div v-else class="text-muted small fst-italic px-1 py-1">
                <i class="bi bi-info-circle me-1"></i>
                {{ localeStore.currentLocale === 'id' ? 'Item struk hanya disimpan di transaksi saja (tidak membuat Shopping Plan).' : 'Line items will be saved to the transaction without creating a Shopping Plan.' }}
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showTxModal = false">{{ $t('common.cancel') }}</button>
            <button type="submit" class="btn btn-primary-gradient" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>
              {{ $t('common.save') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- ===== Vue-Native: Transfer Modal ===== -->
    <div v-if="showTransferModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showTransferModal = false">
      <div class="vue-modal">
        <div class="modal-header">
          <h5 class="modal-title">{{ $t('common.transfer') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showTransferModal = false"></button>
        </div>
        <form @submit.prevent="saveTransfer">
          <div class="modal-body">
            <div v-if="transferError" class="alert alert-danger small">{{ transferError }}</div>
            <div class="mb-3">
              <label class="form-label" for="tfMember">{{ $t('common.member') }}</label>
              <select id="tfMember" name="member_id" v-model="transferForm.member_id" class="form-select" required>
                <option value="" disabled>- {{ $t('common.member') }} -</option>
                <template v-for="m in members" :key="m.id">
                  <option v-if="m.is_active || m.id === transferForm.member_id" :value="m.id">{{ m.name }}{{ !m.is_active ? ' (' + $t('common.inactive') + ')' : '' }}</option>
                </template>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="tfFrom">{{ $t('transactions.fromAccount') }}</label>
              <select id="tfFrom" name="from_account_id" v-model="transferForm.from_account_id" class="form-select" required>
                <option value="" disabled>- {{ $t('transactions.fromAccount') }} -</option>
                <optgroup v-for="(group, type) in groupedAccounts" :key="type" :label="translateAccountType(type)">
                  <option v-for="a in group" :key="a.id" :value="a.id">{{ a.name }} ({{ formatCurrency(a.balance) }})</option>
                </optgroup>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="tfTo">{{ $t('transactions.toAccount') }}</label>
              <select id="tfTo" name="to_account_id" v-model="transferForm.to_account_id" class="form-select" required>
                <option value="" disabled>- {{ $t('transactions.toAccount') }} -</option>
                <optgroup v-for="(group, type) in groupedAccounts" :key="type" :label="translateAccountType(type)">
                  <option v-for="a in group" :key="a.id" :value="a.id" :disabled="a.id === transferForm.from_account_id">{{ a.name }} ({{ formatCurrency(a.balance) }})</option>
                </optgroup>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="tfAmount">{{ $t('common.amount') }} (Rp)</label>
              <input id="tfAmount" name="amount" v-model.number="transferForm.amount" type="number" class="form-control" min="1" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="tfDate">{{ $t('common.date') }}</label>
              <input id="tfDate" name="transaction_date" v-model="transferForm.transaction_date" type="date" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label" for="tfDesc">{{ $t('common.description') }}</label>
              <input id="tfDesc" name="description" v-model="transferForm.description" type="text" class="form-control" :placeholder="$t('common.transfer')" />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showTransferModal = false">{{ $t('common.cancel') }}</button>
            <button type="submit" class="btn btn-primary-gradient" :disabled="saving">{{ $t('common.transfer') }}</button>
          </div>
        </form>
      </div>
    </div>

    <!-- ===== Vue-Native: Delete Confirm Modal ===== -->
    <div v-if="showDeleteModal" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showDeleteModal = false">
      <div class="vue-modal" style="max-width:420px">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title text-danger"><i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('common.delete') }} {{ $t('common.transaction') }}</h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showDeleteModal = false"></button>
        </div>
        <div class="modal-body">
          <p class="mb-0">{{ $t('common.confirmDelete') }}</p>
        </div>
        <div class="modal-footer border-0 pt-0">
          <button class="btn btn-secondary" @click="showDeleteModal = false">{{ $t('common.cancel') }}</button>
          <button class="btn btn-danger" :disabled="deleting" @click="doDelete">
            <span v-if="deleting" class="spinner-border spinner-border-sm me-1"></span>
            {{ $t('common.delete') }}
          </button>
        </div>
      </div>
    </div>

    <!-- ===== Budget Over-Budget Confirmation Modal ===== -->
    <div v-if="showBudgetConfirm" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="showBudgetConfirm = false">
      <div class="vue-modal" style="max-width:460px">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title text-warning">
            <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>{{ $t('transactions.budgetLimit') }} {{ localeStore.currentLocale === 'id' ? 'Terlampaui' : 'Exceeded' }}
          </h5>
          <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="showBudgetConfirm = false"></button>
        </div>
        <div class="modal-body">
          <p class="mb-3">
            {{ $t('transactions.budgetExceededMsg', { category: budgetConfirmData.category }) }}
          </p>
          <div class="table-sm small mb-0">
            <div class="d-flex justify-content-between border-bottom py-1">
               <span class="text-muted">{{ $t('transactions.budgetLimit') }}</span>
               <span class="fw-semibold">{{ budgetConfirmData.limitFmt }}</span>
            </div>
            <div class="d-flex justify-content-between border-bottom py-1">
               <span class="text-muted">{{ $t('transactions.alreadySpent') }}</span>
               <span class="fw-semibold">{{ budgetConfirmData.spentFmt }}</span>
            </div>
            <div class="d-flex justify-content-between border-bottom py-1">
               <span class="text-muted">{{ $t('transactions.thisTransaction') }}</span>
               <span class="fw-semibold text-danger">{{ budgetConfirmData.addingFmt }}</span>
            </div>
            <div class="d-flex justify-content-between py-1">
               <span class="text-muted">{{ $t('transactions.totalAfterSave') }}</span>
               <span class="fw-bold text-danger">{{ budgetConfirmData.totalFmt }} ({{ budgetConfirmData.pct }}%)</span>
            </div>
          </div>
        </div>
        <div class="modal-footer border-0 pt-0">
          <button class="btn btn-secondary" @click="showBudgetConfirm = false">{{ $t('common.cancel') }}</button>
          <button class="btn btn-warning" :disabled="saving" @click="doSaveTransaction">
            <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>
            {{ $t('transactions.yesSaveAnyway') }}
          </button>
        </div>
      </div>
    </div>

  </div>

  <!-- ===== Receipt Image Lightbox ===== -->
  <div v-if="showReceiptLightbox" class="vue-modal-backdrop" role="dialog" aria-modal="true" style="z-index:2000;background:rgba(0,0,0,0.92)" @mousedown.self="showReceiptLightbox = false">
    <div class="d-flex flex-column align-items-center justify-content-center h-100 position-relative p-3">
      <button type="button" class="btn btn-outline-light btn-sm btn-close-lightbox position-absolute top-0 end-0 m-3" :aria-label="$t('common.close')" @click="showReceiptLightbox = false">
        <i class="bi bi-x-lg" aria-hidden="true"></i>
      </button>
      <img :src="receiptLightboxUrl" alt="Receipt image" width="600" height="800" class="rounded" style="max-width:90vw;max-height:85vh;width:auto;height:auto;object-fit:contain" />
      <p class="text-white-50 small mt-2 mb-0">{{ localeStore.currentLocale === 'id' ? 'Klik di luar gambar atau tekan Escape untuk menutup' : 'Click outside or press Escape to close' }}</p>
    </div>
  </div>

</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { supabase } from '../lib/supabase';
import { useRouter } from 'vue-router';
import { useTour } from '../composables/useTour';
import SkeletonLoader from '../components/SkeletonLoader.vue';
import { transactionsTourSteps } from '../tours/transactionsTour';
import { scanReceipt } from '../utils/receiptScanner';
import { useScannerMapping } from '../composables/useScannerMapping';
import { formatCurrency } from '../utils/format';
import { transactionService } from '../services/transactionService';
import { shoppingPlanService } from '../services/shoppingPlanService';
import { memberService } from '../services/memberService';
import { accountService } from '../services/accountService';
import { categoryService } from '../services/categoryService';
import { budgetService } from '../services/budgetService';
import { uploadReceipt, getReceiptSignedUrl, deleteReceipt } from '../services/storageService';
import { todayISO } from '../utils/date';
import { useToastStore } from '../stores/toast';
import { useBudgetStore } from '../stores/budgets';
import { useLocaleStore } from '../stores/locale';
import { useAuthStore } from '../stores/auth';
import { pushDispatcherService } from '../services/pushDispatcherService';
import { whatsappService } from '../services/whatsappService';

const transactions = ref([]);
const meta = ref({});
const members = ref([]);
const accounts = ref([]);
const categories = ref([]);
const loading = ref(false);
const loadError = ref('');
const saving = ref(false);
const deleting = ref(false);
const formError = ref('');
const transferError = ref('');
const editingId = ref(null);
const localeStore = useLocaleStore();
const budgetStore = useBudgetStore();

// Scanner Mapping Composable
const { mapCategory, mapAccount, mapMember } = useScannerMapping(accounts, categories, members);

// Modal visibility
const showTxModal = ref(false);
const showTransferModal = ref(false);
const showDeleteModal = ref(false);
const deletingTx = ref(null);
const toast = useToastStore();

// OCR Scanning state
const receiptScannerInput = ref(null);
const isScanning = ref(false);
const scanProgress = ref(0);
const scanStatus = ref('');

// AI Vision scan result state
const scanConfidence     = ref(null);   // { merchant, amount, date } → 'high'|'medium'|'low'
const scanRawText        = ref('');     // raw OCR output for review panel
const scanProcessedImage = ref('');     // base64 thumbnail of preprocessed image
const showRawOcrPanel    = ref(false);  // toggle for collapsible raw OCR panel
const possibleDuplicate  = ref(null); // { description, amount, date } if duplicate detected
const scannedItems       = ref([]);     // receipt line items extracted from scan
const autoCreatePlan     = ref(true);   // toggle switch to auto-create Shopping Plan from items

// Receipt image (pending upload after scan, or saved URL for existing record)
const pendingReceiptFile = ref(null);   // raw File object from scanner
const pendingReceiptPreview = ref('');  // local object-URL preview
const savedReceiptSignedUrl = ref('');  // signed URL fetched from storage
const receiptUrlToDelete = ref('');     // storage path to clean up on delete

// Lightbox
const showReceiptLightbox = ref(false);
const receiptLightboxUrl = ref('');

const authStore = useAuthStore();

// Budget over-budget confirmation
const showBudgetConfirm = ref(false);
const budgetConfirmData = ref({});
const wasBudgetExceeded = ref(false);

const router = useRouter();

function goToShoppingDetail(planId) {
  router.push(`/shopping/${planId}`);
}

function fmt(n) {
  const sign = n < 0 ? '-' : '';
  return sign + 'Rp ' + Math.abs(Number(n)).toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

function formatCompactItemPrice(price) {
  const p = Number(price) || 0;
  if (p === 0) return 'Rp 0';
  if (p >= 1000000) {
    const m = p / 1000000;
    return m % 1 === 0 ? `Rp ${m}jt` : `Rp ${m.toFixed(1)}jt`;
  }
  if (p >= 1000) {
    const k = p / 1000;
    return k % 1 === 0 ? `Rp ${k}rb` : `Rp ${k.toFixed(1)}rb`;
  }
  return `Rp ${p}`;
}

function getAmountClass(tx) {
  return tx.type === 'income' || (tx.type === 'transfer' && tx.amount > 0) ? 'text-success' : 'text-danger';
}

function formatAmountWithSign(tx) {
  const isIncoming = tx.type === 'income' || (tx.type === 'transfer' && tx.amount > 0);
  const sign = isIncoming ? '+' : '-';
  return `${sign}${formatCurrency(Math.abs(tx.amount))}`;
}

function getTransactionModule(tx) {
  if (tx.shopping_plans && tx.shopping_plans.length > 0) return localeStore.currentLocale === 'id' ? 'Daftar Belanja' : 'Shopping List';
  if (tx.goal_id) return localeStore.currentLocale === 'id' ? 'Kantong Proyek' : 'Project Pockets';
  if (tx.description && tx.description.endsWith('(Auto)')) return localeStore.currentLocale === 'id' ? 'Berulang' : 'Recurring';
  if (tx.type === 'transfer') return 'Transfer';
  return 'Manual';
}

// Mobile View State & Helpers
const mobileViewMode = ref('grouped'); // 'grouped' | 'cards'
const showMobileFilterDrawer = ref(false);
const expandedTxId = ref(null);

function toggleExpandTx(id) {
  expandedTxId.value = expandedTxId.value === id ? null : id;
}

function formatCompact(amount) {
  if (!amount && amount !== 0) return '0';
  const num = Math.abs(Number(amount));
  if (num >= 1000000000) return (num / 1000000000).toFixed(1) + 'B';
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
  if (num >= 1000) return (num / 1000).toFixed(0) + 'k';
  return num.toLocaleString();
}

function formatGroupDateHeader(dateStr) {
  if (!dateStr || dateStr === 'No Date') return dateStr;
  const todayStr = todayISO();
  const yesterday = new Date();
  yesterday.setDate(yesterday.getDate() - 1);
  const yesterdayStr = yesterday.toISOString().split('T')[0];

  if (dateStr === todayStr) {
    return localeStore.currentLocale === 'id' ? 'Hari Ini' : 'Today';
  }
  if (dateStr === yesterdayStr) {
    return localeStore.currentLocale === 'id' ? 'Kemarin' : 'Yesterday';
  }

  try {
    const parts = dateStr.split('-');
    if (parts.length === 3) {
      const d = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
      return d.toLocaleDateString(localeStore.currentLocale === 'id' ? 'id-ID' : 'en-US', {
        weekday: 'short',
        day: 'numeric',
        month: 'short',
        year: 'numeric'
      });
    }
  } catch (e) {
    // fallback
  }
  return dateStr;
}

function getCategoryIconClass(tx) {
  if (getTransactionModule(tx) === 'Transfer' || tx.type === 'transfer') {
    return 'bi bi-arrow-left-right text-info';
  }
  if (tx.type === 'income') {
    return 'bi bi-arrow-down-left-circle-fill text-success';
  }
  const name = ((tx.category?.name || '') + ' ' + (tx.description || '')).toLowerCase();
  if (name.includes('makan') || name.includes('food') || name.includes('resto') || name.includes('kopi') || name.includes('cafe') || name.includes('kuliner')) {
    return 'bi bi-cup-hot-fill text-warning';
  }
  if (name.includes('belanja') || name.includes('supermarket') || name.includes('mart') || name.includes('grocery') || name.includes('pasar')) {
    return 'bi bi-cart-fill text-primary';
  }
  if (name.includes('bensin') || name.includes('fuel') || name.includes('transport') || name.includes('gojek') || name.includes('grab') || name.includes('parkir')) {
    return 'bi bi-fuel-pump-fill text-danger';
  }
  if (name.includes('tagihan') || name.includes('bill') || name.includes('listrik') || name.includes('air') || name.includes('wifi') || name.includes('pulsa')) {
    return 'bi bi-receipt-cutoff text-warning';
  }
  if (name.includes('gaji') || name.includes('salary') || name.includes('bonus')) {
    return 'bi bi-cash-stack text-success';
  }
  return 'bi bi-tag-fill text-danger';
}

const activeFilterCount = computed(() => {
  let count = 0;
  if (filters.value.search) count++;
  if (filters.value.type) count++;
  if (filters.value.category_id) count++;
  if (filters.value.member_id) count++;
  if (filters.value.account_id) count++;
  if (filters.value.date_from) count++;
  if (filters.value.date_to) count++;
  return count;
});

const mobileStats = computed(() => {
  let income = 0;
  let expense = 0;
  for (const tx of transactions.value) {
    const amt = Number(tx.amount) || 0;
    if (tx.type === 'income' || (tx.type === 'transfer' && amt > 0)) {
      income += amt;
    } else {
      expense += Math.abs(amt);
    }
  }
  return {
    income,
    expense,
    net: income - expense
  };
});

const groupedTransactionsByDate = computed(() => {
  const groups = {};
  for (const tx of transactions.value) {
    const dateKey = tx.transaction_date || 'No Date';
    if (!groups[dateKey]) {
      groups[dateKey] = {
        date: dateKey,
        items: [],
        income: 0,
        expense: 0
      };
    }
    groups[dateKey].items.push(tx);
    const amt = Number(tx.amount) || 0;
    if (tx.type === 'income' || (tx.type === 'transfer' && amt > 0)) {
      groups[dateKey].income += amt;
    } else {
      groups[dateKey].expense += Math.abs(amt);
    }
  }
  
  return Object.values(groups).sort((a, b) => (b.date > a.date ? 1 : -1));
});

const filters = ref({
  search: '', type: '', category_id: '', member_id: '',
  account_id: '', date_from: '', date_to: '',
  sort_by: 'transaction_date', sort_dir: 'desc', page: 1, per_page: 15,
});

const form = ref({ type: '', member_id: '', account_id: '', category_id: '', amount: '', transaction_date: todayISO(), description: '' });
const transferForm = ref({ member_id: '', from_account_id: '', to_account_id: '', amount: '', transaction_date: todayISO(), description: '' });

// Translate account types for optgroups
function translateAccountType(type) {
  const t = String(type).toLowerCase();
  if (t === 'bank') return localeStore.t('accounts.type.bank');
  if (t === 'cash') return localeStore.t('accounts.type.cash');
  if (t === 'ewallet' || t === 'e-wallet') return localeStore.t('accounts.type.e_wallet');
  return type;
}

const groupedAccounts = computed(() => {
  const groups = {};
  accounts.value.forEach(a => {
    const t = a.type || 'other';
    let typeLabel = t;
    if (t === 'ewallet') typeLabel = 'e-Wallet';
    else typeLabel = t.charAt(0).toUpperCase() + t.slice(1);
    if (!groups[typeLabel]) groups[typeLabel] = [];
    groups[typeLabel].push(a);
  });
  return groups;
});

const filteredCategories = computed(() => {
  if (!form.value.type) return categories.value;
  return categories.value.filter(c => c.type === form.value.type);
});

const incomeCategories = computed(() => categories.value.filter(c => c.type === 'income'));
const expenseCategories = computed(() => categories.value.filter(c => c.type === 'expense'));

let debounceTimer = null;
function debouncedFetch() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(fetchData, 300);
}

async function fetchData() {
  loading.value = true;
  loadError.value = '';
  try {
    const params = {};
    Object.entries(filters.value).forEach(([k, v]) => {
      if (v !== '' && v !== null) params[k] = v;
    });
    const { data } = await transactionService.list(params);
    transactions.value = data.data || [];
    meta.value = data.meta || {};
  } catch (e) {
    loadError.value = e.response?.data?.message || e.message || localeStore.t('common.error');
  } finally {
    loading.value = false;
  }
}

function sort(field) {
  if (filters.value.sort_by === field) {
    filters.value.sort_dir = filters.value.sort_dir === 'asc' ? 'desc' : 'asc';
  } else {
    filters.value.sort_by = field;
    filters.value.sort_dir = 'desc';
  }
  fetchData();
}

function goToPage(p) {
  filters.value.page = p;
  fetchData();
}

// Reset filters back to default
function resetFilters() {
  filters.value = { search: '', type: '', category_id: '', member_id: '', account_id: '', date_from: '', date_to: '', sort_by: 'transaction_date', sort_dir: 'desc', page: 1, per_page: 15 };
  fetchData();
}

function clearReceiptImage() {
  if (form.value.receipt_url) {
    receiptUrlToDelete.value = form.value.receipt_url;
    form.value.receipt_url = '';
    savedReceiptSignedUrl.value = '';
  }
  if (pendingReceiptPreview.value) {
    URL.revokeObjectURL(pendingReceiptPreview.value);
    pendingReceiptPreview.value = '';
  }
  pendingReceiptFile.value = null;
}

async function openReceiptLightbox(tx) {
  if (!tx.receipt_url) return;
  try {
    const url = await getReceiptSignedUrl(tx.receipt_url);
    receiptLightboxUrl.value = url;
    showReceiptLightbox.value = true;
  } catch {
    toast.error(localeStore.currentLocale === 'id' ? 'Gagal memuat gambar struk.' : 'Failed to load receipt image.');
  }
}

// Confidence badge helpers
function confidenceBadgeClass(level) {
  if (level === 'high')   return 'bg-success text-white';
  if (level === 'medium') return 'bg-warning text-dark';
  return 'bg-danger text-white';
}
function confidenceBadgeLabel(level) {
  const isId = localeStore.currentLocale === 'id';
  if (level === 'high')   return isId ? 'Akurat' : 'Scanned';
  if (level === 'medium') return isId ? 'Periksa' : 'Please verify';
  return isId ? 'Mungkin salah' : 'Likely wrong';
}

function openCreate() {
  formError.value = '';
  editingId.value = null;
  pendingReceiptFile.value = null;
  pendingReceiptPreview.value = '';
  savedReceiptSignedUrl.value = '';
  receiptUrlToDelete.value = '';
  wasBudgetExceeded.value = false;
  scanConfidence.value  = null;
  scanRawText.value     = '';
  showRawOcrPanel.value = false;
  possibleDuplicate.value = null;
  scannedItems.value = [];
  form.value = {
    type: 'expense',
    member_id: '',
    account_id: '',
    category_id: '',
    amount: '',
    transaction_date: todayISO(),
    description: '',
    receipt_url: '',
  };
  showTxModal.value = true;
}

function triggerScan() {
  receiptScannerInput.value?.click();
}

async function onReceiptSelected(event) {
  const file = event.target.files[0];
  if (!file) return;

  // Security: File size & MIME type validation
  const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'image/heic', 'image/jpg'];
  if (file.type && !ALLOWED_TYPES.includes(file.type.toLowerCase()) && !file.type.startsWith('image/')) {
    toast.error(localeStore.currentLocale === 'id' 
      ? 'Format file tidak didukung. Harap pilih gambar (JPG, PNG, WebP).'
      : 'Unsupported file format. Please select an image (JPG, PNG, WebP).');
    event.target.value = '';
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    toast.error(localeStore.currentLocale === 'id' 
      ? 'Ukuran foto struk terlalu besar (maksimal 10 MB).'
      : 'Receipt image is too large (maximum 10 MB).');
    event.target.value = '';
    return;
  }

  isScanning.value = true;
  scanProgress.value = 0;
  scanStatus.value = 'Starting scanner...';
  // Reset scan-specific state
  scanConfidence.value    = null;
  scanRawText.value       = '';
  showRawOcrPanel.value   = false;
  possibleDuplicate.value = null;

  try {
    const data = await scanReceipt(file, (progress, statusMsg) => {
      scanProgress.value = progress;
      if (statusMsg) scanStatus.value = statusMsg;
    });

    // Reset the input so the same file can be selected again
    event.target.value = '';

    // ── Map DB entities using shared composable ────────────────────────────
    const { categoryId: matchedCategoryId, confidence: categoryConf } = mapCategory(data);
    const { accountId: matchedAccountId, confidence: accountConf }   = mapAccount(data);
    const { memberId: matchedMemberId, confidence: memberConf }     = mapMember(data);

    // ── Duplicate detection ───────────────────────────────────────────────
    const scanTotalAmount = data.amount?.total || data.totalAmount || 0;
    const scanMerchantName = data.merchant?.name || data.merchantName || '';

    if (scanTotalAmount && data.date) {
      const fingerprint = `${scanTotalAmount}|${data.date}|${scanMerchantName.toLowerCase()}`;
      const scanDateObj  = new Date(data.date);
      const dupMatch = transactions.value.find(tx => {
        const txDate = new Date(tx.transaction_date);
        const dateDiff = Math.abs(scanDateObj - txDate) / (1000 * 60 * 60 * 24);
        const txFp = `${Math.abs(tx.amount)}|${tx.transaction_date}|${(tx.description ?? '').toLowerCase()}`;
        return txFp === fingerprint || (
          Math.abs(tx.amount) === scanTotalAmount &&
          dateDiff <= 1 &&
          (tx.description ?? '').toLowerCase().includes(scanMerchantName.toLowerCase().substring(0, 5))
        );
      });
      if (dupMatch) {
        possibleDuplicate.value = {
          description: dupMatch.description || '-',
          amount: `Rp ${Number(Math.abs(dupMatch.amount)).toLocaleString('id-ID')}`,
          date: dupMatch.transaction_date,
        };
      }
    }

    // ── Receipt preview ───────────────────────────────────────────────────
    if (pendingReceiptPreview.value) URL.revokeObjectURL(pendingReceiptPreview.value);
    pendingReceiptFile.value    = data.imageFile;
    pendingReceiptPreview.value = data.imageFile ? URL.createObjectURL(data.imageFile) : '';

    // ── Store scan meta for UI ────────────────────────────────────────────
    const newConf = data.fieldConfidence ?? {};
    newConf.member = memberConf;
    newConf.account = accountConf;
    newConf.category = categoryConf;
    scanConfidence.value     = newConf;
    scanRawText.value        = data.rawText ?? '';
    scanProcessedImage.value = data.processedImageDataUrl ?? '';

    // ── Auto-fill form & open modal ───────────────────────────────────────
    formError.value             = '';
    editingId.value             = null;
    savedReceiptSignedUrl.value = '';
    receiptUrlToDelete.value    = '';
    pendingReceiptFile.value    = file;
    pendingReceiptPreview.value = URL.createObjectURL(file);
    let parsedItems = (data.items && Array.isArray(data.items))
      ? data.items.map(i => ({ name: i.name || '', price: Number(i.price || 0), qty: Number(i.qty || 1) }))
      : [];

    // ── Automatic Receipt Discount / Savings Handling ──────────────────────
    // If gross item prices exceed net scanTotalAmount (e.g. items sum 58,600 vs net paid 50,700),
    // append a discount line item so the Shopping Plan total matches the net payment.
    if (parsedItems.length > 0 && scanTotalAmount > 0) {
      const itemsSum = parsedItems.reduce((sum, i) => sum + Number(i.price || 0), 0);
      const diff = itemsSum - scanTotalAmount;
      if (diff > 0) {
        const hasDiscount = parsedItems.some(i => Number(i.price) < 0 || /(diskon|discount|potongan|promo|voucher|hemat|saving)/i.test(i.name));
        if (!hasDiscount) {
          parsedItems.push({
            name: localeStore.currentLocale === 'id' ? 'Diskon / Potongan' : 'Discount / Promo',
            price: -diff,
            qty: 1,
            unit: 'pcs'
          });
        }
      }
    }

    scannedItems.value = parsedItems;

    // ── Smart Default for Auto-Creating Shopping Plan ──────────────────────
    // Pre-check for Groceries/Supermarket/Shopping, pre-uncheck for Dining/Restaurant/Cafe/F&B
    const matchedCatObj = categories.value.find(c => c.id === matchedCategoryId);
    const catName = (matchedCatObj?.name || '').toLowerCase();
    const rawMerchantCat = (data.merchant?.category || data.merchantCategory || '').toLowerCase();
    const isDining = /(dining|restaurant|resto|cafe|coffee|makanan|kuliner|food|beverage|f&b)/i.test(catName) ||
                     /(dining|restaurant|resto|cafe|coffee|f&b)/i.test(rawMerchantCat);
    autoCreatePlan.value = !isDining;

    form.value = {
      type:             'expense',
      member_id:        matchedMemberId,
      account_id:       matchedAccountId,
      category_id:      matchedCategoryId,
      amount:           scanTotalAmount || '',
      transaction_date: data.date || todayISO(),
      description:      scanMerchantName || '',
      receipt_url:      '',
    };
    showTxModal.value = true;
    toast.success(localeStore.currentLocale === 'id' ? 'Struk berhasil dipindai!' : 'Receipt scanned successfully!');

  } catch (error) {
    console.error('[Scanner] Scan failed:', error);
    toast.error(localeStore.currentLocale === 'id' ? 'Gagal memindai struk.' : 'Failed to parse receipt.');
  } finally {
    isScanning.value = false;
  }
}

async function openEdit(tx) {
  editingId.value = tx.id;
  pendingReceiptFile.value = null;
  pendingReceiptPreview.value = '';
  savedReceiptSignedUrl.value = '';
  receiptUrlToDelete.value = '';
  wasBudgetExceeded.value = false;
  scannedItems.value = [];
  form.value = {
    type: tx.type,
    member_id: tx.member?.id,
    account_id: tx.account?.id,
    category_id: tx.category?.id || '',
    amount: tx.amount,
    transaction_date: tx.transaction_date || tx.transaction_date_raw,
    description: tx.description || '',
    receipt_url: tx.receipt_url || '',
  };
  formError.value = '';
  showTxModal.value = true;
  // Fetch signed URL for existing receipt if present
  if (tx.receipt_url) {
    try {
      savedReceiptSignedUrl.value = await getReceiptSignedUrl(tx.receipt_url);
    } catch { /* non-fatal */ }
  }
}

function openDuplicate(tx) {
  editingId.value = null; // Forces creation instead of editing
  form.value = { 
    type: tx.type, 
    member_id: tx.member?.id || '', 
    account_id: tx.account?.id || '', 
    category_id: tx.category?.id || '', 
    amount: tx.amount, 
    transaction_date: todayISO(), 
    description: tx.description || '' 
  };
  formError.value = '';
  showTxModal.value = true;
}

// Run budget pre-check before saving new expenses
async function saveTransaction() {
  if (saving.value) return;
  saving.value = true;
  formError.value = '';

  // Budget pre-check: only for new expenses with a category
  if (!editingId.value && form.value.type === 'expense' && form.value.category_id) {
    try {
      const now = new Date(form.value.transaction_date);
      const { data } = await budgetService.list({ month: now.getMonth() + 1, year: now.getFullYear() });
      const budgets = data.data || [];
      
      const budget = budgets.find(
        b => String(b.category_id) === String(form.value.category_id) &&
             b.month === now.getMonth() + 1 &&
             b.year  === now.getFullYear()
      );

      if (budget) {
        const totalAfter = budget.spent + Number(form.value.amount);
        if (totalAfter > budget.amount) {
          // Show confirmation dialog instead of saving immediately
          budgetConfirmData.value = {
            category:   budget.category?.name ?? 'this category',
            limitFmt:   fmt(budget.amount),
            spentFmt:   fmt(budget.spent),
            addingFmt:  fmt(form.value.amount),
            totalFmt:   fmt(totalAfter),
            pct:        budget.amount > 0 ? ((totalAfter / budget.amount) * 100).toFixed(1) : '∞',
          };
          wasBudgetExceeded.value = true;
          showBudgetConfirm.value = true;
          saving.value = false; // release lock to allow confirmation modal action
          return; // Wait for user to confirm before saving
        }
      }
    } catch { /* ignore budget fetch errors and allow save */ }
  }

  // Save directly when no budget issue applies
  await doSaveTransaction();
}

// Actually performs the API save (called after confirmation or when no budget issue)
async function doSaveTransaction() {
  saving.value = true;
  showBudgetConfirm.value = false;
  formError.value = '';
  try {
    const payload = { ...form.value };

    // ── Upload pending receipt image if present ────────────────────────────
    if (pendingReceiptFile.value && authStore.familyId) {
      try {
        const storagePath = await uploadReceipt(pendingReceiptFile.value, authStore.familyId);
        payload.receipt_url = storagePath; // attach atomically
      } catch (uploadErr) {
        console.warn('[Scanner] Pre-upload failed, saving transaction without receipt:', uploadErr);
        toast.error(localeStore.currentLocale === 'id'
          ? 'Foto struk gagal diunggah. Transaksi akan disimpan tanpa foto.'
          : 'Receipt image upload failed. Transaction will be saved without photo.');
      } finally {
        if (pendingReceiptPreview.value) URL.revokeObjectURL(pendingReceiptPreview.value);
        pendingReceiptFile.value    = null;
        pendingReceiptPreview.value = '';
      }
    }

    let savedTx = null;
    if (editingId.value) {
      const res = await transactionService.update(editingId.value, payload);
      savedTx = res?.data?.data;
    } else {
      const res = await transactionService.create(payload);
      savedTx = res?.data?.data;
    }

    // ── Auto-create Shopping Plan if enabled and scanned receipt items exist ──
    if (autoCreatePlan.value && scannedItems.value.length > 0 && savedTx?.id) {
      try {
        const locationName = payload.description || scanMerchantName || 'Supermarket';
        await shoppingPlanService.createFromReceipt(
          locationName,
          scannedItems.value,
          payload.member_id,
          payload.receipt_url || null,
          savedTx.id
        );

        // Re-enforce transaction amount to net grand total (payload.amount),
        // overriding any gross sum calculations from database triggers.
        await supabase.from('transactions').update({ amount: payload.amount }).eq('id', savedTx.id);

        toast.info(localeStore.currentLocale === 'id'
          ? 'Shopping Plan otomatis dibuat dari item struk!'
          : 'Shopping Plan auto-created from receipt items!');
      } catch (spErr) {
        console.error('[Scanner] Failed to auto-create shopping plan:', spErr);
      }
    }

    // Clean up old receipt image from Supabase Storage if user removed/replaced it
    if (receiptUrlToDelete.value) {
      deleteReceipt(receiptUrlToDelete.value).catch(err => {
        console.error('[Storage] Error deleting old receipt image:', err);
      });
      receiptUrlToDelete.value = '';
    }

    toast.success(localeStore.t('common.success'));
    showTxModal.value = false;
    // Reset scan state after successful save
    scanConfidence.value    = null;
    scanRawText.value       = '';
    showRawOcrPanel.value   = false;
    possibleDuplicate.value = null;
    scannedItems.value      = [];
    fetchData();
    budgetStore.fetchAlerts();

    // Trigger WhatsApp & PWA Web Push Budget Alert if exceeded
    if (wasBudgetExceeded.value) {
      pushDispatcherService.dispatchPushNotification({
        templateKey: 'BUDGET_EXCEEDED',
        params: {
          category: budgetConfirmData.value.category || 'Category',
          description: form.value.description || 'Expense',
          pct: budgetConfirmData.value.pct || '100'
        },
        url: '/transactions'
      }).catch(() => {}); // fire-and-forget so WhatsApp alert is not blocked
      await sendBudgetAlertWhatsApp(budgetConfirmData.value);
      wasBudgetExceeded.value = false;
    }

  } catch (err) {
    showBudgetConfirm.value = false;
    formError.value = err.response?.data?.message || err.message || localeStore.t('common.error');
    toast.error(formError.value);
  } finally {
    saving.value = false;
  }
}

function confirmDelete(tx) {
  deletingTx.value = tx;
  showDeleteModal.value = true;
}

async function doDelete() {
  if (deleting.value) return;
  if (!deletingTx.value) return;
  deleting.value = true;
  const receiptPathToClean = deletingTx.value.receipt_url || '';
  try {
    // If transaction has linked shopping plans, delete linked shopping plans first
    if (deletingTx.value.shopping_plans && deletingTx.value.shopping_plans.length > 0) {
      for (const sp of deletingTx.value.shopping_plans) {
        await supabase.from('shopping_plans').delete().eq('id', sp.id);
      }
    }

    await transactionService.delete(deletingTx.value.id);
    // Clean up receipt image from storage after transaction row is deleted
    if (receiptPathToClean) {
      deleteReceipt(receiptPathToClean).catch(() => {}); // best-effort, non-fatal
    }
    toast.success(localeStore.t('common.success'));
    showDeleteModal.value = false;
    deletingTx.value = null;
    fetchData();
    budgetStore.fetchAlerts();
  } catch (err) {
    toast.error(err.response?.data?.message || err.message || localeStore.t('common.error'));
  } finally {
    deleting.value = false;
  }
}

function openTransfer() {
  transferForm.value = { member_id: '', from_account_id: '', to_account_id: '', amount: '', transaction_date: todayISO(), description: '' };
  transferError.value = '';
  showTransferModal.value = true;
}

async function saveTransfer() {
  if (saving.value) return;
  saving.value = true;
  transferError.value = '';
  try {
    await transactionService.transfer(transferForm.value);
    toast.success(localeStore.t('common.success'));
    showTransferModal.value = false;
    fetchData();
  } catch (err) {
    transferError.value = err.response?.data?.message || err.message || localeStore.t('common.error');
    toast.error(transferError.value);
  } finally {
    saving.value = false;
  }
}

async function sendBudgetAlertWhatsApp(alertData) {
  try {
    const { data: family } = await supabase.from('families').select('whatsapp_group_id').eq('id', authStore.familyId).single();
    if (!family || !family.whatsapp_group_id) {
       console.log('No WhatsApp group ID configured for family. Skipping budget alert.');
       return;
    }

    const memberName = members.value.find(m => m.id === form.value.member_id)?.name || 'Someone';
    const isId = localeStore.currentLocale === 'id';

    const message = isId
      ? `🚨 *PERINGATAN ANGGARAN* 🚨\n*========================*\n\nHalo Keluarga! 👋\n${memberName} baru saja mencatat transaksi yang membuat kategori *${alertData.category}* melebihi anggaran!\n\n💸 *Ditambahkan:* ${alertData.addingFmt}\n📊 *Total Terpakai:* ${alertData.totalFmt}\n⛔ *Batas Bulanan:* ${alertData.limitFmt}\n\n*⚠️ Pemakaian anggaran saat ini mencapai ${alertData.pct}%!*\n\n*------------------------*\nBuka aplikasi FamFin untuk meninjau transaksi ini!`
      : `🚨 *BUDGET ALERT* 🚨\n*========================*\n\nHi Family! 👋\n${memberName} just logged a new transaction that pushed the *${alertData.category}* category over budget!\n\n💸 *Added:* ${alertData.addingFmt}\n📊 *Total Spent:* ${alertData.totalFmt}\n⛔ *Monthly Limit:* ${alertData.limitFmt}\n\n*⚠️ You are currently at ${alertData.pct}% of this budget!*\n\n*------------------------*\nOpen the FamFin app to review this transaction!`;

    toast.info(isId ? 'Mengirim peringatan anggaran ke antrean WhatsApp Hermes...' : 'Queueing Budget Alert via Hermes WhatsApp...');

    await whatsappService.queueMessage({
      eventType: 'budget_alert',
      groupId: family.whatsapp_group_id,
      message
    });

    toast.success(isId ? 'Peringatan anggaran masuk antrean WhatsApp Hermes! 🚀' : 'Budget Alert queued for Hermes WhatsApp! 🚀');
  } catch (err) {
    console.error('WhatsApp Budget Alert Error:', err);
    toast.error(`WhatsApp Alert Error: ${err.message}`);
  }
}


const { startTour, startAutoTour } = useTour('transactions');
const handleTxTour = () => startTour(transactionsTourSteps);

function handleTxEscape(e) {
  if (e.key === 'Escape' && showReceiptLightbox.value) {
    showReceiptLightbox.value = false;
  }
}

onMounted(async () => {
  window.addEventListener('keydown', handleTxEscape);
  const [, memRes, accRes, catRes] = await Promise.all([
    fetchData(),
    memberService.list().catch(() => ({ data: { data: [] } })),
    accountService.list().catch(() => ({ data: { data: [] } })),
    categoryService.list().catch(() => ({ data: { data: [] } })),
  ]);
  members.value = memRes.data.data || [];
  accounts.value = accRes.data.data || [];
  categories.value = catRes.data.data || [];
  startAutoTour(transactionsTourSteps);
  window.addEventListener('start-transactions-tour', handleTxTour);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleTxEscape);
  window.removeEventListener('start-transactions-tour', handleTxTour);
});
</script>
