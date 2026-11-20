-- ============================================================
-- 000041_whatsapp_outbox_queue.sql
-- Outbound WhatsApp Queue for Local Hermes Agent (Baileys QR)
-- Replaces direct Heroku HTTP webhooks with an RLS-protected
-- HTTPS-polled outbox queue (zero domain, zero tunnel, 24h TTL).
-- ============================================================

-- ── 1. Create whatsapp_outbox Table ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.whatsapp_outbox (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    family_id UUID NOT NULL REFERENCES public.families(id) ON DELETE CASCADE,
    event_type VARCHAR(64) NOT NULL DEFAULT 'general',
    target_type VARCHAR(16) NOT NULL CHECK (target_type IN ('group', 'numbers')),
    target_group_id VARCHAR(255),
    target_numbers TEXT[] NOT NULL DEFAULT '{}'::TEXT[],
    message TEXT NOT NULL CHECK (length(trim(message)) > 0),
    status VARCHAR(20) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'processing', 'sent', 'failed', 'expired')),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    max_attempts INTEGER NOT NULL DEFAULT 5 CHECK (max_attempts > 0 AND max_attempts <= 20),
    last_error TEXT,
    idempotency_key VARCHAR(128),
    created_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    expires_at TIMESTAMPTZ NOT NULL DEFAULT (NOW() + INTERVAL '24 hours'),
    claimed_at TIMESTAMPTZ,
    sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_whatsapp_outbox_target CHECK (
        (target_type = 'group' AND target_group_id IS NOT NULL AND length(trim(target_group_id)) > 0)
        OR
        (target_type = 'numbers' AND COALESCE(array_length(target_numbers, 1), 0) > 0)
    )
);

-- Indexes for fast worker polling, family UI history, and duplicate prevention
CREATE INDEX IF NOT EXISTS idx_whatsapp_outbox_pending
    ON public.whatsapp_outbox (created_at ASC)
    WHERE status IN ('pending', 'processing');

CREATE INDEX IF NOT EXISTS idx_whatsapp_outbox_family_created
    ON public.whatsapp_outbox (family_id, created_at DESC);

CREATE UNIQUE INDEX IF NOT EXISTS idx_whatsapp_outbox_idempotency
    ON public.whatsapp_outbox (family_id, idempotency_key)
    WHERE idempotency_key IS NOT NULL;


-- ── 2. Row Level Security (Strict Family Isolation) ──────────────────────────
ALTER TABLE public.whatsapp_outbox ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "WhatsApp Outbox SELECT own family" ON public.whatsapp_outbox;
DROP POLICY IF EXISTS "WhatsApp Outbox INSERT own family" ON public.whatsapp_outbox;
DROP POLICY IF EXISTS "WhatsApp Outbox service_role full access" ON public.whatsapp_outbox;

-- Authenticated family members can inspect their own family's delivery statuses
CREATE POLICY "WhatsApp Outbox SELECT own family"
    ON public.whatsapp_outbox
    FOR SELECT
    TO authenticated
    USING (family_id = public.get_auth_family_id());

-- Authenticated family members can ONLY enqueue fresh pending rows for their own family.
-- Status transitions (processing/sent/failed/expired) are exclusively server/worker owned.
CREATE POLICY "WhatsApp Outbox INSERT own family"
    ON public.whatsapp_outbox
    FOR INSERT
    TO authenticated
    WITH CHECK (
        family_id = public.get_auth_family_id()
        AND status = 'pending'
        AND attempts = 0
        AND claimed_at IS NULL
        AND sent_at IS NULL
    );

-- Local Hermes worker authenticates as service_role
CREATE POLICY "WhatsApp Outbox service_role full access"
    ON public.whatsapp_outbox
    FOR ALL
    TO service_role
    USING (true)
    WITH CHECK (true);


-- ── 3. Atomic Worker Claim RPC (service_role only) ───────────────────────────
CREATE OR REPLACE FUNCTION public.claim_pending_whatsapp_outbox(
    p_family_id UUID DEFAULT NULL,
    p_limit INT DEFAULT 10,
    p_stale_seconds INT DEFAULT 120
) RETURNS SETOF public.whatsapp_outbox AS $$
DECLARE
    v_limit INT := LEAST(GREATEST(COALESCE(p_limit, 10), 1), 50);
    v_stale_secs INT := GREATEST(COALESCE(p_stale_seconds, 120), 30);
