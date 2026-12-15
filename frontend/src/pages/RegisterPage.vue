<template>
  <div class="auth-page min-vh-100 d-flex flex-column justify-content-center align-items-center p-3 py-5 position-relative">
    <!-- Top-right controls: theme & language -->
    <div class="position-absolute top-0 end-0 p-3 d-flex align-items-center gap-2">
      <button
        type="button"
        class="toggle-btn"
        :aria-label="theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'"
        :title="theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'"
        @click="themeStore.toggleTheme()"
      >
        <i class="bi" :class="theme === 'dark' ? 'bi-sun' : 'bi-moon'" aria-hidden="true"></i>
      </button>
      <div class="btn-group" role="group" aria-label="Language">
        <button
          type="button"
          class="btn btn-sm"
          :class="localeStore.currentLocale === 'en' ? 'btn-primary' : 'btn-outline-secondary'"
          @click="localeStore.setLocale('en')"
        >EN</button>
        <button
          type="button"
          class="btn btn-sm"
          :class="localeStore.currentLocale === 'id' ? 'btn-primary' : 'btn-outline-secondary'"
          @click="localeStore.setLocale('id')"
        >ID</button>
      </div>
    </div>

    <main class="auth-card card w-100 my-4" style="max-width: 460px;">
      <div class="card-body p-4 p-md-5">
        <div class="mb-4">
          <div class="auth-mark mb-3" aria-hidden="true">
            <svg width="44" height="44" viewBox="0 0 64 64">
              <rect width="64" height="64" rx="14" fill="#22405E"/>
              <path d="M32 11 L54 30 Q55 31 53.5 31 L48 31 L48 50 Q48 52 46 52 L18 52 Q16 52 16 50 L16 31 L10.5 31 Q9 31 10 30 Z" fill="#F6F4EE"/>
              <rect x="23" y="34" width="18" height="2.8" rx="1.4" fill="#22405E"/>
              <rect x="23" y="40.5" width="18" height="2.8" rx="1.4" fill="#D49A1F"/>
              <rect x="23" y="45.5" width="18" height="2.8" rx="1.4" fill="#D49A1F"/>
            </svg>
          </div>
          <h1 class="h3 font-display fw-semibold mb-1">
            <span class="ledger-total">{{ $t('nav.brand') }}</span>
          </h1>
          <p class="text-muted mb-0 mt-2">{{ $t('auth.register.subtitle') }}</p>
        </div>

        <div v-if="error" class="alert alert-danger d-flex align-items-start justify-content-between gap-2 small" role="alert">
          <span>{{ error }}</span>
          <button type="button" class="btn-close" aria-label="Close" @click="error = ''"></button>
        </div>

        <form @submit.prevent="handleRegister">
          <div class="mb-3">
            <label class="form-label" for="regName">{{ $t('auth.register.familyName') }}</label>
            <div class="input-group">
              <span class="input-group-text" aria-hidden="true"><i class="bi bi-people"></i></span>
              <input
                id="regName"
                name="name"
                v-model="form.name"
                class="form-control"
                :placeholder="$t('auth.register.familyNamePlaceholder')"
                required
                autofocus
                autocomplete="organization"
              />
            </div>
          </div>

          <div class="mb-3">
            <label class="form-label" for="regEmail">{{ $t('auth.register.email') }}</label>
            <div class="input-group">
              <span class="input-group-text" aria-hidden="true"><i class="bi bi-envelope"></i></span>
              <input
                id="regEmail"
                name="email"
                v-model="form.email"
                type="email"
                class="form-control"
                :placeholder="$t('auth.register.emailPlaceholder')"
                required
                autocomplete="email"
              />
            </div>
          </div>

          <div class="mb-3">
            <label class="form-label" for="regPassword">{{ $t('auth.register.password') }}</label>
            <div class="input-group">
              <span class="input-group-text" aria-hidden="true"><i class="bi bi-lock"></i></span>
              <input
                id="regPassword"
                name="password"
                v-model="form.password"
                :type="showPassword ? 'text' : 'password'"
                class="form-control"
                :placeholder="$t('auth.register.passwordPlaceholder')"
                minlength="8"
                required
                autocomplete="new-password"
              />
              <button
                type="button"
                class="btn btn-outline-secondary"
                :aria-label="showPassword ? 'Hide password' : 'Show password'"
                @click="showPassword = !showPassword"
              >
                <i :class="showPassword ? 'bi bi-eye-slash' : 'bi bi-eye'" aria-hidden="true"></i>
              </button>
            </div>
          </div>

          <div class="mb-4">
            <label class="form-label" for="regPasswordConfirm">{{ $t('auth.register.confirmPassword') }}</label>
            <div class="input-group">
              <span class="input-group-text" aria-hidden="true"><i class="bi bi-lock-fill"></i></span>
              <input
                id="regPasswordConfirm"
                name="password_confirmation"
                v-model="form.password_confirmation"
                :type="showPassword ? 'text' : 'password'"
                class="form-control"
                :placeholder="$t('auth.register.confirmPasswordPlaceholder')"
                minlength="8"
                required
                autocomplete="new-password"
              />
            </div>
          </div>

          <button
            type="submit"
            class="btn btn-primary w-100 py-2"
            :disabled="loading"
          >
            <span v-if="loading" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
            {{ loading ? $t('auth.register.creatingAccount') : $t('auth.register.createAccount') }}
          </button>
        </form>

        <p class="text-center text-muted mt-4 mb-0 small">
          {{ $t('auth.register.alreadyHaveAccount') }}
          <router-link to="/login" class="fw-semibold">{{ $t('auth.register.signIn') }}</router-link>
        </p>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { storeToRefs } from 'pinia';
import { useAuthStore } from '../stores/auth';
import { useToastStore } from '../stores/toast';
import { useLocaleStore } from '../stores/locale';
import { useThemeStore } from '../stores/theme';

const router = useRouter();
const authStore = useAuthStore();
const toast = useToastStore();
const localeStore = useLocaleStore();
const themeStore = useThemeStore();
const { currentTheme: theme } = storeToRefs(themeStore);

const form = ref({ name: '', email: '', password: '', password_confirmation: '' });
const error = ref('');
const loading = ref(false);
const showPassword = ref(false);

onMounted(() => {
  themeStore.initTheme();
});

async function handleRegister() {
  if (loading.value) return;
  if (form.value.password !== form.value.password_confirmation) {
    error.value = localeStore.t('auth.register.passwordMismatch');
    return;
  }

  loading.value = true;
  error.value = '';

  try {
    const payload = { ...form.value };
    await authStore.register(payload);

    toast.success(localeStore.t('auth.register.success'));
    router.push('/');
  } catch (err) {
    if (err.response?.data?.errors) {
      const firstErrorKey = Object.keys(err.response.data.errors)[0];
      error.value = err.response.data.errors[firstErrorKey][0];
    } else {
      error.value = err.response?.data?.message || localeStore.t('auth.register.failed');
    }
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.auth-page {
  background-color: var(--paper);
}

.auth-card {
  background: var(--surface);
  border: 1px solid var(--line);
}

.auth-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: 10px;
  overflow: hidden;
}
</style>
