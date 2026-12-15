<template>
  <div v-if="show" class="vue-modal-backdrop" role="dialog" aria-modal="true" @mousedown.self="close">
    <div class="vue-modal">
      <div class="modal-header border-0 pb-0">
        <h5 class="modal-title">
          <i class="bi bi-bell text-warning me-2" aria-hidden="true"></i>
          {{ localeStore.currentLocale === 'id' ? 'Notifikasi Target' : 'Goal Notifications' }}
        </h5>
        <button type="button" class="btn-close" :aria-label="$t('common.close')" @click="close"></button>
      </div>
      <div class="modal-body">
        <div
          v-for="(notif, idx) in notifications"
          :key="idx"
          class="alert mb-3"
          :class="notif.type === 'success' ? 'alert-success' : 'alert-warning'"
        >
          <h6 class="alert-heading fw-semibold">
            <i class="bi me-1" :class="notif.type === 'success' ? 'bi-trophy text-success' : 'bi-exclamation-circle text-warning'" aria-hidden="true"></i>
            {{ notif.title }}
          </h6>
          <p class="mb-0 small">{{ notif.message }}</p>
        </div>
      </div>
      <div class="modal-footer border-0 pt-0">
        <button type="button" class="btn btn-secondary" @click="close">{{ $t('common.close') }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { goalService } from '../services/goalService';
import { useLocaleStore } from '../stores/locale';

const show = ref(false);
const notifications = ref([]);
const localeStore = useLocaleStore();

function close() {
  show.value = false;
}

onMounted(async () => {
  try {
    const { data } = await goalService.list();
    if (!data || !data.data) return;

    const todayObj = new Date();
    const todayStr = todayObj.toLocaleDateString('en-CA');
    const activeGoals = data.data.filter(g => g.status === 'active' && g.deadline);

    const newNotifications = [];
    const isId = localeStore.currentLocale === 'id';

    activeGoals.forEach(g => {
      const storageKey = `goal_notified_${g.id}_${todayStr}`;
      if (localStorage.getItem(storageKey)) return;

      const deadlineObj = new Date(g.deadline);
      deadlineObj.setHours(0, 0, 0, 0);
      const currentObj = new Date(todayObj);
      currentObj.setHours(0, 0, 0, 0);

      const diffTime = deadlineObj - currentObj;
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

      const isMet = g.current_amount >= g.target_amount;

      if (isMet && diffDays === 0) {
        newNotifications.push({
          type: 'success',
          title: isId ? `Target Tercapai: ${g.name}` : `Target Met: ${g.name}`,
          message: isId
            ? `Selamat, Anda mencapai target Rp ${g.target_amount.toLocaleString('id-ID')} untuk ${g.name} tepat waktu.`
            : `You reached your target of Rp ${g.target_amount.toLocaleString()} for ${g.name} on time.`
        });
        localStorage.setItem(storageKey, 'true');
      } else if (!isMet && diffDays >= -3 && diffDays <= 3) {
        const dayWord = isId ? 'hari' : (Math.abs(diffDays) === 1 ? 'day' : 'days');
        let timeMsg = '';
        if (diffDays > 0) {
          timeMsg = isId ? `jatuh tempo dalam ${diffDays} hari` : `is due in ${diffDays} ${dayWord}`;
        } else if (diffDays === 0) {
          timeMsg = isId ? 'jatuh tempo hari ini' : 'is due today';
        } else {
          timeMsg = isId ? `lewat jatuh tempo ${Math.abs(diffDays)} hari yang lalu` : `was due ${Math.abs(diffDays)} ${dayWord} ago`;
        }

        newNotifications.push({
          type: 'warning',
          title: isId ? `Pengingat Target: ${g.name}` : `Goal Reminder: ${g.name}`,
          message: isId
            ? `Target "${g.name}" ${timeMsg}. Terkumpul Rp ${g.current_amount.toLocaleString('id-ID')} dari Rp ${g.target_amount.toLocaleString('id-ID')}.`
            : `Goal "${g.name}" ${timeMsg}. Saved Rp ${g.current_amount.toLocaleString()} of Rp ${g.target_amount.toLocaleString()}.`
        });
        localStorage.setItem(storageKey, 'true');
      }
    });

    if (newNotifications.length > 0) {
      notifications.value = newNotifications;
      show.value = true;
    }
  } catch (e) {
    console.error('Failed to load goals for notifications', e);
  }
});
</script>
