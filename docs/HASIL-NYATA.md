# Hasil pada set nyata

Satu putaran A dan D pada 8 pasangan dokumen nyata (`data/nyata/`), 14 Desember 2026, 14:05 sampai 14:13 WIB. Model `gemini-3.5-flash-lite`, `TROTH_MODE=gemini`, `TROTH_SEGAR=1`, `TROTH_TIMEOUT=60`, cache baru `data/cache/nyata/nyata1.jsonl` (84 baris), kode di commit `45073fe`. A dan D memakai cache yang sama dan dijalankan berurutan. Hanya satu putaran, jadi tidak ada ukuran stabilitas untuk set ini. Penghitungan: `python3 data/hitung_nyata.py data/hasil/nyata/nyata1-a.json data/hasil/nyata/nyata1-d.json` (keluaran di `nyata1-metrik.txt`). RPD tidak dibaca saat run; kunci API dibuat khusus di project baru.

Kunci jawabannya disusun Claude, bukan dua pelabel manusia mandiri (`docs/PROTOKOL.md` bagian 4). Angka di bawah mengukur kecocokan dengan kunci itu dan hanya indikatif.

| Konfigurasi | TP | FP | FN | Presisi (Wilson 95%) | Recall (Wilson 95%) | F1 |
| :---- | ---: | ---: | ---: | :---- | :---- | ---: |
| A | 5 | 4 | 7 | 0,556 (0,267 sampai 0,811) | 0,417 (0,193 sampai 0,680) | 0,476 |
| D | 3 | 15 | 9 | 0,167 (0,058 sampai 0,392) | 0,250 (0,089 sampai 0,532) | 0,200 |

Butir kunci: 12 pada 4 pasangan; 4 pasangan berkunci kosong (tanpa perubahan bermakna).

## Yang terlihat

1. Pada set nyata D tidak lebih baik dari A. Ini berlawanan dengan set sintetis (D F1 0,914 sampai 0,944, A 0,878 sampai 0,884). Satu putaran saja, dan A dan D diambil dari ekstraksi yang tidak persis sama, jadi selisihnya tidak dibaca sebagai ukuran tetap.
2. Pasangan berkunci kosong: A tidak memberi peringatan sama sekali (0 dari 4). D memberi 3 peringatan, semuanya pada satu pasangan (nyata-05), yang teksnya hanya diganti kata-katanya dengan komitmen sama. D menandai kalimat yang diparafrase sebagai `tenggat_bergeser`, `cakupan_berubah` dan `dihapus`.
3. Pada pasangan nyata-07 (halaman web yang disusun ulang) D memberi 9 prediksi: 5 `dihapus` untuk kelima butir lama dan 4 `ditambahkan` untuk bunyi baru. Kunci hanya memuat 4 butir. Berapa dari 8 FP itu perubahan nyata yang tidak masuk kunci, dan berapa kesalahan sistem, belum dipisahkan.
4. Recall rendah pada pasangan Vietnam (nyata-03, 1 dari 4 oleh A, 0 dari 4 oleh D). Penyebab belum diperiksa.

## Batas klaim

* 8 pasangan, 12 butir kunci; interval Wilson lebar dan saling tumpang.
* Kunci buatan model dan tidak independen dari pemilihan pasangan.
* Jenis sumber sebagian memprediksi label (pemerintah mayoritas berubah, perusahaan mayoritas tanpa perubahan).
* Satu putaran, tanpa pengulangan.
