<template>
  <div class="settings-page fade-in">
    <div id="tour-settings-header" class="page-header">
      <h4>{{ $t('settings.title') }}</h4>
      <p>{{ $t('settings.subtitle') }}</p>
    </div>
    <div class="row g-4">
      <div class="col-lg-6">
        <!-- Profile info -->
        <div id="tour-settings-profile" class="stat-card mb-4">
          <h6 class="fw-semibold mb-3"><i class="bi bi-person me-2" aria-hidden="true"></i>{{ $t('settings.profile') }}</h6>
          <div v-if="authStore.user">
            <div class="mb-2"><strong>{{ $t('common.name') }}:</strong> {{ authStore.userName }}</div>
            <div class="mb-0"><strong>{{ $t('auth.login.email') }}:</strong> {{ authStore.session?.user?.email }}</div>
          </div>
        </div>

        <!-- Language & Theme Preference -->
        <div id="tour-settings-language" class="stat-card mb-4">
          <h6 class="fw-semibold mb-3"><i class="bi bi-sliders me-2" aria-hidden="true"></i>{{ $t('settings.languagePref') }}</h6>
          <div class="mb-3">
            <label class="form-label" for="settingsLanguageSelect">{{ $t('settings.selectLanguage') }}</label>
            <select
              id="settingsLanguageSelect"
              :value="localeStore.currentLocale"
              class="form-select"
              @change="localeStore.setLocale($event.target.value)"
            >
              <option value="en">English</option>
              <option value="id">Bahasa Indonesia</option>
            </select>
          </div>
          <div>
            <span class="form-label d-block">{{ localeStore.currentLocale === 'id' ? 'Tema Tampilan' : 'Appearance Theme' }}</span>
            <div class="btn-group" role="group" aria-label="Appearance theme">
              <button
                type="button"
                class="btn btn-sm"
                :class="themeStore.currentTheme === 'light' ? 'btn-primary' : 'btn-outline-secondary'"
                @click="setTheme('light')"
              >
                <i class="bi bi-sun me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Terang' : 'Light' }}
              </button>
              <button
                type="button"
                class="btn btn-sm"
                :class="themeStore.currentTheme === 'dark' ? 'btn-primary' : 'btn-outline-secondary'"
                @click="setTheme('dark')"
              >
                <i class="bi bi-moon me-1" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Gelap' : 'Dark' }}
              </button>
            </div>
          </div>
        </div>

        <!-- PWA Push Notifications -->
        <div id="tour-settings-pwa" class="stat-card mb-4">
          <h6 class="fw-semibold mb-3"><i class="bi bi-bell me-2 text-primary" aria-hidden="true"></i>{{ localeStore.currentLocale === 'id' ? 'Notifikasi PWA Push' : 'PWA Push Notifications' }}</h6>
          <div class="d-flex align-items-center justify-content-between gap-2">
            <div>
              <div class="fw-semibold small">{{ localeStore.currentLocale === 'id' ? 'Status Notifikasi Browser' : 'Browser Push Status' }}</div>
              <div class="text-muted small">
                {{ localeStore.currentLocale === 'id' ? 'Bahasa notifikasi menyesuaikan pilihan bahasa aplikasi (' + localeStore.currentLocale.toUpperCase() + ').' : 'Push notifications match your selected app language (' + localeStore.currentLocale.toUpperCase() + ').' }}
              </div>
            </div>
            <PushNotificationToggle />
          </div>
        </div>

        <!-- AI Configuration -->
        <div id="tour-settings-ai" class="stat-card">
          <div class="d-flex align-items-center justify-content-between mb-3 flex-wrap gap-2">
            <h6 class="fw-semibold mb-0"><i class="bi bi-cpu me-2 text-primary" aria-hidden="true"></i>{{ $t('settings.aiConfig') || 'Advisor & OCR Models' }}</h6>
            <span class="badge bg-primary-subtle text-primary border border-primary-subtle px-2 py-1">
              {{ activeProviderBadge }}
            </span>
          </div>

          <!-- Active AI Coach Selector -->
          <div class="mb-4 p-3 rounded bg-light border">
            <label class="form-label fw-semibold small mb-2" for="settingsActiveModelSelect">
              <i class="bi bi-chat-square-text me-1 text-primary" aria-hidden="true"></i>{{ $t('settings.activeAiModel') || 'Default Advisor Model' }}
            </label>
            <select id="settingsActiveModelSelect" v-model="activeModelConfig" class="form-select form-select-sm" @change="saveActiveModel">
              <optgroup label="Google Gemini">
                <option value="gemini:gemini-flash-lite-latest">Gemini 2.5 Flash Lite (Text & Vision OCR)</option>
              </optgroup>
              <optgroup label="DeepSeek">
                <option value="deepseek:deepseek-chat">DeepSeek V3 (General Chat)</option>
                <option value="deepseek:deepseek-reasoner">DeepSeek R1 (Step-by-step Reasoning)</option>
              </optgroup>
              <optgroup label="Groq">
                <option value="groq:openai/gpt-oss-20b">Groq GPT-OSS 20B</option>
                <option value="groq:qwen/qwen3.6-27b">Groq Qwen 3.6 27B (Reasoning)</option>
              </optgroup>
              <optgroup label="OpenRouter">
                <option value="openrouter:google/gemma-4-31b-it:free">OpenRouter (Gemma 4 31B)</option>
              </optgroup>
            </select>
          </div>

          <!-- Provider Key Inputs -->
          <div class="d-flex flex-column gap-3">
            <!-- 1. DeepSeek -->
            <div class="p-3 rounded border" :class="{ 'border-primary bg-light': activeProvider === 'deepseek' }">
              <div class="d-flex align-items-center justify-content-between mb-1">
                <label class="form-label fw-semibold mb-0 small" for="deepseekKeyInput">
                  <i class="bi bi-key me-1 text-primary" aria-hidden="true"></i>{{ $t('settings.deepseekApiKey') || 'DeepSeek API Key' }}
                </label>
                <span v-if="deepseekApiKey" class="badge bg-success-subtle text-success small">Configured</span>
              </div>
              <div class="input-group input-group-sm mt-1">
                <input
                  id="deepseekKeyInput"
                  v-model="deepseekApiKey"
                  type="password"
                  class="form-control"
                  placeholder="sk-..."
                />
                <button type="button" class="btn btn-primary" :disabled="isSavingDeepSeek" @click="saveDeepSeekKey">
                  <span v-if="isSavingDeepSeek" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
                  {{ isSavingDeepSeek ? ($t('common.loading') || 'Checking...') : ($t('common.save') || 'Save') }}
                </button>
              </div>
              <div class="form-text extra-small text-muted mt-1">
                Create a key at <a href="https://platform.deepseek.com" target="_blank" rel="noopener noreferrer">platform.deepseek.com</a> for DeepSeek V3 and R1.
              </div>
            </div>

            <!-- 2. Groq -->
            <div class="p-3 rounded border" :class="{ 'border-primary bg-light': activeProvider === 'groq' }">
              <div class="d-flex align-items-center justify-content-between mb-1">
                <label class="form-label fw-semibold mb-0 small" for="groqKeyInput">
                  <i class="bi bi-key me-1 text-primary" aria-hidden="true"></i>{{ $t('settings.groqApiKey') || 'Groq API Key' }}
                </label>
                <span v-if="groqApiKey" class="badge bg-success-subtle text-success small">Configured</span>
              </div>
              <div class="input-group input-group-sm mt-1">
                <input
                  id="groqKeyInput"
                  v-model="groqApiKey"
                  type="password"
                  class="form-control"
                  placeholder="gsk_..."
                />
                <button type="button" class="btn btn-primary" :disabled="isSavingGroq" @click="saveGroqKey">
                  <span v-if="isSavingGroq" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
                  {{ isSavingGroq ? ($t('common.loading') || 'Checking...') : ($t('common.save') || 'Save') }}
                </button>
              </div>
              <div class="form-text extra-small text-muted mt-1">
                Free key from <a href="https://console.groq.com" target="_blank" rel="noopener noreferrer">console.groq.com</a>.
              </div>
            </div>

            <!-- 3. Google Gemini -->
            <div class="p-3 rounded border" :class="{ 'border-primary bg-light': activeProvider === 'gemini' }">
              <div class="d-flex align-items-center justify-content-between mb-1">
                <label class="form-label fw-semibold mb-0 small" for="geminiKeyInput">
                  <i class="bi bi-google me-1 text-danger" aria-hidden="true"></i>{{ $t('settings.geminiApiKey') || 'Gemini API Key' }}
                </label>
                <span v-if="geminiApiKey" class="badge bg-success-subtle text-success small">Configured</span>
              </div>
              <div class="input-group input-group-sm mt-1">
                <input
                  id="geminiKeyInput"
                  v-model="geminiApiKey"
                  type="password"
                  class="form-control"
                  placeholder="AIzaSy..."
                />
                <button id="tour-settings-add-btn" type="button" class="btn btn-primary" :disabled="isSavingKey" @click="saveGeminiKey">
                  <span v-if="isSavingKey" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
                  {{ isSavingKey ? ($t('common.loading') || 'Checking...') : ($t('common.save') || 'Save') }}
                </button>
              </div>
              <div class="form-text extra-small text-muted mt-1">
                Key from <a href="https://aistudio.google.com/" target="_blank" rel="noopener noreferrer">Google AI Studio</a>. Used for receipt OCR and Gemini Q&A.
              </div>
            </div>

            <!-- 4. OpenRouter -->
            <div class="p-3 rounded border" :class="{ 'border-primary bg-light': activeProvider === 'openrouter' }">
              <div class="d-flex align-items-center justify-content-between mb-1">
                <label class="form-label fw-semibold mb-0 small" for="openrouterKeyInput">
                  <i class="bi bi-hdd-network me-1 text-primary" aria-hidden="true"></i>{{ $t('settings.openrouterApiKey') || 'OpenRouter API Key' }}
                </label>
                <span v-if="openrouterApiKey" class="badge bg-success-subtle text-success small">Configured</span>
              </div>
              <div class="input-group input-group-sm mt-1">
                <input
                  id="openrouterKeyInput"
                  v-model="openrouterApiKey"
                  type="password"
                  class="form-control"
                  placeholder="sk-or-v1-..."
                />
                <button type="button" class="btn btn-primary" :disabled="isSavingOpenRouter" @click="saveOpenRouterKey">
                  <span v-if="isSavingOpenRouter" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
                  {{ isSavingOpenRouter ? ($t('common.loading') || 'Checking...') : ($t('common.save') || 'Save') }}
                </button>
              </div>
              <div class="form-text extra-small text-muted mt-1">
                Multi-model router at <a href="https://openrouter.ai" target="_blank" rel="noopener noreferrer">openrouter.ai</a>.
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-6">
        <!-- WhatsApp Integration -->
        <div id="tour-settings-whatsapp" class="stat-card mb-4">
          <div class="d-flex align-items-center justify-content-between mb-3 flex-wrap gap-2">
            <h6 class="fw-semibold mb-0"><i class="bi bi-whatsapp me-2 text-success" aria-hidden="true"></i>{{ $t('settings.whatsappTitle') || 'WhatsApp (Hermes Gateway)' }}</h6>
            <span class="badge bg-success-subtle text-success small">
              <i class="bi bi-arrow-left-right me-1" aria-hidden="true"></i>{{ $t('settings.whatsappModeBadge') || '2-Way Outbox' }}
            </span>
          </div>
          <div class="mb-3">
            <label class="form-label" for="whatsappGroupInput">{{ $t('settings.whatsappGroupId') || 'Group ID' }}</label>
            <div class="input-group">
              <input
                id="whatsappGroupInput"
                v-model="whatsappGroupId"
                type="text"
                class="form-control"
                placeholder="120363001234567890@g.us"
              />
              <button type="button" class="btn btn-primary" :disabled="isSavingGroupId" @click="saveWhatsAppGroupId">
                <span v-if="isSavingGroupId" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
                {{ isSavingGroupId ? ($t('common.loading') || 'Saving...') : ($t('common.save') || 'Save') }}
              </button>
            </div>
            <div class="form-text small text-muted mt-2">
              <i class="bi bi-info-circle me-1" aria-hidden="true"></i>{{ $t('settings.whatsappHermesHint') || 'Pair WhatsApp via Hermes Agent (Baileys QR), add your number to the Family Group, ask Hermes "berapa group id ini?", then paste the @g.us ID here.' }}
            </div>
          </div>

          <div class="d-flex align-items-center justify-content-between gap-2 flex-wrap pt-2 border-top">
            <button
              type="button"
              class="btn btn-outline-success btn-sm"
              :disabled="isSendingWaTest || !whatsappGroupId.trim()"
              @click="sendWhatsAppTest"
            >
              <span v-if="isSendingWaTest" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
              <i v-else class="bi bi-send me-1" aria-hidden="true"></i>
              {{ $t('settings.whatsappTestBtn') || 'Send Test via Hermes' }}
            </button>
            <button
              type="button"
              class="btn btn-outline-secondary btn-sm"
              :disabled="isLoadingOutbox"
              @click="loadRecentOutbox"
            >
              <i class="bi bi-arrow-clockwise me-1" aria-hidden="true"></i>
              {{ $t('settings.whatsappRefreshQueue') || 'Refresh Queue' }}
            </button>
          </div>

          <!-- Recent Outbox Queue Status -->
          <div v-if="outboxAvailable && recentOutbox.length > 0" class="mt-3 pt-2 border-top">
            <div class="small fw-semibold text-muted mb-2">
              <i class="bi bi-clock-history me-1" aria-hidden="true"></i>{{ $t('settings.whatsappRecentQueue') || 'Recent Hermes Delivery Queue' }}
            </div>
            <div class="d-flex flex-column gap-1">
              <div
                v-for="row in recentOutbox"
                :key="row.id"
                class="d-flex align-items-center justify-content-between gap-2 px-2 py-1 rounded border small"
              >
                <div class="text-truncate">
                  <span class="fw-semibold">{{ row.event_type }}</span>
                  <span class="text-muted ms-2 extra-small">
                    {{ formatOutboxTime(row.sent_at || row.created_at) }}
                  </span>
                </div>
                <span
                  class="badge"
                  :class="{
                    'bg-success': row.status === 'sent',
                    'bg-warning': row.status === 'pending' || row.status === 'processing',
                    'bg-danger': row.status === 'failed',
                    'bg-secondary': row.status === 'expired'
                  }"
                  :title="row.last_error || ''"
                >
                  {{ row.status }}
                </span>
              </div>
            </div>
          </div>
          <div v-else-if="!outboxAvailable" class="form-text small text-warning mt-2">
            <i class="bi bi-exclamation-triangle me-1" aria-hidden="true"></i>{{ $t('settings.whatsappMigrationPending') || 'Apply migration 000041_whatsapp_outbox_queue.sql in Supabase to activate the Hermes queue.' }}
          </div>
        </div>

        <!-- Google Calendar Integration -->
        <div id="tour-settings-google-calendar" class="stat-card mb-4">
          <div class="d-flex align-items-center justify-content-between mb-2">
            <h6 class="fw-semibold mb-0">
              <i class="bi bi-calendar-event me-2 text-primary" aria-hidden="true"></i>Google Calendar Sync
            </h6>
            <span class="badge" :class="googleStore.isConnected ? 'bg-success' : 'bg-secondary'">
              {{ googleStore.isConnected ? 'Connected' : 'Not Connected' }}
            </span>
          </div>

          <p class="text-muted small mb-3">
            Synchronize family tasks, chores, and events with your Google Calendar account.
          </p>

          <div v-if="!googleStore.isConnected" class="d-flex gap-2 flex-wrap">
            <button type="button" class="btn btn-primary btn-sm" @click="isGoogleModalOpen = true">
              <i class="bi bi-link-45deg me-1" aria-hidden="true"></i>Connect Google Calendar
            </button>
            <button type="button" class="btn btn-outline-secondary btn-sm" @click="handleEnableGoogleMock">
              <i class="bi bi-play-circle me-1" aria-hidden="true"></i>Run Local Sandbox Sync
            </button>
          </div>

          <div v-else class="d-flex flex-column gap-2">
            <div class="d-flex align-items-center justify-content-between p-2 rounded border">
              <div class="d-flex align-items-center gap-2">
                <img v-if="googleStore.account?.picture" :src="googleStore.account.picture" class="rounded-circle" width="28" height="28" alt="Connected Google account" />
                <span class="small fw-semibold">{{ googleStore.account?.name }} ({{ googleStore.account?.email }})</span>
              </div>
              <button type="button" class="btn btn-sm btn-outline-danger" @click="googleStore.disconnect">
                Disconnect
              </button>
            </div>

            <div class="d-flex justify-content-between align-items-center mt-1">
              <button type="button" class="btn btn-outline-primary btn-sm" @click="isGoogleModalOpen = true">
                <i class="bi bi-gear me-1" aria-hidden="true"></i>Calendar Settings
              </button>
              <button type="button" class="btn btn-primary btn-sm" :disabled="googleStore.isSyncing" @click="triggerGoogleSync">
                <i class="bi bi-arrow-repeat me-1" aria-hidden="true"></i>
                Sync Now
              </button>
            </div>
          </div>
        </div>

        <!-- Scheduler Notifications & Sound Settings -->
        <div id="tour-settings-scheduler-alarms" class="stat-card mb-4">
          <div class="d-flex align-items-center justify-content-between mb-2">
            <h6 class="fw-semibold mb-0">
              <i class="bi bi-bell me-2 text-primary" aria-hidden="true"></i>Scheduler Alarms & Sound
            </h6>
            <span
              class="badge"
              :class="schedulerNotifPermission === 'granted' ? 'bg-success' : 'bg-warning'"
            >
              {{ schedulerNotifPermission === 'granted' ? 'Alerts Enabled' : 'Alerts ' + schedulerNotifPermission }}
            </span>
          </div>

          <p class="text-muted small mb-3">
            Manage browser alerts, sound chimes, and reminders for scheduled family tasks and chores.
          </p>

          <div class="d-flex flex-column gap-3">
            <div class="d-flex align-items-center justify-content-between p-2 rounded border">
              <div>
                <span class="small fw-semibold d-block">Browser Alerts</span>
                <span class="extra-small text-muted">Permission: {{ schedulerNotifPermission }}</span>
              </div>
              <div class="d-flex gap-2">
                <button
                  v-if="schedulerNotifPermission !== 'granted'"
                  type="button"
                  class="btn btn-primary btn-sm"
                  @click="handleRequestNotifPermission"
                >
                  Enable Alerts
                </button>
                <button
                  v-else
                  type="button"
                  class="btn btn-outline-secondary btn-sm"
                  @click="handleTestNotif"
                >
                  <i class="bi bi-bell me-1" aria-hidden="true"></i>Test Alert
                </button>
              </div>
            </div>

            <div class="d-flex align-items-center justify-content-between p-2 rounded border">
              <div>
                <label class="small fw-semibold d-block mb-0" for="schedulerSoundSwitch">Alarm Audio Chime</label>
                <span class="extra-small text-muted">Play chime when reminders trigger</span>
              </div>
              <div class="d-flex align-items-center gap-2">
                <button
                  type="button"
                  class="btn btn-sm btn-outline-secondary"
                  title="Test Sound"
                  @click="handleTestAudio"
                >
                  <i class="bi bi-volume-up me-1" aria-hidden="true"></i>Test Sound
                </button>
                <div class="form-check form-switch mb-0">
                  <input
                    id="schedulerSoundSwitch"
                    v-model="isSchedulerSoundEnabled"
                    class="form-check-input"
                    type="checkbox"
                    role="switch"
                    @change="handleSoundToggle"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Change Password -->
        <div id="tour-settings-password" class="stat-card">
          <h6 class="fw-semibold mb-3"><i class="bi bi-lock me-2" aria-hidden="true"></i>{{ $t('settings.changePassword') }}</h6>
          <div v-if="success" class="alert alert-success small" role="status">{{ success }}</div>
          <div v-if="error" class="alert alert-danger small" role="alert">{{ error }}</div>
          <form @submit.prevent="changePassword">
            <div class="mb-3">
              <label class="form-label" for="curPasswordInput">{{ $t('settings.currentPassword') }}</label>
              <input id="curPasswordInput" v-model="form.current_password" type="password" class="form-control" required autocomplete="current-password" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="newPasswordInput">{{ $t('settings.newPassword') }}</label>
              <input id="newPasswordInput" v-model="form.password" type="password" class="form-control" minlength="8" required autocomplete="new-password" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="confirmNewPasswordInput">{{ $t('settings.confirmPassword') }}</label>
              <input id="confirmNewPasswordInput" v-model="form.password_confirmation" type="password" class="form-control" required autocomplete="new-password" />
            </div>
            <button type="submit" class="btn btn-primary" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>
              {{ loading ? $t('settings.updatingPassword') : $t('settings.updatePassword') }}
            </button>
          </form>
        </div>
      </div>
    </div>

    <GoogleCalendarModal :is-open="isGoogleModalOpen" @close="isGoogleModalOpen = false" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useTour } from '../composables/useTour';
