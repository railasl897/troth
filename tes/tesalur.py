import re

import pytest

from radar import alur
from radar.model import EkstraksiGagal
from radar.skema import galat


def _butir(id, versi, kutipan, pelaku, tindakan, jumlah_teks=None, tenggat=None, dasar=None,
           kewajiban="tidak_jelas", cakupan=None, halaman=1):
    return {
        "id": id, "versi": versi, "halaman": halaman, "kutipan": kutipan, "pelaku": pelaku, "tindakan": tindakan,
        "nilai": {"jumlah_teks": jumlah_teks, "jumlah": None, "satuan": None, "kondisi": None} if jumlah_teks else None,
        "tenggat": {"ekspresi": tenggat, "iso": None} if tenggat else None,
        "dasar": dasar, "kewajiban": kewajiban, "cakupan": cakupan or [], "catatan": [],
    }


def _tahun(t, bagian=None):
    return {"tipe": "tahun", "nilai": t, "bagian": bagian}


LAMA = """Rencana Kota Uji (2023)

2.1 Pemerintah Kota Uji akan mencapai netralitas emisi pada akhir 2030.
2.2 Pemerintah Kota Uji wajib menanam 500 pohon pada 2028.
2.3 Pemerintah Kota Uji wajib menutup tempat pembuangan lama pada 2027.
"""
BARU = """Rencana Kota Uji (2025)

2.1 Pemerintah Kota Uji akan mencapai netralitas emisi pada akhir 2035.
2.2 Pemerintah Kota Uji berupaya menanam 500 pohon pada 2028.
2.4 Pemerintah Kota Uji wajib memasang 40 panel surya pada 2029.
"""


class Palsu:
    """Adaptor tiruan: tanpa jaringan, tanpa cache."""

    def __init__(self, gagal_pada=None, hakim="sama"):
        self.diekstrak, self.ditanya, self.dinilai = [], 0, 0
        self.gagal_pada, self.hakim = gagal_pada, hakim

    def extract(self, teks, bahasa, *, id_butir="tmp-0", versi="tmp", halaman=None):
        self.diekstrak.append(id_butir)
        if self.gagal_pada and self.gagal_pada in teks:
            raise EkstraksiGagal("rusak")
        tahun = int(re.search(r"(\d{4})", teks).group(1))
        jml = re.search(r"(\d+) (?:pohon|panel)", teks)
        kew = "wajib" if "wajib" in teks else "diupayakan" if "berupaya" in teks else "tidak_jelas"
        tindakan = re.search(r"(?:akan|wajib|berupaya) (.*?) pada", teks).group(1)
        k = teks[teks.index("Pemerintah"):].rstrip(".")
        b = _butir(id_butir, versi, k, "Pemerintah Kota Uji", tindakan, jml.group(0).split()[0] if jml else None,
                   _tahun(tahun, "akhir" if "akhir" in teks else None), None, kew, [])
        b["halaman"] = None
        return b

    def judge_match(self, a, b):
        self.ditanya += 1
        return self.hakim

    def judge_support(self, klaim, kl, kb):
        self.dinilai += 1
        return {"dukungan": "mendukung", "alasan": "ok"}

    def analisis_llm_saja(self, lama, baru, bahasa):
        return [{"jenis": "tenggat_bergeser", "butir_lama": None, "butir_baru": None, "detail": {},
                 "kutipan_lama": "x", "kutipan_baru": "y", "langkah": [],
                 "bukti": {"kutipan_ada": False, "dukungan": "tidak_pasti", "status": "perlu_ditinjau", "alasan": "a"}}]


def jenis(h):
    return sorted(p["jenis"] for p in h["perubahan"])


def test_konfigurasi_d_menjalankan_semua_tahap():
    a = Palsu()
    h = alur.analisis_pasangan(LAMA, BARU, "id", "D", a)
    assert jenis(h) == ["dihapus", "ditambahkan", "kewajiban_berubah", "tenggat_bergeser"]
    assert all("bukti" in p for p in h["perubahan"])
    assert a.dinilai >= 1 and len(a.diekstrak) == 6
    for p in h["perubahan"]:
        assert galat(p, "perubahan") == []


def test_b_tanpa_bukti_dan_tanpa_penilai():
    a = Palsu()
    h = alur.analisis_pasangan(LAMA, BARU, "id", "B", a)
    assert all("bukti" not in p for p in h["perubahan"]) and a.dinilai == 0


def test_c_memeriksa_kutipan_tanpa_memanggil_penilai():
    a = Palsu()
    h = alur.analisis_pasangan(LAMA, BARU, "id", "C", a)
    assert all("bukti" in p for p in h["perubahan"]) and a.dinilai == 0


def test_a_memakai_analisis_llm_saja_tanpa_tahap_lain():
    a = Palsu()
    h = alur.analisis_pasangan(LAMA, BARU, "id", "A", a)
    assert len(h["perubahan"]) == 1 and a.diekstrak == []


def test_tanpa_hakim_tidak_memanggil_judge_match():
    a = Palsu()
    alur.analisis_pasangan(LAMA, BARU, "id", "B", a, tanpa_hakim=True)
    assert a.ditanya == 0


def test_butir_gagal_dilewati_dan_dicatat():
    a = Palsu(gagal_pada="menanam")
    h = alur.analisis_pasangan(LAMA, BARU, "id", "B", a)
    assert len(h["gagal"]) == 2


def test_butir_gagal_tanpa_penampung_melempar():
    with pytest.raises(EkstraksiGagal):
        alur.ekstrak_dokumen(LAMA, "v1", "v1", "id", Palsu(gagal_pada="menanam"))


def test_pemasangan_tidak_pasti_menandai_perlu_ditinjau():
    a = Palsu(hakim="tidak_pasti")
    h = alur.analisis_pasangan(LAMA, BARU, "id", "B", a, ambang_atas=100, ambang_bawah=1)
    assert h["ragu"]
    ditandai = [p for p in h["perubahan"] if "perlu_ditinjau" in p["detail"] and p["jenis"] in ("dihapus", "ditambahkan")]
    assert ditandai


def test_konfig_salah_ditolak():
    with pytest.raises(ValueError):
        alur.analisis_pasangan(LAMA, BARU, "id", "Z", Palsu())
