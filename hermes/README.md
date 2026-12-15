# Hermes Agent 2-Way WhatsApp Integration (Local PC / Zero Domain)

Integrasi ini menghubungkan **Final Finance Family (FamFin)** dengan **WhatsApp (Baileys QR)** milik **Hermes Agent** di PC lokal Anda **tanpa domain publik, tanpa Cloudflare Tunnel/ngrok, dan tanpa Heroku** untuk fitur WhatsApp.

## Arsitektur Singkat

1. **Arah 1 — FamFin → WhatsApp (Outbox Queue, TTL 24 Jam):**
   * Aplikasi Web (`yjsfinance.my.id`) dan laporan mingguan/bulanan (`pg_cron`) menulis pesan ke tabel `public.whatsapp_outbox` di Supabase (dilindungi RLS per `family_id`).
   * Gateway Hook `famfin-outbox` di dalam `hermes gateway` PC lokal menarik antrean keluar lewat HTTPS port `443` menggunakan RPC atomik `claim_pending_whatsapp_outbox`, lalu mengirimnya melalui bridge Baileys resmi Hermes.
   * Jika PC lokal sempat mati/sleep, pesan `< 24 jam` otomatis terkirim saat PC menyala lagi; pesan `> 24 jam` otomatis ditandai `expired`.
2. **Arah 2 — WhatsApp → Hermes → FamFin (2-Arah Interaktif):**
   * Plugin `famfin` mendaftarkan 11 tool terstruktur (`famfin_*`) dan skill `famfin-whatsapp` agar anggota keluarga bisa chat langsung di WhatsApp untuk cek saldo/ringkasan/budget, mencatat pemasukan/pengeluaran/transfer, dan mengelola Shopping Plan & item.

---

## Langkah Setup

### 1. Jalankan Migration Database di Supabase
Karena Ethernet kantor memblokir port `5432`, buka **Supabase Dashboard → SQL Editor** (HTTPS 443), lalu salin dan jalankan isi file:
- `supabase/migrations/000041_whatsapp_outbox_queue.sql`

*(Atau gunakan `npx supabase db push` via hotspot HP.)*

### 2. Pasang Plugin, Hook & Skill ke Hermes Lokal
Jalankan dari root repository:
```powershell
powershell -ExecutionPolicy Bypass -File .\hermes\install-local.ps1
```
Script ini akan:
- Menyalin `plugins/famfin`, `hooks/famfin-outbox`, dan `skills/famfin-whatsapp` ke `%LOCALAPPDATA%\hermes\`.
- Menambahkan toolset `famfin` ke `platform_toolsets.whatsapp` di `%LOCALAPPDATA%\hermes\config.yaml`.

### 3. Isi Variabel Lingkungan Lokal Hermes
Tambahkan 3 variabel wajib berikut ke `%LOCALAPPDATA%\hermes\.env` (**jangan pernah commit ke Git / masukkan ke frontend**):
```env
FAMFIN_SUPABASE_URL=https://<project-ref>.supabase.co
FAMFIN_SUPABASE_SERVICE_ROLE_KEY=<supabase-service-role-key>
FAMFIN_FAMILY_ID=<uuid-dari-tabel-public.families>

# Opsional:
FAMFIN_OUTBOX_POLL_SECONDS=5
FAMFIN_DEFAULT_MEMBER_ID=1
FAMFIN_TIMEZONE=Asia/Jakarta
```
> **Cara cek `FAMFIN_FAMILY_ID`:** jalankan `SELECT id, name FROM public.families;` di Supabase SQL Editor.

### 4. Aktifkan & Pairing WhatsApp (Baileys QR) di Hermes
1. Buka **Hermes Desktop → Channels / Messaging → WhatsApp**, atau jalankan di terminal:
   ```powershell
   hermes gateway setup
   ```
2. Aktifkan **WhatsApp (Baileys QR)**, scan QR dari HP WhatsApp bot/pribadi.
3. Atur allowlist agar hanya nomor anggota keluarga / grup keluarga yang bisa mengakses agent:
   - `WHATSAPP_ALLOWED_USERS=62812xxxx,62813xxxx`
   - Di `config.yaml` (atau pengaturan channel WhatsApp): set `group_policy: allowlist` dan masukkan Group ID keluarga (`...@g.us`).
4. Restart Hermes Gateway (`hermes gateway restart` atau melalui tombol restart di Hermes Desktop).

### 5. Hubungkan Group ID & Tes Pengiriman
1. Masukkan nomor WhatsApp Hermes ke **Grup Keluarga**, lalu kirim pesan (mention jika `require_mention: true`):
   > `berapa group id ini?`
2. Salin ID berakhiran `@g.us`, buka **FamFin → Settings → WhatsApp (Hermes Gateway)**, tempel dan klik **Save**.
3. Klik **Kirim Tes via Hermes** dan pantau status di daftar **Antrean Pengiriman Hermes Terbaru** (`pending` → `sent`).

---

## Contoh Perintah 2-Arah di WhatsApp

- `"Cek saldo semua akun dan ringkasan bulan ini"`
- `"Catat pengeluaran makan siang 45rb pakai GoPay"`
- `"Catat pemasukan gaji 10jt ke Bank BCA"`
- `"Transfer 500rb dari BCA ke OVO untuk belanja"`
- `"Cek sisa budget kategori Groceries bulan ini"`
- `"Lihat daftar belanja yang aktif"`
- `"Buat daftar belanja Superindo: susu 2 liter, telur 1 kg, beras 5 kg"`
- `"Tambahkan minyak goreng 2 liter ke daftar belanja Superindo"`
- `"Tandai susu sudah dibeli harga 38000"`
- `"Cek status antrean notifikasi WhatsApp"`
