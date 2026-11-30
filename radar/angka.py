"""Normalisasi angka dan perbandingan nilai (modul Pledge).

LLM hanya menulis teks angka (misalnya "31,89%"). Modul ini menghitung jumlah dan
satuannya. Pemisah desimal dan ribuan berbeda antara Indonesia dan Inggris, jadi
angka yang ambigu (misalnya "1.000") ditandai perlu_ditinjau kecuali bahasa diberikan.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

_NUM = r"\d[\d.,]*\d|\d"
_PERSEN = r"%|persen|percent|percentage|per cent"
_KALI = {"ribu": 1e3, "thousand": 1e3, "juta": 1e6, "million": 1e6, "miliar": 1e9, "milyar": 1e9, "billion": 1e9}
_BUKAN_SATUAN = {"dari", "of", "by", "pada", "on", "in", "di", "dan", "and", "atau", "or", "dengan", "with",
                 "sampai", "hingga", "to", "yang", "that", "pada", "untuk", "for", "dibanding", "from"}


@dataclass
class Angka:
    jumlah: Optional[float]
    satuan: Optional[str]
    status: str = "ok"  # "ok" atau "perlu_ditinjau"
    batas_bawah: Optional[float] = None
    batas_atas: Optional[float] = None
    langkah: list = field(default_factory=list)


def _ke_float(tok: str, bahasa: str):
    """Kembalikan (nilai, ambigu, catatan)."""
    if "," in tok and "." in tok:
        desimal = "," if tok.rfind(",") > tok.rfind(".") else "."
        ribuan = "." if desimal == "," else ","
        return float(tok.replace(ribuan, "").replace(desimal, ".")), False, f"pemisah desimal '{desimal}'"
    for sep in (",", "."):
        if sep in tok:
            bagian = tok.split(sep)
            semua_tiga = all(len(b) == 3 for b in bagian[1:]) and 1 <= len(bagian[0]) <= 3
            if len(bagian) > 2 and semua_tiga:
                return float(tok.replace(sep, "")), False, f"'{sep}' sebagai pemisah ribuan (berulang)"
            if len(bagian) == 2 and len(bagian[1]) == 3 and 1 <= len(bagian[0]) <= 3:
                if bahasa == "auto":
                    return None, True, f"'{tok}' ambigu: ribuan atau desimal"
                ribuan_sep = "." if bahasa == "id" else ","
                if sep == ribuan_sep:
                    return float(tok.replace(sep, "")), False, f"bahasa {bahasa}: '{sep}' ribuan"
                return float(tok.replace(sep, ".")), False, f"bahasa {bahasa}: '{sep}' desimal"
            return float(tok.replace(sep, ".")), False, f"'{sep}' sebagai desimal"
    return float(tok), False, "bilangan bulat"


def baca_angka(teks: str, bahasa: str = "auto") -> Angka:
    """Baca satu angka atau rentang dari teks. bahasa: auto, id, atau en."""
    s = teks.strip().lower()
    m_rentang = re.search(
        rf"({_NUM}) ?(?:{_PERSEN})? ?(?:-|–|sampai|hingga|to) ?({_NUM}) ?({_PERSEN})?", s)
    m = m_rentang or re.search(rf"({_NUM})", s)
    if not m:
        return Angka(None, None, "perlu_ditinjau", langkah=["tidak ada angka dalam teks"])
    langkah, ambigu = [], False
    nilai = []
    n_tok = 2 if m_rentang else 1
    for i in range(1, n_tok + 1):
        v, amb, cat = _ke_float(m[i], bahasa)
        ambigu = ambigu or amb
        nilai.append(v)
        langkah.append(f"'{m[i]}': {cat}")
    sisa = s[m.end():].strip()
    satuan = None
    if re.search(_PERSEN, s[m.start():m.end()] + " " + sisa[:12]):
        satuan = "persen"
    else:
        kata = re.findall(r"[a-z][a-z0-9]*", sisa)
        pengali = 1.0
        if kata and kata[0] in _KALI:
            pengali = _KALI[kata[0]]
            kata = kata[1:]
            langkah.append(f"pengali {pengali:g}")
        nilai = [v * pengali if v is not None else None for v in nilai]
        if kata and kata[0] not in _BUKAN_SATUAN:
            satuan = kata[0]
    if ambigu:
        return Angka(None, satuan, "perlu_ditinjau", langkah=langkah + ["isi bahasa=id atau en untuk memutuskan"])
    if m_rentang:
        return Angka(None, satuan, "ok", batas_bawah=nilai[0], batas_atas=nilai[1], langkah=langkah)
    return Angka(nilai[0], satuan, "ok", langkah=langkah)


def bandingkan(a: Angka, b: Angka, toleransi: float = 0.01) -> dict:
    """Bandingkan dua angka dalam satuan yang sama. Selisih diukur sebagai b dikurangi a."""
    if a.status != "ok" or b.status != "ok":
        return {"sama": None, "alasan": "salah satu angka perlu ditinjau"}
    if a.satuan != b.satuan:
        return {"sama": False, "satuan_beda": True, "dari": a.satuan, "ke": b.satuan}
    if a.jumlah is None or b.jumlah is None:
        bawah = abs((b.batas_bawah or 0) - (a.batas_bawah or 0)) if a.batas_bawah is not None and b.batas_bawah is not None else None
        atas = abs((b.batas_atas or 0) - (a.batas_atas or 0)) if a.batas_atas is not None and b.batas_atas is not None else None
        if bawah is None or atas is None:
            return {"sama": None, "alasan": "satu sisi rentang dan sisi lain angka tunggal"}
        return {"sama": bawah <= toleransi and atas <= toleransi, "rentang": True}
    selisih = round(b.jumlah - a.jumlah, 10)
    arah = "sama" if abs(selisih) <= toleransi else ("naik" if selisih > 0 else "turun")
    return {"sama": arah == "sama", "arah": arah, "selisih": selisih, "toleransi": toleransi}
