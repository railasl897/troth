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
