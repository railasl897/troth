"""Tahap 5 alur Troth: aturan perubahan. Kode yang memutuskan jenis perubahan, bukan LLM.

Masukan: butir lama dan baru yang sudah dipasangkan (tahap 3, Dessi) dan butir tanpa
pasangan. Keluaran: daftar perubahan sesuai skema `perubahan` kecuali bidang `bukti`,
yang diisi tahap 6 (`radar.bukti`).

Tiap pasangan bisa menghasilkan lebih dari satu perubahan. Pasangan yang semua
bidangnya sama tidak menghasilkan apa-apa (sistem diam), kecuali diminta lewat
`sertakan_tanpa_perubahan`. Bila sebuah perbedaan tidak bisa diputuskan otomatis
(angka ambigu, ekspresi relatif tanpa jangkar, kewajiban yang tidak jelas), perubahan
tetap dilaporkan dengan `detail["perlu_ditinjau"]` berisi alasannya.
"""
from __future__ import annotations

import re
from datetime import date
from typing import Optional

from .angka import bandingkan
from .pesan import T
from .perkaya import hitung_nilai, hitung_tenggat

_WAJIB = re.compile(r"\b(wajib|diwajibkan|harus|mesti|shall|must|required to|is required|are required|obliged to)\b", re.I)
_UPAYA = re.compile(
    r"\b(berupaya|diupayakan|mengupayakan|berusaha|diusahakan|should|aims? to|endeavou?rs? to|strives? to|seeks? to)\b", re.I)
_BAU = re.compile(r"\b(bau|business[- ]as[- ]usual|bisnis seperti biasa)\b", re.I)
_TAHUN = re.compile(r"\b((?:19|20)\d{2})\b")
_RANK = {"diupayakan": 1, "wajib": 2}


def tingkat_kewajiban(kutipan: str) -> tuple:
    """Tingkat kewajiban menurut kamus kata: (tingkat, kata). Tanpa kata kunci: tidak_jelas.

    Bila kata wajib dan kata upaya muncul bersama ("wajib berupaya"), hasilnya diupayakan.
    "akan" dan "will" polos tidak dianggap kewajiban.
    """
    lunak = _UPAYA.search(kutipan)
    if lunak:
        return "diupayakan", lunak.group(0).lower()
    keras = _WAJIB.search(kutipan)
    if keras:
        return "wajib", keras.group(0).lower()
    return "tidak_jelas", None


def _selisih_bulan(a: str, b: str) -> int:
    da, db = date.fromisoformat(a), date.fromisoformat(b)
    return (db.year - da.year) * 12 + (db.month - da.month)


def _norm(teks: str) -> str:
    return " ".join(teks.lower().split())


def _rakit(jenis: str, lama: Optional[dict], baru: Optional[dict], detail: dict, langkah: list) -> dict:
    return {
        "jenis": jenis,
        "butir_lama": lama["id"] if lama else None,
        "butir_baru": baru["id"] if baru else None,
        "detail": detail,
        "kutipan_lama": lama["kutipan"] if lama else None,
        "kutipan_baru": baru["kutipan"] if baru else None,
        "langkah": langkah,
    }


# ---------- aturan per jenis: kembalikan (detail, langkah) bila ada perubahan, selain itu None ----------

