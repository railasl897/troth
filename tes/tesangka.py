import pytest

from radar.angka import bandingkan, baca_angka


@pytest.mark.parametrize("teks,bahasa,jumlah,satuan", [
    ("31,89%", "auto", 31.89, "persen"),
    ("31.89 percent", "auto", 31.89, "persen"),
    ("29 persen", "auto", 29.0, "persen"),
    ("43.20%", "auto", 43.2, "persen"),
    ("1.234,56", "auto", 1234.56, None),
    ("1,234.56 tonnes", "auto", 1234.56, "tonnes"),
    ("1.000.000 ton", "auto", 1_000_000.0, "ton"),
    ("1.000 ton", "id", 1000.0, "ton"),
    ("1.000 ton", "en", 1.0, "ton"),
    ("2,5 juta ton", "auto", 2_500_000.0, "ton"),
    ("2.5 million tonnes", "auto", 2_500_000.0, "tonnes"),
])
def test_baca_angka(teks, bahasa, jumlah, satuan):
    a = baca_angka(teks, bahasa)
    assert a.status == "ok" and a.jumlah == pytest.approx(jumlah) and a.satuan == satuan


def test_ambigu_tanpa_bahasa():
    a = baca_angka("1.000 ton")
    assert a.status == "perlu_ditinjau" and a.jumlah is None


@pytest.mark.parametrize("teks", ["65-75%", "65 sampai 75 persen", "65 to 75 percent"])
def test_rentang(teks):
    a = baca_angka(teks)
    assert (a.batas_bawah, a.batas_atas, a.satuan) == (65.0, 75.0, "persen")


def test_tanpa_angka():
    assert baca_angka("tidak ada angka").status == "perlu_ditinjau"


def test_bandingkan_naik_turun_sama():
    naik = bandingkan(baca_angka("29 persen"), baca_angka("31,89 persen"))
    assert naik["arah"] == "naik" and naik["selisih"] == pytest.approx(2.89)
    assert bandingkan(baca_angka("30 persen"), baca_angka("25 persen"))["arah"] == "turun"
    assert bandingkan(baca_angka("29 persen"), baca_angka("29,0 persen"))["sama"] is True


def test_bandingkan_satuan_beda_dan_perlu_ditinjau():
    assert bandingkan(baca_angka("29 persen"), baca_angka("29 ton"))["satuan_beda"] is True
    assert bandingkan(baca_angka("1.000 ton"), baca_angka("29 ton"))["sama"] is None


def test_bandingkan_rentang_melebar():
    lama, baru = baca_angka("75%"), baca_angka("65-75%")
    assert bandingkan(lama, baru)["sama"] is None
    assert bandingkan(baca_angka("65-75%"), baca_angka("65-75 persen"))["sama"] is True
    assert bandingkan(baca_angka("75-80%"), baca_angka("65-75%"))["sama"] is False
