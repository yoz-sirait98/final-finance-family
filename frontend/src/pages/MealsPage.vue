<template>
  <div class="meals-page-container">
    <!-- Hero Header -->
    <div class="meals-hero mb-4 p-4">
      <div class="row align-items-center g-3">
        <div class="col-12 col-lg-7">
          <div v-if="pantryStore.expiringCount > 0" class="mb-2">
            <span class="badge rounded-pill bg-warning-subtle text-warning-emphasis px-3 py-1">
              <i class="bi bi-exclamation-circle-fill me-1" aria-hidden="true"></i> {{ pantryStore.expiringCount }} {{ isId ? 'perlu segera dimasak' : 'expiring soon' }}
            </span>
          </div>
          <h1 class="h2 fw-bold mb-2">
            {{ isId ? 'Menu & Stok Dapur Keluarga' : 'Family Meals & Pantry Ledger' }}
          </h1>
          <p class="text-muted mb-0">
            {{ isId ? 'Rencanakan menu harian, pantau stok kulkas, dan susun ide resep dari bahan yang ada.' : 'Plan daily menus, track kitchen stock, and turn available ingredients into meals.' }}
          </p>
        </div>

        <div class="col-12 col-lg-5 text-lg-end d-flex flex-wrap gap-2 justify-content-lg-end">
          <button
            type="button"
            class="btn btn-outline-primary d-flex align-items-center gap-2 px-3 py-2 fw-semibold"
            @click="openAiRecipeModal"
          >
            <i class="bi bi-egg-fried" aria-hidden="true"></i>
            <span>{{ isId ? 'Masak dari Kulkas' : 'Pantry Recipe Ideas' }}</span>
          </button>
          <button
            type="button"
            class="btn btn-primary d-flex align-items-center gap-2 px-3 py-2 fw-semibold"
            @click="openPantryModal()"
          >
            <i class="bi bi-plus-lg" aria-hidden="true"></i>
            <span>{{ isId ? 'Bahan Dapur' : 'Add Item' }}</span>
          </button>
          <button
            type="button"
            class="btn btn-outline-secondary d-flex align-items-center gap-2 px-3 py-2 fw-semibold"
            @click="openMealPlanModal()"
          >
            <i class="bi bi-calendar-plus" aria-hidden="true"></i>
            <span>{{ isId ? 'Jadwalkan Menu' : 'Plan Meal' }}</span>
          </button>
        </div>
      </div>

      <!-- Quick Metrics Counters -->
      <div class="row g-2 mt-3 pt-3 border-top">
        <div class="col-6 col-md-3">
          <button
            type="button"
            class="metric-card p-2 d-flex align-items-center gap-2 text-start w-100"
            @click="activeTab = 'pantry'; pantryStore.setLocationFilter('fridge')"
          >
            <span class="metric-icon fridge" aria-hidden="true"><i class="bi bi-snow2"></i></span>
            <span>
              <span class="fw-bold fs-5 mb-0 leading-tight d-inline-block tabular-nums font-display ledger-total">{{ pantryStore.fridgeCount }}</span>
              <span class="text-muted xsmall d-block">{{ isId ? 'Kulkas' : 'Fridge' }}</span>
            </span>
          </button>
        </div>
        <div class="col-6 col-md-3">
          <button
            type="button"
            class="metric-card p-2 d-flex align-items-center gap-2 text-start w-100"
            @click="activeTab = 'pantry'; pantryStore.setLocationFilter('freezer')"
          >
            <span class="metric-icon freezer" aria-hidden="true"><i class="bi bi-badge-vr-fill"></i></span>
            <span>
              <span class="fw-bold fs-5 mb-0 leading-tight d-block tabular-nums">{{ pantryStore.freezerCount }}</span>
              <span class="text-muted xsmall d-block">{{ isId ? 'Freezer' : 'Freezer' }}</span>
            </span>
          </button>
        </div>
        <div class="col-6 col-md-3">
          <button
            type="button"
            class="metric-card p-2 d-flex align-items-center gap-2 text-start w-100"
            @click="activeTab = 'pantry'; pantryStore.setLocationFilter('pantry')"
          >
            <span class="metric-icon pantry" aria-hidden="true"><i class="bi bi-box-seam-fill"></i></span>
            <span>
              <span class="fw-bold fs-5 mb-0 leading-tight d-block tabular-nums">{{ pantryStore.pantryCount }}</span>
              <span class="text-muted xsmall d-block">{{ isId ? 'Lemari Kering' : 'Pantry' }}</span>
            </span>
          </button>
        </div>
        <div class="col-6 col-md-3">
          <button
            type="button"
            class="metric-card p-2 d-flex align-items-center gap-2 text-start w-100"
            :class="{ 'border-warning bg-warning-subtle': pantryStore.expiringCount > 0 }"
            @click="openAiRecipeModal"
          >
            <span class="metric-icon expiring" aria-hidden="true"><i class="bi bi-alarm-fill"></i></span>
            <span>
              <span class="fw-bold fs-5 mb-0 leading-tight d-block tabular-nums">{{ pantryStore.expiringCount }}</span>
              <span class="text-muted xsmall d-block">{{ isId ? 'Dekat Kedaluwarsa' : 'Expiring Soon' }}</span>
            </span>
          </button>
        </div>
      </div>
    </div>

    <!-- Error State -->
    <div v-if="loadError" class="state-block mb-4" role="alert">
      <i class="bi bi-exclamation-triangle fs-3 text-danger d-block mb-2" aria-hidden="true"></i>
      <p class="fw-semibold mb-1">{{ isId ? 'Gagal memuat data menu dan dapur' : 'Could not load meals and pantry data' }}</p>
      <p class="text-muted small mb-3">{{ loadError }}</p>
      <button type="button" class="btn btn-outline-primary btn-sm" @click="loadAllMealsData">
        {{ isId ? 'Coba Muat Ulang' : 'Retry Loading' }}
      </button>
    </div>

    <!-- Expiring Soon Notice Ribbon (if any) -->
    <div
      v-if="pantryStore.expiringSoonItems.length > 0"
      class="alert alert-warning p-3 mb-4 d-flex flex-wrap align-items-center justify-content-between gap-3 expiring-ribbon"
      role="status"
    >
      <div class="d-flex align-items-center gap-3">
        <div class="ribbon-icon" aria-hidden="true">
          <i class="bi bi-exclamation-triangle-fill fs-4 text-warning"></i>
        </div>
        <div>
          <h2 class="h6 fw-bold mb-1">
            {{ isId ? 'Perhatian: Ada Bahan Makanan yang Segera Kedaluwarsa' : 'Attention: Ingredients Expiring Soon' }}
          </h2>
          <div class="d-flex flex-wrap gap-1 align-items-center">
            <span
              v-for="expItem in pantryStore.expiringSoonItems.slice(0, 4)"
              :key="expItem.id"
              class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle"
            >
              {{ expItem.name }} ({{ expItem.quantity }} {{ expItem.unit }}) - {{ formatExpiryText(expItem.expiration_date) }}
            </span>
            <span v-if="pantryStore.expiringSoonItems.length > 4" class="badge bg-secondary-subtle text-muted">
              +{{ pantryStore.expiringSoonItems.length - 4 }} {{ isId ? 'lainnya' : 'more' }}
            </span>
          </div>
        </div>
      </div>

      <button
        type="button"
        class="btn btn-sm btn-primary px-3 py-2 fw-semibold d-flex align-items-center gap-2"
        @click="openAiRecipeModal"
      >
        <i class="bi bi-egg-fried" aria-hidden="true"></i>
        <span>{{ isId ? 'Racik Menu Dari Bahan Ini' : 'Cook With These' }}</span>
      </button>
    </div>

    <!-- Navigation Tabs -->
    <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
      <ul class="nav nav-pills custom-nav-pills p-1 rounded-pill bg-body-tertiary border" role="tablist" aria-label="Meals sections">
        <li class="nav-item" role="presentation">
          <button
            type="button"
            role="tab"
            class="nav-link rounded-pill px-4 py-2 fw-semibold"
            :class="{ active: activeTab === 'planner' }"
            :aria-selected="activeTab === 'planner'"
            @click="activeTab = 'planner'"
          >
            <i class="bi bi-calendar3 me-1" aria-hidden="true"></i>
            {{ isId ? 'Jadwal Menu Mingguan' : 'Weekly Meal Plan' }}
          </button>
        </li>
        <li class="nav-item" role="presentation">
          <button
            type="button"
            role="tab"
            class="nav-link rounded-pill px-4 py-2 fw-semibold"
            :class="{ active: activeTab === 'pantry' }"
            :aria-selected="activeTab === 'pantry'"
            @click="activeTab = 'pantry'"
          >
            <i class="bi bi-box-seam me-1" aria-hidden="true"></i>
            {{ isId ? 'Stok Bahan Dapur' : 'Pantry & Fridge' }}
            <span class="badge rounded-pill bg-primary ms-1 tabular-nums">{{ pantryStore.totalCount }}</span>
          </button>
        </li>
        <li class="nav-item" role="presentation">
          <button
            type="button"
            role="tab"
            class="nav-link rounded-pill px-4 py-2 fw-semibold"
            :class="{ active: activeTab === 'recipes' }"
            :aria-selected="activeTab === 'recipes'"
            @click="activeTab = 'recipes'"
          >
            <i class="bi bi-journal-bookmark me-1" aria-hidden="true"></i>
            {{ isId ? 'Buku Resep' : 'Recipe Box' }}
            <span class="badge rounded-pill bg-secondary ms-1 tabular-nums">{{ recipes.length }}</span>
          </button>
        </li>
      </ul>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 1: WEEKLY MEAL PLANNER -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'planner'" class="tab-pane-fade" role="tabpanel">
      <!-- Week Navigation Toolbar -->
      <div class="planner-toolbar p-3 mb-3 d-flex flex-wrap align-items-center justify-content-between gap-3">
        <div class="d-flex align-items-center gap-2">
          <button
            type="button"
            class="btn btn-outline-secondary btn-sm rounded-circle nav-circle-btn"
            @click="prevWeek"
            :aria-label="isId ? 'Minggu lalu' : 'Previous week'"
          >
            <i class="bi bi-chevron-left" aria-hidden="true"></i>
          </button>
          <div class="text-center px-2">
            <h2 class="h6 fw-bold mb-0 text-nowrap tabular-nums">
              {{ formatWeekRange(mealPlanStore.startDateStr, mealPlanStore.endDateStr) }}
            </h2>
            <span class="text-muted xsmall">
              {{ isCurrentWeek ? (isId ? 'Minggu Berjalan' : 'Current Week') : '' }}
            </span>
          </div>
          <button
            type="button"
            class="btn btn-outline-secondary btn-sm rounded-circle nav-circle-btn"
            @click="nextWeek"
            :aria-label="isId ? 'Minggu depan' : 'Next week'"
          >
            <i class="bi bi-chevron-right" aria-hidden="true"></i>
          </button>
          <button
            v-if="!isCurrentWeek"
            type="button"
            class="btn btn-sm btn-outline-primary ms-2 rounded-pill px-3"
            @click="goToCurrentWeek"
          >
            {{ isId ? 'Minggu Ini' : 'Today' }}
          </button>
        </div>

        <div class="d-flex align-items-center gap-2 flex-wrap">
          <button
            type="button"
            class="btn btn-sm btn-outline-secondary rounded-pill px-3"
            @click="copyWeekNext"
          >
            <i class="bi bi-clipboard-plus me-1" aria-hidden="true"></i>
            {{ isId ? 'Salin ke Minggu Depan' : 'Copy to Next Week' }}
          </button>
        </div>
      </div>

      <!-- Mobile Day Selector Strip (Visible on mobile only) -->
      <div class="mobile-day-strip d-md-none mb-3">
        <div class="d-flex align-items-center gap-1 overflow-x-auto pb-1 no-scrollbar" role="group" aria-label="Filter day on mobile">
          <button
            type="button"
            class="btn btn-sm mobile-day-btn"
            :class="{ active: selectedMobileDay === 'today' }"
            :aria-pressed="selectedMobileDay === 'today'"
            @click="selectedMobileDay = 'today'"
          >
            {{ isId ? 'Hari Ini' : 'Today' }}
          </button>
          <button
            type="button"
            class="btn btn-sm mobile-day-btn"
            :class="{ active: selectedMobileDay === 'all' }"
            :aria-pressed="selectedMobileDay === 'all'"
            @click="selectedMobileDay = 'all'"
          >
            {{ isId ? 'Semua Hari' : 'All Days' }}
          </button>
          <button
            v-for="d in mealPlanStore.weekDaysMatrix"
            :key="d.dateStr"
            type="button"
            class="btn btn-sm mobile-day-btn"
            :class="{
              active: selectedMobileDay === d.dateStr,
              'border-primary': d.isToday
            }"
            :aria-pressed="selectedMobileDay === d.dateStr"
            @click="selectedMobileDay = d.dateStr"
          >
            <span>{{ isId ? d.dayNameId.slice(0, 3) : d.dayNameEn.slice(0, 3) }}</span>
            <span class="day-badge-num ms-1 tabular-nums">{{ d.dayNumber }}</span>
            <span v-if="d.totalMeals > 0" class="badge rounded-pill bg-primary ms-1 tabular-nums" style="font-size: 0.65rem;">
              {{ d.totalMeals }}
            </span>
          </button>
        </div>
      </div>

      <!-- Planner Loading State -->
      <div v-if="mealPlanStore.loading && mealPlanStore.mealPlans.length === 0" class="state-block mb-3" role="status">
        <div class="spinner-border spinner-border-sm text-primary mb-2" aria-hidden="true"></div>
        <p class="text-muted small mb-0">{{ isId ? 'Memuat jadwal makan mingguan...' : 'Loading weekly meal schedule...' }}</p>
      </div>

      <!-- 7-Day Matrix Grid -->
      <div v-else class="week-matrix-grid">
        <div
          v-for="day in displayedDays"
          :key="day.dateStr"
          class="day-column p-3"
          :class="{ 'is-today': day.isToday }"
        >
          <!-- Day Header -->
          <div class="day-header d-flex justify-content-between align-items-center pb-2 mb-2 border-bottom">
            <div>
              <span class="day-name fw-bold" :class="{ 'text-primary': day.isToday }">
                {{ isId ? day.dayNameId : day.dayNameEn }}
              </span>
              <div class="day-date small text-muted tabular-nums">
                {{ day.dayNumber }} {{ day.monthName }}
              </div>
            </div>
            <div class="d-flex align-items-center gap-1">
              <span v-if="day.isToday" class="badge bg-primary rounded-pill xsmall px-2 py-1">
                {{ isId ? 'Hari ini' : 'Today' }}
              </span>
              <span v-else class="badge bg-secondary-subtle text-muted rounded-pill xsmall tabular-nums">
                {{ day.totalMeals }}
              </span>
            </div>
          </div>

          <!-- 4 Meal Slots -->
          <div class="slots-container d-flex flex-column gap-2">
            <!-- Sarapan / Breakfast -->
            <div class="slot-section">
              <div class="slot-label d-flex justify-content-between align-items-center mb-1">
                <span class="xsmall fw-semibold text-muted">
                  <i class="bi bi-cup-hot text-warning me-1" aria-hidden="true"></i>
                  {{ isId ? 'Sarapan' : 'Breakfast' }}
                </span>
                <button
                  type="button"
                  class="btn btn-link btn-sm p-1 text-decoration-none add-dish-btn"
                  @click="openMealPlanModal(null, day.dateStr, 'breakfast')"
                  :aria-label="(isId ? 'Tambah sarapan untuk ' : 'Add breakfast for ') + (isId ? day.dayNameId : day.dayNameEn)"
                >
                  <i class="bi bi-plus-circle" aria-hidden="true"></i>
                </button>
              </div>
              <div class="meals-slot-list d-flex flex-column gap-1">
                <div
                  v-for="meal in day.meals.breakfast"
                  :key="meal.id"
                  class="meal-card p-2 border"
                  :class="{ 'completed-meal': meal.is_completed }"
                >
                  <div class="d-flex align-items-start justify-content-between gap-1">
                    <div class="d-flex align-items-start gap-2 min-w-0 flex-grow-1">
                      <input
                        :id="'meal-chk-' + meal.id"
                        class="form-check-input mt-1 flex-shrink-0"
                        type="checkbox"
                        :checked="meal.is_completed"
                        :aria-label="(meal.is_completed ? (isId ? 'Tandai belum dimasak: ' : 'Mark incomplete: ') : (isId ? 'Tandai selesai: ' : 'Mark completed: ')) + meal.recipe_title"
                        @change="toggleMealCompleted(meal)"
                      />
                      <button
                        type="button"
                        class="meal-title-btn fw-semibold small text-start"
                        @click="openMealPlanModal(meal)"
                      >
                        {{ meal.recipe_title }}
                      </button>
                    </div>
                    <button
                      class="btn btn-link btn-xs p-1 text-muted flex-shrink-0"
                      type="button"
                      :aria-label="(isId ? 'Hapus menu ' : 'Remove meal ') + meal.recipe_title"
                      @click="confirmDeleteMeal(meal)"
                    >
                      <i class="bi bi-x" aria-hidden="true"></i>
                    </button>
                  </div>
                  <div class="d-flex align-items-center justify-content-between mt-1 pt-1 border-top">
                    <span v-if="meal.assigned_member" class="cook-badge xsmall text-truncate" style="max-width: 110px;">
                      <i class="bi bi-person-fill me-1 text-primary" aria-hidden="true"></i>{{ meal.assigned_member.name }}
                    </span>
                    <span v-else class="text-muted xsmall">{{ isId ? 'Belum diatur' : 'Unassigned' }}</span>
                    <button
                      v-if="meal.ingredients && meal.ingredients.length > 0"
                      type="button"
                      class="btn btn-link btn-xs p-1 text-warning text-decoration-none"
                      @click="exportMealToShopping(meal)"
                      :aria-label="(isId ? 'Kirim bahan ke belanja untuk ' : 'Export ingredients for ') + meal.recipe_title"
                    >
                      <i class="bi bi-cart-plus" aria-hidden="true"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Makan Siang / Lunch -->
            <div class="slot-section">
              <div class="slot-label d-flex justify-content-between align-items-center mb-1">
                <span class="xsmall fw-semibold text-muted">
                  <i class="bi bi-sun text-success me-1" aria-hidden="true"></i>
                  {{ isId ? 'Siang' : 'Lunch' }}
                </span>
                <button
                  type="button"
                  class="btn btn-link btn-sm p-1 text-decoration-none add-dish-btn"
                  @click="openMealPlanModal(null, day.dateStr, 'lunch')"
                  :aria-label="(isId ? 'Tambah makan siang untuk ' : 'Add lunch for ') + (isId ? day.dayNameId : day.dayNameEn)"
                >
                  <i class="bi bi-plus-circle" aria-hidden="true"></i>
                </button>
              </div>
              <div class="meals-slot-list d-flex flex-column gap-1">
                <div
                  v-for="meal in day.meals.lunch"
                  :key="meal.id"
                  class="meal-card p-2 border"
                  :class="{ 'completed-meal': meal.is_completed }"
                >
                  <div class="d-flex align-items-start justify-content-between gap-1">
                    <div class="d-flex align-items-start gap-2 min-w-0 flex-grow-1">
                      <input
                        :id="'meal-chk-' + meal.id"
                        class="form-check-input mt-1 flex-shrink-0"
                        type="checkbox"
                        :checked="meal.is_completed"
                        :aria-label="(meal.is_completed ? (isId ? 'Tandai belum dimasak: ' : 'Mark incomplete: ') : (isId ? 'Tandai selesai: ' : 'Mark completed: ')) + meal.recipe_title"
                        @change="toggleMealCompleted(meal)"
                      />
                      <button
                        type="button"
                        class="meal-title-btn fw-semibold small text-start"
                        @click="openMealPlanModal(meal)"
                      >
                        {{ meal.recipe_title }}
                      </button>
                    </div>
                    <button
                      class="btn btn-link btn-xs p-1 text-muted flex-shrink-0"
                      type="button"
                      :aria-label="(isId ? 'Hapus menu ' : 'Remove meal ') + meal.recipe_title"
                      @click="confirmDeleteMeal(meal)"
                    >
                      <i class="bi bi-x" aria-hidden="true"></i>
                    </button>
                  </div>
                  <div class="d-flex align-items-center justify-content-between mt-1 pt-1 border-top">
                    <span v-if="meal.assigned_member" class="cook-badge xsmall text-truncate" style="max-width: 110px;">
                      <i class="bi bi-person-fill me-1 text-primary" aria-hidden="true"></i>{{ meal.assigned_member.name }}
                    </span>
                    <span v-else class="text-muted xsmall">{{ isId ? 'Belum diatur' : 'Unassigned' }}</span>
                    <button
                      v-if="meal.ingredients && meal.ingredients.length > 0"
                      type="button"
                      class="btn btn-link btn-xs p-1 text-warning text-decoration-none"
                      @click="exportMealToShopping(meal)"
                      :aria-label="(isId ? 'Kirim bahan ke belanja untuk ' : 'Export ingredients for ') + meal.recipe_title"
                    >
                      <i class="bi bi-cart-plus" aria-hidden="true"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Makan Malam / Dinner -->
            <div class="slot-section">
              <div class="slot-label d-flex justify-content-between align-items-center mb-1">
                <span class="xsmall fw-semibold text-muted">
                  <i class="bi bi-moon-stars text-primary me-1" aria-hidden="true"></i>
                  {{ isId ? 'Malam' : 'Dinner' }}
                </span>
                <button
                  type="button"
                  class="btn btn-link btn-sm p-1 text-decoration-none add-dish-btn"
                  @click="openMealPlanModal(null, day.dateStr, 'dinner')"
                  :aria-label="(isId ? 'Tambah makan malam untuk ' : 'Add dinner for ') + (isId ? day.dayNameId : day.dayNameEn)"
                >
                  <i class="bi bi-plus-circle" aria-hidden="true"></i>
                </button>
              </div>
              <div class="meals-slot-list d-flex flex-column gap-1">
                <div
                  v-for="meal in day.meals.dinner"
                  :key="meal.id"
                  class="meal-card p-2 border"
                  :class="{ 'completed-meal': meal.is_completed }"
                >
                  <div class="d-flex align-items-start justify-content-between gap-1">
                    <div class="d-flex align-items-start gap-2 min-w-0 flex-grow-1">
                      <input
                        :id="'meal-chk-' + meal.id"
                        class="form-check-input mt-1 flex-shrink-0"
                        type="checkbox"
                        :checked="meal.is_completed"
                        :aria-label="(meal.is_completed ? (isId ? 'Tandai belum dimasak: ' : 'Mark incomplete: ') : (isId ? 'Tandai selesai: ' : 'Mark completed: ')) + meal.recipe_title"
                        @change="toggleMealCompleted(meal)"
                      />
                      <button
                        type="button"
                        class="meal-title-btn fw-semibold small text-start"
                        @click="openMealPlanModal(meal)"
                      >
                        {{ meal.recipe_title }}
                      </button>
                    </div>
                    <button
                      class="btn btn-link btn-xs p-1 text-muted flex-shrink-0"
                      type="button"
                      :aria-label="(isId ? 'Hapus menu ' : 'Remove meal ') + meal.recipe_title"
                      @click="confirmDeleteMeal(meal)"
                    >
                      <i class="bi bi-x" aria-hidden="true"></i>
                    </button>
                  </div>
                  <div class="d-flex align-items-center justify-content-between mt-1 pt-1 border-top">
                    <span v-if="meal.assigned_member" class="cook-badge xsmall text-truncate" style="max-width: 110px;">
                      <i class="bi bi-person-fill me-1 text-primary" aria-hidden="true"></i>{{ meal.assigned_member.name }}
                    </span>
                    <span v-else class="text-muted xsmall">{{ isId ? 'Belum diatur' : 'Unassigned' }}</span>
                    <button
                      v-if="meal.ingredients && meal.ingredients.length > 0"
                      type="button"
                      class="btn btn-link btn-xs p-1 text-warning text-decoration-none"
                      @click="exportMealToShopping(meal)"
                      :aria-label="(isId ? 'Kirim bahan ke belanja untuk ' : 'Export ingredients for ') + meal.recipe_title"
                    >
                      <i class="bi bi-cart-plus" aria-hidden="true"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Camilan / Bekal / Snack -->
            <div class="slot-section">
              <div class="slot-label d-flex justify-content-between align-items-center mb-1">
                <span class="xsmall fw-semibold text-muted">
                  <i class="bi bi-egg-fried text-info me-1" aria-hidden="true"></i>
                  {{ isId ? 'Camilan / Bekal' : 'Snack / Lunchbox' }}
                </span>
                <button
                  type="button"
                  class="btn btn-link btn-sm p-1 text-decoration-none add-dish-btn"
                  @click="openMealPlanModal(null, day.dateStr, 'snack')"
                  :aria-label="(isId ? 'Tambah camilan untuk ' : 'Add snack for ') + (isId ? day.dayNameId : day.dayNameEn)"
                >
                  <i class="bi bi-plus-circle" aria-hidden="true"></i>
                </button>
              </div>
              <div class="meals-slot-list d-flex flex-column gap-1">
                <div
                  v-for="meal in day.meals.snack"
                  :key="meal.id"
                  class="meal-card p-2 border"
                  :class="{ 'completed-meal': meal.is_completed }"
                >
                  <div class="d-flex align-items-start justify-content-between gap-1">
                    <div class="d-flex align-items-start gap-2 min-w-0 flex-grow-1">
                      <input
                        :id="'meal-chk-' + meal.id"
                        class="form-check-input mt-1 flex-shrink-0"
                        type="checkbox"
                        :checked="meal.is_completed"
                        :aria-label="(meal.is_completed ? (isId ? 'Tandai belum dimasak: ' : 'Mark incomplete: ') : (isId ? 'Tandai selesai: ' : 'Mark completed: ')) + meal.recipe_title"
                        @change="toggleMealCompleted(meal)"
                      />
                      <button
                        type="button"
                        class="meal-title-btn fw-semibold small text-start"
                        @click="openMealPlanModal(meal)"
                      >
                        {{ meal.recipe_title }}
                      </button>
                    </div>
                    <button
                      class="btn btn-link btn-xs p-1 text-muted flex-shrink-0"
                      type="button"
                      :aria-label="(isId ? 'Hapus menu ' : 'Remove meal ') + meal.recipe_title"
                      @click="confirmDeleteMeal(meal)"
                    >
                      <i class="bi bi-x" aria-hidden="true"></i>
                    </button>
                  </div>
                  <div class="d-flex align-items-center justify-content-between mt-1 pt-1 border-top">
                    <span v-if="meal.assigned_member" class="cook-badge xsmall text-truncate" style="max-width: 110px;">
                      <i class="bi bi-person-fill me-1 text-primary" aria-hidden="true"></i>{{ meal.assigned_member.name }}
                    </span>
                    <span v-else class="text-muted xsmall">{{ isId ? 'Belum diatur' : 'Unassigned' }}</span>
                    <button
                      v-if="meal.ingredients && meal.ingredients.length > 0"
                      type="button"
                      class="btn btn-link btn-xs p-1 text-warning text-decoration-none"
                      @click="exportMealToShopping(meal)"
                      :aria-label="(isId ? 'Kirim bahan ke belanja untuk ' : 'Export ingredients for ') + meal.recipe_title"
                    >
                      <i class="bi bi-cart-plus" aria-hidden="true"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 2: PANTRY & FRIDGE INVENTORY -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'pantry'" class="tab-pane-fade" role="tabpanel">
      <!-- Filter Bar -->
      <div class="pantry-filter-bar p-3 mb-3 d-flex flex-wrap align-items-center justify-content-between gap-3">
        <!-- Zone Switcher Pills -->
        <div class="d-flex flex-wrap gap-2" role="group" aria-label="Filter storage zone">
          <button
            type="button"
            class="btn btn-sm zone-filter-btn"
            :class="{ active: pantryStore.filterLocation === 'all' }"
            :aria-pressed="pantryStore.filterLocation === 'all'"
            @click="pantryStore.setLocationFilter('all')"
          >
            {{ isId ? 'Semua Area' : 'All Zones' }} ({{ pantryStore.totalCount }})
          </button>
          <button
            type="button"
            class="btn btn-sm zone-filter-btn"
            :class="{ active: pantryStore.filterLocation === 'fridge' }"
            :aria-pressed="pantryStore.filterLocation === 'fridge'"
            @click="pantryStore.setLocationFilter('fridge')"
          >
            <i class="bi bi-snow2 me-1" aria-hidden="true"></i>
            {{ isId ? 'Kulkas' : 'Fridge' }} ({{ pantryStore.fridgeCount }})
          </button>
          <button
            type="button"
            class="btn btn-sm zone-filter-btn"
            :class="{ active: pantryStore.filterLocation === 'freezer' }"
            :aria-pressed="pantryStore.filterLocation === 'freezer'"
            @click="pantryStore.setLocationFilter('freezer')"
          >
            <i class="bi bi-badge-vr-fill me-1" aria-hidden="true"></i>
            {{ isId ? 'Freezer' : 'Freezer' }} ({{ pantryStore.freezerCount }})
          </button>
          <button
            type="button"
            class="btn btn-sm zone-filter-btn"
            :class="{ active: pantryStore.filterLocation === 'pantry' }"
            :aria-pressed="pantryStore.filterLocation === 'pantry'"
            @click="pantryStore.setLocationFilter('pantry')"
          >
            <i class="bi bi-box-seam-fill me-1" aria-hidden="true"></i>
            {{ isId ? 'Lemari Kering' : 'Pantry' }} ({{ pantryStore.pantryCount }})
          </button>
        </div>

        <!-- Search & Category -->
        <div class="d-flex align-items-center gap-2 flex-grow-1 flex-md-grow-0" style="min-width: 240px;">
          <label for="pantry-search-input" class="visually-hidden">
            {{ isId ? 'Cari bahan dapur' : 'Search pantry items' }}
          </label>
          <div class="input-group input-group-sm">
            <span class="input-group-text bg-transparent border-end-0">
              <i class="bi bi-search text-muted" aria-hidden="true"></i>
            </span>
            <input
              id="pantry-search-input"
              type="text"
              class="form-control border-start-0"
              :placeholder="isId ? 'Cari bahan dapur...' : 'Search pantry items...'"
              v-model="pantryStore.searchQuery"
            />
          </div>
          <button
            type="button"
            class="btn btn-sm btn-primary text-nowrap d-flex align-items-center gap-1"
            @click="openPantryModal()"
          >
            <i class="bi bi-plus-lg" aria-hidden="true"></i>
            <span>{{ isId ? 'Tambah' : 'Add' }}</span>
          </button>
        </div>
      </div>

      <!-- Inventory Items Grid -->
      <div v-if="pantryStore.loading" class="state-block" role="status">
        <div class="spinner-border text-primary mb-2" aria-hidden="true"></div>
        <p class="text-muted small mb-0">{{ isId ? 'Memuat stok bahan...' : 'Loading pantry items...' }}</p>
      </div>

      <div v-else-if="pantryStore.filteredItems.length === 0" class="empty-state-box text-center py-5 border">
        <div class="empty-icon mb-3" aria-hidden="true">
          <i class="bi bi-basket3 text-muted display-4"></i>
        </div>
        <h2 class="h5 fw-bold">{{ isId ? 'Belum Ada Bahan di Area Ini' : 'No Items in This Zone' }}</h2>
        <p class="text-muted small mb-3">
          {{ isId ? 'Catat stok kulkas atau lemari kering Anda agar lebih mudah merencanakan menu.' : 'Add your kitchen stock to easily plan weekly recipes.' }}
        </p>
        <button type="button" class="btn btn-primary rounded-pill px-4" @click="openPantryModal()">
          <i class="bi bi-plus-lg me-1" aria-hidden="true"></i> {{ isId ? 'Tambah Bahan Pertama' : 'Add First Item' }}
        </button>
      </div>

      <div v-else class="pantry-items-grid">
        <div
          v-for="item in pantryStore.filteredItems"
          :key="item.id"
          class="pantry-card p-3 border position-relative"
          :class="{
            'border-danger-subtle bg-danger-subtle bg-opacity-10': isExpired(item.expiration_date),
            'border-warning-subtle bg-warning-subtle bg-opacity-10': isExpiring(item.expiration_date)
          }"
        >
          <!-- Zone & Category Badges + Expiry -->
          <div class="pantry-card-badges d-flex align-items-center justify-content-between flex-wrap gap-1 mb-2">
            <div class="d-flex align-items-center flex-wrap gap-1 min-w-0">
              <span class="badge rounded-pill zone-tag xsmall" :class="item.location">
                <i class="bi" :class="getLocationIcon(item.location)" aria-hidden="true"></i>
                {{ getLocationName(item.location) }}
              </span>
              <span class="badge rounded-pill bg-body-secondary text-body-secondary xsmall text-capitalize">
                {{ item.category }}
              </span>
            </div>

            <!-- Expiry indicator -->
            <span
              v-if="item.expiration_date"
              class="badge rounded-pill xsmall ms-auto flex-shrink-0 tabular-nums"
              :class="getExpiryBadgeClass(item.expiration_date)"
            >
              <i class="bi bi-clock-history me-1" aria-hidden="true"></i>
              {{ formatExpiryText(item.expiration_date) }}
            </span>
          </div>

          <!-- Item Name & Notes -->
          <h3 class="h6 fw-bold mb-1 item-name">{{ item.name }}</h3>
          <p v-if="item.notes" class="text-muted xsmall mb-2 text-truncate">{{ item.notes }}</p>

          <!-- Stepper & Actions -->
          <div class="d-flex align-items-center justify-content-between mt-3 pt-2 border-top">
            <!-- Stepper -->
            <div class="quantity-stepper d-flex align-items-center gap-2">
              <button
                type="button"
                class="btn btn-sm btn-stepper"
                @click="adjustQty(item, -1)"
                :aria-label="(isId ? 'Kurangi jumlah ' : 'Decrease quantity of ') + item.name"
              >
                <i class="bi bi-dash" aria-hidden="true"></i>
              </button>
              <span class="fw-bold px-1 fs-6 tabular-nums">
                {{ item.quantity }} <span class="text-muted fw-normal xsmall">{{ item.unit || 'pcs' }}</span>
              </span>
              <button
                type="button"
                class="btn btn-sm btn-stepper"
                @click="adjustQty(item, 1)"
                :aria-label="(isId ? 'Tambah jumlah ' : 'Increase quantity of ') + item.name"
              >
                <i class="bi bi-plus" aria-hidden="true"></i>
              </button>
            </div>

            <!-- Actions -->
            <div class="d-flex align-items-center gap-1">
              <button
                type="button"
                class="btn btn-sm btn-outline-secondary btn-icon-round"
                @click="openPantryModal(item)"
                :aria-label="(isId ? 'Ubah bahan ' : 'Edit item ') + item.name"
              >
                <i class="bi bi-pencil" aria-hidden="true"></i>
              </button>
              <button
                type="button"
                class="btn btn-sm btn-outline-danger btn-icon-round"
                @click="confirmDeleteItem(item)"
                :aria-label="(isId ? 'Hapus bahan ' : 'Delete item ') + item.name"
              >
                <i class="bi bi-trash" aria-hidden="true"></i>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ========================================================================= -->
    <!-- TAB 3: RECIPE BOX -->
    <!-- ========================================================================= -->
    <div v-if="activeTab === 'recipes'" class="tab-pane-fade" role="tabpanel">
      <!-- Recipe Toolbar -->
      <div class="pantry-filter-bar p-3 mb-3 d-flex flex-wrap align-items-center justify-content-between gap-3">
        <div class="d-flex align-items-center gap-2 flex-wrap">
          <button
            type="button"
            class="btn btn-sm"
            :class="recipeFilterFav ? 'btn-warning text-dark' : 'btn-outline-secondary'"
            :aria-pressed="recipeFilterFav"
            @click="toggleRecipeFavFilter"
          >
            <i class="bi bi-star-fill me-1" aria-hidden="true"></i>
            {{ isId ? 'Hanya Favorit' : 'Favorites Only' }}
          </button>
        </div>

        <div class="d-flex align-items-center gap-2 flex-grow-1 flex-md-grow-0" style="min-width: 240px;">
          <label for="recipes-search-input" class="visually-hidden">
            {{ isId ? 'Cari resep' : 'Search recipes' }}
          </label>
          <div class="input-group input-group-sm">
            <span class="input-group-text bg-transparent border-end-0">
              <i class="bi bi-search text-muted" aria-hidden="true"></i>
            </span>
            <input
              id="recipes-search-input"
              type="text"
              class="form-control border-start-0"
              :placeholder="isId ? 'Cari resep favorit...' : 'Search recipes...'"
              v-model="recipeSearch"
              @input="loadRecipes"
            />
          </div>
          <button
            type="button"
            class="btn btn-sm btn-primary text-nowrap d-flex align-items-center gap-1"
            @click="openAiRecipeModal"
          >
            <i class="bi bi-egg-fried" aria-hidden="true"></i>
            <span>{{ isId ? 'Ide Resep' : 'Suggest Recipes' }}</span>
          </button>
        </div>
      </div>

      <!-- Recipes Error State -->
      <div v-if="recipesError" class="state-block mb-3" role="alert">
        <i class="bi bi-exclamation-triangle fs-3 text-danger d-block mb-2" aria-hidden="true"></i>
        <p class="fw-semibold mb-1">{{ isId ? 'Gagal memuat daftar resep' : 'Could not load recipes' }}</p>
        <p class="text-muted small mb-3">{{ recipesError }}</p>
        <button type="button" class="btn btn-outline-primary btn-sm" @click="loadRecipes">
          {{ isId ? 'Coba Lagi' : 'Retry' }}
        </button>
      </div>

      <!-- Recipes Grid -->
      <div v-else-if="loadingRecipes" class="state-block" role="status">
        <div class="spinner-border text-primary mb-2" aria-hidden="true"></div>
        <p class="text-muted small mb-0">{{ isId ? 'Memuat buku resep...' : 'Loading recipe box...' }}</p>
      </div>

      <div v-else-if="recipes.length === 0" class="empty-state-box text-center py-5 border">
        <div class="empty-icon mb-3" aria-hidden="true">
          <i class="bi bi-journal-album text-muted display-4"></i>
        </div>
        <h2 class="h5 fw-bold">{{ isId ? 'Belum Ada Resep Tersimpan' : 'No Recipes Saved Yet' }}</h2>
        <p class="text-muted small mb-3">
          {{ isId ? 'Susun ide resep dari stok kulkas dan simpan hidangan favorit keluarga di sini.' : 'Create recipes from your kitchen ingredients and save household favorites here.' }}
        </p>
        <button type="button" class="btn btn-primary rounded-pill px-4" @click="openAiRecipeModal">
          <i class="bi bi-egg-fried me-1" aria-hidden="true"></i> {{ isId ? 'Susun Ide Resep' : 'Suggest Recipes' }}
        </button>
      </div>

      <div v-else class="recipes-grid">
        <div
          v-for="recipe in recipes"
          :key="recipe.id"
          class="recipe-box-card p-3 border d-flex flex-column justify-content-between"
        >
          <div>
            <div class="d-flex justify-content-between align-items-start mb-2">
              <span class="badge rounded-pill bg-primary-subtle text-primary xsmall text-capitalize">
                {{ recipe.category || 'Dinner' }}
              </span>
              <button
                type="button"
                class="btn btn-link btn-sm p-1 text-warning"
                :aria-pressed="!!recipe.is_favorite"
                :aria-label="(recipe.is_favorite ? (isId ? 'Hapus dari favorit: ' : 'Remove favorite: ') : (isId ? 'Tandai favorit: ' : 'Mark favorite: ')) + recipe.name"
                @click="toggleRecipeFav(recipe)"
              >
                <i class="bi" :class="recipe.is_favorite ? 'bi-star-fill' : 'bi-star'" aria-hidden="true"></i>
              </button>
            </div>

            <button
              type="button"
              class="recipe-title-btn fw-bold h6 mb-1 text-start"
              @click="openRecipeDetail(recipe)"
            >
              {{ recipe.name }}
            </button>
            <p class="text-muted small mb-3 text-truncate-2">{{ recipe.description }}</p>

            <div class="d-flex align-items-center gap-3 text-muted xsmall mb-3 tabular-nums">
              <span><i class="bi bi-clock me-1 text-warning" aria-hidden="true"></i>{{ (recipe.prep_time_minutes || 10) + (recipe.cook_time_minutes || 15) }}m</span>
              <span><i class="bi bi-people me-1 text-primary" aria-hidden="true"></i>{{ recipe.servings || 4 }} {{ isId ? 'porsi' : 'servings' }}</span>
              <span><i class="bi bi-fire me-1 text-danger" aria-hidden="true"></i>{{ recipe.difficulty || 'Easy' }}</span>
            </div>
          </div>

          <div class="d-flex align-items-center justify-content-between pt-2 border-top">
            <button
              type="button"
              class="btn btn-sm btn-outline-primary d-flex align-items-center gap-1"
              @click="scheduleRecipeToMealPlan(recipe)"
            >
              <i class="bi bi-calendar-plus" aria-hidden="true"></i>
              <span>{{ isId ? 'Jadwalkan' : 'Schedule' }}</span>
            </button>
            <button
              type="button"
              class="btn btn-sm btn-link text-decoration-none text-primary fw-semibold"
              @click="openRecipeDetail(recipe)"
            >
              {{ isId ? 'Detail Resep' : 'View Recipe' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modals -->
    <PantryItemModal
      :show="showPantryModal"
      :item-data="selectedPantryItem"
      @close="showPantryModal = false"
      @save="handleSavePantryItem"
    />

    <MealPlanModal
      :show="showMealPlanModal"
      :plan-data="selectedMealPlan"
      :default-date="defaultPlanDate"
      :default-slot="defaultPlanSlot"
      @close="showMealPlanModal = false"
      @save="handleSaveMealPlan"
    />

    <AiRecipeModal
      :show="showAiModal"
      :pantry-items="pantryStore.items"
      @close="showAiModal = false"
      @schedule="handleAiSchedule"
      @save-recipe="handleAiSaveRecipe"
      @export-shopping="handleAiExportShopping"
    />

    <RecipeDetailModal
      :show="showRecipeDetailModal"
      :recipe="selectedRecipe"
      @close="showRecipeDetailModal = false"
      @toggle-fav="handleRecipeDetailToggleFav"
      @schedule="handleRecipeDetailSchedule"
      @export-shopping="handleRecipeDetailExportShopping"
    />

    <ExportShoppingModal
      :show="showExportShoppingModal"
      :ingredients="exportIngredientsList"
      @close="showExportShoppingModal = false"
      @success="handleExportSuccess"
    />

    <!-- Delete Confirmation Modal -->
    <div
      v-if="showDeleteModal"
      class="vue-modal-backdrop"
      role="dialog"
      aria-modal="true"
      aria-labelledby="meals-delete-title"
      @mousedown.self="showDeleteModal = false"
    >
      <div class="vue-modal p-4" style="max-width: 400px;">
        <div class="text-center mb-3">
          <div class="delete-icon-circle mx-auto mb-2 bg-danger-subtle text-danger" aria-hidden="true">
            <i class="bi bi-exclamation-triangle-fill fs-3"></i>
          </div>
          <h2 id="meals-delete-title" class="h5 fw-bold">{{ isId ? 'Konfirmasi Hapus' : 'Confirm Delete' }}</h2>
          <p class="text-muted small mb-0">
            {{ isId ? `Apakah Anda yakin ingin menghapus "${itemToDelete?.title}"?` : `Are you sure you want to delete "${itemToDelete?.title}"?` }}
          </p>
        </div>
        <div class="d-flex gap-2 justify-content-center">
          <button
            type="button"
            class="btn btn-outline-secondary px-3"
            data-modal-dismiss
            :disabled="isDeleting"
            @click="showDeleteModal = false"
          >
            {{ isId ? 'Batal' : 'Cancel' }}
          </button>
          <button type="button" class="btn btn-danger px-4" :disabled="isDeleting" @click="executeDelete">
            <span v-if="isDeleting" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
            {{ isId ? 'Hapus' : 'Delete' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useLocaleStore } from '../stores/locale';
import { usePantryStore } from '../stores/pantry';
import { useMealPlanStore } from '../stores/mealPlan';
import { useToastStore } from '../stores/toast';
import { recipeService } from '../services/recipeService';

import PantryItemModal from '../components/meals/PantryItemModal.vue';
import MealPlanModal from '../components/meals/MealPlanModal.vue';
import AiRecipeModal from '../components/meals/AiRecipeModal.vue';
import RecipeDetailModal from '../components/meals/RecipeDetailModal.vue';
import ExportShoppingModal from '../components/meals/ExportShoppingModal.vue';

const localeStore = useLocaleStore();
const pantryStore = usePantryStore();
const mealPlanStore = useMealPlanStore();
const toastStore = useToastStore();

const isId = computed(() => localeStore.currentLocale === 'id');

const activeTab = ref('planner'); // 'planner' | 'pantry' | 'recipes'

// Mobile Day Filter
const selectedMobileDay = ref('today'); // 'today' | 'all' | 'YYYY-MM-DD'
const isMobileScreen = ref(false);

function checkMobileScreen() {
  if (typeof window !== 'undefined') {
    isMobileScreen.value = window.innerWidth <= 768;
  }
}

const displayedDays = computed(() => {
  if (!isMobileScreen.value || selectedMobileDay.value === 'all') {
    return mealPlanStore.weekDaysMatrix;
  }
  if (selectedMobileDay.value === 'today') {
    const todayCol = mealPlanStore.weekDaysMatrix.find((d) => d.isToday);
    return todayCol ? [todayCol] : (mealPlanStore.weekDaysMatrix.length ? [mealPlanStore.weekDaysMatrix[0]] : []);
  }
  const found = mealPlanStore.weekDaysMatrix.find((d) => d.dateStr === selectedMobileDay.value);
  return found ? [found] : mealPlanStore.weekDaysMatrix;
});

// Modals state
const showPantryModal = ref(false);
const selectedPantryItem = ref(null);

const showMealPlanModal = ref(false);
const selectedMealPlan = ref(null);
const defaultPlanDate = ref('');
const defaultPlanSlot = ref('dinner');

const showAiModal = ref(false);

const showRecipeDetailModal = ref(false);
const selectedRecipe = ref(null);

const showExportShoppingModal = ref(false);
const exportIngredientsList = ref([]);

// Delete modal state
const showDeleteModal = ref(false);
const itemToDelete = ref(null); // { type: 'pantry' | 'meal' | 'recipe', id, title }
const isDeleting = ref(false);
const isSavingMeal = ref(false);
const isSavingPantry = ref(false);
const isSavingRecipe = ref(false);

// Recipes & Page State
const recipes = ref([]);
const loadingRecipes = ref(false);
const recipesError = ref('');
const loadError = ref('');
const recipeFilterFav = ref(false);
const recipeSearch = ref('');

async function loadAllMealsData() {
  loadError.value = '';
  try {
    await Promise.all([
      pantryStore.fetchItems(),
      mealPlanStore.fetchCurrentWeek(),
      loadRecipes()
    ]);
  } catch (err) {
    loadError.value = err?.message || 'Failed to load data';
  }
}

onMounted(async () => {
  checkMobileScreen();
  window.addEventListener('resize', checkMobileScreen);
  await loadAllMealsData();
});

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', checkMobileScreen);
  }
});

