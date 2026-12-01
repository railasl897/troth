from pathlib import Path

import pytest

from radar.pemecah import pecah_butir
from radar.penjajar import AMBANG_ATAS, AMBANG_BAWAH, jajarkan, skor

ROOT = Path(__file__).resolve().parent.parent


def b(id, tindakan, jumlah=None):
    return {"id": id, "tindakan": tindakan, "nilai": {"jumlah_teks": jumlah} if jumlah else None}


class Hakim:
    def __init__(self, jawab):
        self.jawab, self.panggilan = jawab, []

    def __call__(self, lama, baru):
        self.panggilan.append((lama["id"], baru["id"]))
        return self.jawab


def tes_dua_sisi_kosong_tidak_memanggil_hakim():
    hakim = Hakim("sama")
    lama = [b("v1-001", "menanam pohon")]
    r = jajarkan(lama, [], hakim)
    assert r.pasangan == [] and r.lama_tanpa_pasangan == lama and r.baru_tanpa_pasangan == []
    r = jajarkan([], lama, hakim)
    assert r.baru_tanpa_pasangan == lama and hakim.panggilan == []


def tes_butir_mirip_dipasangkan_tanpa_hakim_walau_urutan_berubah():
    lama = [b("v1-001", "menanam pohon di kota", "500"), b("v1-002", "menyediakan halte bus", "10")]
    baru = [b("v2-001", "menyediakan halte bus", "12"), b("v2-002", "menanam pohon di kota", "500")]
    hakim = Hakim("berbeda")
    r = jajarkan(lama, baru, hakim)
    assert [(x["id"], y["id"]) for x, y in r.pasangan] == [("v1-001", "v2-002"), ("v1-002", "v2-001")]
    assert hakim.panggilan == [] and r.ditanya == 0


def tes_butir_tanpa_lawan_menjadi_dihapus_dan_ditambahkan_tanpa_hakim():
    lama = [b("v1-001", "menanam pohon di kota"), b("v1-002", "melarang air kemasan botol")]
    baru = [b("v2-001", "menanam pohon di kota"), b("v2-002", "mengelola limbah elektronik rumah tangga")]
    hakim = Hakim("sama")
    r = jajarkan(lama, baru, hakim)
    assert [x["id"] for x in r.lama_tanpa_pasangan] == ["v1-002"]
    assert [x["id"] for x in r.baru_tanpa_pasangan] == ["v2-002"]
    assert hakim.panggilan == []


def _abu_abu():
    lama, baru = [b("v1-001", "menurunkan emisi sektor energi dan transportasi pada 2030")], \
                 [b("v2-001", "menurunkan emisi sektor pertanian pada 2035")]
    assert AMBANG_BAWAH <= skor(lama[0], baru[0]) < AMBANG_ATAS
    return lama, baru


def tes_zona_abu_abu_sama_memasangkan():
    lama, baru = _abu_abu()
    hakim = Hakim("sama")
    r = jajarkan(lama, baru, hakim)
    assert len(r.pasangan) == 1 and r.ditanya == 1 and r.ragu == []


def tes_zona_abu_abu_berbeda_tidak_memasangkan():
    lama, baru = _abu_abu()
    r = jajarkan(lama, baru, Hakim("berbeda"))
    assert r.pasangan == [] and r.ditanya == 1 and r.ragu == []
    assert r.lama_tanpa_pasangan == lama and r.baru_tanpa_pasangan == baru


@pytest.mark.parametrize("jawab", ["tidak_pasti", "entah"])
def tes_zona_abu_abu_abstain_dicatat_ragu(jawab):
    lama, baru = _abu_abu()
    r = jajarkan(lama, baru, Hakim(jawab))
    assert r.pasangan == [] and r.ragu == [(lama[0], baru[0])]


def tes_tanpa_hakim_zona_abu_abu_dicatat_ragu_dan_tidak_dipasangkan():
    lama, baru = _abu_abu()
    r = jajarkan(lama, baru)
    assert r.pasangan == [] and r.ragu == [(lama[0], baru[0])] and r.ditanya == 0


def tes_satu_lawan_satu_dua_butir_mirip_satu_lawan():
    lama = [b("v1-001", "menanam 500 pohon di kota"), b("v1-002", "menanam 500 pohon di kota")]
    baru = [b("v2-001", "menanam 500 pohon di kota")]
    r = jajarkan(lama, baru)
    assert len(r.pasangan) == 1 and len(r.lama_tanpa_pasangan) == 1


def tes_ambang_tidak_valid():
    with pytest.raises(ValueError):
        jajarkan([b("a-1", "x")], [b("b-1", "x")], ambang_atas=40, ambang_bawah=60)


def tes_butir_pemecah_tanpa_ekstraksi_memakai_teks():
    lama = pecah_butir((ROOT / "data/sintetis/s01lama.txt").read_text(encoding="utf-8"), "lama", "v1")
    baru = pecah_butir((ROOT / "data/sintetis/s01baru.txt").read_text(encoding="utf-8"), "baru", "v2")
    r = jajarkan(lama, baru)
    assert len(r.pasangan) + len(r.lama_tanpa_pasangan) == len(lama)
    assert len(r.pasangan) + len(r.baru_tanpa_pasangan) == len(baru)
    assert all(x["id"].startswith("v1-") and y["id"].startswith("v2-") for x, y in r.pasangan)
