import pytest

from radar.bukti import kutipan_ada, lengkapi_bukti, normalisasi, putuskan_status, rumuskan_klaim
from radar.skema import galat

TEKS_LAMA = "1. Pemerintah Kota wajib menyediakan 20 halte bus listrik sampai 2028.\n2. Pemerintah Kota akan menanam 100.000 pohon."
TEKS_BARU = "1. Pemerintah Kota wajib menyediakan 20 halte bus listrik sampai 2032.\n2. Pemerintah Kota akan menanam 100.000 pohon."


# ---------- pencocokan kutipan persis ----------

def test_kutipan_persis_ditemukan():
    assert kutipan_ada("wajib menyediakan 20 halte bus listrik sampai 2028", TEKS_LAMA)


def test_spasi_dan_baris_baru_dirapikan():
    teks = "Pemerintah Kota wajib\n   menyediakan  20 halte\tbus listrik"
    assert kutipan_ada("wajib menyediakan 20 halte bus listrik", teks)


def test_kata_terpotong_tanda_hubung_di_akhir_baris_disambung():
    assert kutipan_ada("emissions reduction", "greenhouse gas emis-\nsions reduction by 2030")


def test_kutipan_kutip_melengkung_disamakan():
    assert kutipan_ada('he said "yes"', "he said “yes” to the plan")


def test_kutipan_yang_diubah_satu_kata_ditolak():
    assert not kutipan_ada("wajib menyediakan 25 halte bus listrik", TEKS_LAMA)


def test_huruf_besar_kecil_dibedakan():
    assert not kutipan_ada("WAJIB menyediakan 20 halte", TEKS_LAMA)


def test_kutipan_kosong_atau_none_tidak_dianggap_ada():
    assert not kutipan_ada("", TEKS_LAMA)
    assert not kutipan_ada("   ", TEKS_LAMA)


def test_normalisasi_idempoten():
    teks = "a  b\n c “d” – e"
    assert normalisasi(normalisasi(teks)) == normalisasi(teks)


# ---------- tabel keputusan ----------

@pytest.mark.parametrize("ada,dukungan,selaras,status", [
    (True, "mendukung", True, "terverifikasi"),
    (False, "mendukung", True, "ditolak"),
    (False, "tidak_pasti", True, "ditolak"),
    (True, "tidak_mendukung", True, "ditolak"),
    (True, "tidak_mendukung", False, "ditolak"),
    (True, "tidak_pasti", True, "perlu_ditinjau"),
    (True, "mendukung", False, "perlu_ditinjau"),
    (True, "tidak_pasti", False, "perlu_ditinjau"),
    (True, None, True, "perlu_ditinjau"),
])
def test_tabel_keputusan(ada, dukungan, selaras, status):
    assert putuskan_status(ada, dukungan, selaras, "id")["status"] == status


def test_dukungan_di_luar_nilai_sah_gagal_keras():
    with pytest.raises(ValueError):
        putuskan_status(True, "mungkin", True, "id")


def test_alasan_dua_bahasa():
    assert putuskan_status(False, "mendukung", True, "id")["alasan"] != putuskan_status(False, "mendukung", True, "en")["alasan"]


# ---------- melengkapi perubahan ----------

def perubahan(jenis="tenggat_bergeser", **ubah):
    dasar = {
        "jenis": jenis, "butir_lama": "v1-001", "butir_baru": "v2-001",
        "detail": {"dari": "2028-12-31", "ke": "2032-12-31", "selisih_bulan": 48},
        "kutipan_lama": "wajib menyediakan 20 halte bus listrik sampai 2028",
        "kutipan_baru": "wajib menyediakan 20 halte bus listrik sampai 2032",
        "langkah": ["x"],
    }
    dasar.update(ubah)
    return dasar


def penilai_setuju(klaim, kutipan_lama, kutipan_baru):
    return {"dukungan": "mendukung", "alasan": "Tahunnya berbeda."}


def test_terverifikasi_lolos_skema():
    hasil = lengkapi_bukti(perubahan(), TEKS_LAMA, TEKS_BARU, penilai_setuju, "id")
    assert hasil["bukti"]["status"] == "terverifikasi" and hasil["bukti"]["kutipan_ada"] is True
    assert hasil["bukti"]["dukungan"] == "mendukung" and "Tahunnya berbeda." in hasil["bukti"]["alasan"]
    assert galat(hasil, "perubahan") == []


def test_tidak_mengubah_masukan_dan_menambah_bukti_saja():
    asli = perubahan()
    hasil = lengkapi_bukti(asli, TEKS_LAMA, TEKS_BARU, penilai_setuju, "id")
    assert "bukti" not in asli
    assert {k: v for k, v in hasil.items() if k != "bukti"} == asli


def test_kutipan_tak_ada_ditolak_dan_penilai_tidak_dipanggil():
    dipanggil = []
    def penilai(*a):
        dipanggil.append(a)
        return {"dukungan": "mendukung", "alasan": "-"}
    p = perubahan(kutipan_baru="wajib menyediakan 99 halte bus listrik sampai 2032")
    hasil = lengkapi_bukti(p, TEKS_LAMA, TEKS_BARU, penilai, "id")
    assert hasil["bukti"]["status"] == "ditolak" and hasil["bukti"]["kutipan_ada"] is False
    assert dipanggil == [], "hemat kuota: tidak perlu menilai kutipan yang tidak ada"
    assert galat(hasil, "perubahan") == []