async function loadRecipes() {
  loadingRecipes.value = true;
  recipesError.value = '';
  try {
    const params = {};
    if (recipeFilterFav.value) params.is_favorite = true;
    if (recipeSearch.value.trim()) params.search = recipeSearch.value.trim();
    const res = await recipeService.list(params);
    recipes.value = res.data?.data || [];
  } catch (err) {
    console.error('Failed to load recipes:', err);
    recipesError.value = err?.message || 'Failed to load recipes';
  } finally {
    loadingRecipes.value = false;
  }
}

// Week navigation
const isCurrentWeek = computed(() => {
  const today = new Date().toISOString().split('T')[0];
  return today >= mealPlanStore.startDateStr && today <= mealPlanStore.endDateStr;
});

function prevWeek() {
  mealPlanStore.prevWeek();
}

function nextWeek() {
  mealPlanStore.nextWeek();
}

function goToCurrentWeek() {
  mealPlanStore.goToCurrentWeek();
}

async function copyWeekNext() {
  try {
    await mealPlanStore.copyWeekToNext();
    toastStore.success(isId.value ? 'Menu berhasil disalin ke minggu depan!' : 'Meal plan copied to next week!');
  } catch (err) {
    toastStore.error(err.message || 'Error copying week');
  }
}

function formatWeekRange(startStr, endStr) {
  if (!startStr || !endStr) return '';
  const s = new Date(startStr);
  const e = new Date(endStr);
  const locale = isId.value ? 'id-ID' : 'en-US';
  return `${s.toLocaleDateString(locale, { day: 'numeric', month: 'short' })} - ${e.toLocaleDateString(locale, { day: 'numeric', month: 'short', year: 'numeric' })}`;
}

