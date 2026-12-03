"""Data demo untuk antarmuka: keluaran asli pipeline penuh (konfigurasi D), diputar ulang
dari jawaban model yang sudah direkam di data/cache. Tidak ada panggilan model baru dan
tidak ada butir buatan tangan.

Penilai dukungan menulis alasannya dalam bahasa Indonesia. Berkas demo bahasa Inggris tidak
memuat catatan itu; keputusan penilainya tetap dipakai. Berkas bahasa Indonesia memuatnya.

    python -m radar.demo
"""
from __future__ import annotations

import json
from pathlib import Path

from .alur import analisis_pasangan
from .model import adaptor as adaptor_bawaan

ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = ROOT / "data" / "demo"

PASANGAN = (
    {"id": "ndc-2021-2022", "bahasa": "en", "versi_lama": "2021", "versi_baru": "2022",
     "lama": "data/ndc/ndc-2021-target.txt", "baru": "data/ndc/ndc-2022-target.txt",
     "judul": {"en": "Indonesia NDC, 2021 to 2022 (public text)",
               "id": "NDC Indonesia, 2021 ke 2022 (teks publik)"}},
    {"id": "sint-01", "bahasa": "id", "versi_lama": "2023", "versi_baru": "2025",
     "lama": "data/sintetis/sint-01-lama.txt", "baru": "data/sintetis/sint-01-baru.txt",
     "judul": {"en": "Larasati city climate action plan, 2023 to 2025 (synthetic)",
               "id": "Rencana Aksi Iklim Kota Larasati, 2023 ke 2025 (sintetis)"}},
)

CATATAN = {
    "en": "Real output of the full pipeline, replayed from recorded model answers. The support judge writes "
          "its note in Indonesian, so the English file leaves that note out.",
    "id": "Keluaran asli pipeline penuh, diputar ulang dari jawaban model yang direkam.",
}


class _TanpaCatatanPenilai:
    """Adaptor yang sama, tetapi alasan penilai dikosongkan sebelum status diputuskan."""

    def __init__(self, adaptor):
        self._adaptor = adaptor

    def __getattr__(self, nama):
        return getattr(self._adaptor, nama)

    def judge_support(self, klaim, kutipan_lama, kutipan_baru):
        return {**self._adaptor.judge_support(klaim, kutipan_lama, kutipan_baru), "alasan": ""}


def _pasangan(p: dict, keluaran: str, adaptor) -> dict:
    lama, baru = ((ROOT / p[k]).read_text(encoding="utf-8") for k in ("lama", "baru"))
    hasil = analisis_pasangan(lama, baru, p["bahasa"], "D", adaptor, keluaran)
    return {"id": p["id"], "judul": p["judul"][keluaran], "bahasa": p["bahasa"],
            "versi_lama": p["versi_lama"], "versi_baru": p["versi_baru"], "teks_lama": lama, "teks_baru": baru,
            "perubahan": hasil["perubahan"], "buatan_tangan": [], "sumber_butir": "pipeline"}


def bangun_demo(keluaran: str = "en", adaptor=None) -> dict:
    a = adaptor or adaptor_bawaan()
    if a.k.mode != "contoh":
        raise RuntimeError("data demo hanya dibangun dari jawaban yang direkam (TROTH_MODE=contoh)")
    if keluaran == "en":
        a = _TanpaCatatanPenilai(a)
    return {"versi_demo": 1, "catatan": CATATAN[keluaran],
            "pasangan": [_pasangan(p, keluaran, a) for p in PASANGAN]}


if __name__ == "__main__":
    for bahasa, nama in (("en", "demo.json"), ("id", "demo.id.json")):
        tujuan = DEMO_DIR / nama
        tujuan.write_text(json.dumps(bangun_demo(bahasa), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("ditulis", tujuan)
