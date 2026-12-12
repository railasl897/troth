# Uji stabilitas Konfigurasi A dan D

Tiga putaran jalan lengkap pada set yang sama (`data/sintetis/pasangan.json` dan `data/ndc/pasangan-ndc.json`) dengan cache kosong, di dua hari: putaran 1 dan 2 pada 8 Desember 2026, putaran 3 pada 11 Desember 2026. Tujuannya melihat seberapa jauh hasil bergeser bila model dipanggil ulang. Berkas ini tidak mengganti angka beku di `data/cache/model.jsonl` (143 entri, rekam 2 Desember, commit `2185c5a`); cache itu tidak diubah.

## Berkas hasil

Berkas hasil tidak bisa dibangun ulang dari cache. Pada putaran dengan `TROTH_SEGAR=1`, teks `extract` yang sama dikirim berulang (26 duplikat per putaran) dan cache hanya menyimpan baris terakhir per kunci, jadi menjalankan mode `contoh` dari `stabilN.jsonl` bisa menghasilkan keluaran lain daripada run aslinya. Karena itu berkas hasil ikut di-commit.

| Berkas (`data/hasil/stabilitas/`) | Konfigurasi | Cache asal | Tanggal | Commit kode | Panggilan | Sintetis TP/FP/FN, F1 (ditolak) |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| `a-dari-model-jsonl.json` | A | `data/cache/model.jsonl` (mode `contoh`, `--konfig A`) | 8 Des, dari cache rekam 2 Des | tidak tercatat saat dibuat; cache dari `2185c5a` | 0 (tanpa API) | 19/5/0, 0,884 (0) |
| `d-dari-model-jsonl.json` | D | `data/cache/model.jsonl` (mode `contoh`, `--konfig D`) | 8 Des, dari cache rekam 2 Des | tidak tercatat saat dibuat; cache dari `2185c5a` | 0 (tanpa API) | 17/0/2, 0,944 (9) |
| `stabil1-d.json` | D | `data/cache/stabil/stabil1.jsonl` | 8 Des | `565ea58` (tercatat) | 149 baris cache, 123 kunci unik; RPD awal tidak tercatat | 17/1/2, 0,919 (15) |
| `stabil2-d.json` | D | `data/cache/stabil/stabil2.jsonl` | 8 Des | `565ea58` atau `7a9c38e` (`radar/` identik) | 146 baris, 120 kunci unik; 166 panggilan (RPD 162 ke 328) | 17/0/2, 0,944 (13) |
| `stabil3-a.json` | A | `data/cache/stabil/stabil3.jsonl` (satu cache untuk A dan D) | 11 Des | `7a9c38e` | A 24 baris | 18/4/1, 0,878 (0) |
| `stabil3-d.json` | D | `data/cache/stabil/stabil3.jsonl` | 11 Des | `7a9c38e` | D 145 baris; A dan D bersama 169 baris, 143 kunci unik, 184 panggilan (RPD 0 ke 184) | 16/0/3, 0,914 (14) |

Hitung ulang F1 dari berkas hasil (NDC dilaporkan terpisah oleh skripnya):

```bash
python3 data/hitung_f1.py data/hasil/stabilitas/a-dari-model-jsonl.json data/hasil/stabilitas/d-dari-model-jsonl.json
python3 data/hitung_f1.py data/hasil/stabilitas/a-dari-model-jsonl.json data/hasil/stabilitas/stabil1-d.json
python3 data/hitung_f1.py data/hasil/stabilitas/a-dari-model-jsonl.json data/hasil/stabilitas/stabil2-d.json
python3 data/hitung_f1.py data/hasil/stabilitas/stabil3-a.json data/hasil/stabilitas/stabil3-d.json
python3 data/hitung_f1.py data/hasil/stabilitas/a-dari-model-jsonl.json data/hasil/stabilitas/stabil3-d.json
```

A pada putaran 1 dan 2 tidak dijalankan ulang; kolom A di tiga perintah pertama dan kelima memakai A dari cache rekam 2 Desember. A dijalankan ulang hanya pada putaran 3.

## Hasil

