# Adaptor model Troth

Pemilik: Dessi. Tanggal keputusan: 30 November 2026. Kode: `radar/model.py`, prompt dan skema: `radar/prompt.py`.

## Keputusan penyedia

Penyedia: **Gemini lewat Google AI Studio**, paket gratis. Tier 1 belum diaktifkan. Pustaka: `google-genai` (Interactions API).

Model: **gemini-3.5-flash-lite** (bawaan `TROTH_MODEL`), dipakai untuk ekstraksi dan penilaian. Konfigurasi A sampai D memakai model yang sama supaya perbandingan evaluasi adil. `gemini-4-hydrogen` dan `gemini-3.8-flash` hanya 20 RPD sehingga tidak cukup untuk sekitar 210–350 panggilan (lihat "Anggaran panggilan").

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
- `TROTH_THINKING`: bawaan kode `low` (sejak 30 November 2026). Tingkat thinking saat perekaman 2 Desember tidak tersimpan di cache (cache hanya menyimpan model dan versi prompt). Perintah uji (`python -m radar.model uji`) memakai `minimal` untuk latensi dan kuota yang lebih hemat.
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

## Anggaran panggilan dan keputusan biaya

Angka di bawah dihitung dari data nyata: pemecah butir dijalankan pada `data/sintetis/pasangan.json` dan `data/ndc/pasangan-ndc.json` tanpa memanggil API. Taksiran awal (sekitar 460–510 panggilan, `extract` sintetis ~240) diganti karena data sintetis hanya berisi 88 butir.

| Fungsi / Konfigurasi | Rincian | Panggilan | Jenis angka |
| :---- | :---- | :---- | :---- |
| `extract` (sintetis) | 88 butir dari pemecah; teks yang sama dijawab cache sekali | ≤ 88 | batas atas |
| `extract` (NDC) | 9 butir dari pemecah | ≤ 9 | batas atas |
| `extract` (total) | | **≤ 97** | batas atas |
| `judge_match` | Satu per kandidat pasangan; hanya zona ragu penjajaran yang ditanyakan | **≤ 46** | batas atas |
| `judge_support` | 21 = jumlah kunci jawaban. Jumlah sebenarnya ditentukan oleh jumlah klaim yang dihasilkan sistem di Konfigurasi D, bukan jumlah kunci. Perkiraan lama 100–150 | **≥ 21** | batas bawah |
| Konfigurasi A (LLM saja) | End-to-end pada data yang sama | ~25 | perkiraan |
| Cadangan coba ulang | 10% dari subtotal; percobaan ulang tetap dihitung ke RPD | ~19–32 | perkiraan |
| **Total** | **Sekali rekam ke cache** | **~210 sampai ~350** | lihat di bawah |

Cara membaca total: **~210** bila `extract` dan `judge_match` di batas atasnya dan `judge_support` tetap 21 ((97 + 46 + 21 + 25) × 1,1). **~350** bila `judge_support` naik ke 150 ((97 + 46 + 150 + 25) × 1,1). Angka sebenarnya diketahui setelah runner Konfigurasi D berjalan dan jumlah klaim jelas.

### Keputusan biaya

* **Jalur utama (opsi 0, paket gratis):** Tier 1 belum diaktifkan (putusan Rifa, 1 Desember 2026). Kuota `gemini-3.5-flash-lite` (500 RPD, 15 RPM) cukup untuk total ~210 sampai ~350 panggilan, jadi perekaman bisa selesai dalam satu hari tanpa biaya. Perekaman penuh baru dimulai setelah prompt final dan pasangan uji Noval final, jadi rekam dilakukan **Rabu 2 Desember 2026** (commit 2185c5a). Cache berisi 143 entri: extract 79, judge_match 3, judge_support 37, llm_saja 24 (Konfigurasi A). Dua syarat dari Rifa:
  1. Runner harus bisa dilanjutkan dari cache. Bila kena 429, lanjutkan setelah reset (sekitar 15.00 WIB), tidak mulai dari nol.
  2. Sebelum merekam, cek `aistudio.google.com/rate-limit` dan kabari Rifa angka RPD yang tampil hari itu.
* **Urutan rekam:** `extract` dulu, periksa hasil penjajaran secara offline (tanpa kuota), baru `judge_match`, lalu `judge_support`. Kunci cache `judge_match` bergantung pada pasangan yang ditanyakan, jadi ambang penjajaran harus final sebelum `judge_match` direkam.
* **Cadangan (Tier 1):** tidak perlu disiapkan dari sekarang karena aktivasinya langsung berlaku. Rifa mengaktifkannya hanya bila (a) RPD yang tampil pada hari rekam ternyata di bawah angka yang tercatat di tabel kuota, atau (b) masih kena 429 terus sampai Jumat 4 Desember 2026 siang. Cadangannya satu akun dengan batas anggaran, dan keputusan akhir ada pada Rifa. Perkiraan biaya lama (sekitar $2–$5, dihitung untuk ~260 panggilan `extract`) belum dihitung ulang dengan angka 97 dan belum dicocokkan dengan halaman harga resmi (`ai.google.dev/gemini-api/docs/pricing`); hitung ulang dulu sebelum penagihan diaktifkan.