import { settingsTourSteps } from '../tours/settingsTour';
import { useAuthStore } from '../stores/auth';
import { useLocaleStore } from '../stores/locale';
import { useThemeStore } from '../stores/theme';
import { useToastStore } from '../stores/toast';
import { authService } from '../services/authService';
import PushNotificationToggle from '../components/PushNotificationToggle.vue';
import GoogleCalendarModal from '../components/scheduler/GoogleCalendarModal.vue';
import { useGoogleCalendarStore } from '../stores/googleCalendar';
import { reminderService } from '../services/scheduler/reminderService';
import { audioService } from '../services/scheduler/audioService';
import { whatsappService } from '../services/whatsappService';
import { supabase } from '../lib/supabase';

const { startAutoTour, startTour } = useTour('settings');
const handleTour = () => startTour(settingsTourSteps);

const authStore = useAuthStore();
const themeStore = useThemeStore();
const googleStore = useGoogleCalendarStore();
const isGoogleModalOpen = ref(false);

function setTheme(target) {
  if (themeStore.currentTheme !== target) {
    themeStore.toggleTheme();
    window.dispatchEvent(new CustomEvent('theme-changed', { detail: themeStore.currentTheme }));
  }
}

const schedulerNotifPermission = ref(reminderService.getNotificationPermission());
const isSchedulerSoundEnabled = ref(audioService.isSoundEnabled());

