"""Pemecah butir: memecah teks dokumen menjadi butir, satu butir satu calon komitmen.

Aturan, berurutan:
1. Ada baris bernomor dua tingkat ("2.1 ...", "2.2 ..."): hanya baris itu yang menjadi butir.
   Judul dokumen, judul bagian ("1. Latar belakang"), dan paragraf biasa dilewati.
2. Tidak ada, tetapi ada baris bernomor satu tingkat ("1. ..."): baris itu yang menjadi butir.
3. Tidak ada penomoran (mis. teks NDC): tiap paragraf (dipisah baris kosong) menjadi satu butir.

Id butir mengikuti skema/butir.schema.json: awalan-NNN, nomor urut dalam dokumen.
Pemecah tidak menilai apakah butir benar-benar komitmen; itu tugas extract (None bila bukan).
"""
from __future__ import annotations

import re
from typing import List, Optional

_DUA = re.compile(r"^\s*(\d+\.\d+)\s+(\S.*?)\s*$")
_SATU = re.compile(r"^\s*(\d+)\.\s+(\S.*?)\s*$")
_AWALAN = re.compile(r"^[a-z0-9]+$")
_PARAGRAF = re.compile(r"\n\s*\n")


def _butir(awalan, versi, halaman, urut, nomor, teks):
    return {"id": f"{awalan}-{urut:03d}", "versi": versi, "halaman": halaman,
            "nomor": nomor, "teks": teks}


def pecah_butir(teks: str, versi: str, awalan: str, halaman: Optional[int] = None) -> List[dict]:
    """Daftar butir {"id", "versi", "halaman", "nomor", "teks"} dalam urutan dokumen.

    awalan: huruf kecil/angka tanpa tanda hubung (mis. "v1", "ndc22").
    nomor: nomor asli di dokumen ("2.1"), atau None untuk mode paragraf.
    Argumen extract: teks -> teks_butir, id -> id_butir, versi, halaman.
    """
    if not _AWALAN.match(awalan):
        raise ValueError(f"awalan harus huruf kecil atau angka tanpa tanda hubung: {awalan!r}")
    isi = teks.replace("\r\n", "\n").replace("\r", "\n")
    baris = isi.split("\n")
    for pola in (_DUA, _SATU):
        cocok = [m for m in map(pola.match, baris) if m]
        if cocok:
            return [_butir(awalan, versi, halaman, i, m.group(1), m.group(2))
                    for i, m in enumerate(cocok, 1)]
    paragraf = [" ".join(p.split()) for p in _PARAGRAF.split(isi)]
    return [_butir(awalan, versi, halaman, i, None, p)
            for i, p in enumerate((p for p in paragraf if p), 1)]
