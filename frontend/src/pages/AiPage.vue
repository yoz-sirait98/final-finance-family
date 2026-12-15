<template>
  <div class="ai-page fade-in h-100 d-flex flex-column">
    <!-- Header with Model Switcher Bar -->
    <div class="d-flex flex-wrap align-items-center justify-content-between gap-3 mb-3">
      <div id="tour-ai-header" class="page-header mb-0">
        <h4 class="mb-1">{{ $t('ai.title') || 'Aurora Financial Advisor' }}</h4>
        <p class="text-muted mb-0 small">{{ $t('ai.subtitle') || 'Review your budgets, spending history, and savings goals through guided Q&A.' }}</p>
      </div>

      <!-- Engine Selector & Settings Quick Link -->
      <div class="d-flex align-items-center gap-2">
        <div class="engine-picker d-flex align-items-center gap-2 px-3 py-1 rounded border">
          <i class="bi bi-cpu text-primary" aria-hidden="true"></i>
          <label for="aiEngineSelect" class="visually-hidden">Select AI model</label>
          <select
            id="aiEngineSelect"
            v-model="selectedEngine"
            class="form-select form-select-sm border-0 bg-transparent py-0 ps-1 pe-4 fw-semibold"
            style="width: auto; max-width: 230px; min-height: 34px;"
            @change="handleEngineChange"
          >
            <option value="gemini:gemini-flash-lite-latest">Gemini 2.5 Flash</option>
            <option value="deepseek:deepseek-chat">DeepSeek V3 (Chat)</option>
            <option value="deepseek:deepseek-reasoner">DeepSeek R1 (Reasoner)</option>
            <option value="groq:openai/gpt-oss-20b">Groq GPT-OSS 20B</option>
            <option value="groq:qwen/qwen3.6-27b">Groq Qwen 3.6 (Thinking)</option>
            <option value="openrouter:google/gemma-4-31b-it:free">OpenRouter Hub</option>
          </select>
        </div>
        <button
          type="button"
          class="toggle-btn border"
          aria-label="Configure API keys in Settings"
          title="Configure API keys"
          @click="router.push('/settings')"
        >
          <i class="bi bi-gear" aria-hidden="true"></i>
        </button>
      </div>
    </div>

    <!-- API Key Missing State for Active Provider -->
    <div v-if="!hasKeyForActiveEngine" class="flex-grow-1 d-flex align-items-center justify-content-center">
      <div class="stat-card text-center p-4 p-md-5" style="max-width: 500px;">
        <div class="ai-empty-icon mx-auto mb-3" aria-hidden="true">
          <i class="bi bi-key"></i>
        </div>
        <h5 class="fw-semibold mb-2">Connect {{ activeProviderName }}</h5>
        <p class="text-muted small mb-4">
          To ask questions with <strong>{{ selectedEngineLabel }}</strong>, add your {{ activeProviderName }} API key in Settings.
        </p>
        <div class="d-flex justify-content-center gap-2 flex-wrap">
          <button type="button" class="btn btn-primary px-4" @click="router.push('/settings')">
            <i class="bi bi-gear me-1" aria-hidden="true"></i>Open Settings
          </button>
          <button v-if="selectedEngine.startsWith('deepseek')" type="button" class="btn btn-outline-secondary px-3" @click="switchEngine('groq:openai/gpt-oss-20b')">
            Switch to Groq
          </button>
        </div>
      </div>
    </div>

    <!-- Active Chat State -->
    <div v-else class="flex-grow-1 d-flex flex-column overflow-hidden chat-container mb-3">
      <!-- Messages List -->
      <div class="flex-grow-1 overflow-y-auto p-3 p-md-4 d-flex flex-column gap-3 messages-list" ref="messagesContainer" aria-live="polite">
        <!-- Welcome Message -->
        <div class="message-bubble assistant">
          <div class="avatar" aria-hidden="true"><i class="bi bi-chat-square-text"></i></div>
          <div class="message-content">
            <div class="d-flex align-items-center justify-content-between gap-2 mb-1">
              <h6 class="fw-semibold mb-0">Aurora</h6>
              <span class="badge bg-primary-subtle text-primary x-small">{{ selectedEngineLabel }}</span>
            </div>
            <p class="mb-0 small">
              {{ $t('ai.welcome') || 'Hello. Ask me about your monthly budgets, spending history, savings goals, or account balances.' }}
            </p>
          </div>
        </div>

        <!-- Dynamic Message History -->
        <div
          v-for="(msg, idx) in chatHistory"
          :key="idx"
          class="message-bubble"
          :class="msg.sender === 'user' ? 'user align-self-end' : 'assistant'"
        >
          <div v-if="msg.sender === 'assistant'" class="avatar" aria-hidden="true">
            <i class="bi bi-chat-square-text"></i>
          </div>
          <div class="message-content">
            <div class="d-flex align-items-center justify-content-between gap-2 mb-1">
              <h6 class="fw-semibold mb-0">{{ msg.sender === 'user' ? ($t('common.you') || 'You') : 'Aurora' }}</h6>
              <span v-if="msg.sender === 'assistant' && msg.modelUsed" class="badge bg-secondary-subtle text-secondary x-small">
                {{ formatModelBadge(msg.modelUsed) }}
              </span>
            </div>

            <!-- Expandable Chain of Thought / Reasoning Accordion -->
            <div v-if="msg.reasoning" class="reasoning-container my-2 rounded border">
              <button
                type="button"
                class="btn btn-sm reasoning-toggle d-flex align-items-center justify-content-between w-100 px-3 py-2"
                :aria-expanded="Boolean(msg.showReasoning)"
                @click="msg.showReasoning = !msg.showReasoning"
              >
                <span class="d-flex align-items-center gap-2 small fw-semibold text-primary">
                  <i class="bi bi-journal-code" aria-hidden="true"></i>
                  <span>{{ msg.showReasoning ? ($t('ai.hideThinking') || 'Hide calculation notes') : ($t('ai.showThinking') || 'View calculation notes') }}</span>
                </span>
                <i class="bi" :class="msg.showReasoning ? 'bi-chevron-up' : 'bi-chevron-down'" aria-hidden="true"></i>
              </button>
              <div v-if="msg.showReasoning" class="reasoning-body p-3 pt-2 border-top">
                <div class="reasoning-content small" v-html="formatMessage(msg.reasoning)"></div>
              </div>
            </div>

            <!-- Formatted Final Answer Content -->
            <div class="mb-0 small" v-html="formatMessage(msg.text)"></div>
          </div>
        </div>

        <!-- Loading / Typing Indicator -->
        <div v-if="loading" class="message-bubble assistant">
          <div class="avatar" aria-hidden="true">
            <span class="spinner-border spinner-border-sm" role="status"></span>
          </div>
          <div class="message-content">
            <div class="d-flex align-items-center gap-2">
              <h6 class="fw-semibold mb-0">Aurora</h6>
              <span class="text-muted x-small">Preparing answer with {{ selectedEngineLabel }}...</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Quick suggestions -->
      <div v-if="chatHistory.length === 0" class="suggestions-bar px-3 px-md-4 py-2 d-flex flex-wrap gap-2">
        <button
          v-for="(sug, idx) in suggestions"
          :key="idx"
          type="button"
          class="btn btn-sm btn-outline-secondary"
          @click="useSuggestion(sug)"
        >
          {{ sug }}
        </button>
      </div>

      <!-- Chat Input -->
      <div class="chat-input-bar p-3">
        <form @submit.prevent="sendMessage" class="d-flex gap-2">
          <label for="aiChatInput" class="visually-hidden">Question for financial advisor</label>
          <input
            id="aiChatInput"
            v-model="userInput"
            type="text"
            class="form-control px-3"
            :placeholder="`Ask ${selectedEngineLabel} about your finances...`"
            required
            :disabled="loading"
          />
          <button
            type="submit"
            class="btn btn-primary px-3"
            aria-label="Send message"
            :disabled="loading || !userInput.trim()"
          >
            <i class="bi bi-send" aria-hidden="true"></i>
            <span class="d-none d-sm-inline">{{ localeStore.currentLocale === 'id' ? 'Kirim' : 'Send' }}</span>
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { useTour } from '../composables/useTour';
import { aiTourSteps } from '../tours/aiTour';
import { useLocaleStore } from '../stores/locale';
import { aiService } from '../services/aiService';