async function handleRequestNotifPermission() {
  const res = await reminderService.requestNotificationPermission();
  schedulerNotifPermission.value = res;
  if (res === 'granted') {
    reminderService.showNotification('Family Finance Scheduler', {
      body: 'Browser notifications are now enabled.',
    });
  }
}

function handleTestNotif() {
  reminderService.showNotification('Family Finance Scheduler Test', {
    body: 'Browser notifications are working.',
  });
}

function handleTestAudio() {
  audioService.playConfirmSound();
}

function handleSoundToggle() {
  audioService.setSoundEnabled(isSchedulerSoundEnabled.value);
}

function handleEnableGoogleMock() {
  googleStore.connectMock();
  triggerGoogleSync();
}

async function triggerGoogleSync() {
  try {
    await googleStore.sync(authStore.familyId, authStore.user?.id);
  } catch (e) {
    console.warn('Google Calendar sync error:', e);
  }
}

const localeStore = useLocaleStore();
const toast = useToastStore();

const form = ref({ current_password: '', password: '', password_confirmation: '' });
const loading = ref(false);
const success = ref('');
const error = ref('');

const currentProvider = ref(localStorage.getItem('ai_provider') || 'gemini');
const currentModel = ref(localStorage.getItem('ai_model') || 'gemini-flash-lite-latest');
const activeModelConfig = ref(`${currentProvider.value}:${currentModel.value}`);

