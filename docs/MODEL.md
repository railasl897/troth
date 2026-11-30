# Adaptor model Troth

Pemilik: Dessi. Tanggal keputusan: 30 November 2026. Kode: `radar/model.py`, prompt dan skema: `radar/prompt.py`.

## Keputusan penyedia

Penyedia: **Gemini lewat Google AI Studio**, model **`gemini-4-hydrogen`**, paket gratis. Pustaka: `google-genai` (Interactions API).

Alasan: model ini tersedia di paket gratis, mendukung keluaran JSON berskema, dan kuncinya tidak perlu kartu pembayaran. Adaptornya memakai satu antarmuka, jadi penyedia lain bisa ditambahkan dengan satu kelas `Penyedia` bila kuota tidak cukup.

Hal yang belum terbukti dan harus dicek Dessi malam ini:

1. Buka halaman batas laju di AI Studio (`aistudio.google.com/rate-limit`), catat RPM, TPM, dan RPD untuk `gemini-4-hydrogen`, lalu tulis di bagian "Kuota tercatat" di bawah. Angka ini tidak tercantum di dokumentasi yang bisa dibaca saat rancangan ini ditulis, dan Google menyatakan batasnya tidak dijamin.
2. Jalankan `python -m radar.model uji` dengan kunci asli. Uji otomatis di repo tidak menjangkau server Google, jadi panggilan pertama ini yang membuktikan kunci, model, dan skema diterima.

Paket gratis bisa memakai isi permintaan untuk keperluan Google. Aman untuk rencana kita karena demo hanya memakai dokumen publik (NDC) dan dokumen fiktif tim, tetapi jangan pernah memasukkan dokumen tempat kerja siapa pun.

## Mode

| `TROTH_MODE` | Perilaku |
|---|---|
| `contoh` (bawaan) | Hanya membaca `data/cache/model.jsonl`. Tanpa jaringan, tanpa kunci, tanpa pustaka google-genai. Jawaban belum ada: `CacheMeleset`, tidak pernah mengarang. |
| `gemini` | Cache lebih dulu. Bila meleset, panggil Gemini dan simpan jawabannya. |

Merekam jawaban untuk mode contoh: jalankan pipeline sekali dengan `TROTH_MODE=gemini`, lalu commit `data/cache/model.jsonl`. Juri yang menjalankan repo tanpa kunci melihat jawaban yang sama persis. Kunci cache memuat versi prompt (`PROMPT_VERSI`), jadi **ubah versi itu setiap kali prompt atau skema berubah**, dan rekam ulang.

Cache dipakai juga pada ablasi A sampai D: konfigurasi B, C, dan D membaca ekstraksi yang sama, sehingga perbandingannya adil dan hanya membayar kuota sekali.

## Variabel lingkungan

Lihat `.env.example`. Yang paling berguna: `TROTH_MODEL_PENILAI` (model berbeda untuk `judge_support`), `TROTH_JEDA_DETIK` (jarak antarpanggilan agar tidak melewati RPM), `TROTH_THINKING` (bawaan `low`), `TROTH_SKEMA_RINGAN=1` (bila API menolak skema dengan 400).

## Aturan yang dijaga kode

- LLM tidak mengisi `nilai.jumlah`, `nilai.satuan`, `tenggat.iso`; selalu `null` dari adaptor.
- `kutipan` harus potongan persis dari teks butir, `jumlah_teks` harus tertulis di teks, tahun pada ekspresi tenggat harus tertulis di teks. Pelanggaran: coba ulang sekali dengan pesan galat, lalu `EkstraksiGagal`.
- `judge_match` dan `judge_support` yang keluarannya rusak menjadi `tidak_pasti`. Galat jaringan atau kuota tidak diubah menjadi `tidak_pasti`; itu `PenyediaGagal`, supaya angka evaluasi tidak tercemar galat teknis.
- Teks dokumen dibungkus tag dan diperlakukan sebagai data, bukan perintah.

## Penyimpangan kecil dari kontrak (mohon disetujui Rifa)

1. `extract` menerima argumen opsional `id_butir`, `versi`, `halaman`, karena skema butir mewajibkan ketiganya dan pemecah butirlah yang tahu nilainya.
2. `extract` mengembalikan `None` bila teks ternyata bukan komitmen (filter kata kunci pasti meloloskan sebagian "will" yang hanya deskriptif). Alternatifnya memaksa LLM mengarang butir.
3. Bila satu teks memuat beberapa komitmen, hanya yang pertama diekstrak dan butir diberi `catatan`. Pemecah butir sebaiknya memecah sampai satu komitmen per butir.
4. Kata "akan" dan "will" polos diberi `kewajiban: tidak_jelas` oleh prompt. Samakan dengan kamus Rifa.

## Perkiraan kuota (asumsi, hitung ulang setelah run pertama)

Asumsi: 20 pasangan sintetis dengan sekitar 6 butir per versi, ditambah dokumen NDC dengan 100 sampai 300 butir kandidat. Itu sekitar 240 panggilan `extract` untuk sintetis, 100 sampai 300 untuk NDC, sekitar 30 `judge_match`, dan 100 sampai 150 `judge_support`. Totalnya kira-kira **500 sampai 800 panggilan**, termasuk coba ulang, bila cache dipakai. Konfigurasi A (LLM saja) menambah panggilan sendiri dan belum ada di kontrak.

Jika RPD `gemini-4-hydrogen` di paket gratis di bawah angka itu: (1) pindahkan `judge_support` ke `gemini-3.5-flash-lite` lewat `TROTH_MODEL_PENILAI`, karena batas dicantumkan per model; (2) sebar rekaman ke beberapa hari, karena cache bersifat tambah-saja; (3) bila tetap kurang, aktifkan penagihan (Tier 1). Dengan harga yang dikutip artikel pihak ketiga (1,50 dolar input dan 7,50 dolar output per juta token), 800 panggilan kira-kira beberapa dolar, belum termasuk token thinking. Cek harga resmi sebelum memutuskan.

Setelah run pertama: `python -m radar.model info` menampilkan jumlah entri cache. Itu angka sebenarnya, ganti perkiraan di atas.

## Kuota tercatat

RPM: 5  TPM: 250K  RPD: 20  (diisi Dessi dari AI Studio, tanggal: 30 November 2026)

## Yang masih draf

Prompt di `radar/prompt.py` adalah versi pertama dan belum diuji pada model sungguhan. Penyetelan dilakukan 1 Desember pada bagian target NDC 2022. Contoh few-shot memakai dokumen fiktif Laut Tenang dan Harbourview Council; jangan sampai muncul di pasangan uji Noval.
