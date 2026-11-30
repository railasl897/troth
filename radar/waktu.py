"""Penyelesai waktu (modul Pledge).

Aturan dasar: LLM tidak pernah menulis tanggal akhir. LLM hanya mengisi ekspresi
terstruktur (lihat docs/KONTRAK.md). Modul ini yang menghitung tanggal ISO-nya.
Hanya memakai pustaka standar Python.

Konvensi (ditulis juga di README supaya tidak ada tebakan tersembunyi):
  tahun tanpa keterangan, "akhir"/"end of"  -> 31 Desember
  "pertengahan"/"mid"                       -> 30 Juni
  "awal"/"early"                            -> 31 Maret (akhir kuartal 1)
  bulan tanpa tanggal                       -> hari terakhir bulan itu
  kuartal N                                 -> hari terakhir kuartal itu
  format 12/03/2030                         -> hari/bulan/tahun
  rentang                                   -> iso = akhir rentang
  ekspresi relatif tanpa tanggal jangkar    -> perlu_ditinjau, tidak dihitung
  "sebelum"/"before" + tahun                -> perlu_ditinjau (batasnya ambigu)
"""
from __future__ import annotations

import calendar
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional

BULAN = {
    "januari": 1, "jan": 1, "january": 1,
    "februari": 2, "pebruari": 2, "feb": 2, "february": 2,
    "maret": 3, "mar": 3, "march": 3,
    "april": 4, "apr": 4,
    "mei": 5, "may": 5,
    "juni": 6, "jun": 6, "june": 6,
    "juli": 7, "jul": 7, "july": 7,
    "agustus": 8, "agu": 8, "agt": 8, "aug": 8, "august": 8,
    "september": 9, "sep": 9, "sept": 9,
    "oktober": 10, "okt": 10, "oct": 10, "october": 10,
    "november": 11, "nov": 11,
    "desember": 12, "des": 12, "dec": 12, "december": 12,
}
KATA_ANGKA = {
    "satu": 1, "dua": 2, "tiga": 3, "empat": 4, "lima": 5, "enam": 6,
    "tujuh": 7, "delapan": 8, "sembilan": 9, "sepuluh": 10, "sebelas": 11, "dua belas": 12,
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
}
SATUAN = {
    "hari": "hari", "day": "hari", "days": "hari",
    "minggu": "minggu", "pekan": "minggu", "week": "minggu", "weeks": "minggu",
    "bulan": "bulan", "month": "bulan", "months": "bulan",
    "tahun": "tahun", "year": "tahun", "years": "tahun",
}
ROMAWI = {"i": 1, "ii": 2, "iii": 3, "iv": 4}

_NAMA_BULAN = "|".join(sorted(BULAN, key=len, reverse=True))
_KATA = "|".join(sorted(KATA_ANGKA, key=len, reverse=True))
_SAT = "|".join(sorted(SATUAN, key=len, reverse=True))


@dataclass
class Hasil:
    iso: Optional[str]
    status: str  # "ok" atau "perlu_ditinjau"
    langkah: list = field(default_factory=list)
    iso_awal: Optional[str] = None


def akhir_bulan(tahun: int, bulan: int) -> date:
    return date(tahun, bulan, calendar.monthrange(tahun, bulan)[1])


def tambah_bulan(d: date, n: int) -> date:
    idx = d.year * 12 + (d.month - 1) + n
    tahun, bulan = divmod(idx, 12)
    bulan += 1
    hari = min(d.day, calendar.monthrange(tahun, bulan)[1])
    return date(tahun, bulan, hari)


def _ok(d: date, *langkah) -> Hasil:
    return Hasil(d.isoformat(), "ok", list(langkah))


def _tinjau(*langkah) -> Hasil:
    return Hasil(None, "perlu_ditinjau", list(langkah))


def _tahun_valid(t) -> bool:
    return isinstance(t, int) and 1900 <= t <= 2200


