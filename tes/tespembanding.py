import pytest

from radar.pembanding import bandingkan_butir, susun_perubahan, tingkat_kewajiban


def butir(id="v1-001", versi="2021", kutipan="Pemerintah wajib menurunkan emisi 29% pada 2030", **ubah):
    dasar = {
        "id": id, "versi": versi, "halaman": 1, "kutipan": kutipan,
        "pelaku": "Pemerintah", "tindakan": "menurunkan emisi",
        "nilai": {"jumlah_teks": "29%", "jumlah": None, "satuan": None, "kondisi": None},
        "tenggat": {"ekspresi": {"tipe": "tahun", "nilai": 2030, "bagian": None}, "iso": None},
        "dasar": None, "kewajiban": "wajib", "cakupan": ["semua sektor"],
    }
    dasar.update(ubah)
    return dasar


def tenggat_tahun(t, bagian=None):
    return {"ekspresi": {"tipe": "tahun", "nilai": t, "bagian": bagian}, "iso": None}


def nilai(teks):
    return {"jumlah_teks": teks, "jumlah": None, "satuan": None, "kondisi": None}


def jenis(hasil):
    return [p["jenis"] for p in hasil]


# ---------- tanpa perubahan ----------

def test_butir_identik_tidak_menghasilkan_perubahan():
    assert bandingkan_butir(butir(), butir(id="v2-001", versi="2022"), "id") == []


def test_format_angka_beda_tapi_nilai_sama_bukan_perubahan():
    lama = butir(nilai=nilai("25%"))
    baru = butir(id="v2-001", nilai=nilai("25 persen"))
    assert bandingkan_butir(lama, baru, "id") == []


def test_koma_dan_titik_desimal_sama_bukan_perubahan():
    assert bandingkan_butir(butir(nilai=nilai("31,89%")), butir(id="v2-001", nilai=nilai("31.89 percent")), "auto") == []


def test_tahun_akhir_dan_tanggal_31_desember_bukan_perubahan():
    lama = butir(tenggat=tenggat_tahun(2030, "akhir"))
    baru = butir(id="v2-001", tenggat={"ekspresi": {"tipe": "tanggal", "hari": 31, "bulan": 12, "tahun": 2030}, "iso": None})
    assert bandingkan_butir(lama, baru, "id") == []


# ---------- nilai_berubah ----------

def test_nilai_berubah_menyimpan_dari_ke_satuan_arah():
    hasil = bandingkan_butir(butir(nilai=nilai("29%")), butir(id="v2-001", versi="2022", nilai=nilai("31,89%")), "id")
    assert jenis(hasil) == ["nilai_berubah"]
    p = hasil[0]
    assert p["detail"] == {"dari": 29.0, "ke": 31.89, "satuan": "persen", "arah": "naik"}
    assert p["butir_lama"] == "v1-001" and p["butir_baru"] == "v2-001"
    assert p["kutipan_lama"] and p["kutipan_baru"]
    assert any("tolerance" in l for l in p["langkah"])


def test_nilai_turun_dicatat_turun():
    hasil = bandingkan_butir(butir(nilai=nilai("40 percent")), butir(id="v2-001", nilai=nilai("30 percent")), "en")
    assert hasil[0]["detail"]["arah"] == "turun"


def test_satuan_beda_adalah_nilai_berubah():
    hasil = bandingkan_butir(butir(nilai=nilai("20 halte")), butir(id="v2-001", nilai=nilai("20 stasiun")), "id")
    assert jenis(hasil) == ["nilai_berubah"]
    assert hasil[0]["detail"]["satuan_dari"] == "halte" and hasil[0]["detail"]["satuan_ke"] == "stasiun"


def test_angka_ambigu_yang_teksnya_beda_ditandai_perlu_ditinjau():
    hasil = bandingkan_butir(butir(nilai=nilai("1.000 ton")), butir(id="v2-001", nilai=nilai("1.200 ton")), "auto")
    assert jenis(hasil) == ["nilai_berubah"]
    assert hasil[0]["detail"].get("perlu_ditinjau")


