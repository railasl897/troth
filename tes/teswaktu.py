from datetime import date

import pytest

from radar.waktu import baca_teks, periksa_selaras, selesaikan

JANGKAR = date(2022, 9, 23)


def iso(teks, jangkar=None):
    ekspresi = baca_teks(teks)
    assert ekspresi is not None, f"tidak terbaca: {teks}"
    return selesaikan(ekspresi, jangkar)


@pytest.mark.parametrize("teks,harapan", [
    ("2030", "2030-12-31"),
    ("pada tahun 2030", "2030-12-31"),
    ("akhir 2030", "2030-12-31"),
    ("end of 2030", "2030-12-31"),
    ("by 2030", "2030-12-31"),
    ("pertengahan 2030", "2030-06-30"),
    ("mid-2030", "2030-06-30"),
    ("awal 2030", "2030-03-31"),
    ("31 Desember 2030", "2030-12-31"),
    ("December 31, 2030", "2030-12-31"),
    ("2030-12-31", "2030-12-31"),
    ("31/12/2030", "2030-12-31"),
    ("Juni 2030", "2030-06-30"),
    ("February 2028", "2028-02-29"),
    ("kuartal II 2030", "2030-06-30"),
    ("Q4 2029", "2029-12-31"),
    ("2030 Q1", "2030-03-31"),
])
def test_tanggal_tetap(teks, harapan):
    h = iso(teks)
    assert h.status == "ok" and h.iso == harapan


def test_relatif_dengan_jangkar():
    assert iso("lima tahun setelah penetapan", JANGKAR).iso == "2027-09-23"
    assert iso("within 5 years of adoption", JANGKAR).iso == "2027-09-23"
    assert iso("dua minggu sebelum penetapan", JANGKAR).iso == "2022-09-09"
    assert iso("6 bulan sejak penetapan", JANGKAR).iso == "2023-03-23"


def test_relatif_ujung_bulan_dipotong():
    assert iso("3 months after adoption", date(2026, 11, 30)).iso == "2027-02-28"


def test_relatif_tanpa_jangkar_perlu_ditinjau():
    h = iso("lima tahun setelah penetapan")
    assert h.status == "perlu_ditinjau" and h.iso is None


def test_rentang_memakai_akhir_rentang():
    h = iso("2030-2035")
    assert h.iso == "2035-12-31" and h.iso_awal == "2030-12-31"


@pytest.mark.parametrize("teks", ["segera", "as soon as possible", "sebelum 2030", "before 2030"])
def test_ambigu_perlu_ditinjau(teks):
    assert iso(teks).status == "perlu_ditinjau"


def test_tanpa_tenggat_ok_tanpa_tanggal():
    h = iso("tanpa batas waktu")
    assert h.status == "ok" and h.iso is None


def test_tanggal_tidak_ada():
    assert iso("31 Februari 2030").status == "perlu_ditinjau"


def test_tidak_ada_pola():
    assert baca_teks("dilaksanakan dengan baik") is None


def test_ekspresi_rusak_dari_llm():
    assert selesaikan({"tipe": "tahun", "nilai": "dua ribu tiga puluh"}).status == "perlu_ditinjau"
    assert selesaikan({"nilai": 2030}).status == "perlu_ditinjau"
    assert selesaikan({"tipe": "aneh"}).status == "perlu_ditinjau"


def test_periksa_silang():
    assert periksa_selaras("akhir 2030", {"tipe": "tahun", "nilai": 2030, "bagian": "akhir"})["status"] == "selaras"
    salah = periksa_selaras("akhir 2030", {"tipe": "tahun", "nilai": 2035})
    assert salah["status"] == "tidak_selaras" and salah["iso_aturan"] == "2030-12-31"
    assert periksa_selaras("dilaksanakan baik", {"tipe": "tahun", "nilai": 2030})["status"] == "tidak_dapat_diperiksa"