def _aturan_nilai(lama, baru, bahasa, kel):
    a, b = hitung_nilai(lama, bahasa), hitung_nilai(baru, bahasa)
    if a is None and b is None:
        return None
    if a is None or b is None:
        ada = b if a is None else a
        detail = {"dari": a.jumlah if a else None, "ke": b.jumlah if b else None}
        langkah = [T("nilai_muncul" if a is None else "nilai_hilang", kel)]
        if ada.status != "ok":
            detail["perlu_ditinjau"] = "; ".join(ada.langkah)
        return detail, langkah
    langkah = [T("nilai_dibaca", kel, teks=lama["nilai"]["jumlah_teks"], jumlah=a.jumlah, satuan=a.satuan),
               T("nilai_dibaca", kel, teks=baru["nilai"]["jumlah_teks"], jumlah=b.jumlah, satuan=b.satuan)]
    c = bandingkan(a, b)
    if c["sama"] is True:
        return None
    if c["sama"] is None:
        if _norm(lama["nilai"]["jumlah_teks"]) == _norm(baru["nilai"]["jumlah_teks"]):
            return None
        alasan = c.get("alasan") or "; ".join(a.langkah + b.langkah)
        return ({"dari": a.jumlah, "ke": b.jumlah, "perlu_ditinjau": alasan},
                langkah + [T("nilai_tinjau", kel, alasan=alasan)])
    if c.get("satuan_beda"):
        return ({"dari": a.jumlah, "ke": b.jumlah, "satuan_dari": a.satuan, "satuan_ke": b.satuan},
                langkah + [T("nilai_satuan_beda", kel, dari=a.satuan, ke=b.satuan)])
    if c.get("rentang"):
        dari, ke = [a.batas_bawah, a.batas_atas], [b.batas_bawah, b.batas_atas]
        return ({"dari": dari, "ke": ke, "satuan": a.satuan, "rentang": True},
                langkah + [T("nilai_rentang_beda", kel, dari=dari, ke=ke)])
    return ({"dari": a.jumlah, "ke": b.jumlah, "satuan": a.satuan, "arah": c["arah"]},
            langkah + [T("nilai_selisih", kel, selisih=c["selisih"], toleransi=c["toleransi"])])


def _aturan_tenggat(lama, baru, jangkar, kel):
    a, b = hitung_tenggat(lama, jangkar), hitung_tenggat(baru, jangkar)
    if a is None and b is None:
        return None
    ekspresi_a = (lama.get("tenggat") or {}).get("ekspresi")
    ekspresi_b = (baru.get("tenggat") or {}).get("ekspresi")
    iso_a = a.iso if a and a.status == "ok" else None
    iso_b = b.iso if b and b.status == "ok" else None
    ok_a = a is None or a.status == "ok"
    ok_b = b is None or b.status == "ok"
    if not (ok_a and ok_b):
        if ekspresi_a == ekspresi_b:
            return None
        alasan = "; ".join((a.langkah if a and not ok_a else []) + (b.langkah if b and not ok_b else []))
        return ({"dari": iso_a, "ke": iso_b, "perlu_ditinjau": alasan},
                [T("tenggat_dibaca", kel, dari=iso_a, ke=iso_b), T("tenggat_tinjau", kel, alasan=alasan)])
    awal_a = a.iso_awal if a else None
    awal_b = b.iso_awal if b else None
    if iso_a == iso_b and awal_a == awal_b:
        return None
    detail = {"dari": iso_a, "ke": iso_b}
    langkah = [T("tenggat_dibaca", kel, dari=iso_a, ke=iso_b)]
    if iso_a and iso_b:
        bulan = _selisih_bulan(iso_a, iso_b)
        detail["selisih_bulan"] = bulan
        langkah.append(T("tenggat_selisih", kel, bulan=bulan))
    else:
        langkah.append(T("tenggat_hilang_muncul", kel))
    if awal_a != awal_b:
        detail["awal_dari"], detail["awal_ke"] = awal_a, awal_b
    return detail, langkah


def _tingkat_butir(butir, kel):
    tingkat, kata = tingkat_kewajiban(butir["kutipan"])
    if tingkat != "tidak_jelas":
        langkah = [T("kew_kamus", kel, kata=kata, tingkat=tingkat)]
        llm = butir.get("kewajiban")
        if llm and llm != tingkat and llm != "tidak_jelas":
            langkah.append(T("kew_label_beda", kel, llm=llm, kamus=tingkat))
        return tingkat, langkah
    tingkat = butir.get("kewajiban") or "tidak_jelas"
    return tingkat, [T("kew_label", kel, tingkat=tingkat)]


def _aturan_kewajiban(lama, baru, kel):
    a, la = _tingkat_butir(lama, kel)
    b, lb = _tingkat_butir(baru, kel)
    if a == b:
        return None
    langkah = la + lb
    if "tidak_jelas" in (a, b):
        langkah.append(T("kew_tinjau", kel, dari=a, ke=b))
        return {"dari": a, "ke": b, "perlu_ditinjau": T("kew_tinjau", kel, dari=a, ke=b)}, langkah
    arah = "melemah" if _RANK[b] < _RANK[a] else "menguat"
    langkah.append(T("kew_beda", kel, dari=a, ke=b, arah=arah))
    return {"dari": a, "ke": b, "arah": arah}, langkah