def selesaikan(ekspresi: dict, jangkar: Optional[date] = None) -> Hasil:
    """Ubah ekspresi terstruktur menjadi tanggal ISO beserta langkah hitungnya."""
    if not isinstance(ekspresi, dict) or "tipe" not in ekspresi:
        return _tinjau("ekspresi tidak berbentuk {tipe: ...}")
    tipe = ekspresi["tipe"]
    try:
        if tipe == "tahun":
            t = ekspresi.get("nilai")
            if not _tahun_valid(t):
                return _tinjau(f"tahun {t!r} di luar rentang 1900 sampai 2200")
            bagian = ekspresi.get("bagian")
            if bagian in (None, "akhir"):
                return _ok(date(t, 12, 31), f"tahun {t}, bagian {bagian or 'tanpa keterangan'}: 31 Desember")
            if bagian == "pertengahan":
                return _ok(date(t, 6, 30), f"pertengahan {t}: 30 Juni")
            if bagian == "awal":
                return _ok(date(t, 3, 31), f"awal {t}: akhir kuartal 1, 31 Maret")
            return _tinjau(f"bagian tahun {bagian!r} tidak dikenal")
        if tipe == "bulan":
            t, b = ekspresi.get("tahun"), ekspresi.get("bulan")
            if not _tahun_valid(t) or b not in range(1, 13):
                return _tinjau(f"bulan {b!r} tahun {t!r} tidak valid")
            d = akhir_bulan(t, b)
            return _ok(d, f"bulan {b} tahun {t}: hari terakhir bulan, {d.isoformat()}")
        if tipe == "kuartal":
            t, q = ekspresi.get("tahun"), ekspresi.get("kuartal")
            if not _tahun_valid(t) or q not in (1, 2, 3, 4):
                return _tinjau(f"kuartal {q!r} tahun {t!r} tidak valid")
            d = akhir_bulan(t, q * 3)
            return _ok(d, f"kuartal {q} tahun {t}: hari terakhir kuartal, {d.isoformat()}")
        if tipe == "tanggal":
            t, b, h = ekspresi.get("tahun"), ekspresi.get("bulan"), ekspresi.get("hari")
            if not _tahun_valid(t):
                return _tinjau(f"tahun {t!r} tidak valid")
            d = date(t, b, h)  # ValueError bila tanggal tidak ada
            return _ok(d, f"tanggal {h}/{b}/{t} dibaca langsung")
        if tipe == "relatif":
            if jangkar is None:
                return _tinjau("ekspresi relatif memerlukan tanggal jangkar dan jangkar tidak tersedia")
            n, sat = ekspresi.get("jumlah"), ekspresi.get("satuan")
            arah = ekspresi.get("arah", "setelah")
            if not isinstance(n, int) or sat not in ("hari", "minggu", "bulan", "tahun") or arah not in ("setelah", "sebelum"):
                return _tinjau(f"ekspresi relatif tidak lengkap: {ekspresi}")
            tanda = 1 if arah == "setelah" else -1
            if sat == "hari":
                d = jangkar + timedelta(days=tanda * n)
            elif sat == "minggu":
                d = jangkar + timedelta(weeks=tanda * n)
            elif sat == "bulan":
                d = tambah_bulan(jangkar, tanda * n)
            else:
                d = tambah_bulan(jangkar, tanda * n * 12)
            return _ok(d, f"jangkar {jangkar.isoformat()} {arah} {n} {sat} = {d.isoformat()}")
        if tipe == "rentang":
            a = selesaikan(ekspresi.get("dari", {}), jangkar)
            b = selesaikan(ekspresi.get("sampai", {}), jangkar)
            if a.status != "ok" or b.status != "ok":
                return _tinjau("salah satu ujung rentang tidak bisa dihitung", *a.langkah, *b.langkah)
            return Hasil(b.iso, "ok", ["rentang: iso adalah akhir rentang", *a.langkah, *b.langkah], iso_awal=a.iso)
        if tipe == "tanpa_tenggat":
            return Hasil(None, "ok", ["dokumen tidak menyebut tenggat"])
        if tipe == "tidak_jelas":
            return _tinjau(f"ekspresi tidak jelas: {ekspresi.get('alasan', 'tanpa alasan')}")
    except (ValueError, TypeError) as e:
        return _tinjau(f"ekspresi tidak bisa dihitung: {e}")
    return _tinjau(f"tipe ekspresi {tipe!r} tidak dikenal")


def _angka(s: str) -> int:
    s = s.strip().lower()
    return int(s) if s.isdigit() else KATA_ANGKA[s]