// Meal Plan handlers
function openMealPlanModal(meal = null, date = '', slot = 'dinner') {
  selectedMealPlan.value = meal;
  defaultPlanDate.value = date || new Date().toISOString().split('T')[0];
  defaultPlanSlot.value = slot || 'dinner';
  showMealPlanModal.value = true;
}

async function handleSaveMealPlan({ id, data }) {
  if (isSavingMeal.value) return;
  isSavingMeal.value = true;
  try {
    if (id) {
      await mealPlanStore.updateMealPlan(id, data);
      toastStore.success(isId.value ? 'Menu berhasil diperbarui!' : 'Meal updated!');
    } else {
      await mealPlanStore.addMealPlan(data);
      toastStore.success(isId.value ? 'Menu berhasil dijadwalkan!' : 'Meal scheduled!');
    }
    showMealPlanModal.value = false;
  } catch (err) {
    toastStore.error(err.message || 'Error saving meal');
  } finally {
    isSavingMeal.value = false;
  }
}

async function toggleMealCompleted(meal) {
  try {
    await mealPlanStore.toggleCompleted(meal.id, !meal.is_completed);
  } catch (err) {
    toastStore.error('Failed to update meal status');
  }
}

function exportMealToShopping(meal) {
  if (meal.ingredients && meal.ingredients.length > 0) {
    exportIngredientsList.value = meal.ingredients;
    showExportShoppingModal.value = true;
  }
}

