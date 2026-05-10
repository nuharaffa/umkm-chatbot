import os
import json
import httpx
from google.genai import types

EXTERNAL_API_URL = os.environ.get("EXTERNAL_API_URL", "https://api.nuharaffa.com")


# --- Tool Declarations for Gemini Function Calling ---

tool_declarations = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="check_availability",
            description="Cek ketersediaan tanggal untuk pemesanan kue.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "tanggal": {
                        "type": "string",
                        "description": "Tanggal acara dalam format YYYY-MM-DD",
                    }
                },
                "required": ["tanggal"],
            },
        ),
        types.FunctionDeclaration(
            name="create_booking",
            description="Buat booking pesanan kue baru setelah semua data lengkap dan user konfirmasi. Mengembalikan order_id dan order_page_url untuk pembayaran.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "nama": {"type": "string", "description": "Nama pemesan"},
                    "no_wa": {"type": "string", "description": "Nomor WhatsApp pemesan"},
                    "product_name": {"type": "string", "description": "Nama produk yang dipesan"},
                    "tanggal_acara": {
                        "type": "string",
                        "description": "Tanggal acara format YYYY-MM-DD",
                    },
                    "total_harga": {
                        "type": "integer",
                        "description": "Total harga dalam rupiah",
                    },
                    "nominal_dp": {
                        "type": "integer",
                        "description": "Nominal DP (50% total harga) dalam rupiah",
                    },
                },
                "required": [
                    "nama",
                    "no_wa",
                    "product_name",
                    "tanggal_acara",
                    "total_harga",
                    "nominal_dp",
                ],
            },
        ),
        types.FunctionDeclaration(
            name="get_order_status",
            description="Cek status pesanan berdasarkan nomor WhatsApp.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "no_wa": {
                        "type": "string",
                        "description": "Nomor WhatsApp yang dipakai saat pesan",
                    }
                },
                "required": ["no_wa"],
            },
        ),
    ]
)


async def execute_tool_call(function_call: types.FunctionCall) -> dict:
    name = function_call.name
    args = dict(function_call.args) if function_call.args else {}

    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0)) as http:
        if name == "check_availability":
            resp = await http.get(
                f"{EXTERNAL_API_URL}/api/availability",
                params={"tanggal": args["tanggal"]},
            )
            resp.raise_for_status()
            return resp.json()

        elif name == "create_booking":
            resp = await http.post(
                f"{EXTERNAL_API_URL}/api/bookings",
                json=args,
            )
            resp.raise_for_status()
            return resp.json()

        elif name == "get_order_status":
            resp = await http.get(
                f"{EXTERNAL_API_URL}/api/orders/status",
                params={"no_wa": args["no_wa"]},
            )
            resp.raise_for_status()
            return resp.json()

    return {"error": f"Unknown tool: {name}"}
