"""Pemecah butir: memecah teks dokumen menjadi butir, satu butir satu calon komitmen.

Aturan, berurutan:
1. Ada baris bernomor dua tingkat ("2.1 ...", "2.2 ..."): baris itu menjadi butir. Baris tak bernomor
   yang memuat kata kewajiban (akan, wajib, berupaya, dst.) juga menjadi butir dengan nomor None,
   supaya komitmen yang dipindah ke bagian tanpa nomor tidak terlewat. Judul dokumen (baris tak
   kosong pertama), judul bagian ("1. Latar belakang"), dan kalimat lain dilewati.
   Nomor dua tingkat hanya dikenali bila diikuti huruf besar atau tanda kutip, sehingga paragraf
   seperti "31.89 persen dari emisi ..." tidak dibaca sebagai butir bernomor 31.89.
   Baris lanjutan (butir yang terpotong ganti baris) digabung ke butir sebelumnya bila: tidak ada
   baris kosong di antaranya, butir sebelumnya belum berakhir tanda baca akhir kalimat (. ! ? ; :),
   dan baris itu bukan nomor butir/judul bagian serta tidak memuat kata kewajiban. Baris yang memuat
   kata kewajiban tetap menjadi butir sendiri (batasan yang disengaja).
2. Tidak ada, tetapi ada baris bernomor satu tingkat ("1. ..."): baris itu yang menjadi butir.
3. Tidak ada penomoran (mis. teks NDC): tiap paragraf (dipisah baris kosong) menjadi satu butir.

Id butir mengikuti skema/butir.schema.json: awalan-NNN, nomor urut dalam dokumen.
Pemecah tidak menilai apakah butir benar-benar komitmen; itu tugas extract (None bila bukan).
"""
from __future__ import annotations

import re
from typing import List, Optional

_DUA = re.compile(r"^\s*(\d+\.\d+)\s+(?=[A-Z\"'\u201c\u2018])(\S.*?)\s*$")
_SATU = re.compile(r"^\s*(\d+)\.\s+(\S.*?)\s*$")
_AWALAN = re.compile(r"^[a-z0-9]+$")
_AKHIR = re.compile(r"[.!?;:][\"'\u201d\u2019)]*$")
_PARAGRAF = re.compile(r"\n\s*\n")
_KATA = re.compile(r"\b(akan|wajib|harus|berupaya|dilarang|diupayakan|menargetkan|will|shall|must|should|aims?)\b", re.I)


def _butir(awalan, versi, halaman, urut, nomor, teks):
    return {"id": f"{awalan}-{urut:03d}", "versi": versi, "halaman": halaman,
            "nomor": nomor, "teks": teks}


def pecah_butir(teks: str, versi: str, awalan: str, halaman: Optional[int] = None) -> List[dict]:
    """Daftar butir {"id", "versi", "halaman", "nomor", "teks"} dalam urutan dokumen.

    awalan: huruf kecil/angka tanpa tanda hubung (mis. "v1", "ndc22").
    nomor: nomor asli di dokumen ("2.1"), atau None (baris/paragraf tanpa nomor).
    Argumen extract: teks -> teks_butir, id -> id_butir, versi, halaman.
    """
    if not _AWALAN.match(awalan):
        raise ValueError(f"awalan harus huruf kecil atau angka tanpa tanda hubung: {awalan!r}")
    isi = teks.replace("\r\n", "\n").replace("\r", "\n")
    baris = isi.split("\n")

    if any(_DUA.match(b) for b in baris):
        butir, pertama, menyambung = [], True, False
        for b in baris:
            if not b.strip():
                menyambung = False
                continue
            m = _DUA.match(b)
            if m:
                butir.append([m.group(1), m.group(2)])
                menyambung = True
            elif not pertama and not _SATU.match(b) and _KATA.search(b):
                butir.append([None, " ".join(b.split())])
                menyambung = True
            elif menyambung and not _SATU.match(b) and not _AKHIR.search(butir[-1][1]):
                butir[-1][1] += " " + " ".join(b.split())
            else:
                menyambung = False
            pertama = False
        return [_butir(awalan, versi, halaman, i, n, t) for i, (n, t) in enumerate(butir, 1)]

    cocok = [m for m in map(_SATU.match, baris) if m]
    if cocok:
        return [_butir(awalan, versi, halaman, i, m.group(1), m.group(2))
                for i, m in enumerate(cocok, 1)]

    paragraf = [" ".join(p.split()) for p in _PARAGRAF.split(isi)]
    return [_butir(awalan, versi, halaman, i, None, p)
            for i, p in enumerate((p for p in paragraf if p), 1)]