def test_penilai_bilang_tidak_mendukung_ditolak_dengan_alasan():
    def penilai(*a):
        return {"dukungan": "tidak_mendukung", "alasan": "Kutipan tidak menyebut tenggat."}
    hasil = lengkapi_bukti(perubahan(), TEKS_LAMA, TEKS_BARU, penilai, "id")
    assert hasil["bukti"]["status"] == "ditolak" and "tidak menyebut tenggat" in hasil["bukti"]["alasan"]


def test_detail_perlu_ditinjau_menahan_status_meski_penilai_setuju():
    p = perubahan(detail={"dari": None, "ke": "2030-12-31", "perlu_ditinjau": "ekspresi tidak jelas"})
    hasil = lengkapi_bukti(p, TEKS_LAMA, TEKS_BARU, penilai_setuju, "id")
    assert hasil["bukti"]["status"] == "perlu_ditinjau"


def test_penilai_menerima_klaim_dan_kedua_kutipan():
    diterima = {}
    def penilai(klaim, kl, kb):
        diterima.update(klaim=klaim, kl=kl, kb=kb)
        return {"dukungan": "tidak_pasti", "alasan": "?"}
    hasil = lengkapi_bukti(perubahan(), TEKS_LAMA, TEKS_BARU, penilai, "en")
    assert "2028-12-31" in diterima["klaim"] and "2032-12-31" in diterima["klaim"]
    assert diterima["kl"].endswith("2028") and diterima["kb"].endswith("2032")
    assert hasil["bukti"]["status"] == "perlu_ditinjau"


def test_klaim_ke_penilai_selalu_inggris_walau_keluaran_indonesia():
    diterima = []
    def penilai(klaim, kl, kb):
        diterima.append(klaim)
        return {"dukungan": "mendukung", "alasan": "-"}
    en = lengkapi_bukti(perubahan(), TEKS_LAMA, TEKS_BARU, penilai, "en")
    indo = lengkapi_bukti(perubahan(), TEKS_LAMA, TEKS_BARU, penilai, "id")
    # penilai direkam dengan klaim bahasa Inggris; bahasa keluaran hanya untuk teks yang ditampilkan
    assert diterima == [rumuskan_klaim(perubahan(), "en")] * 2
    assert indo["bukti"]["alasan"] != en["bukti"]["alasan"]


def test_galat_penilai_tidak_ditelan():
    def penilai(*a):
        raise RuntimeError("kuota habis")
    with pytest.raises(RuntimeError):
        lengkapi_bukti(perubahan(), TEKS_LAMA, TEKS_BARU, penilai, "id")


def test_tanpa_penilai_status_perlu_ditinjau_bila_kutipan_ada():
    hasil = lengkapi_bukti(perubahan(), TEKS_LAMA, TEKS_BARU, None, "id")
    assert hasil["bukti"]["status"] == "perlu_ditinjau" and hasil["bukti"]["dukungan"] == "tidak_pasti"


def test_dihapus_hanya_memeriksa_kutipan_lama():
    p = perubahan("dihapus", butir_baru=None, kutipan_baru=None, detail={},
                  kutipan_lama="akan menanam 100.000 pohon")
    # kutipan lama masih ada di versi baru: butir tidak benar-benar dihapus
    hasil = lengkapi_bukti(p, TEKS_LAMA, TEKS_BARU, penilai_setuju, "id")
    assert hasil["bukti"]["status"] == "ditolak"
    assert galat(hasil, "perubahan") == []


def test_dihapus_sungguhan_terverifikasi():
    p = perubahan("dihapus", butir_baru=None, kutipan_baru=None, detail={},
                  kutipan_lama="wajib menyediakan 20 halte bus listrik sampai 2028")
    hasil = lengkapi_bukti(p, TEKS_LAMA, "1. Dokumen baru tanpa butir itu.", penilai_setuju, "id")
    assert hasil["bukti"]["status"] == "terverifikasi"


def test_ditambahkan_yang_kutipannya_sudah_ada_di_versi_lama_ditolak():
    p = perubahan("ditambahkan", butir_lama=None, kutipan_lama=None, detail={},
                  kutipan_baru="akan menanam 100.000 pohon")
    assert lengkapi_bukti(p, TEKS_LAMA, TEKS_BARU, penilai_setuju, "id")["bukti"]["status"] == "ditolak"


# ---------- rumusan klaim untuk penilai ----------

@pytest.mark.parametrize("jenis,detail,kata", [
    ("nilai_berubah", {"dari": 29.0, "ke": 31.89, "satuan": "persen", "arah": "naik"}, "31.89"),
    ("tenggat_bergeser", {"dari": "2028-12-31", "ke": "2032-12-31"}, "2032-12-31"),
    ("kewajiban_berubah", {"dari": "wajib", "ke": "diupayakan", "arah": "melemah"}, "tries to"),
    ("dasar_berubah", {"dari": "tahun 2015", "ke": "BAU"}, "BAU"),
    ("cakupan_berubah", {"dari": ["a"], "ke": ["b"], "ditambah": ["b"], "dihapus": ["a"]}, "b"),
    ("dihapus", {}, "old"),
    ("ditambahkan", {}, "new"),
])
def test_rumuskan_klaim_memuat_isi_perubahan(jenis, detail, kata):
    p = perubahan(jenis, detail=detail)
    assert kata in rumuskan_klaim(p, "en")
