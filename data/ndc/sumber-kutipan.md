# Sumber kutipan bagian target NDC

Berkas teks pada folder ini hanya berisi kutipan bagian target. `ndc-2022-target.txt` masih tiga paragraf dan harus diganti dengan bagian 4.1 utuh dari PDF. Keterangan sumber sengaja dipisah dari berkas teks supaya tidak ikut terbaca saat ekstraksi.

Status: kutipan dibaca lewat alat baca web, belum disalin dari PDF. Cocokkan dengan PDF (Ctrl+F) sebelum dipakai di submission.

| Berkas | Dokumen | Bagian | Halaman | Tautan |
|---|---|---|---|---|
| ndc-2016-target.txt | First NDC, November 2016 (salinan ADB) | 6. Reduction Level | 7 atau 8, dua pembacaan memberi hasil berbeda | https://lpr.adb.org/sites/default/files/resource/795/indonesia-first-ndc-submitted-to-unfccc-set-november-2016.pdf.pdf |
| ndc-2021-target.txt | Updated NDC, versi corrected | 4.1 Quantifiable information | 11 | https://unfccc.int/sites/default/files/NDC/2022-06/Updated%20NDC%20Indonesia%202021%20-%20corrected%20version.pdf |
| ndc-2022-target.txt | Enhanced NDC, 23 September 2022 | 4.1 | 12 | https://unfccc.int/sites/default/files/NDC/2022-09/23.09.2022_Enhanced%20NDC%20Indonesia.pdf |

Catatan penyusunan:

- Alat baca membatasi kutipan sekitar 125 karakter, jadi tiap kalimat disusun dari potongan berurutan. Spasi dan tanda baca pada sambungan bisa berbeda dari PDF. Kalimat pertama 2022 sudah diberi titik.
- Kalimat target 2016 dan 2021 sama persis. Tidak ada kalimat BAU di berkas ini, supaya selisih penulisan angka BAU masuk ke kasus uji satuan.
- Kalimat pertama 2022 menyebut angka lama (29%) sebagai rujukan ke NDC pertama. Itu bukan target baru, jadi pipeline tidak boleh membacanya sebagai komitmen yang tidak berubah.

## Kunci

Pasangan ada di `pasangan-ndc.json`.

- ndc-2016-2021: tidak ada perubahan bermakna pada kutipan target. Kutipan kedua dokumen identik, jadi ini hanya uji kewarasan dan dilaporkan terpisah dari F1 utama.
- ndc-2021-2022: dua `nilai_berubah`, yaitu tak bersyarat 29% menjadi 31,89% dan bersyarat hingga 41% menjadi hingga 43,20%.