def _kunci_dasar(teks):
    if not teks or not teks.strip():
        return None, False
    if _BAU.search(teks):
        return "bau", False
    tahun = _TAHUN.findall(teks)
    if tahun:
        return f"tahun {tahun[0]}", False
    return _norm(teks), True


def _aturan_dasar(lama, baru, kel):
    ka, bebas_a = _kunci_dasar(lama.get("dasar"))
    kb, bebas_b = _kunci_dasar(baru.get("dasar"))
    if ka == kb:
        return None
    detail = {"dari": lama.get("dasar"), "ke": baru.get("dasar")}
    langkah = [T("dasar_beda", kel, dari=detail["dari"], ke=detail["ke"])]
    if ka is not None and kb is not None and bebas_a and bebas_b:
        detail["perlu_ditinjau"] = T("dasar_teks_bebas", kel)
        langkah.append(detail["perlu_ditinjau"])
    return detail, langkah


def _aturan_cakupan(lama, baru, kel):
    a = {_norm(x): x for x in lama.get("cakupan") or []}
    b = {_norm(x): x for x in baru.get("cakupan") or []}
    if set(a) == set(b):
        return None
    detail = {"dari": [a[k] for k in sorted(a)], "ke": [b[k] for k in sorted(b)],
              "ditambah": [b[k] for k in sorted(set(b) - set(a))],
              "dihapus": [a[k] for k in sorted(set(a) - set(b))]}
    return detail, [T("cakupan_beda", kel)]


def bandingkan_butir(lama: dict, baru: dict, bahasa: str = "auto", jangkar: Optional[date] = None,
                     keluaran: str = "en") -> list:
    """Perubahan antara dua butir yang sudah dipasangkan. Kosong bila tidak ada yang berubah.

    bahasa: bahasa dokumen untuk membaca angka. keluaran: bahasa langkah (id atau en).
    Urutan: nilai, tenggat, kewajiban, dasar, cakupan.
    """
    aturan = [
        ("nilai_berubah", lambda: _aturan_nilai(lama, baru, bahasa, keluaran)),
        ("tenggat_bergeser", lambda: _aturan_tenggat(lama, baru, jangkar, keluaran)),
        ("kewajiban_berubah", lambda: _aturan_kewajiban(lama, baru, keluaran)),
        ("dasar_berubah", lambda: _aturan_dasar(lama, baru, keluaran)),
        ("cakupan_berubah", lambda: _aturan_cakupan(lama, baru, keluaran)),
    ]
    hasil = []
    for jenis, jalankan in aturan:
        keputusan = jalankan()
        if keputusan:
            detail, langkah = keputusan
            hasil.append(_rakit(jenis, lama, baru, detail, langkah))
    return hasil


def susun_perubahan(pasangan: list, lama_tanpa_pasangan: list, baru_tanpa_pasangan: list,
                    bahasa: str = "auto", jangkar: Optional[date] = None, keluaran: str = "en",
                    sertakan_tanpa_perubahan: bool = False) -> list:
    """Daftar perubahan lengkap: pasangan lama-baru, lalu dihapus, lalu ditambahkan."""
    hasil = []
    for lama, baru in pasangan:
        ubah = bandingkan_butir(lama, baru, bahasa, jangkar, keluaran)
        if ubah:
            hasil.extend(ubah)
        elif sertakan_tanpa_perubahan:
            hasil.append(_rakit("tidak_ada_perubahan_bermakna", lama, baru, {}, [T("tanpa_perubahan", keluaran)]))
    for lama in lama_tanpa_pasangan:
        hasil.append(_rakit("dihapus", lama, None, {}, [T("dihapus", keluaran)]))
    for baru in baru_tanpa_pasangan:
        hasil.append(_rakit("ditambahkan", None, baru, {}, [T("ditambahkan", keluaran)]))
    return hasil