def test_nilai_muncul_dari_tidak_ada_dihitung_berubah():
    hasil = bandingkan_butir(butir(nilai=None), butir(id="v2-001", nilai=nilai("30%")), "id")
    assert jenis(hasil) == ["nilai_berubah"]
    assert hasil[0]["detail"]["dari"] is None and hasil[0]["detail"]["ke"] == 30.0


def test_rentang_sama_bukan_perubahan_rentang_beda_adalah_perubahan():
    assert bandingkan_butir(butir(nilai=nilai("65-75%")), butir(id="v2-001", nilai=nilai("65 to 75 percent")), "id") == []
    hasil = bandingkan_butir(butir(nilai=nilai("65-75%")), butir(id="v2-001", nilai=nilai("60-70%")), "id")
    assert jenis(hasil) == ["nilai_berubah"] and hasil[0]["detail"]["rentang"] is True


# ---------- tenggat_bergeser ----------

def test_tenggat_bergeser_hitung_selisih_bulan():
    hasil = bandingkan_butir(butir(tenggat=tenggat_tahun(2028)), butir(id="v2-001", tenggat=tenggat_tahun(2032)), "id")
    assert jenis(hasil) == ["tenggat_bergeser"]
    assert hasil[0]["detail"] == {"dari": "2028-12-31", "ke": "2032-12-31", "selisih_bulan": 48}


def test_tenggat_dimajukan_selisih_negatif():
    hasil = bandingkan_butir(butir(tenggat=tenggat_tahun(2035)), butir(id="v2-001", tenggat=tenggat_tahun(2030)), "id")
    assert hasil[0]["detail"]["selisih_bulan"] == -60


def test_tenggat_hilang_dihitung_bergeser():
    baru = butir(id="v2-001", tenggat={"ekspresi": {"tipe": "tanpa_tenggat"}, "iso": None})
    hasil = bandingkan_butir(butir(tenggat=tenggat_tahun(2030)), baru, "id")
    assert jenis(hasil) == ["tenggat_bergeser"]
    assert hasil[0]["detail"]["ke"] is None


def test_tenggat_tidak_jelas_ditandai_perlu_ditinjau():
    baru = butir(id="v2-001", tenggat={"ekspresi": {"tipe": "tidak_jelas", "alasan": "segera"}, "iso": None})
    hasil = bandingkan_butir(butir(tenggat=tenggat_tahun(2030)), baru, "id")
    assert jenis(hasil) == ["tenggat_bergeser"]
    assert hasil[0]["detail"].get("perlu_ditinjau")


def test_relatif_sama_tanpa_jangkar_bukan_perubahan():
    rel = {"ekspresi": {"tipe": "relatif", "jumlah": 5, "satuan": "tahun", "arah": "setelah", "jangkar": "adoption"}, "iso": None}
    assert bandingkan_butir(butir(tenggat=rel), butir(id="v2-001", tenggat=dict(rel)), "en") == []


def test_relatif_beda_tanpa_jangkar_ditandai_perlu_ditinjau():
    a = {"ekspresi": {"tipe": "relatif", "jumlah": 5, "satuan": "tahun", "arah": "setelah", "jangkar": "adoption"}, "iso": None}
    b = {"ekspresi": {"tipe": "relatif", "jumlah": 7, "satuan": "tahun", "arah": "setelah", "jangkar": "adoption"}, "iso": None}
    hasil = bandingkan_butir(butir(tenggat=a), butir(id="v2-001", tenggat=b), "en")
    assert jenis(hasil) == ["tenggat_bergeser"] and hasil[0]["detail"].get("perlu_ditinjau")