const activeProvider = computed(() => activeModelConfig.value.split(':')[0] || 'gemini');

const activeProviderBadge = computed(() => {
  const [provider, model] = activeModelConfig.value.split(':');
  if (provider === 'deepseek') return model.includes('reasoner') ? 'DeepSeek-R1' : 'DeepSeek-V3';
  if (provider === 'groq') return model.includes('qwen') ? 'Groq Qwen 3.6' : 'Groq GPT-OSS';
  if (provider === 'openrouter') return 'OpenRouter';
  return 'Gemini Flash';
});

function saveActiveModel() {
  const [provider, model] = activeModelConfig.value.split(':');
  localStorage.setItem('ai_provider', provider);
  localStorage.setItem('ai_model', model);
  toast.success(`Default advisor model set to ${activeProviderBadge.value}`);
}

const geminiApiKey = ref(localStorage.getItem('gemini_api_key') || '');
const deepseekApiKey = ref(localStorage.getItem('deepseek_api_key') || '');
const groqApiKey = ref(localStorage.getItem('groq_api_key') || '');
const openrouterApiKey = ref(localStorage.getItem('openrouter_api_key') || '');

const isSavingKey = ref(false);
const isSavingDeepSeek = ref(false);
const isSavingGroq = ref(false);
const isSavingOpenRouter = ref(false);