function confirmDeleteMeal(meal) {
  itemToDelete.value = {
    type: 'meal',
    id: meal.id,
    title: meal.recipe_title
  };
  showDeleteModal.value = true;
}

// Pantry Handlers
function openPantryModal(item = null) {
  selectedPantryItem.value = item;
  showPantryModal.value = true;
}

async function handleSavePantryItem({ id, data }) {
  if (isSavingPantry.value) return;
  isSavingPantry.value = true;
  try {
    if (id) {
      await pantryStore.updateItem(id, data);
      toastStore.success(isId.value ? 'Bahan dapur diperbarui!' : 'Item updated!');
    } else {
      await pantryStore.addItem(data);
      toastStore.success(isId.value ? 'Bahan dapur berhasil ditambahkan!' : 'Item added!');
    }
    showPantryModal.value = false;
  } catch (err) {
    toastStore.error(err.message || 'Error saving item');
  } finally {
    isSavingPantry.value = false;
  }
}

async function adjustQty(item, delta) {
  try {
    await pantryStore.adjustQuantity(item.id, delta);
  } catch (err) {
    toastStore.error('Failed to update quantity');
  }
}

function confirmDeleteItem(item) {
  itemToDelete.value = {
    type: 'pantry',
    id: item.id,
    title: item.name
  };
  showDeleteModal.value = true;
}