def test_relatif_dengan_jangkar_dihitung():
    from datetime import date
    a = {"ekspresi": {"tipe": "relatif", "jumlah": 5, "satuan": "tahun", "arah": "setelah", "jangkar": "adoption"}, "iso": None}
    b = {"ekspresi": {"tipe": "relatif", "jumlah": 7, "satuan": "tahun", "arah": "setelah", "jangkar": "adoption"}, "iso": None}
    hasil = bandingkan_butir(butir(tenggat=a), butir(id="v2-001", tenggat=b), "en", jangkar=date(2022, 9, 23))
    assert hasil[0]["detail"]["selisih_bulan"] == 24 and not hasil[0]["detail"].get("perlu_ditinjau")


# ---------- kewajiban_berubah ----------

@pytest.mark.parametrize("kutipan,tingkat", [
    ("wajib menyediakan 10 halte", "wajib"),
    ("harus memilih pemasok", "wajib"),
    ("The Council shall publish an inventory", "wajib"),
    ("operators must report annually", "wajib"),
    ("berupaya memilih pemasok", "diupayakan"),
    ("diupayakan untuk menyusun anggaran", "diupayakan"),
    ("The Council aims to publish an inventory", "diupayakan"),
    ("the city should reduce waste", "diupayakan"),
    ("akan membangun 12 halte", "tidak_jelas"),
    ("will install 8 connections", "tidak_jelas"),
    ("memenuhi kewajiban pelaporan", "tidak_jelas"),
    ("wajib berupaya mengurangi sampah", "diupayakan"),
])
def test_kamus_tingkat_kewajiban(kutipan, tingkat):
    assert tingkat_kewajiban(kutipan)[0] == tingkat


def test_kewajiban_melemah():
    lama = butir(kutipan="Setiap unit kerja harus memilih pemasok", kewajiban="wajib")
    baru = butir(id="v2-001", kutipan="Setiap unit kerja berupaya memilih pemasok", kewajiban="diupayakan")
    hasil = bandingkan_butir(lama, baru, "id")
    kew = [p for p in hasil if p["jenis"] == "kewajiban_berubah"]
    assert len(kew) == 1 and kew[0]["detail"] == {"dari": "wajib", "ke": "diupayakan", "arah": "melemah"}


def test_kewajiban_inggris_shall_ke_aims_to():
    lama = butir(kutipan="The Council shall publish an inventory", kewajiban="wajib")
    baru = butir(id="v2-001", kutipan="The Council aims to publish an inventory", kewajiban="diupayakan")
    assert "kewajiban_berubah" in jenis(bandingkan_butir(lama, baru, "en"))


def test_kamus_menang_atas_label_llm():
    # LLM salah memberi label wajib untuk kalimat yang jelas "berupaya"
    lama = butir(kutipan="wajib mengelola sampah", kewajiban="wajib")
    baru = butir(id="v2-001", kutipan="berupaya mengelola sampah", kewajiban="wajib")
    assert "kewajiban_berubah" in jenis(bandingkan_butir(lama, baru, "id"))


def test_label_llm_dipakai_bila_kutipan_tanpa_kata_kewajiban():
    lama = butir(kutipan="menurunkan emisi 29% pada 2030", kewajiban="wajib")
    baru = butir(id="v2-001", kutipan="menurunkan emisi 29% pada 2030", kewajiban="diupayakan")
    hasil = bandingkan_butir(lama, baru, "id")
    kew = [p for p in hasil if p["jenis"] == "kewajiban_berubah"]
    assert len(kew) == 1 and any("LLM" in l for l in kew[0]["langkah"])


def test_will_polos_ke_wajib_ditandai_perlu_ditinjau():
    lama = butir(kutipan="Pemerintah akan membangun halte", kewajiban="tidak_jelas")
    baru = butir(id="v2-001", kutipan="Pemerintah wajib membangun halte", kewajiban="wajib")
    hasil = bandingkan_butir(lama, baru, "id")
    kew = [p for p in hasil if p["jenis"] == "kewajiban_berubah"]
    assert len(kew) == 1 and kew[0]["detail"].get("perlu_ditinjau")