const { startAutoTour, startTour } = useTour('ai');
const handleTour = () => startTour(aiTourSteps);

const router = useRouter();
const localeStore = useLocaleStore();

const savedProvider = localStorage.getItem('ai_provider') || 'gemini';
const savedModel = localStorage.getItem('ai_model') || 'gemini-flash-lite-latest';
const selectedEngine = ref(`${savedProvider}:${savedModel}`);

const activeProvider = computed(() => selectedEngine.value.split(':')[0] || 'gemini');

const activeProviderName = computed(() => {
  const p = activeProvider.value;
  if (p === 'deepseek') return 'DeepSeek';
  if (p === 'groq') return 'Groq';
  if (p === 'openrouter') return 'OpenRouter';
  return 'Google Gemini';
});

const selectedEngineLabel = computed(() => {
  const [provider, model] = selectedEngine.value.split(':');
  if (provider === 'deepseek') return model.includes('reasoner') ? 'DeepSeek-R1' : 'DeepSeek-V3';
  if (provider === 'groq') return model.includes('qwen') ? 'Groq Qwen 3.6' : 'Groq GPT-OSS';
  if (provider === 'openrouter') return 'OpenRouter';
  return 'Gemini Flash';
});

const hasKeyForActiveEngine = computed(() => {
  const provider = activeProvider.value;
  if (provider === 'gemini') return !!(localStorage.getItem('gemini_api_key') || import.meta.env.VITE_GEMINI_API_KEY);
  if (provider === 'deepseek') return !!(localStorage.getItem('deepseek_api_key') || import.meta.env.VITE_DEEPSEEK_API_KEY);
  if (provider === 'groq') return !!(localStorage.getItem('groq_api_key') || import.meta.env.VITE_GROQ_API_KEY);
  if (provider === 'openrouter') return !!(localStorage.getItem('openrouter_api_key') || import.meta.env.VITE_OPENROUTER_API_KEY);
  return true;
});