BEGIN
    -- Defense-in-depth: block non-service_role API callers
    IF NULLIF(auth.role(), '') IS NOT NULL AND auth.role() <> 'service_role' THEN
        RAISE EXCEPTION 'Security violation: service_role required';
    END IF;

    -- A. Mark expired rows (> 24h TTL while local PC was offline)
    UPDATE public.whatsapp_outbox
    SET status = 'expired',
        last_error = COALESCE(last_error, 'Expired after 24h TTL before local Hermes gateway could deliver'),
        updated_at = NOW()
    WHERE status IN ('pending', 'processing')
      AND expires_at <= NOW()
      AND (p_family_id IS NULL OR family_id = p_family_id);

    -- B. Reclaim stale processing rows (worker crashed/restarted mid-send)
    UPDATE public.whatsapp_outbox
    SET status = CASE WHEN attempts >= max_attempts THEN 'failed' ELSE 'pending' END,
        last_error = COALESCE(last_error, 'Worker claim timed out before completion'),
        updated_at = NOW()
    WHERE status = 'processing'
      AND claimed_at < (NOW() - make_interval(secs => v_stale_secs))
      AND expires_at > NOW()
      AND (p_family_id IS NULL OR family_id = p_family_id);

    -- C. Atomically claim next batch of pending rows (SKIP LOCKED prevents double-send)
    RETURN QUERY
    WITH next_batch AS (
        SELECT id
        FROM public.whatsapp_outbox
        WHERE status = 'pending'
          AND expires_at > NOW()
          AND attempts < max_attempts
          AND (p_family_id IS NULL OR family_id = p_family_id)
        ORDER BY created_at ASC
        LIMIT v_limit
        FOR UPDATE SKIP LOCKED
    )
    UPDATE public.whatsapp_outbox o
    SET status = 'processing',
        claimed_at = NOW(),
        attempts = o.attempts + 1,
        updated_at = NOW()
    FROM next_batch nb
    WHERE o.id = nb.id
    RETURNING o.*;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp;

REVOKE ALL ON FUNCTION public.claim_pending_whatsapp_outbox(UUID, INT, INT) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.claim_pending_whatsapp_outbox(UUID, INT, INT) TO service_role;


-- ── 4. Atomic Worker Completion RPC (service_role only) ──────────────────────
CREATE OR REPLACE FUNCTION public.complete_whatsapp_outbox(
    p_id UUID,
    p_success BOOLEAN,
    p_error TEXT DEFAULT NULL
) RETURNS JSONB AS $$
DECLARE
    v_row public.whatsapp_outbox;
    v_next_status VARCHAR(20);
