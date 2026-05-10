# Solusi Chatbot 24 Jam FREE untuk UMKM

Chatbot AI berbasis RAG yang menjawab pertanyaan pelanggan berdasarkan dokumen bisnis kamu — akurat, tidak mengarang, dan mengarahkan ke halaman order. **100% gratis untuk deploy.**

> Dibangun oleh [Nuharaffa](https://github.com/nuharaffa) - solusi nyata untuk scale up bisnis UMKM.

**Live:** **[umkm.nuharaffa.com](https://umkm.nuharaffa.com)**

<img width="600" height=auto alt="image" src="https://github.com/user-attachments/assets/c45daf55-c54e-4792-baa9-a312959cc80d" />

---

## Fitur

- **Pure RAG** — Jawaban hanya dari dokumen bisnis, tidak mengarang
- **Konfigurasi via `.env`** — Nama bisnis, chatbot, WhatsApp, order URL
- **Dokumen custom** — Taruh `.txt` di `ingest/docs/`, jalankan ingest
- **Deploy gratis** — Google Cloud Run free tier
- **Embeddable** — Widget chat siap ditanamkan di website mana pun

---

## Tech Stack

| Layer | Teknologi |
|---|---|
| LLM | Gemini 2.5 Flash Lite |
| Embedding | Gemini Embedding 001 |
| Vector DB | Qdrant Cloud (free) |
| Backend | Python + FastAPI |
| Deploy | Google Cloud Run (free) |

---

## Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/nuharaffa/umkm-chatbot.git
cd umkm-chatbot
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Konfigurasi `.env`

```bash
cp .env.example .env
```

```env
GEMINI_KEY=your_key              # aistudio.google.com (gratis)
QDRANT_URL=https://xxx.qdrant.io # cloud.qdrant.io (gratis 1GB)
QDRANT_KEY=your_key
INTERNAL_API_KEY=your_secret
BUSINESS_NAME=Nama Toko
BUSINESS_TYPE=toko
CHATBOT_NAME=Nama Bot
OWNER_NAME=Nama Pemilik
ORDER_PAGE_URL=https://website-kamu.com/order
WHATSAPP_NUMBER=628xxxxxxxxxx
CORS_ORIGINS=https://website-kamu.com
```

### 3. Siapkan Dokumen & Ingest

Taruh file `.txt` di `ingest/docs/` (menu, FAQ, cara pesan, dll), lalu:

```bash
python ingest/ingest.py
```

### 4. Jalankan Lokal

```bash
uvicorn app.main:app --reload --port 8000
```

### 5. Deploy ke Cloud Run (Gratis)

```bash
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com

# Buat secrets
echo -n "your_gemini_key" | gcloud secrets create GEMINI_KEY --data-file=-
echo -n "your_qdrant_url" | gcloud secrets create QDRANT_URL --data-file=-
echo -n "your_qdrant_key" | gcloud secrets create QDRANT_KEY --data-file=-
echo -n "your_internal_key" | gcloud secrets create INTERNAL_API_KEY --data-file=-

# Grant akses
PROJECT_NUM=$(gcloud projects describe YOUR_PROJECT_ID --format="value(projectNumber)")
for SECRET in GEMINI_KEY QDRANT_URL QDRANT_KEY INTERNAL_API_KEY; do
  gcloud secrets add-iam-policy-binding $SECRET \
    --member serviceAccount:${PROJECT_NUM}-compute@developer.gserviceaccount.com \
    --role roles/secretmanager.secretAccessor
done

# Build & Deploy
gcloud builds submit --tag asia-southeast2-docker.pkg.dev/YOUR_PROJECT_ID/cloud-run-source-deploy/umkm-chatbot
gcloud run deploy umkm-chatbot \
  --image asia-southeast2-docker.pkg.dev/YOUR_PROJECT_ID/cloud-run-source-deploy/umkm-chatbot \
  --region asia-southeast2 --platform managed --allow-unauthenticated \
  --port 8080 --memory 512Mi --cpu 1 --min-instances 0 --max-instances 2 \
  --set-env-vars "BUSINESS_NAME=Nama Toko,BUSINESS_TYPE=toko,CHATBOT_NAME=Nama Bot,OWNER_NAME=Nama Owner,ORDER_PAGE_URL=https://website-kamu.com/order,WHATSAPP_NUMBER=628xxx,CORS_ORIGINS=https://website-kamu.com" \
  --set-secrets "GEMINI_KEY=GEMINI_KEY:latest,QDRANT_URL=QDRANT_URL:latest,QDRANT_KEY=QDRANT_KEY:latest,INTERNAL_API_KEY=INTERNAL_API_KEY:latest"
```

### 6. Embed Widget di Website

```html
<link rel="stylesheet" href="https://your-chatbot-url/widget/style.css">
<script src="https://your-chatbot-url/widget/chat.js"
  data-api-url="https://your-chatbot-url"
  data-chatbot-name="Nama Bot"
  data-business-name="Nama Toko"
></script>
```

---

## API

| Endpoint | Method | Deskripsi |
|---|---|---|
| `/chat` | POST | Kirim pesan → `{"message":"...", "history":[...]}` → `{"answer":"..."}` |
| `/health` | GET | Cek status → `{"status":"ok"}` |

---

## Environment Variables

| Variable | Wajib | Keterangan |
|---|---|---|
| `GEMINI_KEY` | ✅ | Google Gemini API key |
| `QDRANT_URL` | ✅ | URL cluster Qdrant Cloud |
| `QDRANT_KEY` | ✅ | API key Qdrant Cloud |
| `INTERNAL_API_KEY` | ⬜ | Secret key auth (opsional) |
| `BUSINESS_NAME` | ✅ | Nama bisnis |
| `BUSINESS_TYPE` | ✅ | Jenis bisnis |
| `CHATBOT_NAME` | ✅ | Nama chatbot |
| `OWNER_NAME` | ⬜ | Nama pemilik |
| `OWNER_PROFILE` | ⬜ | Deskripsi pemilik |
| `ORDER_PAGE_URL` | ⬜ | URL halaman order |
| `WHATSAPP_NUMBER` | ⬜ | WhatsApp bisnis (628xxx) |
| `CORS_ORIGINS` | ✅ | Domain yang diizinkan |

---

## Rencana Pengembangan

- **Integrasi WhatsApp** — Kompatibilitas dengan WAHA, WhatsApp Business API, dan platform WA lainnya agar chatbot bisa melayani pelanggan langsung dari WhatsApp
- **Multi-bahasa** — Dukungan bahasa Inggris dan bahasa daerah
- **Analytics dashboard** — Tracking pertanyaan frequent & insight pelanggan
- **Multi-format dokumen** — Dukungan PDF, DOCX, dan URL scraping

---

## Lisensi

MIT License — bebas digunakan, dimodifikasi, dan didistribusikan.

---

*Dibuat dengan ❤️ oleh [Nuharaffa](https://github.com/nuharaffa)*
