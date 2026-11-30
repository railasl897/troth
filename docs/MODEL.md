# Adaptor model Troth

Pemilik: Dessi. Tanggal keputusan: 30 November 2026. Kode: `radar/model.py`, prompt dan skema: `radar/prompt.py`.

## Keputusan penyedia

Penyedia: **Gemini lewat Google AI Studio**, paket gratis. Tier 1 belum diaktifkan. Pustaka: `google-genai` (Interactions API).

Model: **gemini-3.5-flash-lite** (bawaan `TROTH_MODEL`), dipakai untuk ekstraksi dan penilaian. Konfigurasi A sampai D memakai model yang sama supaya perbandingan evaluasi adil. `gemini-4-hydrogen` dan `gemini-3.8-flash` hanya 20 RPD sehingga tidak cukup untuk sekitar 460–510 panggilan (lihat "Anggaran panggilan").

Alasan: mendukung keluaran JSON berskema, kuncinya tersedia lewat Google AI Studio tanpa kartu pembayaran untuk paket gratis, dan adaptornya memakai satu antarmuka.

Hasil verifikasi yang dilakukan Dessi (30 November 2026):

1. **Batas laju AI Studio (`aistudio.google.com/rate-limit`):** sudah dicek per model dan dicatat pada bagian "Kuota tercatat" di bawah.
2. **Uji panggilan nyata (`python -m radar.model uji`):** dijalankan dengan kunci asli dan model bawaan. Panggilan berhasil untuk `extract`, `judge_match`, dan `judge_support`. Baris `cache=` dibuang dari kutipan di bawah.

```text
$ TROTH_MODE=gemini TROTH_THINKING=minimal python -u -m radar.model uji
mode=gemini model=gemini-3.5-flash-lite penilai=gemini-3.5-flash-lite thinking=minimal jeda=0.0s prompt=2026-11-30.1
extract      -> {"id": "uji-1", "versi": "uji", "halaman": null, "kutipan": "Pemerintah Kabupaten Contoh wajib menanam 500 pohon pada akhir 2029", "pelaku": "Pemerintah Kabupaten Contoh", "tindakan": "menanam pohon", "nilai": {"jumlah_teks": "500", "jumlah": null, "satuan": null, "kondisi": null}, "tenggat": {"ekspresi": {"tipe": "tahun", "nilai": 2029, "bagian": "akhir"}, "iso": null}, "dasar": null, "kewajiban": "wajib", "cakupan": [], "catatan": []}
judge_match  -> sama
judge_support-> {'dukungan': 'mendukung', 'alasan': 'Kutipan lama menyebutkan akhir 2029 dan kutipan baru menyebutkan akhir 2031, yang menunjukkan pergeseran tenggat sesuai dengan klaim.'}
selesai dalam 6.3 detik; 3 panggilan (kurang bila ada yang dari cache)
```

Paket gratis bisa memakai isi permintaan untuk keperluan Google. Aman untuk rencana kita karena demo hanya memakai dokumen publik (NDC) dan dokumen fiktif tim, tetapi jangan pernah memasukkan dokumen tempat kerja siapa pun.

## Mode

| `TROTH_MODE` | Perilaku |
| :---- | :---- |
| `contoh` (bawaan) | Hanya membaca `data/cache/model.jsonl`. Tanpa jaringan, tanpa kunci, tanpa pustaka `google-genai`. Jawaban belum ada: `CacheMeleset`, tidak pernah mengarang. |
| `gemini` | Cache lebih dulu. Bila meleset, panggil Gemini dan simpan jawabannya. |

Merekam jawaban untuk mode `contoh`: rekam ke `data/cache/model.jsonl` **hanya setelah prompt selesai dituning dan `PROMPT_VERSI` final** (tanpa menyertakan entri `uji-1`), lalu commit `data/cache/model.jsonl`. Juri yang menjalankan repo tanpa kunci melihat jawaban yang sama persis. Kunci cache memuat versi prompt (`PROMPT_VERSI`), jadi **ubah versi itu setiap kali prompt atau skema berubah**, dan rekam ulang.

Cache dipakai juga pada ablasi A sampai D: konfigurasi B, C, dan D membaca ekstraksi yang sama, sehingga perbandingannya adil dan hanya membayar kuota sekali.

## Variabel lingkungan

Lihat `.env.example`. Yang paling berguna:

- `TROTH_MODEL`: model utama (bawaan `gemini-3.5-flash-lite`). Pastikan seragam untuk Konfigurasi A–D.
- `TROTH_MODEL_PENILAI`: model penilai bila dipisah. Kosong berarti sama dengan model ekstraksi.
- `TROTH_JEDA_DETIK`: jarak antarpanggilan agar tidak melewati RPM. Isi 60 dibagi batas RPM; untuk 15 RPM pakai 4.
- `TROTH_THINKING`: bawaan kode `low`; uji dan perekaman memakai `minimal` untuk latensi dan kuota yang lebih hemat.
- `TROTH_SKEMA_RINGAN=1`: bila API menolak skema dengan galat 400.
- `TROTH_CACHE`: lokasi berkas cache (bawaan `data/cache/model.jsonl`).

## Aturan yang dijaga kode

