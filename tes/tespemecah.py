import re

import pytest

from radar.pemecah import pecah_butir
from radar.skema import muat_skema

DUA_TINGKAT = """Rencana Contoh Kota Fiktif (Versi 2020)

1. Latar belakang
Kota Fiktif adalah kota contoh untuk pengujian.

2. Komitmen
2.1 Pemerintah Kota Fiktif akan menanam 500 pohon pada 2024.
2.2 Seluruh sekolah wajib memilah sampah setiap hari.

3. Pemantauan
Dinas Contoh menerbitkan laporan setiap tahun.
"""

SATU_TINGKAT = """Komitmen Contoh (fiktif), versi 2021

1. Pemerintah Kota Fiktif wajib menyediakan 10 halte.
2. Pemerintah Kota Fiktif berupaya menanam 1.000 pohon pada 2025.
"""


def tes_dua_tingkat_hanya_baris_bernomor():
    butir = pecah_butir(DUA_TINGKAT, versi="2020", awalan="v1")
    assert [b["nomor"] for b in butir] == ["2.1", "2.2"]
    assert [b["id"] for b in butir] == ["v1-001", "v1-002"]
    assert butir[0]["teks"] == "Pemerintah Kota Fiktif akan menanam 500 pohon pada 2024."
    assert all(b["versi"] == "2020" and b["halaman"] is None for b in butir)


def tes_satu_tingkat_gaya_demo():
    butir = pecah_butir(SATU_TINGKAT, "2021", "v2")
    assert [b["id"] for b in butir] == ["v2-001", "v2-002"]
    assert [b["nomor"] for b in butir] == ["1", "2"]
    assert butir[1]["teks"].startswith("Pemerintah Kota Fiktif berupaya")


def tes_paragraf_tanpa_nomor():
    teks = "Negara Contoh berkomitmen\nmengurangi emisi 30%.\n\n\nNegara Contoh dapat menambah target.\n"
    butir = pecah_butir(teks, "2022", "ndc22", halaman=12)
    assert len(butir) == 2
    assert butir[0]["teks"] == "Negara Contoh berkomitmen mengurangi emisi 30%."
    assert butir[0]["nomor"] is None and butir[0]["halaman"] == 12
    assert butir[1]["id"] == "ndc22-002"


def tes_crlf_sama_dengan_lf():
    assert pecah_butir(DUA_TINGKAT.replace("\n", "\r\n"), "2020", "v1") == pecah_butir(DUA_TINGKAT, "2020", "v1")


def tes_dokumen_kosong():
    assert pecah_butir("", "2020", "v1") == []
    assert pecah_butir("  \n\n  \n", "2020", "v1") == []


def tes_id_sesuai_pola_skema():
    pola = re.compile(muat_skema("butir")["properties"]["id"]["pattern"])
    semua = pecah_butir(DUA_TINGKAT, "2020", "v1") + pecah_butir("a\n\nb", "2022", "ndc22")
    for b in semua:
        assert pola.match(b["id"]), b["id"]


@pytest.mark.parametrize("awalan", ["v-1", "V1", "", "v 1"])
def tes_awalan_tidak_valid(awalan):
    with pytest.raises(ValueError):
        pecah_butir("2.1 isi", "2020", awalan)


BAGIAN_TAMBAHAN = DUA_TINGKAT + """
4. Target tambahan
Kota Fiktif akan memilah 75 persen sampah pada 2029.
"""


def tes_baris_tanpa_nomor_berkata_kewajiban_ikut_jadi_butir():
    butir = pecah_butir(BAGIAN_TAMBAHAN, "2020", "v1")
    assert [b["nomor"] for b in butir] == ["2.1", "2.2", None]
    assert [b["id"] for b in butir] == ["v1-001", "v1-002", "v1-003"]
    assert butir[2]["teks"] == "Kota Fiktif akan memilah 75 persen sampah pada 2029."


def tes_judul_dokumen_tidak_ikut_walau_memuat_kata_kewajiban():
    teks = "Rencana yang akan datang\n\n2.1 Pemerintah Fiktif wajib menanam 10 pohon.\n"
    butir = pecah_butir(teks, "2020", "v1")
    assert [b["nomor"] for b in butir] == ["2.1"]
