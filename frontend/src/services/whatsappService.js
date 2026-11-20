import { supabase } from '../lib/supabase';
import { useAuthStore } from '../stores/auth';

/**
 * Normalize a WhatsApp phone number to E.164 digits-only format (no leading '+').
 * Indonesian local numbers starting with '0' are converted to '62...'.
 */
export function normalizeWhatsAppNumber(raw) {
  if (!raw) return '';
  let digits = String(raw).replace(/[^\d]/g, '');
  if (!digits) return '';
  if (digits.startsWith('0')) {
    digits = '62' + digits.slice(1);
  }
  return digits;
}

function isMissingOutboxTableError(error) {
  if (!error) return false;
  const code = String(error.code || '');
  const msg = String(error.message || '').toLowerCase();
  return (
    code === '42P01' ||
    code === 'PGRST205' ||
    msg.includes('whatsapp_outbox') && (msg.includes('does not exist') || msg.includes('schema cache'))
  );
}

export const whatsappService = {
  /**
   * Enqueue an outbound WhatsApp message into public.whatsapp_outbox
   * for pickup by the local Hermes Agent (Baileys QR) gateway worker.
   *
   * @param {Object} opts
   * @param {string} opts.message - Formatted WhatsApp text
   * @param {string} [opts.eventType='general'] - e.g. 'shopping_created', 'shopping_checkout', 'budget_alert', 'test'
   * @param {string|null} [opts.groupId=null] - WhatsApp Group JID (e.g. '120363...@g.us')
   * @param {string[]|null} [opts.numbers=null] - List of member phone numbers (for DM target)
   * @param {string|null} [opts.idempotencyKey=null] - Optional deduplication key per family
   */
  async queueMessage({
    message,
    eventType = 'general',
    groupId = null,
    numbers = null,
    idempotencyKey = null
  }) {
    const authStore = useAuthStore();
    const familyId = authStore.familyId;
    if (!familyId) {
      throw new Error('Family session not initialized');
    }

    const trimmedMsg = String(message || '').trim();
    if (!trimmedMsg) {
      throw new Error('WhatsApp message cannot be empty');
    }

    const trimmedGroupId = groupId ? String(groupId).trim() : '';
    const cleanedNumbers = Array.isArray(numbers)
      ? [...new Set(numbers.map(normalizeWhatsAppNumber).filter(Boolean))]
      : [];

    let targetType = null;
    if (trimmedGroupId) {
      targetType = 'group';
    } else if (cleanedNumbers.length > 0) {
      targetType = 'numbers';
    } else {
      throw new Error('No WhatsApp target group or phone numbers provided');
    }

    const row = {
      family_id: familyId,
      event_type: eventType,
      target_type: targetType,
      target_group_id: targetType === 'group' ? trimmedGroupId : null,
      target_numbers: targetType === 'numbers' ? cleanedNumbers : [],
      message: trimmedMsg,
      status: 'pending',
      attempts: 0,
      created_by: authStore.user?.id || null
    };

    if (idempotencyKey) {
      row.idempotency_key = String(idempotencyKey).slice(0, 128);
    }

    const { data, error } = await supabase
      .from('whatsapp_outbox')
      .insert([row])
      .select('id, status, created_at')
      .single();

    if (error) {
      if (error.code === '23505') {
        return { queued: true, duplicate: true, id: null };
      }
      if (isMissingOutboxTableError(error)) {
        throw new Error(
          'Tabel whatsapp_outbox belum tersedia di Supabase. Jalankan migration 000041_whatsapp_outbox_queue.sql terlebih dahulu.'
        );
      }
      throw error;
    }

    return { queued: true, duplicate: false, id: data?.id || null, status: data?.status || 'pending' };
  },

  /**
   * Queue a bilingual test notification to verify local Hermes WhatsApp delivery.
   */
  async sendTestMessage({ groupId, locale = 'id' }) {
    const isId = locale === 'id';
    const nowStr = new Date().toLocaleString(isId ? 'id-ID' : 'en-GB', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });

    const message = isId
      ? `*========================*\n✅  *TES WHATSAPP HERMES*  ✅\n*========================*\n\nHalo! 👋 Koneksi antrean WhatsApp FamFin → Hermes lokal berfungsi dengan baik.\n\n🕒 *Waktu:* ${nowStr}\n🤖 *Gateway:* Hermes Agent (Baileys QR)`
      : `*========================*\n✅  *HERMES WHATSAPP TEST*  ✅\n*========================*\n\nHi! 👋 Your FamFin → local Hermes WhatsApp queue connection is working properly.\n\n🕒 *Time:* ${nowStr}\n🤖 *Gateway:* Hermes Agent (Baileys QR)`;

    return this.queueMessage({
      eventType: 'test',
      groupId,
      message
    });
  },

  /**
   * Fetch recent outbound WhatsApp queue entries for the current family.
   * Gracefully returns { available: false, rows: [] } if migration 000041 is pending.
   */
  async listRecentOutbox(limit = 5) {
    const { data, error } = await supabase
      .from('whatsapp_outbox')
      .select('id, event_type, target_type, target_group_id, status, attempts, last_error, sent_at, created_at')
      .order('created_at', { ascending: false })
      .limit(limit);

    if (error) {
      if (isMissingOutboxTableError(error)) {
        return { available: false, rows: [] };
      }
      throw error;
    }

    return { available: true, rows: data || [] };
  }
};
