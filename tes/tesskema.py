import json
from datetime import date
from pathlib import Path

import pytest

from radar.angka import baca_angka
from radar.skema import galat
from radar.waktu import selesaikan

AKAR = Path(__file__).resolve().parent.parent
CONTOH = AKAR / "data" / "contoh"


def muat(nama):
    return json.loads((CONTOH / nama).read_text(encoding="utf-8"))


@pytest.mark.parametrize("berkas,skema", [("butir.json", "butir"), ("perubahan.json", "perubahan"), ("pasangan.json", "pasangan")])
def test_contoh_valid(berkas, skema):
    assert galat(muat(berkas), skema) == []


def test_skema_menolak_bidang_asing_dan_enum_salah():
    b = muat("butir.json")
    b["kewajiban"] = "mungkin"
    b["bidang_asing"] = 1
    pesan = " ".join(galat(b, "butir"))
    assert "kewajiban" in pesan and "bidang_asing" in pesan


def test_butir_contoh_selaras_dengan_penyelesai():
    """Bidang jumlah dan iso adalah milik kode, bukan LLM. Contoh harus cocok dengan hitungan kode."""
    b = muat("butir.json")
    assert selesaikan(b["tenggat"]["ekspresi"]).iso == b["tenggat"]["iso"]
    assert baca_angka(b["nilai"]["jumlah_teks"]).jumlah == b["nilai"]["jumlah"]


def test_kutipan_ada_di_dokumen_contoh():
    p = muat("pasangan.json")
    lama = (AKAR / p["berkas_lama"]).read_text(encoding="utf-8")
    baru = (AKAR / p["berkas_baru"]).read_text(encoding="utf-8")
    for k in p["kunci"]:
        if k["kutipan_lama"]:
            assert k["kutipan_lama"] in lama, k
        if k["kutipan_baru"]:
            assert k["kutipan_baru"] in baru, k


def test_kutipan_perubahan_contoh_ada_di_dokumen():
    c = muat("perubahan.json")
    p = muat("pasangan.json")
    lama = (AKAR / p["berkas_lama"]).read_text(encoding="utf-8")
    baru = (AKAR / p["berkas_baru"]).read_text(encoding="utf-8")
    assert c["kutipan_lama"] in lama and c["kutipan_baru"] in baru
