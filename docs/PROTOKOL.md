# Protokol evaluasi pasangan dokumen nyata

Dokumen ini ditulis dan di-commit **sebelum** evaluasi pada pasangan dokumen nyata dijalankan. Tujuannya satu: hasil pada data nyata tidak boleh memengaruhi aturan yang mengujinya. Tanggal dan hash commit dokumen ini adalah buktinya.

## 1. Cakupan

Protokol ini mengatur set uji baru berisi pasangan versi dokumen komitmen iklim nyata. Set ini dilaporkan **terpisah** dari 21 pasangan sintetis (konfigurasi A dan D) dan dari pasangan NDC. Angka tiga kelompok itu tidak digabung.

Angka sintetis yang dipakai di video demo dan Devpost tidak berubah karena protokol ini.

## 2. Hal yang dibekukan

Sebelum pasangan nyata dijalankan, hal berikut dibekukan:

* kode di `radar/` pada commit yang mendahului commit protokol ini,
* `PROMPT_VERSI` dan isi prompt,
* ambang penjajaran (85 dan 55),
* model (`gemini-3.5-flash-lite`) dan pengaturannya,
* skema `skema/pasangan.schema.json` dan taksonomi jenis perubahan: `dihapus`, `ditambahkan`, `nilai_berubah`, `tenggat_bergeser`, `kewajiban_berubah`, `dasar_berubah`, `cakupan_berubah`.

Pasangan nyata **tidak dipakai untuk menyetel** apa pun di atas. Bila setelah melihat hasil ada perubahan kode, prompt, atau ambang, aturannya:

1. Perubahan dikerjakan di commit terpisah dan dinyatakan sebagai perubahan setelah melihat data uji.
2. Konfigurasi A dan D dijalankan ulang pada 21 pasangan sintetis dan pada set nyata.
3. Laporan memuat angka **sebelum dan sesudah** perubahan, berdampingan.

## 3. Pemilihan pasangan

* Sumber: dokumen komitmen iklim yang diterbitkan publik (misalnya pernyataan komitmen perusahaan atau pembaruan dokumen kebijakan) dengan dua versi bertanggal yang dapat ditunjuk.
* Jumlah target: 10 sampai 15 pasangan.
* Setiap pasangan dicatat dengan URL kedua versi, tanggal terbit, tanggal akses, dan bahasa (`id` atau `en`) dalam berkas daftar sumber, mengikuti format `data/ndc/sumber-kutipan.md`.
* Pasangan dipilih **sebelum** sistem dijalankan pada pasangan itu dan tidak dipilih atau dibuang berdasarkan keluaran sistem.
* Bila sebuah pasangan dikeluarkan (misalnya dokumen tidak dapat dibaca), alasannya dicatat dan pasangan itu dilaporkan sebagai dikeluarkan, bukan dihilangkan diam-diam.
* Sebagian pasangan sebaiknya tidak memuat perubahan bermakna, supaya presisi dapat diukur (butir palsu).

## 4. Kunci jawaban dan pelabel

* Dua pelabel manusia, masing-masing mengerjakan secara mandiri: Noval dan Nezsya.
* Setiap pelabel tidak melihat kunci pelabel lain dan tidak melihat keluaran model atau sistem.
* Format kunci mengikuti `docs/KONTRAK.md`: potongan kutipan, bukan id butir. Pasangan tanpa perubahan bermakna diberi jenis `tidak ada perubahan bermakna`.
* Pelabel boleh menandai ragu pada sebuah butir. Butir ragu tetap dihitung dan dilaporkan jumlahnya.
* Setelah kedua kunci selesai dan **dibekukan**, kesepakatan dihitung dari kunci sebelum rekonsiliasi. Perbedaan lalu dibahas dan satu kunci rujukan dibuat, dengan catatan alasan untuk setiap butir yang berubah.
* Kunci rujukan disimpan dengan berkas kunci masing-masing pelabel, supaya proses rekonsiliasi dapat ditelusuri.

