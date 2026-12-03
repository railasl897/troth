"""Tahap 6 alur Troth: pemeriksa bukti.

Dua pemeriksaan berurutan sesuai rancangan (bagian 5.5):
1. Kode: kutipan harus muncul persis di teks dokumen (setelah spasi, tanda hubung di
   akhir baris, dan tanda kutip dirapikan). Bila tidak ada, klaim ditolak dan penilai
   tidak dipanggil, supaya kuota tidak terbuang.
2. Penilai (LLM, `judge_support` milik Dessi): apakah kutipan menyokong klaim.

Tabel keputusan:
  kutipan tidak ada                               -> ditolak
  kutipan ada, penilai tidak mendukung            -> ditolak
  kutipan ada, penilai mendukung, aturan sejalan  -> terverifikasi
  penilai tidak pasti, atau aturan tidak sejalan  -> perlu_ditinjau

Tambahan kode (tidak ada di tabel): perubahan `dihapus` ditolak bila kutipan lamanya
masih ada di versi baru, dan `ditambahkan` ditolak bila kutipan barunya sudah ada di versi
lama. Itu tanda salah pasang pada penjajaran. Galat penyedia model (jaringan, kuota)
tidak ditelan: dilempar ke pemanggil supaya tidak menjadi "tidak pasti" palsu.
"""
from __future__ import annotations

import copy
import re
import unicodedata
from typing import Callable, Optional

from .pesan import T

DUKUNGAN = ("mendukung", "tidak_mendukung", "tidak_pasti")
_KUTIP = {"‘": "'", "’": "'", "“": '"', "”": '"', "«": '"', "»": '"'}
_STRIP = {"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-", "­": ""}


def normalisasi(teks: str) -> str:
    """Rapikan teks untuk pencocokan persis. Huruf besar dan kecil tetap dibedakan."""
    teks = unicodedata.normalize("NFKC", teks)
    for a, b in {**_KUTIP, **_STRIP}.items():
        teks = teks.replace(a, b)
    teks = re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1\2", teks)  # kata terpotong di akhir baris
    return " ".join(teks.split())


def kutipan_ada(kutipan: Optional[str], teks_dokumen: str) -> bool:
    if not kutipan or not kutipan.strip():
        return False
    return normalisasi(kutipan) in normalisasi(teks_dokumen)


def putuskan_status(ada: bool, dukungan: Optional[str], selaras: bool, keluaran: str = "en", alasan_penilai: str = "") -> dict:
    """Terapkan tabel keputusan. dukungan None berarti penilai tidak dijalankan."""
    if dukungan is not None and dukungan not in DUKUNGAN:
        raise ValueError(f"dukungan harus salah satu dari {DUKUNGAN}, bukan {dukungan!r}")
    efektif = dukungan or "tidak_pasti"
    if not ada:
        status, kunci = "ditolak", "bukti_tolak_kutipan"
    elif efektif == "tidak_mendukung":
        status, kunci = "ditolak", "bukti_tolak_dukungan"
    elif efektif == "mendukung" and selaras:
        status, kunci = "terverifikasi", "bukti_ok"
    elif dukungan is None:
        status, kunci = "perlu_ditinjau", "bukti_tanpa_penilai"
    elif efektif == "mendukung":
        status, kunci = "perlu_ditinjau", "bukti_tinjau_aturan"
    else:
        status, kunci = "perlu_ditinjau", "bukti_tinjau_penilai"
    alasan = T(kunci, keluaran, alasan="") if kunci == "bukti_tinjau_aturan" else T(kunci, keluaran)
    if alasan_penilai:
        alasan = f"{alasan} {alasan_penilai}".strip()
    return {"kutipan_ada": ada, "dukungan": efektif, "status": status, "alasan": alasan}


def rumuskan_klaim(perubahan: dict, keluaran: str = "en") -> str:
    """Kalimat klaim yang diserahkan ke penilai, dibuat dari jenis dan detail perubahan."""
    d, jenis = perubahan.get("detail") or {}, perubahan["jenis"]
    if jenis == "nilai_berubah":
        return T("klaim_nilai", keluaran, dari=d.get("dari"), ke=d.get("ke"), satuan=d.get("satuan") or "")
    if jenis == "tenggat_bergeser":
        return T("klaim_tenggat", keluaran, dari=d.get("dari"), ke=d.get("ke"))
    if jenis == "kewajiban_berubah":
        return T("klaim_kewajiban", keluaran, dari=d.get("dari"), ke=d.get("ke"))
    if jenis == "dasar_berubah":
        return T("klaim_dasar", keluaran, dari=d.get("dari"), ke=d.get("ke"))
    if jenis == "cakupan_berubah":
        return T("klaim_cakupan", keluaran, dihapus=d.get("dihapus"), ditambah=d.get("ditambah"))
    if jenis == "dihapus":
        return T("klaim_dihapus", keluaran)
    if jenis == "ditambahkan":
        return T("klaim_ditambahkan", keluaran)
    return T("klaim_tanpa_perubahan", keluaran)


def lengkapi_bukti(perubahan: dict, teks_lama: str, teks_baru: str,
                   penilai: Optional[Callable] = None, keluaran: str = "en") -> dict:
    """Kembalikan salinan perubahan dengan bidang `bukti` terisi.

    penilai(klaim, kutipan_lama, kutipan_baru) -> {"dukungan": ..., "alasan": ...}
    (antarmuka judge_support). None berarti penilai tidak dijalankan.
    """
    hasil = copy.deepcopy(perubahan)
    kl, kb = hasil.get("kutipan_lama"), hasil.get("kutipan_baru")
    ada = all(kutipan_ada(k, t) for k, t in ((kl, teks_lama), (kb, teks_baru)) if k is not None)
    masih_ada = (hasil["jenis"] == "dihapus" and kutipan_ada(kl, teks_baru)) or \
                (hasil["jenis"] == "ditambahkan" and kutipan_ada(kb, teks_lama))
    if masih_ada:
        hasil["bukti"] = {"kutipan_ada": ada, "dukungan": "tidak_pasti", "status": "ditolak",
                          "alasan": T("bukti_tolak_masih_ada", keluaran)}
        return hasil
    dukungan, alasan_penilai = None, ""
    if ada and penilai is not None:
        # klaim selalu bahasa Inggris, sama dengan saat dievaluasi dan direkam; keluaran hanya bahasa tampilan
        nilai = penilai(rumuskan_klaim(hasil, "en"), kl, kb)
        dukungan, alasan_penilai = nilai["dukungan"], nilai.get("alasan", "")
    perlu = (hasil.get("detail") or {}).get("perlu_ditinjau")
    bukti = putuskan_status(ada, dukungan, selaras=not perlu, keluaran=keluaran, alasan_penilai=alasan_penilai)
    if perlu and bukti["status"] == "perlu_ditinjau" and dukungan == "mendukung":
        bukti["alasan"] = T("bukti_tinjau_aturan", keluaran, alasan=perlu) + (f" {alasan_penilai}" if alasan_penilai else "")
    hasil["bukti"] = bukti
    return hasil