function handleEngineChange() {
  const [provider, model] = selectedEngine.value.split(':');
  localStorage.setItem('ai_provider', provider);
  localStorage.setItem('ai_model', model);
}

function switchEngine(engineKey) {
  selectedEngine.value = engineKey;
  handleEngineChange();
}

function formatModelBadge(modelName) {
  if (!modelName) return 'Advisor';
  if (modelName.includes('reasoner') || modelName.includes('r1')) return 'DeepSeek-R1';
  if (modelName.includes('deepseek-chat') || modelName.includes('v3')) return 'DeepSeek-V3';
  if (modelName.includes('qwen')) return 'Qwen 3.6';
  if (modelName.includes('gpt-oss')) return 'GPT-OSS';
  if (modelName.includes('gemini')) return 'Gemini Flash';
  return modelName;
}

const userInput = ref('');
const loading = ref(false);
const chatHistory = ref([]);
const messagesContainer = ref(null);

const suggestions = computed(() => {
  if (localeStore.currentLocale === 'id') {
    return [
      'Bagaimana penggunaan anggaran saya bulan ini?',
      'Berikan 3 saran penghematan dari riwayat transaksi',
      'Ringkas posisi aset bersih keluarga saya'
    ];
  }
  return [
    'How is my budget utilization this month?',
    'Give me 3 savings ideas from recent transactions',
    'Summarize my family net worth position'
  ];
});

function useSuggestion(sugText) {
  userInput.value = sugText;
  sendMessage();
}