def baca_teks(teks: str) -> Optional[dict]:
    """Penguraian berbasis aturan atas frasa tenggat (Indonesia dan Inggris).

    Dipakai sebagai pemeriksa silang atas ekspresi buatan LLM dan untuk pengujian.
    Mengembalikan None bila tidak ada pola yang cocok.
    """
    s = re.sub(r"\s+", " ", teks.strip().lower())
    if re.search(r"\b(segera|secepatnya|as soon as possible|asap|sesegera mungkin)\b", s):
        return {"tipe": "tidak_jelas", "alasan": "tidak ada batas waktu yang terukur"}
    if re.search(r"tanpa batas waktu|tidak ada (batas|tenggat)|no (fixed )?deadline|open-ended", s):
        return {"tipe": "tanpa_tenggat"}
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", s)
    if m:
        return {"tipe": "tanggal", "tahun": int(m[1]), "bulan": int(m[2]), "hari": int(m[3])}
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    if m:
        return {"tipe": "tanggal", "tahun": int(m[3]), "bulan": int(m[2]), "hari": int(m[1])}
    m = re.search(rf"\b(\d{{1,2}}) ({_NAMA_BULAN}) (\d{{4}})\b", s)
    if m:
        return {"tipe": "tanggal", "tahun": int(m[3]), "bulan": BULAN[m[2]], "hari": int(m[1])}
    m = re.search(rf"\b({_NAMA_BULAN}) (\d{{1,2}}),? (\d{{4}})\b", s)
    if m:
        return {"tipe": "tanggal", "tahun": int(m[3]), "bulan": BULAN[m[1]], "hari": int(m[2])}
    m = re.search(r"\b(?:q|kuartal|triwulan|quarter) ?(iv|iii|ii|i|[1-4]) (?:of |tahun )?(\d{4})\b", s)
    if m:
        q = ROMAWI.get(m[1]) or int(m[1])
        return {"tipe": "kuartal", "kuartal": q, "tahun": int(m[2])}
    m = re.search(r"\b(\d{4}) ?q([1-4])\b", s)
    if m:
        return {"tipe": "kuartal", "kuartal": int(m[2]), "tahun": int(m[1])}
    m = re.search(rf"\b(\d+|{_KATA}) ({_SAT}) (setelah|sesudah|sejak|sebelum|after|before|of|from|following|since)\b(?: (.+))?", s)
    if m:
        arah = "sebelum" if m[3] in ("sebelum", "before") else "setelah"
        return {"tipe": "relatif", "jumlah": _angka(m[1]), "satuan": SATUAN[m[2]], "arah": arah,
                "jangkar": (m[4] or "tidak_disebut").strip()}
    m = re.search(r"\b(sebelum|before) (\d{4})\b", s)
    if m:
        return {"tipe": "tidak_jelas", "alasan": f"'{m[1]} {m[2]}' ambigu: batas bisa awal atau akhir {m[2]}"}
    m = re.search(r"\b(\d{4}) ?(?:-|sampai|hingga|to|until) ?(\d{4})\b", s)
    if m:
        return {"tipe": "rentang", "dari": {"tipe": "tahun", "nilai": int(m[1])},
                "sampai": {"tipe": "tahun", "nilai": int(m[2])}}
    m = re.search(r"\b(akhir|pertengahan|awal|end of|end|late|mid|middle of|early) ?-?(?:of |tahun )?(\d{4})\b", s)
    if m:
        peta = {"akhir": "akhir", "end of": "akhir", "end": "akhir", "late": "akhir",
                "pertengahan": "pertengahan", "mid": "pertengahan", "middle of": "pertengahan",
                "awal": "awal", "early": "awal"}
        return {"tipe": "tahun", "nilai": int(m[2]), "bagian": peta[m[1]]}
    m = re.search(rf"\b({_NAMA_BULAN}) (\d{{4}})\b", s)
    if m:
        return {"tipe": "bulan", "bulan": BULAN[m[1]], "tahun": int(m[2])}
    m = re.search(r"\b(\d{4})\b", s)
    if m:
        return {"tipe": "tahun", "nilai": int(m[1]), "bagian": None}
    return None


def periksa_selaras(teks: str, ekspresi: dict, jangkar: Optional[date] = None) -> dict:
    """Bandingkan ekspresi buatan LLM dengan pembacaan aturan atas teks yang sama."""
    pembacaan = baca_teks(teks)
    if pembacaan is None:
        return {"status": "tidak_dapat_diperiksa", "alasan": "tidak ada pola aturan yang cocok"}
    a, b = selesaikan(ekspresi, jangkar), selesaikan(pembacaan, jangkar)
    if a.status != "ok" or b.status != "ok":
        return {"status": "tidak_dapat_diperiksa", "alasan": "salah satu sisi perlu ditinjau"}
    if a.iso == b.iso:
        return {"status": "selaras", "iso": a.iso}
    return {"status": "tidak_selaras", "iso_llm": a.iso, "iso_aturan": b.iso,
            "alasan": "ekspresi LLM dan pembacaan aturan menghasilkan tanggal berbeda"}