async function saveGeminiKey() {
  if (isSavingKey.value) return;
  const trimmedKey = geminiApiKey.value.trim();
  if (!trimmedKey) {
    localStorage.removeItem('gemini_api_key');
    try {
      await supabase.from('families').update({ gemini_api_key: null }).eq('id', authStore.familyId);
      toast.success(localeStore.t('settings.apiKeyRemoved') || 'API key removed.');
    } catch (e) {
      console.error('Failed to remove key from database:', e);
      toast.error('Failed to remove key from database.');
    }
    return;
  }

  isSavingKey.value = true;
  try {
    const response = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent?key=${trimmedKey}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          contents: [{ role: 'user', parts: [{ text: 'respond with ok' }] }]
        })
      }
    );

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.error?.message || `API returned status ${response.status}`);
    }

    localStorage.setItem('gemini_api_key', trimmedKey);
    await supabase.from('families').update({ gemini_api_key: trimmedKey }).eq('id', authStore.familyId);
    toast.success(localeStore.t('settings.apiKeySaved') || 'Gemini API key saved.');
  } catch (err) {
    console.error('Gemini verification failed:', err);
    toast.error(`Gemini verification failed: ${err.message || 'Invalid key.'}`);
  } finally {
    isSavingKey.value = false;
  }
}