**Perubahan untuk set nyata (14 Desember 2026).** Set nyata tidak dilabeli oleh dua pelabel manusia mandiri: Rifa memilih pasangannya dan kuncinya disusun Claude (lihat butir terakhir). Dua pelabel mandiri seperti di atas tidak dikerjakan untuk set ini. Akibatnya:

* Kappa Cohen tidak dihitung untuk set nyata, dan tidak ada klaim kesepakatan antarpelabel manusia untuk set ini.
* Karena pemilih pasangan dan penyusun kunci berkaitan, hasil pada set nyata hanya indikatif.
* Kunci Noval dan Nezsya untuk dua pasangan NDC (Vietnam dan Malaysia) tidak dipakai. Isi kunci Noval pernah dibaca oleh asistennya sebelum ia melabeli, jadi tidak mandiri.
* Kunci set nyata (`data/kunci-nyata-claude.csv`) disusun oleh Claude dari membaca teks kedua versi, bukan oleh pelabel manusia mandiri, lalu ditinjau Rifa. Claude juga membantu mengumpulkan dan merapikan pasangan dokumennya, jadi kunci tidak independen dari proses pemilihan. Kunci dibuat sebelum keluaran sistem dilihat dan dibekukan di repo sebelum A dan D dijalankan.
* Pada set ini, kesepakatan sistem dengan kunci adalah kesepakatan dengan kunci buatan model, bukan dengan manusia mandiri, dan ditulis begitu di laporan.


## 5. Metrik

Per kelompok data (sintetis, NDC, nyata), untuk konfigurasi A (hanya model) dan D (jalur lengkap):

* TP, FP, FN, presisi, recall, F1, dihitung dengan aturan pencocokan yang sudah ada di harness (jenis sama dan kutipan tumpang tindih, minimal 15 karakter).
* **Interval Wilson 95%** untuk presisi dan recall. Jumlah butir kecil, sehingga angka titik saja tidak cukup.
* Rincian per jenis perubahan, termasuk jenis yang tidak pernah muncul di set (dilaporkan nol, bukan dibuang).
* Jumlah penolakan oleh juri bukti, dan berapa di antaranya perubahan nyata (penolakan keliru).
* **Kesepakatan dua pelabel manusia**: persen kesepakatan dan kappa Cohen. Kappa hanya dilaporkan bila jumlah butir cukup; bila tidak, ditulis apa adanya dan tidak dibulatkan menjadi klaim kuat. Skrip `data/hitung_kesepakatan.py` saat ini membandingkan kunci dengan lembar jawab dan tidak menghitung kappa. Menghitung kappa antara dua pelabel memerlukan tambahan skrip, yang ditulis sebelum kunci dibuka dan ikut di-commit.
* Kesepakatan antara kunci dan sistem tidak disebut kesepakatan antarpelabel manusia.

## 6. Hal yang tidak boleh diklaim

* Hasil pada sekitar belasan pasangan tidak mewakili semua dokumen komitmen iklim. Klaim dibatasi pada set yang diuji.
* Data sintetis dan kuncinya dibuat dengan bantuan Claude. Itu dinyatakan di berkas yang menjelaskan data, dan alasan set nyata dibuat adalah untuk mengurangi ketergantungan pada data buatan.
* Tidak ada klaim bahwa sistem "menjamin" atau "memverifikasi" perubahan. Sistem menampilkan kutipan dan tanda tinjau.
* Angka dalam teks Devpost dan README harus dapat dilacak ke berkas hasil dan commit di repo ini.

## 7. Urutan kerja

1. Commit protokol ini (commit sendiri, tanpa perubahan lain).
2. Pilih dan catat pasangan dan sumbernya.
3. Dua pelabel membuat kunci mandiri. Kunci dibekukan di repo.
4. Jalankan A dan D pada set nyata. Cache baru disimpan di berkas terpisah dari `data/cache/model.jsonl`, supaya cache yang dipakai mode `contoh` tidak berubah.
5. Hitung metrik dan kesepakatan. Tulis laporan dengan batas klaim di bagian 6.
6. Rekonsiliasi kunci, lalu laporkan perubahan yang timbul dari rekonsiliasi secara terpisah.
