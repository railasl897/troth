"""Data demo harus keluaran pipeline asli (konfigurasi D) yang diputar dari cache."""
import json
from pathlib import Path

import pytest

from radar.alur import analisis_pasangan
from radar.bukti import putuskan_status
from radar.demo import bangun_demo
from radar.model import adaptor
from radar.skema import galat

ROOT = Path(__file__).resolve().parent.parent
DEMO = bangun_demo("en")
DEMO_ID = bangun_demo("id")
DUA_BAHASA = DEMO["pasangan"] + DEMO_ID["pasangan"]


def _pas(demo, pid):
    return next(p for p in demo["pasangan"] if p["id"] == pid)


def _ringkas(pas):
    return [(p["jenis"], p["bukti"]["status"]) for p in pas["perubahan"]]


def _templat(bukti, bahasa):
    return putuskan_status(bukti["kutipan_ada"], bukti["dukungan"], True, bahasa)["alasan"]


def test_dua_pasangan_memakai_teks_dokumen_aslinya():
    assert [p["id"] for p in DEMO["pasangan"]] == ["ndc-2021-2022", "sint-01"]
    berkas = [("data/ndc/ndc-2021-target.txt", "data/ndc/ndc-2022-target.txt"),
              ("data/sintetis/sint-01-lama.txt", "data/sintetis/sint-01-baru.txt")]
    for pas, (lama, baru) in zip(DEMO["pasangan"], berkas):
        assert pas["teks_lama"] == (ROOT / lama).read_text(encoding="utf-8")
        assert pas["teks_baru"] == (ROOT / baru).read_text(encoding="utf-8")


def test_hanya_kunci_yang_diwajibkan_dan_sumbernya_pipeline():
    for pas in DUA_BAHASA:
        assert set(pas) == {"id", "judul", "bahasa", "versi_lama", "versi_baru", "teks_lama", "teks_baru",
                            "perubahan", "buatan_tangan", "sumber_butir"}
        assert pas["sumber_butir"] == "pipeline" and pas["buatan_tangan"] == []


def test_perubahan_sama_dengan_keluaran_pipeline_d():
    for pas in DEMO["pasangan"]:
        asli = analisis_pasangan(pas["teks_lama"], pas["teks_baru"], pas["bahasa"], "D", adaptor(), "en")["perubahan"]
        assert len(pas["perubahan"]) == len(asli)
        for tampil, p in zip(pas["perubahan"], asli):
            assert {k: v for k, v in tampil.items() if k != "bukti"} == {k: v for k, v in p.items() if k != "bukti"}
            for kunci in ("kutipan_ada", "dukungan", "status"):
                assert tampil["bukti"][kunci] == p["bukti"][kunci]
            assert p["bukti"]["alasan"].startswith(tampil["bukti"]["alasan"])


def test_ndc_memuat_empat_perubahan_asli():
    ndc = _pas(DEMO, "ndc-2021-2022")
    assert _ringkas(ndc) == [("nilai_berubah", "terverifikasi"), ("dasar_berubah", "terverifikasi"),
                             ("dihapus", "terverifikasi"), ("ditambahkan", "terverifikasi")]
    nilai = ndc["perubahan"][0]["detail"]
    assert (nilai["dari"], nilai["ke"]) == (41.0, 43.2)


def test_sint01_memuat_dua_terverifikasi_dan_satu_ditolak():
    s = _pas(DEMO, "sint-01")
    assert _ringkas(s) == [("tenggat_bergeser", "terverifikasi"), ("kewajiban_berubah", "terverifikasi"),
                           ("cakupan_berubah", "ditolak")]
    tenggat, kewajiban, cakupan = s["perubahan"]
    assert (tenggat["detail"]["dari"], tenggat["detail"]["ke"]) == ("2030-12-31", "2035-12-31")
    assert (kewajiban["detail"]["dari"], kewajiban["detail"]["ke"]) == ("wajib", "diupayakan")
    assert cakupan["bukti"]["kutipan_ada"] is True and cakupan["bukti"]["dukungan"] == "tidak_mendukung"


def test_semua_perubahan_lolos_skema():
    for pas in DUA_BAHASA:
        for p in pas["perubahan"]:
            assert galat(p, "perubahan") == [], p["jenis"]


def test_kutipan_ada_persis_di_teks_dokumen():
    # UI menyorot kutipan dengan indexOf, jadi harus persis, bukan sekadar mirip
    for pas in DUA_BAHASA:
        for p in pas["perubahan"]:
            assert p["kutipan_lama"] is None or p["kutipan_lama"] in pas["teks_lama"]
            assert p["kutipan_baru"] is None or p["kutipan_baru"] in pas["teks_baru"]


def test_demo_inggris_hanya_kalimat_templat_tanpa_catatan_penilai():
    for pas in DEMO["pasangan"]:
        for p in pas["perubahan"]:
            assert p["bukti"]["alasan"] == _templat(p["bukti"], "en")


def test_demo_indonesia_memuat_templat_dan_catatan_penilai():
    for pas in DEMO_ID["pasangan"]:
        for p in pas["perubahan"]:
            templat = _templat(p["bukti"], "id")
            assert p["bukti"]["alasan"].startswith(templat) and len(p["bukti"]["alasan"]) > len(templat)


def test_dua_bahasa_sama_isinya_kecuali_teks_tampilan():
    def isi(p):
        return p["jenis"], p["kutipan_lama"], p["kutipan_baru"], p["bukti"]["status"]
    for en, indo in zip(DEMO["pasangan"], DEMO_ID["pasangan"]):
        assert en["id"] == indo["id"] and en["judul"] != indo["judul"]
        assert [isi(p) for p in en["perubahan"]] == [isi(p) for p in indo["perubahan"]]


def test_menolak_dibangun_di_luar_mode_contoh():
    class AdaptorHidup:
        class k:
            mode = "gemini"
    with pytest.raises(RuntimeError):
        bangun_demo("en", AdaptorHidup())


def test_berkas_data_demo_sinkron_dengan_pembangun():
    for nama, demo in (("demo.json", DEMO), ("demo.id.json", DEMO_ID)):
        berkas = ROOT / "data" / "demo" / nama
        assert json.loads(berkas.read_text(encoding="utf-8")) == json.loads(json.dumps(demo))
