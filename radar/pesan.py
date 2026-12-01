"""Katalog pesan dua bahasa untuk langkah hitung dan alasan status.

Kode menulis langkah dan alasan dari templat di sini, bukan LLM, supaya hasilnya
konsisten dan bisa diuji. Bahasa keluaran: "id" atau "en". Bahasa lain jatuh ke "en".
"""
from __future__ import annotations

PESAN = {
    "tgl_sama": {"id": "tanggal sama: {dari}", "en": "same date: {dari}"},
    "catatan_angka": {"id": "angka '{teks}' perlu ditinjau: {alasan}",
                      "en": "number '{teks}' needs review: {alasan}"},
    "catatan_rentang": {"id": "rentang nilai {bawah} sampai {atas}", "en": "value range {bawah} to {atas}"},
    "catatan_tenggat": {"id": "tenggat perlu ditinjau: {alasan}",
                        "en": "deadline needs review: {alasan}"},
    "nilai_dibaca": {"id": "'{teks}' dibaca {jumlah} {satuan}", "en": "'{teks}' read as {jumlah} {satuan}"},
    "nilai_selisih": {"id": "selisih {selisih}, melebihi toleransi {toleransi}",
                      "en": "difference {selisih}, above tolerance {toleransi}"},
    "nilai_satuan_beda": {"id": "satuan berbeda: {dari} menjadi {ke}", "en": "unit differs: {dari} to {ke}"},
    "nilai_rentang_beda": {"id": "batas rentang berbeda: {dari} menjadi {ke}", "en": "range bounds differ: {dari} to {ke}"},
    "nilai_muncul": {"id": "nilai tidak ada di versi lama, ada di versi baru", "en": "no value in the old version, one in the new"},
    "nilai_hilang": {"id": "nilai ada di versi lama, tidak ada di versi baru", "en": "value in the old version, none in the new"},
    "nilai_tinjau": {"id": "nilai tidak bisa dibandingkan otomatis: {alasan}", "en": "values cannot be compared automatically: {alasan}"},
    "tenggat_dibaca": {"id": "tenggat lama {dari}, tenggat baru {ke}", "en": "old deadline {dari}, new deadline {ke}"},
    "tenggat_selisih": {"id": "tanggal berbeda: selisih {bulan} bulan, tenggat bergeser",
                        "en": "dates differ: {bulan} months apart, deadline shifted"},
    "tenggat_hilang_muncul": {"id": "salah satu versi tanpa tenggat: tenggat bergeser",
                              "en": "one version has no deadline: deadline shifted"},
    "tenggat_tinjau": {"id": "tenggat tidak bisa dibandingkan otomatis: {alasan}",
                       "en": "deadlines cannot be compared automatically: {alasan}"},
    "kew_kamus": {"id": "kata kewajiban '{kata}' dibaca {tingkat}", "en": "obligation word '{kata}' read as {tingkat}"},
    "kew_label": {"id": "tidak ada kata kewajiban pada kutipan, memakai label LLM: {tingkat}",
                  "en": "no obligation word in the quote, using the LLM label: {tingkat}"},
    "kew_beda": {"id": "kewajiban {dari} menjadi {ke} ({arah})", "en": "obligation {dari} to {ke} ({arah})"},
    "kew_tinjau": {"id": "salah satu sisi tidak jelas ({dari} dan {ke}), perlu ditinjau manusia",
                   "en": "one side is unclear ({dari} and {ke}), needs human review"},
    "kew_label_beda": {"id": "label LLM '{llm}' berbeda dari kamus '{kamus}', memakai kamus",
                       "en": "LLM label '{llm}' differs from the dictionary '{kamus}', using the dictionary"},
    "dasar_beda": {"id": "dasar pembanding berbeda: {dari} menjadi {ke}", "en": "baseline differs: {dari} to {ke}"},
    "dasar_teks_bebas": {"id": "kedua dasar berupa teks bebas, tidak bisa dipastikan beda makna",
                         "en": "both baselines are free text, a difference in meaning cannot be confirmed"},
    "cakupan_beda": {"id": "himpunan cakupan berbeda (dibandingkan sebagai teks)",
                     "en": "scope sets differ (compared as text)"},
    "dihapus": {"id": "butir lama tidak punya pasangan di versi baru", "en": "old item has no counterpart in the new version"},
    "ditambahkan": {"id": "butir baru tidak punya pasangan di versi lama", "en": "new item has no counterpart in the old version"},
    "tanpa_perubahan": {"id": "semua bidang bernilai sama", "en": "all fields are equal"},
    "bukti_ok": {"id": "Kutipan ada persis di dokumen dan penilai menyatakan mendukung, sejalan dengan aturan.",
                 "en": "The quotes appear verbatim in the documents, the judge says they support the claim, and the rules agree."},
    "bukti_tolak_kutipan": {"id": "Kutipan tidak ditemukan persis di dokumen, jadi klaim ditolak.",
                            "en": "A quote was not found verbatim in the document, so the claim is rejected."},
    "bukti_tolak_masih_ada": {"id": "Kutipan yang dinyatakan hilang atau baru masih ada di versi lain, jadi klaim ditolak.",
                              "en": "The quote said to be removed or added is still in the other version, so the claim is rejected."},
    "bukti_tolak_dukungan": {"id": "Kutipan ada tetapi penilai menyatakan tidak mendukung klaim, jadi ditolak.",
                             "en": "The quotes exist but the judge says they do not support the claim, so it is rejected."},
    "bukti_tinjau_penilai": {"id": "Penilai tidak pasti, perlu ditinjau manusia.",
                             "en": "The judge is unsure, a human should review this."},
    "bukti_tinjau_aturan": {"id": "Penilai mendukung tetapi aturan kode tidak bisa memutuskan: {alasan}",
                            "en": "The judge supports the claim but the code rules cannot decide: {alasan}"},
    "bukti_tanpa_penilai": {"id": "Penilai tidak dijalankan, perlu ditinjau manusia.",
                            "en": "The support check was not run, a human should review this."},
    "klaim_nilai": {"id": "Nilai berubah dari {dari} menjadi {ke} {satuan}.", "en": "The value changed from {dari} to {ke} {satuan}."},
    "klaim_tenggat": {"id": "Tenggat bergeser dari {dari} menjadi {ke}.", "en": "The deadline moved from {dari} to {ke}."},
    "klaim_kewajiban": {"id": "Tingkat kewajiban berubah dari {dari} menjadi {ke}.", "en": "The obligation level changed from {dari} to {ke}."},
    "klaim_dasar": {"id": "Dasar pembanding berubah dari {dari} menjadi {ke}.", "en": "The baseline changed from {dari} to {ke}."},
    "klaim_cakupan": {"id": "Cakupan berubah: dihapus {dihapus}, ditambah {ditambah}.", "en": "The scope changed: removed {dihapus}, added {ditambah}."},
    "klaim_dihapus": {"id": "Komitmen pada versi lama tidak ada lagi di versi baru.", "en": "The commitment in the old version is absent from the new version."},
    "klaim_ditambahkan": {"id": "Komitmen pada versi baru tidak ada di versi lama.", "en": "The commitment in the new version is absent from the old version."},
    "klaim_tanpa_perubahan": {"id": "Kedua kutipan memuat komitmen yang sama tanpa perubahan bermakna.",
                              "en": "Both quotes state the same commitment with no meaningful change."},
}


# Nilai baku disimpan dengan kata Indonesia di data ("persen", "wajib", "melemah"); di keluaran
# Inggris ditulis dengan kata Inggris. Hanya bidang yang memuat nilai baku, bukan kutipan.
NILAI_EN = {"persen": "percent", "wajib": "must", "diupayakan": "tries to", "tidak_jelas": "unclear",
            "melemah": "weaker", "menguat": "stronger"}
BIDANG_BAKU = ("satuan", "dari", "ke", "tingkat", "arah", "llm", "kamus")


def T(kunci: str, bahasa: str = "en", **isi) -> str:
    templat = PESAN[kunci]  # KeyError bila kunci salah, supaya salah ketik ketahuan
    if bahasa != "id":
        isi = {k: (NILAI_EN.get(v, v) if k in BIDANG_BAKU and isinstance(v, str) else v) for k, v in isi.items()}
    return templat.get(bahasa, templat["en"]).format(**isi)