// AI Recipe Modal Handlers
function openAiRecipeModal() {
  showAiModal.value = true;
}

function handleAiSchedule(recipe) {
  showAiModal.value = false;
  selectedMealPlan.value = null;
  defaultPlanDate.value = new Date().toISOString().split('T')[0];
  defaultPlanSlot.value = recipe.category || 'dinner';
  // Pre-fill
  selectedMealPlan.value = {
    recipe_title: recipe.name,
    description: recipe.description + (recipe.tips ? ` | Tips: ${recipe.tips}` : ''),
    meal_type: recipe.category || 'dinner',
    ingredients: recipe.ingredients || []
  };
  showMealPlanModal.value = true;
}

async function handleAiSaveRecipe(recipe) {
  if (isSavingRecipe.value) return;
  isSavingRecipe.value = true;
  try {
    const payload = {
      name: recipe.name,
      title: recipe.name,
      description: recipe.description || '',
      category: recipe.category || 'dinner',
      prep_time_minutes: recipe.prep_time_minutes || 15,
      cook_time_minutes: recipe.cook_time_minutes || 20,
      servings: recipe.servings || 4,
      difficulty: recipe.difficulty || 'easy',
      ingredients: recipe.ingredients || [],
      instructions: recipe.instructions || [],
      tips: recipe.tips || '',
      is_favorite: true
    };
    await recipeService.create(payload);
    await loadRecipes();
    toastStore.success(isId.value ? 'Resep berhasil disimpan ke Buku Resep!' : 'Recipe saved to Recipe Box!');
  } catch (err) {
    toastStore.error(err.message || 'Failed to save recipe');
  } finally {
    isSavingRecipe.value = false;
  }
}

