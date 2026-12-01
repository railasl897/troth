"""Tahap 4 alur Troth: kode mengisi bidang hitungan pada butir hasil ekstraksi.

LLM hanya menulis `nilai.jumlah_teks` dan `tenggat.ekspresi`. Modul ini mengisi
`nilai.jumlah`, `nilai.satuan`, dan `tenggat.iso` memakai `radar.angka` dan
`radar.waktu`. Nilai yang ditulis LLM di bidang itu selalu ditimpa. Bila angka atau
tanggal tidak bisa dihitung, bidangnya `null` dan alasannya masuk `catatan`.
"""
from __future__ import annotations

import copy
from datetime import date
from typing import Optional

from .angka import Angka, baca_angka
from .pesan import T
from .waktu import Hasil, selesaikan


def hitung_nilai(butir: dict, bahasa: str = "auto") -> Optional[Angka]:
    """Hasil pembacaan jumlah_teks, atau None bila butir tidak punya nilai."""
    nilai = butir.get("nilai")
    if not nilai or not nilai.get("jumlah_teks"):
        return None
    return baca_angka(nilai["jumlah_teks"], bahasa)


def hitung_tenggat(butir: dict, jangkar: Optional[date] = None) -> Optional[Hasil]:
    """Hasil penyelesaian ekspresi tenggat, atau None bila butir tidak punya tenggat."""
    tenggat = butir.get("tenggat")
    if not tenggat or not tenggat.get("ekspresi"):
        return None
    return selesaikan(tenggat["ekspresi"], jangkar)


def _catat(butir: dict, pesan: str) -> None:
    catatan = butir.setdefault("catatan", [])
    if pesan not in catatan:
        catatan.append(pesan)


def perkaya(butir: dict, bahasa: str = "auto", jangkar: Optional[date] = None, keluaran: str = "en") -> dict:
    """Kembalikan salinan butir dengan jumlah, satuan, dan iso terisi oleh kode.

    bahasa: bahasa dokumen untuk membaca angka (auto, id, en).
    keluaran: bahasa catatan (id atau en).
    """
    hasil = copy.deepcopy(butir)
    angka = hitung_nilai(hasil, bahasa)
    if angka is not None:
        if angka.status == "ok" and angka.jumlah is not None:
            hasil["nilai"]["jumlah"] = angka.jumlah
            hasil["nilai"]["satuan"] = angka.satuan
        elif angka.status == "ok":  # rentang: tidak ada satu jumlah, batasnya dicatat
            hasil["nilai"]["jumlah"] = None
            hasil["nilai"]["satuan"] = angka.satuan
            _catat(hasil, T("catatan_rentang", keluaran, bawah=angka.batas_bawah, atas=angka.batas_atas))
        else:
            hasil["nilai"]["jumlah"] = None
            hasil["nilai"]["satuan"] = angka.satuan
            alasan = "; ".join(angka.langkah) if angka.langkah else "?"
            _catat(hasil, T("catatan_angka", keluaran, teks=hasil["nilai"]["jumlah_teks"], alasan=alasan))
    waktu = hitung_tenggat(hasil, jangkar)
    if waktu is not None:
        hasil["tenggat"]["iso"] = waktu.iso if waktu.status == "ok" else None
        if waktu.status != "ok":
            _catat(hasil, T("catatan_tenggat", keluaran, alasan="; ".join(waktu.langkah)))
    return hasil
