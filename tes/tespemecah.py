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


def tes_baris_lanjutan_digabung_ke_butir_bernomor():
    teks = "Rencana Contoh\n\n2.1 Pemerintah Kota Fiktif akan menurunkan emisi sebesar\n29 persen pada 2030.\n2.2 Seluruh sekolah wajib memilah sampah.\n"
    butir = pecah_butir(teks, "2020", "v1")
    assert [b["nomor"] for b in butir] == ["2.1", "2.2"]
    assert butir[0]["teks"] == "Pemerintah Kota Fiktif akan menurunkan emisi sebesar 29 persen pada 2030."
    assert butir[1]["teks"] == "Seluruh sekolah wajib memilah sampah."


def tes_baris_lanjutan_beberapa_baris_dan_butir_tanpa_nomor():
    teks = ("Rencana Contoh\n\n"
            "2.1 Pemerintah Kota Fiktif akan menurunkan emisi sebesar\n29 persen pada\n2030.\n\n"
            "Kota Fiktif akan memilah 75 persen\nsampah pada 2029.\n")
    butir = pecah_butir(teks, "2020", "v1")
    assert [b["nomor"] for b in butir] == ["2.1", None]
    assert butir[0]["teks"] == "Pemerintah Kota Fiktif akan menurunkan emisi sebesar 29 persen pada 2030."
    assert butir[1]["teks"] == "Kota Fiktif akan memilah 75 persen sampah pada 2029."


def tes_baris_setelah_kalimat_selesai_atau_baris_kosong_bukan_lanjutan():
    # Butir sebelumnya berakhir titik: baris berikutnya kalimat baru, tidak digabung.
    a = pecah_butir("Rencana\n\n2.1 Pemerintah Fiktif wajib menanam 10 pohon.\nDinas Contoh menerbitkan laporan.\n", "2020", "v1")
    assert [b["teks"] for b in a] == ["Pemerintah Fiktif wajib menanam 10 pohon."]
    # Ada baris kosong: tidak digabung walau butir sebelumnya belum berakhir titik.
    b = pecah_butir("Rencana\n\n2.1 Pemerintah Fiktif wajib menanam pohon sebanyak\n\n10 batang pada 2030.\n", "2020", "v1")
    assert [x["teks"] for x in b] == ["Pemerintah Fiktif wajib menanam pohon sebanyak"]


def tes_judul_bagian_bernomor_tidak_ikut_digabung():
    teks = "Rencana\n\n2.1 Pemerintah Fiktif wajib menanam pohon sebanyak 10 batang\n3. Pemantauan\n"
    butir = pecah_butir(teks, "2020", "v1")
    assert [b["teks"] for b in butir] == ["Pemerintah Fiktif wajib menanam pohon sebanyak 10 batang"]


def tes_batasan_baris_lanjutan_berkata_kewajiban_tetap_butir_sendiri():
    # Batasan yang disengaja: baris tanpa nomor yang memuat kata kewajiban dianggap komitmen
    # tersendiri (aturan 1), bukan lanjutan, walau butir sebelumnya belum selesai.
    teks = "Rencana\n\n2.1 Pemerintah Fiktif akan menurunkan emisi\nsebesar 29 persen dan akan memantaunya.\n"
    butir = pecah_butir(teks, "2020", "v1")
    assert [b["nomor"] for b in butir] == ["2.1", None]


def tes_paragraf_diawali_angka_desimal_bukan_butir_bernomor():
    # Dokumen tanpa penomoran (gaya NDC): paragraf yang diawali "31.89 persen" tidak boleh
    # memicu aturan 1, kalau tidak paragraf lain terbuang.
    teks = ("Negara Contoh berkomitmen mengurangi emisi.\n\n"
            "31.89 persen dari emisi nasional berasal dari sektor energi.\n\n"
            "Negara Contoh akan menambah target pada 2030.\n")
    butir = pecah_butir(teks, "2022", "ndc22")
    assert [b["nomor"] for b in butir] == [None, None, None]
    assert butir[1]["teks"].startswith("31.89 persen")
    assert len(butir) == 3


def tes_angka_desimal_di_dokumen_bernomor_tidak_menggeser_butir():
    teks = ("Rencana\n\n2.1 Pemerintah Fiktif wajib menanam 10 pohon.\n"
            "31.89 persen lahan kota adalah lahan terbuka.\n"
            "2.2 Dinas Contoh akan memilah sampah.\n")
    butir = pecah_butir(teks, "2020", "v1")
    assert [b["nomor"] for b in butir] == ["2.1", "2.2"]


@pytest.mark.parametrize("awal", ['Pemerintah', '"Pemerintah"', "\u201cPemerintah\u201d", "\u2018Pemerintah\u2019"])
def tes_nomor_dua_tingkat_diterima_bila_diikuti_huruf_besar_atau_tanda_kutip(awal):
    butir = pecah_butir(f"Rencana\n\n2.1 {awal} Fiktif akan menanam pohon.\n", "2020", "v1")
    assert [b["nomor"] for b in butir] == ["2.1"]