def test_kewajiban_sama_tidak_diubah():
    lama = butir(kutipan="harus melapor")
    baru = butir(id="v2-001", kutipan="wajib melapor")
    assert "kewajiban_berubah" not in jenis(bandingkan_butir(lama, baru, "id"))


# ---------- dasar_berubah dan cakupan_berubah ----------

def test_dasar_tahun_ke_bau():
    hasil = bandingkan_butir(butir(dasar="tingkat emisi tahun 2015"), butir(id="v2-001", dasar="skenario bisnis seperti biasa"), "id")
    assert "dasar_berubah" in jenis(hasil)


def test_dasar_sinonim_bau_bukan_perubahan():
    hasil = bandingkan_butir(butir(dasar="skenario BAU"), butir(id="v2-001", dasar="business as usual scenario"), "en")
    assert "dasar_berubah" not in jenis(hasil)


def test_dasar_tahun_berbeda_adalah_perubahan():
    hasil = bandingkan_butir(butir(dasar="baseline 2010"), butir(id="v2-001", dasar="tahun dasar 2015"), "en")
    assert "dasar_berubah" in jenis(hasil)


def test_cakupan_menyempit():
    hasil = bandingkan_butir(butir(cakupan=["semua sektor"]), butir(id="v2-001", cakupan=["sektor transportasi"]), "id")
    assert "cakupan_berubah" in jenis(hasil)


def test_cakupan_urutan_dan_huruf_besar_bukan_perubahan():
    hasil = bandingkan_butir(butir(cakupan=["Energi", "transportasi"]), butir(id="v2-001", cakupan=["TRANSPORTASI", "energi"]), "id")
    assert "cakupan_berubah" not in jenis(hasil)


# ---------- beberapa perubahan dalam satu pasangan ----------

def test_satu_pasangan_dua_perubahan_dipisah():
    lama = butir(kutipan="wajib mencapai netralitas pada 2030", tenggat=tenggat_tahun(2030, "akhir"))
    baru = butir(id="v2-001", kutipan="berupaya mencapai netralitas pada 2035", tenggat=tenggat_tahun(2035, "akhir"), kewajiban="diupayakan")
    assert jenis(bandingkan_butir(lama, baru, "id")) == ["tenggat_bergeser", "kewajiban_berubah"]


# ---------- dihapus, ditambahkan, susun_perubahan ----------

def test_susun_perubahan_dihapus_dan_ditambahkan():
    lama_tanpa = [butir(id="v1-009", kutipan="menghentikan pembakaran sampah pada 2027")]
    baru_tanpa = [butir(id="v2-010", kutipan="memasang 500 titik pengisian pada 2031")]
    hasil = susun_perubahan([], lama_tanpa, baru_tanpa, "id")
    assert jenis(hasil) == ["dihapus", "ditambahkan"]
    dihapus, ditambah = hasil
    assert dihapus["butir_baru"] is None and dihapus["kutipan_baru"] is None
    assert dihapus["kutipan_lama"] == "menghentikan pembakaran sampah pada 2027"
    assert ditambah["butir_lama"] is None and ditambah["kutipan_lama"] is None


def test_susun_perubahan_urutan_butir_lama_dulu_dan_bahasa_keluaran():
    pasangan = [(butir(), butir(id="v2-001", nilai=nilai("31,89%")))]
    hasil_en = susun_perubahan(pasangan, [], [], "id", keluaran="en")
    hasil_id = susun_perubahan(pasangan, [], [], "id", keluaran="id")
    assert hasil_en[0]["langkah"] != hasil_id[0]["langkah"]
    assert "melebihi" in " ".join(hasil_id[0]["langkah"])


def test_susun_perubahan_opsi_sertakan_tanpa_perubahan():
    pasangan = [(butir(), butir(id="v2-001"))]
    assert susun_perubahan(pasangan, [], [], "id") == []
    hasil = susun_perubahan(pasangan, [], [], "id", sertakan_tanpa_perubahan=True)
    assert jenis(hasil) == ["tidak_ada_perubahan_bermakna"]