function handleAiExportShopping(ingredients) {
  exportIngredientsList.value = ingredients;
  showExportShoppingModal.value = true;
}

// Recipe Box Handlers
function openRecipeDetail(recipe) {
  selectedRecipe.value = recipe;
  showRecipeDetailModal.value = true;
}

async function toggleRecipeFav(recipe) {
  try {
    recipe.is_favorite = !recipe.is_favorite;
    await recipeService.toggleFavorite(recipe.id, recipe.is_favorite);
  } catch (err) {
    toastStore.error('Failed to update favorite');
  }
}

function toggleRecipeFavFilter() {
  recipeFilterFav.value = !recipeFilterFav.value;
  loadRecipes();
}

function scheduleRecipeToMealPlan(recipe) {
  selectedMealPlan.value = null;
  defaultPlanDate.value = new Date().toISOString().split('T')[0];
  defaultPlanSlot.value = recipe.category || 'dinner';
  selectedMealPlan.value = {
    recipe_title: recipe.name,
    description: recipe.description,
    meal_type: recipe.category || 'dinner',
    ingredients: recipe.ingredients || []
  };
  showMealPlanModal.value = true;
}

function handleRecipeDetailSchedule(recipe) {
  showRecipeDetailModal.value = false;
  scheduleRecipeToMealPlan(recipe);
}

