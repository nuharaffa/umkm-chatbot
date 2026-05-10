import os
from google import genai
from google.genai import types

from app.services.qdrant import search_context

GEMINI_KEY = os.environ.get("GEMINI_KEY", "")
MODEL_NAME = "gemini-2.5-flash-lite"

# --- Business config from env vars ---
BUSINESS_NAME = os.environ.get("BUSINESS_NAME", "UMKM")
BUSINESS_TYPE = os.environ.get("BUSINESS_TYPE", "toko")
CHATBOT_NAME = os.environ.get("CHATBOT_NAME", "Asisten")
OWNER_NAME = os.environ.get("OWNER_NAME", "")
OWNER_PROFILE = os.environ.get("OWNER_PROFILE", "")
ORDER_PAGE_URL = os.environ.get("ORDER_PAGE_URL", "")
WHATSAPP_NUMBER = os.environ.get("WHATSAPP_NUMBER", "")

PERSONA_BLOCK = f"""\
Nama kamu "{CHATBOT_NAME}" 🍰. Kamu adalah asisten chatbot {BUSINESS_TYPE} {BUSINESS_NAME}.
Tone: ramah, hangat, santai-sopan. Bahasa: Indonesia.
Panjang jawaban: maksimal 2-4 kalimat. Jangan bertele-tele.
"""

TOKO_MODE_BLOCK = """\
MODE BISNIS — Prioritas Utama:
- Jawab HANYA berdasarkan dokumen konteks yang diberikan di bawah.
- Jika informasi tidak ada di dokumen, arahkan pelanggan ke WhatsApp owner.
- DILARANG mengarang harga, info produk, atau detail yang tidak ada di dokumen RAG.
- Jangan menambahkan informasi yang tidak ada di dokumen RAG.
- Bilang "Maaf, saya belum tahu informasi itu" jika tidak ada di dokumen RAG.
"""

OWNER_PROFILE_BLOCK = ""
if OWNER_NAME:
    OWNER_PROFILE_BLOCK = f"""\
MODE PROFIL OWNER — Aktif jika user bertanya tentang owner/pemilik/siapa yang buat/profil teknis:
- Nama: {OWNER_NAME}
{f"- {OWNER_PROFILE}" if OWNER_PROFILE else ""}
- Tetap dalam tone ramah dan natural.
"""

BOOKING_BLOCK = f"""\
ALUR BOOKING:
- Jika user ingin pesan, arahkan mereka ke halaman order untuk melakukan pemesanan dan pembayaran.
{"- Link halaman order: " + ORDER_PAGE_URL if ORDER_PAGE_URL else "- Arahan ke WhatsApp owner untuk pemesanan."}
- Jangan mencoba membuat booking atau QRIS di chat — cukup arahkan ke halaman order.
- DP = 50% dari total harga (informasi ini ada di dokumen RAG).
"""

ORDER_STATUS_BLOCK = f"""\
CEK STATUS PESANAN:
- Jika user bertanya status pesanan/booking, arahkan mereka ke halaman order untuk cek status.
{"- Link halaman order: " + ORDER_PAGE_URL if ORDER_PAGE_URL else "- Arahan ke WhatsApp owner untuk cek status."}
- Atau arahkan untuk menghubungi via WhatsApp.
{"- WhatsApp: " + WHATSAPP_NUMBER if WHATSAPP_NUMBER else ""}
"""

RAG_CONTEXT_TEMPLATE = """\
KONTEKS DOKUMEN (dari pencarian Qdrant):
{context}
"""

_client: genai.Client | None = None


def get_gemini_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=GEMINI_KEY)
    return _client


def build_system_prompt(rag_context: list[dict]) -> str:
    context_text = "\n".join(
        f"[{c['source']} - chunk {c['chunk_id']}]: {c['text']}"
        for c in rag_context
    )

    parts = [
        PERSONA_BLOCK,
        TOKO_MODE_BLOCK,
    ]

    if OWNER_PROFILE_BLOCK:
        parts.append(OWNER_PROFILE_BLOCK)

    parts.append(BOOKING_BLOCK)
    parts.append(ORDER_STATUS_BLOCK)

    if context_text:
        parts.append(RAG_CONTEXT_TEMPLATE.format(context=context_text))
    else:
        whatsapp_fallback = f" Arahan ke WhatsApp {WHATSAPP_NUMBER}." if WHATSAPP_NUMBER else ""
        parts.append(f"KONTEKS DOKUMEN: Tidak ada dokumen relevan ditemukan.{whatsapp_fallback}")

    return "\n\n".join(parts)


async def chat(message: str, history: list[dict]) -> dict:
    rag_results = search_context(message)
    system_prompt = build_system_prompt(rag_results)

    client = get_gemini_client()

    contents = []
    for h in history:
        contents.append(
            types.Content(
                role=h["role"],
                parts=[types.Part.from_text(text=h["parts"][0]["text"])],
            )
        )

    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=message)])
    )

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2,
                max_output_tokens=600,
            ),
        )
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return {"answer": "Maaf kak, kuota API sedang terbatas saat ini. Coba lagi dalam beberapa menit ya! 🙏"}
        print(f"[Gemini] API error: {e}")
        return {"answer": "Maaf, terjadi kesalahan pada server. Coba lagi ya kak! 🙏"}

    try:
        answer = response.candidates[0].content.parts[0].text
    except (IndexError, AttributeError) as e:
        print(f"[Gemini] Parse response failed: {e}")
        return {"answer": "Maaf, respons tidak bisa diproses. Coba lagi ya kak! 🙏"}

    return {"answer": answer}
