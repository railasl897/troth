from radar.pesan import T


def test_pesan_dua_bahasa():
    assert T("tgl_sama", "id", dari="2028-12-31", ke="2028-12-31") == "tanggal sama: 2028-12-31"
    assert T("tgl_sama", "en", dari="2028-12-31", ke="2028-12-31") == "same date: 2028-12-31"


def test_bahasa_tak_dikenal_jatuh_ke_inggris():
    assert T("tgl_sama", "fr", dari="a", ke="a") == "same date: a"


def test_kunci_tak_dikenal_gagal_keras():
    import pytest
    with pytest.raises(KeyError):
        T("tidak_ada", "id")


def test_satuan_persen_ditulis_percent_di_keluaran_inggris():
    assert T("nilai_dibaca", "en", teks="29%", jumlah=29.0, satuan="persen") == "'29%' read as 29.0 percent"
    assert T("nilai_dibaca", "id", teks="29%", jumlah=29.0, satuan="persen") == "'29%' dibaca 29.0 persen"
    assert T("klaim_nilai", "en", dari=29.0, ke=31.89, satuan="persen") == "The value changed from 29.0 to 31.89 percent."
    assert T("nilai_satuan_beda", "en", dari="persen", ke="ha") == "unit differs: percent to ha"


def test_tingkat_kewajiban_dan_arah_ditulis_inggris_di_keluaran_inggris():
    assert T("kew_beda", "en", dari="wajib", ke="diupayakan", arah="melemah") == "obligation must to tries to (weaker)"
    assert T("kew_beda", "id", dari="wajib", ke="diupayakan", arah="melemah") == "kewajiban wajib menjadi diupayakan (melemah)"
    assert T("kew_kamus", "en", kata="berupaya", tingkat="diupayakan") == "obligation word 'berupaya' read as tries to"
    assert T("kew_label_beda", "en", llm="wajib", kamus="diupayakan") == "LLM label 'must' differs from the dictionary 'tries to', using the dictionary"
