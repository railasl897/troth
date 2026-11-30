# Adaptor model Troth

Pemilik: Dessi. Tanggal keputusan: 30 November 2026. Kode: `radar/model.py`, prompt dan skema: `radar/prompt.py`.

## Keputusan penyedia

Penyedia: **Gemini lewat Google AI Studio**, paket gratis (jalur gratis digunakan lebih dulu dengan penyebaran rekaman pada 1 dan 2 Desember 2026; cadangan penagihan Tier 1 di satu akun dengan batas anggaran bila kuota gratis masih kurang setelah 2 Desember). Pustaka: `google-genai` (Interactions API).

Alasan: mendukung keluaran JSON berskema dan kuncinya tersedia lewat Google AI Studio tanpa kartu pembayaran untuk paket gratis. Adaptornya memakai satu antarmuka, dan **Konfigurasi A sampai D menggunakan model yang sama** agar perbandingan evaluasi adil.

Hasil verifikasi yang dilakukan Dessi (30 November 2026):

1. **Batas laju AI Studio (`aistudio.google.com/rate-limit`):** Sudah dicek per model dan dicatat pada bagian "Kuota tercatat" di bawah (`gemini-4-hydrogen` = 20 RPD; `gemini-3.8-flash` = 20 RPD; `gemini-3.5-flash-lite` = 500 RPD).
2. **Uji panggilan nyata (`python -m radar.model uji`):** Sudah dijalankan dengan kunci asli (`TROTH_MODE=gemini`, `TROTH_THINKING=minimal`). Panggilan berhasil untuk `extract`, `judge_match`, dan `judge_support` (path lokal dan entri `uji-1` tidak disertakan dalam cache akhir):

```text
$ TROTH_THINKING=minimal python -u -m radar.model uji
mode=gemini model=gemini-4-hydrogen penilai=gemini-4-hydrogen thinking=minimal jeda=0.0s prompt=2026-11-30.1
extract      -> {"id": "uji-1", "versi": "uji", "halaman": null, "kutipan": "Pemerintah Kabupaten Contoh wajib menanam 500 pohon pada akhir 2029.", "pelaku": "Pemerintah Kabupaten Contoh", "tindakan": "menanam pohon", "nilai": {"jumlah_teks": "500", "jumlah": null, "satuan": null, "kondisi": null}, "tenggat": {"ekspresi": {"tipe": "tahun", "nilai": 2029, "bagian": "akhir"}, "iso": null}, "dasar": null, "kewajiban": "wajib", "cakupan": [], "catatan": []}
judge_match  -> sama
judge_support-> {'dukungan': 'mendukung', 'alasan': 'Kutipan lama menyebutkan akhir 2029 dan kutipan baru menyebutkan akhir 2031, yang sesuai dengan klaim pergeseran tenggat.'}
selesai dalam 6.6 detik; 3 panggilan (kurang bila ada yang dari cache)