1. F1 D pada empat jalur 0,914 sampai 0,944; F1 A pada dua jalur 0,878 dan 0,884. D di atas A di tiap putaran.
2. Bedanya paling kuat di presisi: FP D 0 sampai 1, FP A 4 sampai 5. Harganya recall: D 0,842 sampai 0,895, A 0,947 sampai 1,000. Jadi D menukar sedikit recall dengan presisi lebih tinggi; ini tidak dibaca sebagai "D lebih baik".
3. 0,944 adalah nilai terbaik D. README dan Devpost akan menulis rentangnya (0,914 sampai 0,944), bukan angka tunggal.
4. FN sint-15 kunci 0 (`kewajiban_berubah`, must ke should) dan kunci 1 (`tenggat_bergeser`, 2030 ke 2032) sama di keempat jalur D, dan dicatat sebagai keterbatasan terpisah. FN ketiga pada putaran 3 adalah sint-15 kunci 2 (`cakupan_berubah`, "for its three main hospitals"), satu-satunya kunci yang ditandai ragu oleh Nezsya. Pada D asli butir itu satu-satunya klaim sint-15 yang terverifikasi. Pada putaran 3 sistem tetap menghasilkan `cakupan_berubah` untuk kalimat itu, tetapi klaimnya berbeda (D asli: dari `[]` ke `["its three main hospitals"]`; putaran 3: dari `["sustainability"]` ke `["three main hospitals"]`) dan ditolak juri. Untuk butir ini cache menunjukkan keluaran `extract` yang berbeda untuk masukan yang sama (`cakupan` butir lama `[]` di `data/cache/model.jsonl`, `['sustainability']` di `stabil3.jsonl`). Untuk butir lain, sumber perubahan (ekstraksi, pembanding, juri) belum dipisahkan.
5. Yang tidak diklaim: penyebab penolakan ekstra pada D (15, 13, 14 lawan 9 pada D asli), dan selisih D dengan A sebagai signifikan. Set sintetis 21 pasangan; satu butir kunci menggeser F1 sekitar 0,03.

## Pengaturan

- Model dan penilai `gemini-3.5-flash-lite`, `PROMPT_VERSI` `2026-11-30.1`. Variabel: `TROTH_MODE=gemini`, `TROTH_SEGAR=1`, `TROTH_CACHE=data/cache/stabil/stabilN.jsonl`, `TROTH_TIMEOUT=60`. Thinking `low` (bawaan, tidak di-set) dan jeda 4,0 detik (bawaan sejak PR #10).
- Beda dari rekaman 2 Desember: jeda 0,0 detik (sebelum bawaan baru PR #10), `TROTH_TIMEOUT` 240 lalu 60 saat diulang, dan tingkat thinking saat rekam tidak tersimpan di cache. Jeda hanya mengatur jarak antarpanggilan dan tidak disamakan.
- Kode: pada putaran 3, `git diff 7a9c38e -- radar/` kosong. Sejak `2185c5a` hanya `radar/bukti.py` (klaim dikunci bahasa Inggris, sama dengan saat direkam) dan `radar/demo.py` yang berubah; keduanya tidak memengaruhi ekstraksi atau juri.

## Panggilan dan anggaran

Faktor 1,15 dipakai untuk anggaran. Terukur 1,14 (putaran 2: 166 panggilan untuk 146 baris cache) dan 1,09 (putaran 3: 184 untuk 169). Putaran 1 tidak punya RPD awal. RPD dibaca dari halaman Rate Limit AI Studio (rentang 1 hari) dan mengandaikan tidak ada pemakai lain dengan kunci yang sama. Selisih panggilan terhadap baris cache punya tiga kandidat yang belum dipisahkan: (1) coba ulang sekali bila keluaran rusak (satu baris cache, dua panggilan); (2) coba ulang jaringan sampai 4 kali bila 429 atau 5xx; (3) `TROTH_TIMEOUT` 60 (rekaman 2 Desember: 240 lalu 60), karena timeout dihitung sebagai coba ulang jaringan juga.

Batas klaim mengikuti `docs/PROTOKOL.md` bagian 6.