RPD direset tengah malam waktu Pasifik, kira-kira pukul 15.00 WIB pada musim dingin (belum dicek ulang di halaman rate limit; cek `aistudio.google.com/rate-limit` sebelum merekam). Jam 00.00–15.00 WIB masih memakai kuota hari sebelumnya.

Setelah run final selesai: `python -m radar.model info` menampilkan jumlah entri cache aktual.

## Status prompt dan riwayat tuning

Prompt di `radar/prompt.py` sudah final (keputusan 1 Desember 2026). Penyetelan memakai **8 panggilan tuning + 3 panggilan uji = 11 panggilan** (PR #1), jauh di bawah batas 100, dan sesudahnya prompt tidak diubah lagi. Angka ini dicatat supaya klaim di Devpost bisa dicek.

* Data tuning: hanya bagian target **NDC 2022**. Karena itu **hasil pada NDC bukan held-out**.
* `extract` mewajibkan argumen `bahasa` (`"id"` atau `"en"`).
* Contoh few-shot memakai dokumen fiktif Laut Tenang dan Harbourview Council; keduanya dilarang muncul di pasangan uji Noval.
* Perekaman ke `data/cache/model.jsonl` dilakukan hanya dengan `PROMPT_VERSI` final dan tanpa entri `uji-1`. Mengubah prompt atau skema berarti mengubah `PROMPT_VERSI` dan merekam ulang.

## Tuning Konfigurasi A (LLM saja)

Prompt A memakai konstanta versi terpisah `PROMPT_VERSI_A` (sekarang `A-2026-12-01.1`) dan cache tuning terpisah dari `data/cache/model.jsonl`, sehingga cache rekam final tidak tercemar.

**Data.** Tiga pasangan sintetis buatan sendiri (Bukit Hijau, Harbourview, Muara Sunyi). Bukan NDC, bukan salinan atau parafrase pasangan Noval, dan kunci jawaban Noval tidak dilihat. `t1` dan `t2` dipakai saat tuning; `t3` disimpan untuk fase uji.

**Anggaran.** Batas sama seperti B sampai D: 8 panggilan tuning + 3 panggilan uji, dihitung di skrip (termasuk coba ulang karena keluaran rusak; coba ulang jaringan di penyedia tidak terhitung). Terpakai: tuning 2/8, uji 1/3.

**Hasil (jenis perubahan yang dikembalikan dibanding yang diharapkan).**

| Fase | Pasangan | Bahasa | Keterangan | Jenis | Kutipan tidak ada di teks |
|---|---|---|---|---|---|
| tuning | t1 | id | tuning | COCOK | 0 dari 5 |
| tuning | t2 | en | tuning | COCOK | 0 dari 3 |
| uji | t1 | id | dari cache, sudah dipakai tuning | COCOK | 0 dari 5 |
| uji | t2 | en | dari cache, sudah dipakai tuning | COCOK | 0 dari 3 |
| uji | t3 | id | held-out | COCOK | 0 dari 4 |

Hanya baris berketerangan "held-out" yang menguji prompt pada pasangan yang belum pernah dilihat. Baris uji untuk pasangan tuning dijawab dari cache (tanpa panggilan baru) dan tidak dihitung sebagai bukti held-out.

**Prompt diubah selama tuning:** tidak (versi tetap A-2026-12-01.1).
**Fase uji dimulai:** ya, prompt dibekukan pada A-2026-12-01.1.

**Perlakuan anggaran.** Yang disamakan antara A dan B sampai D adalah batas anggaran dan perlakuannya, bukan jumlah panggilan yang terpakai: A memakai 2 dari 8 panggilan tuning dan 1 dari 3 panggilan uji, sedangkan B sampai D memakai 8 + 3. A cocok semua pada putaran tuning pertama, sehingga tidak ada pasangan yang ditambah dan prompt A tetap beku di `A-2026-12-01.1`.

**Pengukuran kutipan.** `kutipan_ada` pada A dihitung dengan `bukti.kutipan_ada`, normalisasi yang sama dengan B sampai D (kutip lengkung, tanda hubung, spasi), sehingga persen kutipan yang ada sebanding antara A dan D. Pada A nilai ini hanya menandai dan tidak menyaring.

## Merekam cache dengan `radar.alur`

`radar/alur.py` merangkai pemecah, `extract`, `perkaya`, penjajar, pembanding, dan pemeriksa bukti. Urutan merekam, satu perintah per tahap (butuh `TROTH_MODE=gemini` dan kunci untuk tahap yang memanggil model):

```
python -m radar.alur ekstrak data/sintetis/pasangan.json data/ndc/pasangan-ndc.json
python -m radar.alur penjajaran data/sintetis/pasangan.json data/ndc/pasangan-ndc.json
python -m radar.alur jalankan data/sintetis/pasangan.json data/ndc/pasangan-ndc.json --konfig D --keluar hasil-d.json
```

* `ekstrak` merekam semua panggilan `extract` dan melaporkan butir yang gagal.
* `penjajaran` tidak memanggil model. Ia hanya membaca cache `extract` dan melaporkan, per pasangan, berapa pasangan di zona abu-abu (calon `judge_match`). Periksa angkanya dan ambang 85/55 sebelum lanjut.
* `jalankan` memanggil `judge_match` dan, untuk konfigurasi D, `judge_support`. `--konfig A` memanggil `analisis_llm_saja`. `--hanya sint-01,ndc-2021-2022` membatasi pasangan.
