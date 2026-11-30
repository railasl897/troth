"""Uji jalur SDK google-genai yang sebenarnya, terhadap server HTTP lokal palsu.
Memastikan nama dan bentuk parameter diterima serta diserialisasi SDK. Tidak memakai jaringan
luar dan tidak membuktikan perilaku server Google. Dilewati bila google-genai belum terpasang."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from radar import model as M

genai = pytest.importorskip("google.genai")


def _server(jawaban: str):
    diambil = []

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            badan = self.rfile.read(int(self.headers.get("content-length", 0)))
            diambil.append(json.loads(badan))
            keluar = json.dumps({"id": "int_1", "status": "completed", "model": "gemini-4-hydrogen", "object": "interaction",
                                 "steps": [{"type": "model_output", "content": [{"type": "text", "text": jawaban}]}],
                                 "usage": {"total_tokens": 10}}).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(keluar)))
            self.end_headers()
            self.wfile.write(keluar)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, diambil


def test_sdk_menerima_dan_mengirim_parameter_adaptor():
    srv, diambil = _server(json.dumps({"alasan": "ok", "dukungan": "mendukung"}))
    try:
        klien = genai.Client(api_key="kunci-palsu", http_options={"base_url": f"http://127.0.0.1:{srv.server_address[1]}"})
        k = M.Konfigurasi(mode="gemini", thinking="low", maks_coba_jaringan=1)
        teks = M.PenyediaGemini(k, klien=klien).hasilkan(
            sistem="SISTEM", pesan="PESAN", skema={"type": "object"}, model="gemini-4-hydrogen")
    finally:
        srv.shutdown()
    assert json.loads(teks)["dukungan"] == "mendukung"
    b = diambil[0]
    assert b["model"] == "gemini-4-hydrogen" and b["input"] == "PESAN" and b["system_instruction"] == "SISTEM"
    assert b["generation_config"] == {"temperature": 0.0, "thinking_level": "low"}
    assert b["response_format"] == {"type": "text", "mime_type": "application/json", "schema": {"type": "object"}}
    assert b["store"] is False
