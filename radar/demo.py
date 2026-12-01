"""Data demo untuk antarmuka. Butir dibuat tangan (belum ada hasil ekstraksi LLM), lalu
dibandingkan dan diperiksa buktinya oleh kode asli, supaya mesin pembanding dan
pemeriksa bukti terlihat berjalan pada data contoh.

Satu contoh ditolak ditulis tangan: kutipannya ada di dokumen, tetapi klaimnya tidak
disokong. Ia ditandai di `buatan_tangan` pada pasangannya. Penilai di sini juga tiruan
(`penilai_demo`); penilai sungguhan (`judge_support`) milik tahap LLM.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .bukti import lengkapi_bukti
from .pembanding import susun_perubahan

ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = ROOT / "data" / "demo"


TEKS = {
    "ragu": {"en": "The wording is weaker, but the quotes alone do not settle whether the duty was softened.",
             "id": "Kata kewajibannya lebih lemah, tetapi kutipan saja belum menentukan apakah kewajibannya benar-benar diperlonggar."},
    "lama_saja": {"en": "The quote only recalls the earlier target and states no new value.",
                  "id": "Kutipan hanya mengingat target sebelumnya dan tidak menyebut nilai baru."},
    "setuju": {"en": "The two quotes state the same commitment with the changed detail.",
               "id": "Kedua kutipan menyatakan komitmen yang sama dengan rincian yang berubah."},
    "palsu": {"en": "The quotes restate the same sentence and name no count of reports, so the claimed value change is not supported.",
              "id": "Kedua kutipan mengulang kalimat yang sama dan tidak menyebut jumlah laporan, jadi perubahan nilai yang diklaim tidak didukung."},
    "langkah_palsu": {"en": "hand-written example: a change an extraction step might wrongly propose",
                      "id": "contoh buatan tangan: perubahan yang bisa salah diusulkan oleh tahap ekstraksi"},
    "judul_ndc": {"en": "Indonesia NDC, 2021 to 2022 (public text)", "id": "NDC Indonesia, 2021 ke 2022 (teks publik)"},
    "judul_demo": {"en": "Sungai Biru city climate pledge, 2025 to 2027 (synthetic)",
                   "id": "Komitmen iklim Kota Sungai Biru, 2025 ke 2027 (sintetis)"},
    "catatan": {"en": "Items are hand-made; the comparer and the evidence check are the real code, the support judge is a stand-in.",
                "id": "Butir dibuat tangan; pembanding dan pemeriksa bukti adalah kode asli, penilai dukungan hanya tiruan."},
}


def _butir(id, versi, kutipan, pelaku, tindakan, jumlah_teks=None, tenggat=None, dasar=None,
           kewajiban="tidak_jelas", cakupan=None, halaman=1):
    return {
        "id": id, "versi": versi, "halaman": halaman, "kutipan": kutipan, "pelaku": pelaku, "tindakan": tindakan,
        "nilai": {"jumlah_teks": jumlah_teks, "jumlah": None, "satuan": None, "kondisi": None} if jumlah_teks else None,
        "tenggat": {"ekspresi": tenggat, "iso": None} if tenggat else None,
        "dasar": dasar, "kewajiban": kewajiban, "cakupan": cakupan or [], "catatan": [],
    }


def _tahun(t, bagian=None):
    return {"tipe": "tahun", "nilai": t, "bagian": bagian}


def penilai_demo(klaim: str, kutipan_lama: Optional[str], kutipan_baru: Optional[str], k: str = "en") -> dict:
    """Tiruan judge_support: setuju kecuali dua contoh sengaja (satu ragu, satu tidak disokong)."""
    if kutipan_baru and "berupaya mengelola 60 persen sampah organik" in kutipan_baru:
        # contoh penilai ragu: kata kewajiban melemah, tetapi apakah itu pelemahan nyata tidak jelas
        return {"dukungan": "tidak_pasti", "alasan": TEKS["ragu"][k]}
    if "emission" in klaim and kutipan_baru and "Indonesia in its 1st NDC" in kutipan_baru:
        return {"dukungan": "tidak_mendukung", "alasan": TEKS["lama_saja"][k]}
    return {"dukungan": "mendukung", "alasan": TEKS["setuju"][k]}


def _baca(nama: str) -> str:
    return (DEMO_DIR / nama).read_text(encoding="utf-8")


def _pasangan_ndc(k: str = "en") -> dict:
    lama, baru = _baca("ndc-2021.txt"), _baca("ndc-2022.txt")
    a1 = _butir("v1-001", "2021", "committed to reduce unconditionally 29% of its greenhouse gasses emissions against the business as usual scenario by the year of 2030",
                "Indonesia", "reduce greenhouse gas emissions", "29%", _tahun(2030), "business as usual scenario", "wajib", ["emissions"])
    a2 = _butir("v1-002", "2021", "up to 41% reduction of emissions by 2030, subject to availability of international support",
                "Indonesia", "increase its emission reduction", "41%", _tahun(2030), None, "diupayakan", ["emissions"])
    b1 = _butir("v2-001", "2022", "increases unconditional emission reduction target of 31.89%, compared to 29% in the 1st NDC",
                "Indonesia", "reduce greenhouse gas emissions", "31.89%", None, "business as usual scenario", "wajib", ["emissions"])
    b2 = _butir("v2-002", "2022", "up to 43.20% reduction of emissions in 2030 conditionally, subject to availability of international support",
                "Indonesia", "increase its emission reduction", "43.20%", _tahun(2030), None, "diupayakan", ["emissions"])
    b1["tenggat"] = {"ekspresi": _tahun(2030), "iso": None}
    perubahan = susun_perubahan([(a1, b1), (a2, b2)], [], [], bahasa="en", keluaran=k)
    # kutipan lama/baru milik butir, dipasang ke kutipan yang lebih pendek agar mudah dibaca
    for p, (kl, kb) in zip(perubahan, [("committed to reduce unconditionally 29% of its greenhouse gasses emissions", "increases unconditional emission reduction target of 31.89%"),
                                       ("up to 41% reduction of emissions by 2030", "up to 43.20% reduction of emissions in 2030")]):
        p["kutipan_lama"], p["kutipan_baru"] = kl, kb
    return {"id": "ndc-2021-2022", "judul": TEKS["judul_ndc"][k], "bahasa": "en",
            "versi_lama": "2021", "versi_baru": "2022", "teks_lama": lama, "teks_baru": baru,
            "perubahan": perubahan, "buatan_tangan": [], "sumber_butir": "tangan"}


def _pasangan_demo01(k: str = "en") -> dict:
    lama, baru = _baca("demo-01-lama.txt"), _baca("demo-01-baru.txt")
    p = "Pemerintah Kota Sungai Biru"
    l1 = _butir("v1-001", "2025", f"{p} wajib mengurangi emisi gas rumah kaca sebesar 30 persen dibanding tahun dasar 2020 pada akhir 2030.", p, "mengurangi emisi gas rumah kaca", "30 persen", _tahun(2030, "akhir"), "tahun dasar 2020", "wajib", ["emisi"])
    l2 = _butir("v1-002", "2025", f"{p} wajib menyediakan 20 halte bus listrik sampai 2028.", p, "menyediakan halte bus listrik", "20", _tahun(2028), None, "wajib", ["transportasi"])
    l3 = _butir("v1-003", "2025", f"{p} berupaya menanam 100.000 pohon pada 2029.", p, "menanam pohon", "100.000", _tahun(2029), None, "diupayakan", ["ruang hijau"])
    l4 = _butir("v1-004", "2025", f"{p} wajib menerbitkan laporan kemajuan setiap tahun.", p, "menerbitkan laporan kemajuan", None, None, None, "wajib", ["pelaporan"])
    l5 = _butir("v1-005", "2025", f"{p} wajib menghentikan pembakaran sampah terbuka pada 2027.", p, "menghentikan pembakaran sampah terbuka", None, _tahun(2027), None, "wajib", ["sampah"])
    l6 = _butir("v1-006", "2025", f"{p} wajib mengelola 60 persen sampah organik di tingkat kelurahan pada akhir 2028.", p, "mengelola sampah organik", "60 persen", _tahun(2028, "akhir"), None, "wajib", ["sampah"])
    b1 = _butir("v2-001", "2027", f"{p} wajib mengurangi emisi gas rumah kaca sebesar 25 persen dibanding tahun dasar 2020 pada akhir 2030.", p, "mengurangi emisi gas rumah kaca", "25 persen", _tahun(2030, "akhir"), "tahun dasar 2020", "wajib", ["emisi"])
    b2 = _butir("v2-002", "2027", f"{p} wajib menyediakan 20 halte bus listrik sampai 2032.", p, "menyediakan halte bus listrik", "20", _tahun(2032), None, "wajib", ["transportasi"])
    b3 = _butir("v2-003", "2027", f"{p} berupaya menanam 100.000 pohon pada 2029.", p, "menanam pohon", "100.000", _tahun(2029), None, "diupayakan", ["ruang hijau"])
    b4 = _butir("v2-004", "2027", f"{p} wajib menerbitkan laporan kemajuan tiap tahun.", p, "menerbitkan laporan kemajuan", None, None, None, "wajib", ["pelaporan"])
    b5 = _butir("v2-005", "2027", f"{p} berupaya mengelola 60 persen sampah organik di tingkat kelurahan pada akhir 2028.", p, "mengelola sampah organik", "60 persen", _tahun(2028, "akhir"), None, "diupayakan", ["sampah"])
    b6 = _butir("v2-006", "2027", f"{p} wajib memasang 500 titik pengisian kendaraan listrik pada 2031.", p, "memasang titik pengisian kendaraan listrik", "500", _tahun(2031), None, "wajib", ["transportasi"])
    perubahan = susun_perubahan([(l1, b1), (l2, b2), (l3, b3), (l4, b4), (l6, b5)], [l5], [b6], bahasa="id", keluaran=k)
    # kutipan pendek yang dipakai tampilan; semuanya muncul persis di dokumen
    pendek = {
        "nilai_berubah": ("sebesar 30 persen dibanding tahun dasar 2020", "sebesar 25 persen dibanding tahun dasar 2020"),
        "tenggat_bergeser": ("wajib menyediakan 20 halte bus listrik sampai 2028", "wajib menyediakan 20 halte bus listrik sampai 2032"),
        "kewajiban_berubah": ("wajib mengelola 60 persen sampah organik", "berupaya mengelola 60 persen sampah organik"),
        "dihapus": ("wajib menghentikan pembakaran sampah terbuka pada 2027", None),
        "ditambahkan": (None, "wajib memasang 500 titik pengisian kendaraan listrik pada 2031"),
    }
    for item in perubahan:
        item["kutipan_lama"], item["kutipan_baru"] = pendek[item["jenis"]]
    # contoh buatan tangan: kutipan ada, tetapi klaim "nilai berubah" tidak disokong
    palsu = {
        "jenis": "nilai_berubah", "butir_lama": "v1-004", "butir_baru": "v2-004",
        "detail": {"dari": 1.0, "ke": 2.0, "satuan": "laporan", "arah": "naik"},
        "kutipan_lama": "wajib menerbitkan laporan kemajuan setiap tahun",
        "kutipan_baru": "wajib menerbitkan laporan kemajuan tiap tahun",
        "langkah": [TEKS["langkah_palsu"][k]],
    }
    perubahan.append(palsu)
    return {"id": "demo-01", "judul": TEKS["judul_demo"][k], "bahasa": "id",
            "versi_lama": "2025", "versi_baru": "2027", "teks_lama": lama, "teks_baru": baru,
            "perubahan": perubahan, "buatan_tangan": [len(perubahan) - 1], "sumber_butir": "tangan"}


def bangun_demo(keluaran: str = "en") -> dict:
    pasangan = [_pasangan_ndc(keluaran), _pasangan_demo01(keluaran)]
    for pas in pasangan:
        pas["perubahan"] = [lengkapi_bukti(p, pas["teks_lama"], pas["teks_baru"], _penilai_untuk(pas, i, keluaran), keluaran)
                            for i, p in enumerate(pas["perubahan"])]
    return {"versi_demo": 1, "catatan": TEKS["catatan"][keluaran], "pasangan": pasangan}


def _penilai_untuk(pas: dict, i: int, k: str = "en"):
    if i in pas["buatan_tangan"]:
        return lambda *a: {"dukungan": "tidak_mendukung", "alasan": TEKS["palsu"][k]}
    return lambda klaim, kl, kb: penilai_demo(klaim, kl, kb, k)


if __name__ == "__main__":
    for bahasa, nama in (("en", "demo.json"), ("id", "demo.id.json")):
        tujuan = DEMO_DIR / nama
        tujuan.write_text(json.dumps(bangun_demo(bahasa), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("ditulis", tujuan)