async function sendMessage() {
  if (!userInput.value.trim() || loading.value) return;

  const text = userInput.value;
  userInput.value = '';

  const [provider, model] = selectedEngine.value.split(':');

  chatHistory.value.push({ sender: 'user', text });
  scrollToBottom();

  loading.value = true;
  try {
    const result = await aiService.chatWithCoach(
      chatHistory.value,
      localeStore.currentLocale,
      { provider, model }
    );

    chatHistory.value.push({
      sender: 'assistant',
      text: result.reply,
      reasoning: result.reasoning,
      showReasoning: false,
      modelUsed: result.modelUsed,
      provider: result.provider
    });
  } catch (error) {
    const errorStr = error.message.toLowerCase();
    const isInsufficientBalance = errorStr.includes('insufficient balance');
    const isRateLimit = errorStr.includes('429') || errorStr.includes('rate limit') || errorStr.includes('quota');

    let advice = 'Please verify your API key in Settings.';
    if (isInsufficientBalance) {
      advice = localeStore.t('ai.insufficientBalance') || 'DeepSeek balance is 0. Top up at platform.deepseek.com or switch to Groq or Gemini in Settings.';
    } else if (isRateLimit) {
      advice = 'Temporary rate limit reached. Try again shortly or switch to another model.';
    }

    chatHistory.value.push({
      sender: 'assistant',
      text: `Error (${selectedEngineLabel.value}): ${error.message}. ${advice}`
    });
  } finally {
    loading.value = false;
    scrollToBottom();
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
    }
  });
}

function formatMessage(text) {
  if (!text) return '';
  let html = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/^\s*-\s+(.*?)$/gm, '<li>$1</li>');
  html = html.replace(/(<li>.*?<\/li>)/gs, '<ul>$1</ul>');
  html = html.replace(/<\/ul>\s*<ul>/g, '');
  html = html.replace(/\n/g, '<br />');

  return html;
}

onMounted(() => {
  startAutoTour(aiTourSteps);
  window.addEventListener('start-ai-tour', handleTour);
  scrollToBottom();
});

onUnmounted(() => {
  window.removeEventListener('start-ai-tour', handleTour);
});
</script>

<style scoped>
.engine-picker {
  background: var(--surface);
  border-color: var(--line) !important;
}

.ai-empty-icon {
  width: 56px;
  height: 56px;
  border-radius: var(--radius);
  background: var(--brand-soft);
  color: var(--brand);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
}

.chat-container {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  display: flex;
  flex-direction: column;
  height: 100%;
}

.messages-list::-webkit-scrollbar {
  width: 6px;
}

.messages-list::-webkit-scrollbar-thumb {
  background: var(--line-strong);
  border-radius: 3px;
}

.message-bubble {
  max-width: min(82%, 680px);
  display: flex;
  gap: 10px;
}

.message-bubble.user {
  flex-direction: row-reverse;
}

.message-bubble .avatar {
  width: 36px;
  height: 36px;
  border-radius: var(--radius);
  background: var(--brand-soft);
  color: var(--brand);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.message-bubble .message-content {
  background: var(--paper);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  padding: 12px 14px;
  color: var(--ink);
}

.message-bubble.user .message-content {
  background: var(--brand-soft);
  border-color: var(--brand-border);
}

.suggestions-bar {
  border-top: 1px solid var(--line);
  background: var(--surface);
}

.chat-input-bar {
  border-top: 1px solid var(--line);
  background: var(--surface-2);
}

.reasoning-container {
  background: var(--surface);
  border-color: var(--line) !important;
  overflow: hidden;
}

.reasoning-toggle {
  background: transparent;
  border: none;
  color: var(--ink);
  font-size: 0.82rem;
}

.reasoning-toggle:hover {
  background: var(--surface-2);
}

.reasoning-body {
  border-top-color: var(--line) !important;
  font-size: 0.8rem;
  line-height: 1.5;
  color: var(--ink-muted);
}

.x-small {
  font-size: 0.72rem;
}
</style>
