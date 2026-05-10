# UMKM Chatbot 🍰

**AI Chatbot siap pakai untuk UMKM Indonesia** — berbasis RAG (Retrieval-Augmented Generation) dengan Gemini sebagai LLM dan Qdrant sebagai vector database. Chatbot ini menjawab pertanyaan pelanggan berdasarkan dokumen bisnis yang kamu sediakan, lalu mengarahkan ke halaman order.

> Dibangun oleh [Nuharaffa](https://github.com/nuharaffa) sebagai capstone project kursus AI/ML — sekaligus solusi nyata untuk bisnis kuenya, Nuharaffa UMKM.

---

## Demo

🌐 Live: **[umkm.nuharaffa.com](https://umkm.nuharaffa.com)**

<img width="600" height=auto alt="image" src="https://github.com/user-attachments/assets/c45daf55-c54e-4792-baa9-a312959cc80d" />

---

## Fitur

- **Pure RAG** — Menjawab hanya berdasarkan dokumen bisnis yang diinput, tidak mengarang
- **Konfigurasi via env vars** — Nama bisnis, nama chatbot, WhatsApp, order page URL semua dari `.env`
- **Dokumen custom** — Cukup letakkan file `.txt` di `ingest/docs/` lalu jalankan ingest
- **Deploy ke Google Cloud Run** — Free tier
- **Embeddable** — Widget chat siap ditanamkan di website mana pun

---

## Tech Stack

| Layer | Teknologi |
|---|---|
| LLM | Google Gemini 2.5 Flash Lite |
| Embedding | Gemini Embedding 001 |
| Vector DB | Qdrant Cloud (free tier) |
| Backend | Python + FastAPI |
| Deploy | Google Cloud Run |

---

## Struktur Proyek

```
umkm-chatbot/
├── app/
│   ├── main.py               # FastAPI entrypoint + CORS
│   ├── routes/
│   │   └── chat.py           # POST /chat endpoint
│   ├── models/
│   │   └── schemas.py        # Request/Response schema
│   └── services/
│       ├── gemini.py         # LLM + system prompt builder (RAG)
│       └── qdrant.py         # Embed query + vector search
├── ingest/
│   ├── docs/                 # ← Letakkan dokumen bisnis kamu di sini (.txt)
│   └── ingest.py             # Script untuk ingest dokumen ke Qdrant
├── .env.example              # Template env vars
├── Dockerfile                # Docker image (Python 3.12)
└── requirements.txt
```

---

## Cara Menggunakan untuk UMKM Lain

### 1. Clone repo

```bash
git clone https://github.com/nuharaffa/umkm-chatbot.git
cd umkm-chatbot
```

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Buat file `.env`

```bash
cp .env.example .env
```

Edit `.env` sesuai bisnis kamu:

```env
# --- AI ---
GEMINI_KEY=your_gemini_api_key

# --- Vector DB ---
QDRANT_URL=https://your-cluster.qdrant.io
QDRANT_KEY=your_qdrant_api_key

# --- Auth ---
INTERNAL_API_KEY=your_random_secret_key

# --- Business Config (sesuaikan ini!) ---
BUSINESS_NAME=Nama Toko Kamu
BUSINESS_TYPE=toko/restoran/laundry/dll
CHATBOT_NAME=Nama Bot Kamu
OWNER_NAME=Nama Pemilik
OWNER_PROFILE=Profesi/Deskripsi Singkat Pemilik
ORDER_PAGE_URL=https://website-kamu.com/order
WHATSAPP_NUMBER=628xxxxxxxxxx

# --- CORS ---
CORS_ORIGINS=http://localhost:3000,https://website-kamu.com
```

**Cara dapat API key:**
- `GEMINI_KEY`: [aistudio.google.com](https://aistudio.google.com) → Get API Key (gratis)
- `QDRANT_URL` + `QDRANT_KEY`: [cloud.qdrant.io](https://cloud.qdrant.io) → Create Cluster (gratis 1GB)

---

### 4. Siapkan Dokumen Bisnis (RAG)

Buat file `.txt` di folder `ingest/docs/` berisi informasi bisnis kamu. Contoh:

**`ingest/docs/menu.txt`**
```
# Menu & Harga — Toko Kamu

Produk A: Rp 50.000
Produk B: Rp 75.000
...
```

**`ingest/docs/cara_pesan.txt`**
```
# Cara Pemesanan

1. Hubungi via WhatsApp ...
2. DP 50% di muka
...
```

**`ingest/docs/faq.txt`**
```
# FAQ

Q: Berapa lama waktu pengerjaan?
A: 3-5 hari kerja
...
```

> Tidak ada batasan jumlah file. Semua file `.txt` di folder `docs/` akan di-ingest.

---

### 5. Ingest Dokumen ke Qdrant

```bash
python ingest/ingest.py
```

Output:
```
Collection 'chatbot_docs' created (size=3072).
menu.txt: 3 chunks
cara_pesan.txt: 2 chunks
faq.txt: 4 chunks
Done! Total 9 vectors ingested to 'chatbot_docs'.
```

> Jalankan ulang perintah ini setiap kali dokumen diupdate.

---

### 6. Jalankan Lokal (Testing)

```bash
uvicorn app.main:app --reload --port 8000
```

Test:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"halo","history":[]}'
```

---

### 7. Deploy ke Google Cloud Run

#### Prasyarat
- Punya akun [Google Cloud](https://console.cloud.google.com)
- Install [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) atau gunakan [Cloud Shell](https://shell.cloud.google.com) (tanpa install)

#### Langkah deploy

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Enable API (sekali saja)
gcloud services enable run.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com

# Buat secrets untuk API key sensitif
echo -n "your_gemini_key" | gcloud secrets create GEMINI_KEY --data-file=-
echo -n "your_qdrant_url" | gcloud secrets create QDRANT_URL --data-file=-
echo -n "your_qdrant_key" | gcloud secrets create QDRANT_KEY --data-file=-
echo -n "your_internal_key" | gcloud secrets create INTERNAL_API_KEY --data-file=-

# Grant akses Cloud Run ke secrets
PROJECT_NUM=$(gcloud projects describe YOUR_PROJECT_ID --format="value(projectNumber)")
for SECRET in GEMINI_KEY QDRANT_URL QDRANT_KEY INTERNAL_API_KEY; do
  gcloud secrets add-iam-policy-binding $SECRET \
    --member serviceAccount:${PROJECT_NUM}-compute@developer.gserviceaccount.com \
    --role roles/secretmanager.secretAccessor
done

# Build Docker image
gcloud builds submit --tag asia-southeast2-docker.pkg.dev/YOUR_PROJECT_ID/cloud-run-source-deploy/umkm-chatbot

# Deploy ke Cloud Run
gcloud run deploy umkm-chatbot \
  --image asia-southeast2-docker.pkg.dev/YOUR_PROJECT_ID/cloud-run-source-deploy/umkm-chatbot \
  --region asia-southeast2 \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 2 \
  --set-env-vars "BUSINESS_NAME=Nama Toko,BUSINESS_TYPE=toko,CHATBOT_NAME=Nama Bot,OWNER_NAME=Nama Owner,ORDER_PAGE_URL=https://website-kamu.com/order,WHATSAPP_NUMBER=628xxx,CORS_ORIGINS=https://website-kamu.com" \
  --set-secrets "GEMINI_KEY=GEMINI_KEY:latest,QDRANT_URL=QDRANT_URL:latest,QDRANT_KEY=QDRANT_KEY:latest,INTERNAL_API_KEY=INTERNAL_API_KEY:latest"
```

Setelah deploy, kamu dapat URL seperti:
```
https://umkm-chatbot-xxxxxxxxxx-et.a.run.app
```

#### Update kode

```bash
gcloud builds submit --tag asia-southeast2-docker.pkg.dev/YOUR_PROJECT_ID/cloud-run-source-deploy/umkm-chatbot
gcloud run deploy umkm-chatbot --image asia-southeast2-docker.pkg.dev/YOUR_PROJECT_ID/cloud-run-source-deploy/umkm-chatbot --region asia-southeast2
```

---

### 8. Embed Widget di Website

Setelah chatbot di-deploy, embed widget chat di website UMKM kamu. Tambahkan script berikut sebelum tag `</body>`:

```html
<!-- UMKM Chatbot Widget -->
<link rel="stylesheet" href="https://umkm-chatbot-xxxxxxxxxx-et.a.run.app/widget/style.css">
<script
  src="https://umkm-chatbot-xxxxxxxxxx-et.a.run.app/widget/chat.js"
  data-api-url="https://umkm-chatbot-xxxxxxxxxx-et.a.run.app"
  data-chatbot-name="Nama Bot"
  data-business-name="Nama Toko"
></script>
```

> Atau integrasikan endpoint `/chat` ke dalam framework frontend pilihanmu (React, Vue, plain JS, dll).

#### Contoh integrasi manual (plain JS)

```html
<script>
async function sendMessage(message) {
  const response = await fetch('https://umkm-chatbot-xxxxxxxxxx-et.a.run.app/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, history: [] })
  });
  const data = await response.json();
  console.log(data.answer);
}

sendMessage('Halo, apa menu tersedia?');
</script>
```

---

## API Reference

### `POST /chat`

Kirim pesan ke chatbot.

**Request:**
```json
{
  "message": "Berapa harga produk A?",
  "history": [
    {
      "role": "user",
      "parts": [{"text": "halo"}]
    },
    {
      "role": "model",
      "parts": [{"text": "Halo! Ada yang bisa saya bantu?"}]
    }
  ]
}
```

**Response:**
```json
{
  "answer": "Produk A seharga Rp 50.000 kak 😊"
}
```

### `GET /health`

Cek status service.

**Response:**
```json
{
  "status": "ok",
  "service": "umkm-chatbot"
}
```

---

## Environment Variables

| Variable | Wajib | Keterangan |
|---|---|---|
| `GEMINI_KEY` | ✅ | Google Gemini API key |
| `QDRANT_URL` | ✅ | URL cluster Qdrant Cloud |
| `QDRANT_KEY` | ✅ | API key Qdrant Cloud |
| `INTERNAL_API_KEY` | ⬜ | Secret key untuk auth endpoint (opsional) |
| `BUSINESS_NAME` | ✅ | Nama bisnis UMKM |
| `BUSINESS_TYPE` | ✅ | Jenis bisnis (toko kue, restoran, dll) |
| `CHATBOT_NAME` | ✅ | Nama chatbot yang ditampilkan ke user |
| `OWNER_NAME` | ⬜ | Nama pemilik bisnis |
| `OWNER_PROFILE` | ⬜ | Deskripsi singkat pemilik |
| `ORDER_PAGE_URL` | ⬜ | URL halaman order untuk redirect pemesanan |
| `WHATSAPP_NUMBER` | ⬜ | Nomor WhatsApp bisnis (format: 628xxx) |
| `CORS_ORIGINS` | ✅ | Daftar domain yang diizinkan (pisah koma) |

---

## Lisensi

MIT License — bebas digunakan, dimodifikasi, dan didistribusikan.

---

*Dibuat dengan ❤️ oleh [Nuharaffa](https://github.com/nuharaffa)*
