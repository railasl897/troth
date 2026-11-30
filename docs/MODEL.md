# Adaptor model Troth

Pemilik: Dessi. Tanggal keputusan: 30 November 2026. Kode: `radar/model.py`, prompt dan skema: `radar/prompt.py`.

## Keputusan penyedia

Penyedia: **Gemini lewat Google AI Studio**, model **`gemini-4-hydrogen`** dan **`gemini-3.5-flash-lite`**, paket gratis (dengan opsi penagihan Tier 1 berbatas anggaran di satu akun bila diperlukan). Pustaka: `google-genai` (Interactions API).

Alasan: mendukung keluaran JSON berskema dan kuncinya tersedia lewat Google AI Studio tanpa kartu pembayaran untuk paket gratis. Adaptornya memakai satu antarmuka, jadi model penilai (`TROTH_MODEL_PENILAI`) maupun model utama bisa diatur lewat variabel lingkungan sesuai batas kuota harian masing-masing model.

Hasil verifikasi yang dilakukan Dessi (30 November 2026):

1. **Batas laju AI Studio (`aistudio.google.com/rate-limit`):** Sudah dicek per model dan dicatat pada bagian "Kuota tercatat" di bawah (`gemini-4-hydrogen` = 20 RPD; `gemini-3.5-flash-lite` = 500 RPD).
2. **Uji panggilan nyata (`python -m radar.model uji`):** Sudah dijalankan dengan kunci asli (`TROTH_MODE=gemini`, `TROTH_THINKING=minimal`). Panggilan pertama berhasil dalam 6,6 detik untuk `extract`, `judge_match`, dan `judge_support`, serta terverifikasi terbaca kembali dari cache dalam 0,0 detik:

```text
$ TROTH_MODEL=gemini-3.5-flash-lite TROTH_MODEL_PENILAI=gemini-3.5-flash-lite TROTH_THINKING=minimal python -u -m radar.model uji
mode=gemini model=gemini-3.5-flash-lite penilai=gemini-3.5-flash-lite thinking=minimal jeda=0.0s prompt=2026-11-30.1
cache=C:\Users\LENOVO\Downloads\troth\data\cache\model.jsonl entri=0
extract      -> {"id": "uji-1", "versi": "uji", "halaman": null, "kutipan": "Pemerintah Kabupaten Contoh wajib menanam 500 pohon pada akhir 2029.", "pelaku": "Pemerintah Kabupaten Contoh", "tindakan": "menanam pohon", "nilai": {"jumlah_teks": "500", "jumlah": null, "satuan": null, "kondisi": null}, "tenggat": {"ekspresi": {"tipe": "tahun", "nilai": 2029, "bagian": "akhir"}, "iso": null}, "dasar": null, "kewajiban": "wajib", "cakupan": [], "catatan": []}
judge_match  -> sama
judge_support-> {'dukungan': 'mendukung', 'alasan': 'Kutipan lama menyebutkan akhir 2029 dan kutipan baru menyebutkan akhir 2031, yang sesuai dengan klaim pergeseran tenggat.'}
selesai dalam 6.6 detik; 3 panggilan (kurang bila ada yang dari cache)