function handleRecipeDetailToggleFav({ id, isFavorite }) {
  recipeService.toggleFavorite(id, isFavorite);
}

function handleRecipeDetailExportShopping(ingredients) {
  exportIngredientsList.value = ingredients;
  showExportShoppingModal.value = true;
}

function handleExportSuccess() {
  // Can trigger refresh if needed
}

// Delete execution
async function executeDelete() {
  if (!itemToDelete.value || isDeleting.value) return;
  isDeleting.value = true;
  try {
    if (itemToDelete.value.type === 'pantry') {
      await pantryStore.deleteItem(itemToDelete.value.id);
      toastStore.success(isId.value ? 'Bahan dapur berhasil dihapus' : 'Item deleted');
    } else if (itemToDelete.value.type === 'meal') {
      await mealPlanStore.deleteMealPlan(itemToDelete.value.id);
      toastStore.success(isId.value ? 'Menu berhasil dihapus' : 'Meal deleted');
    } else if (itemToDelete.value.type === 'recipe') {
      await recipeService.delete(itemToDelete.value.id);
      await loadRecipes();
      toastStore.success(isId.value ? 'Resep berhasil dihapus' : 'Recipe deleted');
    }
    showDeleteModal.value = false;
  } catch (err) {
    toastStore.error(err.message || 'Error deleting item');
  } finally {
    isDeleting.value = false;
  }
}

