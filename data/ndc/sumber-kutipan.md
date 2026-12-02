# Sumber kutipan NDC

Teks pada berkas `.txt` di folder ini diambil dari tiga PDF dengan alat ekstraksi teks (bukan dari ringkasan atau ingatan), lalu dirapikan: baris yang patah digabung, satu paragraf per baris, nomor halaman dan judul bagian dibuang. Ejaan asli dipertahankan, termasuk "gasses" dan "up-dated" (tanda hubung akhir baris pada PDF 2016). Keterangan sumber dipisah dari berkas teks supaya tidak ikut terbaca saat ekstraksi.

| Berkas | Dokumen | Bagian | Halaman cetak (halaman di penampil PDF) | Tautan |
|---|---|---|---|---|
| ndc-2016-target.txt | First NDC, November 2016 (salinan ADB) | 6. Reduction Level, butir (a) dan (b) | 7 (8) | https://lpr.adb.org/sites/default/files/resource/795/indonesia-first-ndc-submitted-to-unfccc-set-november-2016.pdf.pdf |
| ndc-2021-target.txt | Updated NDC, versi corrected | 4.1, butir (a) dan (b) | 10 (20) | https://unfccc.int/sites/default/files/NDC/2022-06/Updated%20NDC%20Indonesia%202021%20-%20corrected%20version.pdf |
| ndc-2022-target.txt | Enhanced NDC, 23 September 2022 | 4.1, butir (a) dan (b) | 12 (17) | https://unfccc.int/sites/default/files/NDC/2022-09/23.09.2022_Enhanced%20NDC%20Indonesia.pdf |
| ndc-2021-lts.txt | Updated NDC 2021 | 1.2 Long-term strategy, paragraf "The LTS will strengthen..." | 4 (14) | tautan 2021 di atas |
| ndc-2022-lts.txt | Enhanced NDC 2022 | 1.2 Long-term strategy, paragraf yang sama | 4 (9) | tautan 2022 di atas |

Salinan 2016 berasal dari ADB. Salinan di registry UNFCCC belum ditemukan.

## Catatan

- Kalimat 2060 ("It is expected that net zero emissions (NZE) will be achieved by 2060 or sooner.") ada di 2022 dan tidak ada di 2021 (pencarian "2060" pada teks PDF 2021: nol hasil).
- Tabel 1 pada PDF 2016 (halaman cetak 9) menulis total CM2 sebesar 38 persen, sedangkan teks 2016 menulis hingga 41 persen. Dokumennya sendiri tidak konsisten. Tabel 1 tidak dipakai sebagai sumber angka.
- BAU 2030 ditulis "2,869 GtCO2e" (2016), "2.87 GtCO2e" (2021) dan "2.869 GtCO2-eq" (2022). Ini kasus uji satuan, bukan perubahan.

## Kunci

Pasangan ada di `pasangan-ndc.json`.

- ndc-2016-2021: kunci kosong. Teksnya tidak lagi identik: 2016 menulis "agriculture and fisheries' productivity" sedangkan 2021 "agriculture productivity", "is projected approximately 2,869 GtCO2e" lawan "was projected approximately 2.87 GtCO2e", dan "current condition" lawan "existing condition". Perlu keputusan Rifa apakah selisih "fisheries'" dihitung `cakupan_berubah`. Selama belum diputuskan, pasangan ini tetap uji kewarasan dan dilaporkan terpisah dari F1 utama.
- ndc-2021-2022: dua `nilai_berubah` (29 ke 31,89 persen dan hingga 41 ke hingga 43,20 persen) dan satu `dihapus` (komitmen 26 persen pada 2020, ada di 2021 dan tidak ada di 2022).
- ndc-2021-2022-lts: satu `ditambahkan` (kalimat net zero 2060). Pasangan ini menunggu persetujuan Rifa.
