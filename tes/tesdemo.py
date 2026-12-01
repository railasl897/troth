import json
from pathlib import Path

from radar.demo import bangun_demo
from radar.skema import galat

DEMO = bangun_demo()
SEMUA = [p for pas in DEMO["pasangan"] for p in pas["perubahan"]]


def test_semua_perubahan_lolos_skema():
    for p in SEMUA:
        assert galat(p, "perubahan") == [], p["jenis"]


def test_ada_dua_pasangan_dengan_teks_dokumen():
    ids = [p["id"] for p in DEMO["pasangan"]]
    assert ids == ["ndc-2021-2022", "demo-01"]
    for pas in DEMO["pasangan"]:
        assert pas["teks_lama"] and pas["teks_baru"] and pas["bahasa"] in ("en", "id")


def test_ndc_dua_nilai_berubah_terverifikasi():
    ndc = DEMO["pasangan"][0]["perubahan"]
    nilai = [p for p in ndc if p["jenis"] == "nilai_berubah"]
    assert [(p["detail"]["dari"], p["detail"]["ke"]) for p in nilai] == [(29.0, 31.89), (41.0, 43.2)]
    assert all(p["bukti"]["status"] == "terverifikasi" for p in nilai)


def test_demo01_memuat_lima_jenis_dan_tanpa_butir_sama():
    pas = DEMO["pasangan"][1]
    jenis = sorted(p["jenis"] for i, p in enumerate(pas["perubahan"]) if i not in pas["buatan_tangan"])
    assert jenis == ["dihapus", "ditambahkan", "kewajiban_berubah", "nilai_berubah", "tenggat_bergeser"]


def test_kutipan_semua_ada_di_teks_dokumen():
    from radar.bukti import kutipan_ada
    for pas in DEMO["pasangan"]:
        for p in pas["perubahan"]:
            if p["bukti"]["status"] != "ditolak" or p["bukti"]["kutipan_ada"]:
                assert kutipan_ada(p["kutipan_lama"], pas["teks_lama"]) or p["kutipan_lama"] is None
                assert kutipan_ada(p["kutipan_baru"], pas["teks_baru"]) or p["kutipan_baru"] is None


def test_tepat_satu_contoh_ditolak_dan_ditandai_buatan_tangan():
    ditolak = [(pas["id"], i) for pas in DEMO["pasangan"] for i, p in enumerate(pas["perubahan"])
               if p["bukti"]["status"] == "ditolak"]
    assert len(ditolak) == 1
    pid, i = ditolak[0]
    pas = next(x for x in DEMO["pasangan"] if x["id"] == pid)
    bukti = pas["perubahan"][i]["bukti"]
    assert bukti["kutipan_ada"] is True and bukti["dukungan"] == "tidak_mendukung"
    assert pas["buatan_tangan"] == [i]
    assert all(x["buatan_tangan"] == [] for x in DEMO["pasangan"] if x["id"] != pid)


def test_tepat_satu_contoh_perlu_ditinjau_karena_penilai_ragu():
    ragu = [(pas["id"], p) for pas in DEMO["pasangan"] for p in pas["perubahan"]
            if p["bukti"]["status"] == "perlu_ditinjau"]
    assert len(ragu) == 1
    pid, p = ragu[0]
    assert pid == "demo-01" and p["jenis"] == "kewajiban_berubah"
    assert p["bukti"]["kutipan_ada"] is True and p["bukti"]["dukungan"] == "tidak_pasti"


def test_hanya_pasangan_dan_perubahan_yang_diwajibkan_kunci():
    for pas in DEMO["pasangan"]:
        assert set(pas) == {"id", "judul", "bahasa", "versi_lama", "versi_baru", "teks_lama", "teks_baru",
                            "perubahan", "buatan_tangan", "sumber_butir"}
        assert pas["sumber_butir"] == "tangan"


def test_berkas_data_contoh_sinkron_dengan_pembangun():
    berkas = Path(__file__).resolve().parent.parent / "data" / "demo" / "demo.json"
    assert json.loads(berkas.read_text()) == json.loads(json.dumps(DEMO))


def test_versi_indonesia_punya_status_sama_dan_teks_berbeda():
    from radar.demo import bangun_demo as bangun
    id_ = bangun("id")
    for pen, pid in zip(DEMO["pasangan"], id_["pasangan"]):
        assert pen["id"] == pid["id"]
        assert [p["bukti"]["status"] for p in pen["perubahan"]] == [p["bukti"]["status"] for p in pid["perubahan"]]
        assert pen["judul"] != pid["judul"]
    assert DEMO["pasangan"][0]["perubahan"][0]["bukti"]["alasan"] != id_["pasangan"][0]["perubahan"][0]["bukti"]["alasan"]


def test_berkas_demo_indonesia_sinkron_dengan_pembangun():
    from radar.demo import bangun_demo as bangun
    berkas = Path(__file__).resolve().parent.parent / "data" / "demo" / "demo.id.json"
    assert json.loads(berkas.read_text()) == json.loads(json.dumps(bangun("id")))