async function saveDeepSeekKey() {
  if (isSavingDeepSeek.value) return;
  const trimmedKey = deepseekApiKey.value.trim();
  if (!trimmedKey) {
    localStorage.removeItem('deepseek_api_key');
    toast.success('DeepSeek API key removed.');
    return;
  }

  isSavingDeepSeek.value = true;
  try {
    const response = await fetch('https://api.deepseek.com/user/balance', {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${trimmedKey}`,
        'Accept': 'application/json'
      }
    });

    const data = await response.json().catch(() => ({}));

    if (response.status === 401 || response.status === 403) {
      throw new Error('Authentication failed. Invalid DeepSeek API key.');
    }

    localStorage.setItem('deepseek_api_key', trimmedKey);

    if (data && data.is_available === false) {
      toast.warning('DeepSeek key saved. Account balance is 0; top up at platform.deepseek.com or switch to Groq/Gemini.');
    } else {
      toast.success('DeepSeek API key verified and saved.');
    }
  } catch (err) {
    console.error('DeepSeek key verification error:', err);
    localStorage.setItem('deepseek_api_key', trimmedKey);
    toast.warning(`DeepSeek key saved with notice: ${err.message}`);
  } finally {
    isSavingDeepSeek.value = false;
  }
}

async function saveGroqKey() {
  if (isSavingGroq.value) return;
  const trimmedKey = groqApiKey.value.trim();
  if (!trimmedKey) {
    localStorage.removeItem('groq_api_key');
    toast.success('Groq API key removed.');
    return;
  }

  isSavingGroq.value = true;
  try {
    const response = await fetch('https://api.groq.com/openai/v1/models', {
      headers: { 'Authorization': `Bearer ${trimmedKey}` }
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.error?.message || `Groq returned status ${response.status}`);
    }

    localStorage.setItem('groq_api_key', trimmedKey);
    toast.success('Groq API key verified and saved.');
  } catch (err) {
    console.error('Groq verification error:', err);
    toast.error(`Groq verification failed: ${err.message}`);
  } finally {
    isSavingGroq.value = false;
  }
}

async function saveOpenRouterKey() {
  if (isSavingOpenRouter.value) return;
  const trimmedKey = openrouterApiKey.value.trim();
  if (!trimmedKey) {
    localStorage.removeItem('openrouter_api_key');
    toast.success('OpenRouter API key removed.');
    return;
  }

  isSavingOpenRouter.value = true;
  try {
    const response = await fetch('https://openrouter.ai/api/v1/models', {
      headers: { 'Authorization': `Bearer ${trimmedKey}` }
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.error?.message || `OpenRouter returned status ${response.status}`);
    }

    localStorage.setItem('openrouter_api_key', trimmedKey);
    toast.success('OpenRouter API key verified and saved.');
  } catch (err) {
    console.error('OpenRouter verification error:', err);
    toast.error(`OpenRouter verification failed: ${err.message}`);
  } finally {
    isSavingOpenRouter.value = false;
  }
}

async function changePassword() {
  if (loading.value) return;
  if (form.value.password !== form.value.password_confirmation) {
    error.value = localeStore.currentLocale === 'id'
      ? 'Konfirmasi password baru tidak cocok.'
      : 'New password confirmation does not match.';
    return;
  }
  if (form.value.password.length < 8) {
    error.value = localeStore.currentLocale === 'id'
      ? 'Password minimal harus 8 karakter.'
      : 'Password must be at least 8 characters.';
    return;
  }
  loading.value = true;
  success.value = '';
  error.value = '';
  try {
    await authService.changePassword(form.value);
    success.value = localeStore.t('settings.passwordSuccess');
    form.value = { current_password: '', password: '', password_confirmation: '' };
  } catch (e) {
    error.value = e.message || e.response?.data?.message || 'Failed';
  } finally {
    loading.value = false;
  }
}

const whatsappGroupId = ref('');
const isSavingGroupId = ref(false);
const isSendingWaTest = ref(false);
const isLoadingOutbox = ref(false);
const outboxAvailable = ref(true);
const recentOutbox = ref([]);

async function loadRecentOutbox() {
  if (isLoadingOutbox.value) return;
  isLoadingOutbox.value = true;
  try {
    const res = await whatsappService.listRecentOutbox(5);
    outboxAvailable.value = res.available;
    recentOutbox.value = res.rows;
  } catch (err) {
    console.warn('Failed to load WhatsApp outbox:', err);
  } finally {
    isLoadingOutbox.value = false;
  }
}

async function sendWhatsAppTest() {
  if (isSendingWaTest.value) return;
  const trimmedId = whatsappGroupId.value.trim();
  if (!trimmedId) {
    toast.warning(localeStore.currentLocale === 'id' ? 'Simpan Group ID terlebih dahulu.' : 'Please enter a Group ID first.');
    return;
  }
  isSendingWaTest.value = true;
  try {
    await whatsappService.sendTestMessage({
      groupId: trimmedId,
      locale: localeStore.currentLocale
    });
    toast.success(
      localeStore.currentLocale === 'id'
        ? 'Pesan tes masuk antrean Hermes. Pastikan gateway Hermes aktif di PC lokal.'
        : 'Test message queued for Hermes. Make sure Hermes gateway is running locally.'
    );
    await loadRecentOutbox();
  } catch (err) {
    console.error('Failed to queue WA test:', err);
    toast.error(`WhatsApp Test Error: ${err.message}`);
  } finally {
    isSendingWaTest.value = false;
  }
}

function formatOutboxTime(isoStr) {
  if (!isoStr) return '';
  try {
    return new Date(isoStr).toLocaleString(localeStore.currentLocale === 'id' ? 'id-ID' : 'en-GB', {
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit'
    });
  } catch {
    return '';
  }
}

onMounted(async () => {
  startAutoTour(settingsTourSteps);
  window.addEventListener('start-settings-tour', handleTour);

  if (authStore.familyId) {
    const { data } = await supabase.from('families').select('whatsapp_group_id').eq('id', authStore.familyId).single();
    if (data && data.whatsapp_group_id) {
      whatsappGroupId.value = data.whatsapp_group_id;
    }
    loadRecentOutbox();
  }
});

async function saveWhatsAppGroupId() {
  if (isSavingGroupId.value) return;
  isSavingGroupId.value = true;
  try {
    const trimmedId = whatsappGroupId.value.trim();
    const { error } = await supabase.from('families').update({ whatsapp_group_id: trimmedId || null }).eq('id', authStore.familyId);
    if (error) throw error;
    toast.success('WhatsApp Group ID saved.');
  } catch (err) {
    console.error('Failed to save Group ID:', err);
    toast.error('Failed to save Group ID.');
  } finally {
    isSavingGroupId.value = false;
  }
}

onUnmounted(() => {
  window.removeEventListener('start-settings-tour', handleTour);
});
</script>
