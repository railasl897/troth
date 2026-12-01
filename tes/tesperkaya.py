import copy

from radar.perkaya import perkaya
from radar.skema import galat


def butir(**ubah):
    dasar = {
        "id": "v2-001", "versi": "2022", "halaman": 12,
        "kutipan": "increases unconditional emission reduction target of 31.89%",
        "pelaku": "Indonesia", "tindakan": "reduce emissions",
        "nilai": {"jumlah_teks": "31,89%", "jumlah": None, "satuan": None, "kondisi": None},
        "tenggat": {"ekspresi": {"tipe": "tahun", "nilai": 2030, "bagian": "akhir"}, "iso": None},
        "dasar": None, "kewajiban": "wajib", "cakupan": [],
    }
    dasar.update(ubah)
    return dasar


def test_mengisi_jumlah_dan_satuan_dari_teks():
    hasil = perkaya(butir(), "id")
    assert hasil["nilai"]["jumlah"] == 31.89
    assert hasil["nilai"]["satuan"] == "persen"


def test_mengisi_iso_dari_ekspresi():
    assert perkaya(butir(), "id")["tenggat"]["iso"] == "2030-12-31"


def test_tidak_mengubah_masukan():
    asli = butir()
    salinan = copy.deepcopy(asli)
    perkaya(asli, "id")
    assert asli == salinan


def test_angka_ambigu_dibiarkan_null_dan_dicatat():
    b = butir(nilai={"jumlah_teks": "1.000 ton", "jumlah": None, "satuan": None, "kondisi": None})
    hasil = perkaya(b, "auto")
    assert hasil["nilai"]["jumlah"] is None
    assert any("1.000" in c for c in hasil["catatan"])


def test_ekspresi_relatif_tanpa_jangkar_dicatat():
    b = butir(tenggat={"ekspresi": {"tipe": "relatif", "jumlah": 5, "satuan": "tahun", "arah": "setelah",
                                    "jangkar": "adoption"}, "iso": None})
    hasil = perkaya(b, "en")
    assert hasil["tenggat"]["iso"] is None
    assert hasil["catatan"], "alasan perlu ditinjau harus masuk catatan"


def test_nilai_buatan_llm_ditimpa_hitungan_kode():
    b = butir(nilai={"jumlah_teks": "31,89%", "jumlah": 999, "satuan": "x", "kondisi": None})
    hasil = perkaya(b, "id")
    assert hasil["nilai"]["jumlah"] == 31.89 and hasil["nilai"]["satuan"] == "persen"


def test_nilai_dan_tenggat_null_tetap_null():
    hasil = perkaya(butir(nilai=None, tenggat=None), "id")
    assert hasil["nilai"] is None and hasil["tenggat"] is None


def test_idempoten_catatan_tidak_berlipat():
    b = butir(nilai={"jumlah_teks": "1.000 ton", "jumlah": None, "satuan": None, "kondisi": None})
    sekali = perkaya(b, "auto")
    dua_kali = perkaya(sekali, "auto")
    assert sekali["catatan"] == dua_kali["catatan"]


def test_hasil_lolos_skema_butir():
    assert galat(perkaya(butir(), "id"), "butir") == []


def test_rentang_tidak_dianggap_perlu_ditinjau():
    b = butir(nilai={"jumlah_teks": "65-75%", "jumlah": 70, "satuan": None, "kondisi": None})
    hasil = perkaya(b, "id")
    assert hasil["nilai"]["jumlah"] is None, "rentang tidak punya satu jumlah"
    assert hasil["nilai"]["satuan"] == "persen"
    assert not any("perlu ditinjau" in c or "needs review" in c for c in hasil.get("catatan", []))
    assert any("65" in c and "75" in c for c in hasil["catatan"]), "batas rentang dicatat"