// Helper formats
function getLocationIcon(loc) {
  switch (loc) {
    case 'fridge': return 'bi-snow2';
    case 'freezer': return 'bi-badge-vr-fill';
    case 'pantry': return 'bi-box-seam-fill';
    default: return 'bi-archive';
  }
}

function getLocationName(loc) {
  if (isId.value) {
    switch (loc) {
      case 'fridge': return 'Kulkas';
      case 'freezer': return 'Freezer';
      case 'pantry': return 'Lemari Kering';
      default: return 'Pantry';
    }
  }
  return loc ? loc.toUpperCase() : 'PANTRY';
}

function getDaysDiff(dateStr) {
  if (!dateStr) return 0;
  const parts = dateStr.split('-').map(Number);
  if (parts.length < 3 || isNaN(parts[0])) return 0;
  const targetDate = new Date(parts[0], parts[1] - 1, parts[2]);
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  return Math.round((targetDate - today) / (1000 * 60 * 60 * 24));
}

function isExpired(dateStr) {
  if (!dateStr) return false;
  return getDaysDiff(dateStr) < 0;
}

function isExpiring(dateStr) {
  if (!dateStr) return false;
  const diff = getDaysDiff(dateStr);
  return diff >= 0 && diff <= 3;
}

function formatExpiryText(dateStr) {
  if (!dateStr) return '';
  const diff = getDaysDiff(dateStr);
  if (diff < 0) return isId.value ? `Kadaluarsa (${Math.abs(diff)}h)` : `Expired (${Math.abs(diff)}d)`;
  if (diff === 0) return isId.value ? 'Hari ini!' : 'Today!';
  if (diff === 1) return isId.value ? 'Besok' : 'Tomorrow';
  return isId.value ? `${diff} hari lagi` : `In ${diff} days`;
}

function getExpiryBadgeClass(dateStr) {
  if (isExpired(dateStr)) return 'bg-danger text-white';
  if (isExpiring(dateStr)) return 'bg-warning text-dark';
  return 'bg-success-subtle text-success';
}
</script>

<style scoped>
.meals-page-container {
  padding-bottom: 50px;
}

.meals-hero {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
}

.metric-card {
  background: var(--surface-2);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  color: var(--ink);
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.metric-card:hover {
  border-color: var(--brand);
}

.metric-icon {
  width: 38px;
  height: 38px;
  border-radius: var(--radius);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.15rem;
  flex-shrink: 0;
}

.metric-icon.fridge,
.metric-icon.freezer {
  background: var(--brand-soft);
  color: var(--brand);
}

.metric-icon.pantry {
  background: var(--warning-soft);
  color: var(--warning-ink);
}

.metric-icon.expiring {
  background: var(--expense-soft);
  color: var(--expense);
}

.expiring-ribbon {
  background: var(--warning-soft);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-lg);
  color: var(--ink);
}

.custom-nav-pills .nav-link {
  color: var(--ink-muted);
  transition: background-color 0.15s ease, color 0.15s ease;
}

.custom-nav-pills .nav-link.active {
  background: var(--brand);
  color: var(--on-brand);
}

.planner-toolbar,
.pantry-filter-bar {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
}

.nav-circle-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 7-Day Matrix Layout */
.week-matrix-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 12px;
}

@media (max-width: 1400px) {
  .week-matrix-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

@media (max-width: 992px) {
  .week-matrix-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 576px) {
  .week-matrix-grid {
    grid-template-columns: 1fr;
  }
}

.day-column {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  min-height: 450px;
}

.day-column.is-today {
  border: 1.5px solid var(--brand);
}

.meal-card {
  background: var(--surface-2);
  border-color: var(--line) !important;
  border-radius: var(--radius);
  transition: border-color 0.15s ease;
}

.meal-card:hover {
  border-color: var(--brand) !important;
}

.completed-meal {
  opacity: 0.65;
}

.meal-title-btn {
  background: transparent;
  border: none;
  padding: 0;
  color: var(--ink);
  line-height: 1.35;
  cursor: pointer;
}

.meal-title-btn:hover {
  color: var(--brand);
  text-decoration: underline;
}

.completed-meal .meal-title-btn {
  text-decoration: line-through;
}

.cook-badge {
  color: var(--ink-muted);
}

.add-dish-btn {
  color: var(--brand);
  font-size: 0.95rem;
}

/* Pantry Inventory Grid */
.pantry-items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(275px, 1fr));
  gap: 16px;
}

.pantry-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  overflow: hidden;
  word-break: break-word;
}

.pantry-card .item-name {
  word-break: break-word;
  overflow-wrap: anywhere;
}

.pantry-card-badges {
  min-height: 24px;
}

.zone-tag {
  font-size: 0.72rem;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.zone-tag.fridge,
.zone-tag.freezer {
  background: var(--brand-soft);
  color: var(--brand);
}

.zone-tag.pantry {
  background: var(--warning-soft);
  color: var(--warning-ink);
}

.btn-stepper {
  width: 36px;
  height: 36px;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--surface-2);
  color: var(--ink);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.btn-stepper:hover {
  background: var(--brand);
  color: var(--on-brand);
  border-color: var(--brand);
}

.btn-icon-round {
  width: 36px;
  height: 36px;
  border-radius: var(--radius);
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.zone-filter-btn {
  border: 1px solid var(--line);
  background: var(--surface-2);
  color: var(--ink-muted);
  border-radius: var(--radius-pill);
  font-weight: 500;
}

.zone-filter-btn.active {
  background: var(--brand);
  color: var(--on-brand);
  border-color: var(--brand);
}

.empty-state-box {
  background: var(--surface);
  border-radius: var(--radius-lg);
}

/* Recipes Grid */
.recipes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.recipe-box-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  min-height: 200px;
}

.recipe-box-card:hover {
  border-color: var(--brand);
}

.recipe-title-btn {
  background: transparent;
  border: none;
  padding: 0;
  color: var(--ink);
  cursor: pointer;
}

.recipe-title-btn:hover {
  color: var(--brand);
  text-decoration: underline;
}

.text-truncate-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.delete-icon-circle {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.xsmall {
  font-size: 0.75rem;
}

/* Mobile Responsiveness */
@media (max-width: 768px) {
  .meals-hero {
    padding: 1rem !important;
  }

  .meals-hero .btn {
    font-size: 0.82rem;
    min-height: 44px;
    padding: 0.45rem 0.75rem !important;
  }

  .custom-nav-pills {
    width: 100%;
    display: flex;
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    border-radius: var(--radius-lg) !important;
    gap: 4px;
    padding: 4px !important;
  }

  .custom-nav-pills::-webkit-scrollbar {
    display: none;
  }

  .custom-nav-pills .nav-item {
    flex-shrink: 0;
  }

  .custom-nav-pills .nav-link {
    padding: 8px 14px !important;
    min-height: 44px;
    font-size: 0.85rem;
    white-space: nowrap;
  }

  .planner-toolbar,
  .pantry-filter-bar {
    padding: 0.75rem !important;
    gap: 0.5rem !important;
  }

  .mobile-day-strip {
    width: 100%;
  }

  .mobile-day-btn {
    white-space: nowrap;
    font-size: 0.8rem;
    min-height: 44px;
    padding: 0.35rem 0.75rem;
    border-radius: var(--radius-pill);
    border: 1px solid var(--line);
    background: var(--surface);
    color: var(--ink-muted);
    flex-shrink: 0;
  }

  .mobile-day-btn.active {
    background: var(--brand);
    color: var(--on-brand);
    border-color: var(--brand);
    font-weight: 600;
  }

  .day-column {
    min-height: auto !important;
    padding: 1rem !important;
  }

  .pantry-items-grid,
  .recipes-grid {
    grid-template-columns: 1fr;
  }

  .btn-stepper,
  .btn-icon-round {
    width: 44px !important;
    height: 44px !important;
  }

  .no-scrollbar {
    scrollbar-width: none;
    -ms-overflow-style: none;
  }

  .no-scrollbar::-webkit-scrollbar {
    display: none;
  }
}
</style>