* LLM tidak mengisi `nilai.jumlah`, `nilai.satuan`, `tenggat.iso`; selalu `null` dari adaptor.
* `kutipan` harus potongan persis dari teks butir, `jumlah_teks` harus tertulis di teks, tahun pada ekspresi tenggat harus tertulis di teks. Pelanggaran: coba ulang sekali dengan pesan galat, lalu `EkstraksiGagal`.
* `judge_match` dan `judge_support` yang keluarannya rusak menjadi `tidak_pasti`. Galat jaringan atau kuota tidak diubah menjadi `tidak_pasti`; itu `PenyediaGagal`, supaya angka evaluasi tidak tercemar galat teknis.
* Teks dokumen dibungkus tag dan diperlakukan sebagai data, bukan perintah.

## Penyimpangan kecil dari kontrak (disetujui Rifa)

1. `extract` menerima argumen opsional `id_butir`, `versi`, `halaman`, karena skema butir mewajibkan ketiganya dan pemecah butirlah yang tahu nilainya.
2. `extract` mengembalikan `None` bila teks ternyata bukan komitmen (filter kata kunci pasti meloloskan sebagian "will" yang hanya deskriptif). Alternatifnya memaksa LLM mengarang butir.
3. Bila satu teks memuat beberapa komitmen, hanya yang pertama diekstrak dan butir diberi catatan. Pemecah butir memecah sampai satu komitmen per butir, dan butir yang masih memuat dua komitmen dicatat di `catatan`.
4. Kata "akan" dan "will" polos diberi `kewajiban: tidak_jelas` oleh prompt. Di sisi pembanding Rifa, perubahan kewajiban yang melibatkan `tidak_jelas` ditandai `perlu_ditinjau`.

## Kuota tercatat (paket gratis AI Studio, 30 November 2026)

| Model | RPM | TPM | RPD |
| :---- | :---- | :---- | :---- |
| gemini-4-hydrogen | 5 | 250K | 20 |
| gemini-3.8-flash | 5 | 250K | 20 |
| gemini-3.5-flash-lite | 15 | 250K | 500 |

## Anggaran panggilan dan keputusan biaya (tenggat 8 Desember 2026)

Dengan cakupan dokumen NDC pada bagian target saja (sekitar 10 butir per dokumen) serta penyertaan Konfigurasi A (LLM saja), berikut anggaran panggilan per fungsi untuk sekali rekam ke `data/cache/model.jsonl`:

| Fungsi / Konfigurasi | Rincian cakupan | Perkiraan panggilan |
| :---- | :---- | :---- |
| `extract` (sintetis) | 20 pasang × ~6 butir × 2 versi | ~240 |
| `extract` (dokumen NDC) | Bagian target saja (~10 butir × 2 versi) | ~20 |
| `judge_match` | Pencocokan pasangan butir | ~30 |
| `judge_support` | Verifikasi dukungan klaim | ~100–150 |
| Konfigurasi A (LLM saja) | End-to-end (20 pasang sintetis + dokumen NDC) | ~25 |
| Cadangan coba ulang (~10%) | Percobaan ulang saat validasi gagal (tetap dihitung ke RPD) | ~45 |
| **Total anggaran panggilan** | **Sekali rekam ke cache** | **~460–510** |

### Keputusan biaya

* **Jalur utama (opsi 0, paket gratis):** Tier 1 belum diaktifkan. Penyetelan prompt pada **1 Desember 2026** dibatasi sekitar **100 panggilan** (pakai `TROTH_CACHE` terpisah), karena ikut memakai RPD dan tiap perubahan `PROMPT_VERSI` membuat cache lama tidak terpakai. Perekaman penuh memakai `gemini-3.5-flash-lite` (500 RPD, 15 RPM) dan baru dimulai setelah prompt final dan pasangan uji Noval final (Rabu 2 Desember 23.00), jadi rekam sintetis kemungkinan **Kamis 3 Desember 2026**, disebar ke dua jendela kuota bila perlu. Cache bersifat tambah-saja dan percobaan ulang dihitung ke RPD, jadi tiap jendela disisakan margin.
* **Cadangan (Tier 1):** hanya bila setelah perekaman tahap pertama kuota gratis masih kurang. Dessi mengabari Rifa; cadangannya satu akun dengan batas anggaran, dan keputusan akhir ada pada Rifa. Perkiraan kasar untuk ~260 panggilan `extract` (di bawah 500K token input dan 150K token output): sekitar $2–$5, berdasarkan tarif yang dicatat Dessi (~$2–$4 per 1M token input dan ~$10–$20 per 1M token output untuk lini model utama). Angka ini belum dicocokkan ulang dengan halaman harga resmi (`ai.google.dev/gemini-api/docs/pricing`); cek dulu sebelum penagihan diaktifkan.

RPD direset tengah malam waktu Pasifik, kira-kira pukul 15.00 WIB pada musim dingin (belum dicek ulang di halaman rate limit; cek `aistudio.google.com/rate-limit` sebelum merekam). Jam 00.00–15.00 WIB masih memakai kuota hari sebelumnya.

Setelah run final selesai: `python -m radar.model info` menampilkan jumlah entri cache aktual.

## Yang masih draf

Prompt di `radar/prompt.py` masih berstatus draf awal yang baru lolos uji panggilan dasar. Penyetelan dilakukan pada 1 Desember menggunakan bagian target NDC 2022, dibatasi sekitar 100 panggilan. Perekaman ke `data/cache/model.jsonl` baru dilakukan setelah prompt selesai dituning dan `PROMPT_VERSI` ditetapkan final (tanpa entri `uji-1`). Contoh few-shot memakai dokumen fiktif Laut Tenang dan Harbourview Council; keduanya dilarang muncul di pasangan uji Noval.