BEGIN
    IF NULLIF(auth.role(), '') IS NOT NULL AND auth.role() <> 'service_role' THEN
        RAISE EXCEPTION 'Security violation: service_role required';
    END IF;

    SELECT * INTO v_row
    FROM public.whatsapp_outbox
    WHERE id = p_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RETURN jsonb_build_object('found', false, 'id', p_id);
    END IF;

    IF p_success THEN
        v_next_status := 'sent';
        UPDATE public.whatsapp_outbox
        SET status = 'sent',
            sent_at = NOW(),
            last_error = NULL,
            updated_at = NOW()
        WHERE id = p_id;
    ELSE
        IF v_row.expires_at <= NOW() THEN
            v_next_status := 'expired';
        ELSIF v_row.attempts >= v_row.max_attempts THEN
            v_next_status := 'failed';
        ELSE
            v_next_status := 'pending';
        END IF;

        UPDATE public.whatsapp_outbox
        SET status = v_next_status,
            last_error = LEFT(COALESCE(p_error, 'WhatsApp delivery failed'), 1000),
            updated_at = NOW()
        WHERE id = p_id;
    END IF;

    RETURN jsonb_build_object(
        'found', true,
        'id', p_id,
        'status', v_next_status,
        'attempts', v_row.attempts
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp;

REVOKE ALL ON FUNCTION public.complete_whatsapp_outbox(UUID, BOOLEAN, TEXT) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.complete_whatsapp_outbox(UUID, BOOLEAN, TEXT) TO service_role;


-- ── 5. Upgrade Weekly & Monthly Summary Engine to Enqueue into Outbox ────────
-- Replaces legacy pg_net Heroku webhook calls so scheduled summaries deliver
-- through the local Hermes WhatsApp gateway without requiring a public URL.
CREATE OR REPLACE FUNCTION public.generate_summary_notifications(p_period TEXT DEFAULT 'weekly')
RETURNS VOID AS $$
DECLARE
    v_family RECORD;
    v_category RECORD;
    v_total_spent NUMERIC;
    v_total_income NUMERIC;
    v_start_date DATE;
    v_end_date DATE;
    v_message TEXT;
    v_title TEXT;
    v_event_type VARCHAR(64);
    v_idempotency_key VARCHAR(128);
    v_category_breakdown TEXT;
    v_currency_formatter CONSTANT TEXT := 'FM999,999,999,999';
BEGIN
    IF p_period = 'monthly' THEN
        v_start_date := date_trunc('month', CURRENT_DATE - INTERVAL '1 month')::DATE;
        v_end_date := (date_trunc('month', CURRENT_DATE) - INTERVAL '1 day')::DATE;
        v_title := '📊 *Monthly Family Finance Summary* 📊';
        v_event_type := 'monthly_summary';
    ELSE
        v_end_date := CURRENT_DATE;
        v_start_date := v_end_date - INTERVAL '6 days';
        v_title := '📊 *Weekly Family Finance Summary* 📊';
        v_event_type := 'weekly_summary';
    END IF;

    v_idempotency_key := v_event_type || ':' || to_char(v_end_date, 'YYYY-MM-DD');

    FOR v_family IN
        SELECT id, name, whatsapp_group_id
        FROM public.families
        WHERE whatsapp_group_id IS NOT NULL
          AND length(trim(whatsapp_group_id)) > 0
    LOOP
        v_total_spent := 0;
        v_total_income := 0;
        v_category_breakdown := '';

        SELECT COALESCE(SUM(amount), 0) INTO v_total_income
        FROM public.transactions
        WHERE family_id = v_family.id
          AND type = 'income'
          AND transaction_date >= v_start_date
          AND transaction_date <= v_end_date;

        FOR v_category IN
            SELECT c.name AS cat_name, COALESCE(SUM(t.amount), 0) AS cat_total
            FROM public.transactions t
            JOIN public.categories c ON t.category_id = c.id
            WHERE t.family_id = v_family.id
              AND t.type = 'expense'
              AND t.transaction_date >= v_start_date
              AND t.transaction_date <= v_end_date
            GROUP BY c.name
            ORDER BY cat_total DESC
        LOOP
            v_total_spent := v_total_spent + v_category.cat_total;
            v_category_breakdown := v_category_breakdown
                || '  • ' || v_category.cat_name
                || ': Rp ' || to_char(v_category.cat_total, v_currency_formatter)
                || E'\n';
        END LOOP;

        IF v_total_spent > 0 OR v_total_income > 0 THEN
            v_message := v_title || E'\n' ||
                         '*' || v_family.name || ' Family*' || E'\n' ||
                         '*Period:* ' || to_char(v_start_date, 'DD Mon YYYY') || ' to ' || to_char(v_end_date, 'DD Mon YYYY') || E'\n\n' ||
                         '💸 *Total Income:* + Rp ' || to_char(v_total_income, v_currency_formatter) || E'\n' ||
                         '🛒 *Total Spent:* - Rp ' || to_char(v_total_spent, v_currency_formatter) || E'\n\n';

            IF v_total_spent > 0 THEN
                v_message := v_message || '*Breakdown by Category:*' || E'\n' || v_category_breakdown || E'\n';
            END IF;

            v_message := v_message || 'Great job managing your budget this period! Open the FamFin app to see your full analytics.';

            INSERT INTO public.whatsapp_outbox (
                family_id,
                event_type,
                target_type,
                target_group_id,
                message,
                idempotency_key,
                expires_at
            )
            VALUES (
                v_family.id,
                v_event_type,
                'group',
                trim(v_family.whatsapp_group_id),
                v_message,
                v_idempotency_key,
                NOW() + INTERVAL '24 hours'
            )
            ON CONFLICT (family_id, idempotency_key) WHERE idempotency_key IS NOT NULL
            DO NOTHING;
        END IF;
    END LOOP;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp;


-- ── 6. Add whatsapp_outbox to Supabase Realtime Publication ──────────────────
DO $$
BEGIN
    EXECUTE 'ALTER PUBLICATION supabase_realtime ADD TABLE public.whatsapp_outbox';
EXCEPTION
    WHEN OTHERS THEN
        NULL;
END
$$;
