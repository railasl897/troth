// Pure helpers for the Troth UI: no React in here so they can be tested on their own.

export const JENIS = {
  nilai_berubah: "Value changed",
  tenggat_bergeser: "Deadline moved",
  kewajiban_berubah: "Obligation changed",
  dasar_berubah: "Baseline changed",
  cakupan_berubah: "Scope changed",
  dihapus: "Removed",
  ditambahkan: "Added",
  tidak_ada_perubahan_bermakna: "No meaningful change",
};

export const STATUS = {
  terverifikasi: "Verified",
  perlu_ditinjau: "Needs review",
  ditolak: "Rejected",
};

export const STATUS_URUT = { perlu_ditinjau: 0, terverifikasi: 1, ditolak: 2 };

const potong = (teks) => teks.match(/\S+\s*/g) ?? [];
// Words are compared without punctuation at their edges; the text shown keeps it.
const TEPI = /^[("'\[{“‘«]+|[.,;:!?)"'\]}”’»]+$/g;
const kunci = (token) => token.trim().replace(TEPI, "") || token.trim();

function gabung(segmen) {
  const hasil = [];
  for (const s of segmen) {
    const akhir = hasil[hasil.length - 1];
    if (akhir && akhir.beda === s.beda) akhir.teks += s.teks;
    else hasil.push({ ...s });
  }
  return hasil;
}

// Word-level diff between two quotes. Returns the segments of each side, with `beda`
// true on the words that do not appear in the matching position of the other side.
export function diffKata(lama, baru) {
  if (lama == null || baru == null) {
    return {
      lama: lama == null ? [] : [{ teks: lama, beda: false }],
      baru: baru == null ? [] : [{ teks: baru, beda: false }],
    };
  }
  const a = potong(lama);
  const b = potong(baru);
  const t = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0));
  for (let i = a.length - 1; i >= 0; i--)
    for (let j = b.length - 1; j >= 0; j--)
      t[i][j] = kunci(a[i]) === kunci(b[j]) ? t[i + 1][j + 1] + 1 : Math.max(t[i + 1][j], t[i][j + 1]);
  const sa = [];
  const sb = [];
  let i = 0;
  let j = 0;
  while (i < a.length && j < b.length) {
    if (kunci(a[i]) === kunci(b[j])) {
      sa.push({ teks: a[i++], beda: false });
      sb.push({ teks: b[j++], beda: false });
    } else if (t[i + 1][j] >= t[i][j + 1]) sa.push({ teks: a[i++], beda: true });
    else sb.push({ teks: b[j++], beda: true });
  }
  while (i < a.length) sa.push({ teks: a[i++], beda: true });
  while (j < b.length) sb.push({ teks: b[j++], beda: true });
  return { lama: gabung(sa), baru: gabung(sb) };
}

const KATA = {
  en: { none: "none", months: "months", tambah: "added", hapus: "removed", hilang: "Not in the new version", baru: "Not in the old version", sama: "No meaningful change", kew: { wajib: "must", diupayakan: "tries to", tidak_jelas: "unclear" } },
  id: { none: "tidak ada", months: "bulan", tambah: "ditambah", hapus: "dihapus", hilang: "Tidak ada di versi baru", baru: "Tidak ada di versi lama", sama: "Tidak ada perubahan bermakna", kew: {} },
};

// One line saying what changed, built from `detail` only. `bahasa` is "en" (default) or "id".
export const namaSatuan = (satuan, bahasa = "en") => (satuan ? (bahasa === "en" && satuan === "persen" ? "percent" : satuan) : "");

export function ringkas({ jenis, detail = {} }, bahasa = "en") {
  const k = KATA[bahasa] ?? KATA.en;
  const angka = (v) => {
    if (v == null) return k.none;
    if (Array.isArray(v)) return v.map((x) => (x == null ? "?" : String(x))).join("–");
    return String(v);
  };
  switch (jenis) {
    case "nilai_berubah": {
      const satuan = detail.satuan ? ` ${namaSatuan(detail.satuan, bahasa)}` : "";
      return `${angka(detail.dari)} → ${angka(detail.ke)}${satuan}`;
    }
    case "tenggat_bergeser": {
      const bulan = typeof detail.selisih_bulan === "number" ? ` (${detail.selisih_bulan > 0 ? "+" : ""}${detail.selisih_bulan} ${k.months})` : "";
      return `${detail.dari ?? k.none} → ${detail.ke ?? k.none}${bulan}`;
    }
    case "kewajiban_berubah": {
      const kata = (v) => (v == null ? k.none : (k.kew[v] ?? v));
      return `${kata(detail.dari)} → ${kata(detail.ke)}`;
    }
    case "dasar_berubah":
      return `${detail.dari ?? k.none} → ${detail.ke ?? k.none}`;
    case "cakupan_berubah":
      return `${(detail.ditambah ?? []).length} ${k.tambah}, ${(detail.dihapus ?? []).length} ${k.hapus}`;
    case "dihapus":
      return k.hilang;
    case "ditambahkan":
      return k.baru;
    default:
      return k.sama;
  }
}

export function hitungJenis(daftar, termasukDitolak = false) {
  const hasil = {};
  for (const p of daftar) {
    if (!termasukDitolak && p.bukti.status === "ditolak") continue;
    hasil[p.jenis] = (hasil[p.jenis] ?? 0) + 1;
  }
  return hasil;
}

export function urutkan(daftar) {
  return [...daftar].sort((x, y) => STATUS_URUT[x.bukti.status] - STATUS_URUT[y.bukti.status]);
}

const bulat = (x, n) => Math.round(x * 10 ** n) / 10 ** n;

// Signed difference between two numeric values, with the percent change and a direction word.
export function selisihNilai({ dari, ke } = {}) {
  if (typeof dari !== "number" || typeof ke !== "number") return null;
  const delta = bulat(ke - dari, 2);
  const persen = dari === 0 ? null : bulat((delta / Math.abs(dari)) * 100, 1);
  const arah = delta > 0 ? "naik" : delta < 0 ? "turun" : "tetap";
  return { delta, persen, arah };
}

const SKALA = { tidak_jelas: 0, diupayakan: 1, wajib: 2 };

// Strength of an obligation word on a three step scale, or null for anything else.
export const kekuatan = (kata) => (kata in SKALA ? SKALA[kata] : null);

// Filter changes by type, status and a case-insensitive search over both quotes.
export function saring(daftar, { jenis = null, status = null, cari = "" } = {}) {
  const q = (cari ?? "").trim().toLowerCase();
  return daftar.filter((p) => {
    if (jenis && p.jenis !== jenis) return false;
    if (status && p.bukti.status !== status) return false;
    if (q) {
      const teks = `${p.kutipan_lama ?? ""} ${p.kutipan_baru ?? ""}`.toLowerCase();
      if (!teks.includes(q)) return false;
    }
    return true;
  });
}

// Count of every status (rejected ones included) and the total.
export function statistik(daftar) {
  const hasil = { terverifikasi: 0, perlu_ditinjau: 0, ditolak: 0, total: daftar.length };
  for (const p of daftar) hasil[p.bukti.status] += 1;
  return hasil;
}

// Split a document into plain text and the one exact quote, so the quote can be highlighted in place.
export function bagiTeks(teks, kutipan) {
  const i = kutipan ? teks.indexOf(kutipan) : -1;
  if (i < 0) return [{ teks, sorot: false }];
  const hasil = [];
  if (i > 0) hasil.push({ teks: teks.slice(0, i), sorot: false });
  hasil.push({ teks: kutipan, sorot: true });
  if (i + kutipan.length < teks.length) hasil.push({ teks: teks.slice(i + kutipan.length), sorot: false });
  return hasil;
}

// Scroll only the document box so the highlighted quote shows. scrollIntoView would move the whole page too.
export function gulirDalam(wadah, tanda, jarak = 12) {
  if (!wadah || !tanda) return;
  const k = wadah.getBoundingClientRect();
  const m = tanda.getBoundingClientRect();
  const atas = m.top - k.top - (wadah.clientTop || 0) + wadah.scrollTop;
  const bawah = atas + m.height;
  if (atas < wadah.scrollTop || m.height > wadah.clientHeight) wadah.scrollTop = Math.max(0, atas - jarak);
  else if (bawah > wadah.scrollTop + wadah.clientHeight) wadah.scrollTop = bawah - wadah.clientHeight + jarak;
}

export function tahunDari(tanggal) {
  const m = typeof tanggal === "string" ? tanggal.match(/^(\d{4})-\d{2}-\d{2}/) : null;
  return m ? Number(m[1]) : null;
}

// Markdown report of one comparison. `ulasan` maps a change's index to a reviewer mark ("benar" or "salah").
export function eksporMarkdown({ judul, versiLama, versiBaru, perubahan, ulasan = {} }) {
  const tanda = { benar: "marked right", salah: "marked wrong" };
  const blok = (p, i) => {
    const baris = [`### ${JENIS[p.jenis]}: ${ringkas(p)}`, `Status: ${STATUS[p.bukti.status]}`];
    if (p.kutipan_lama != null) baris.push(`- Old (${versiLama}): "${p.kutipan_lama}"`);
    if (p.kutipan_baru != null) baris.push(`- New (${versiBaru}): "${p.kutipan_baru}"`);
    if (p.bukti.alasan) baris.push(`Why: ${p.bukti.alasan}`);
    if (ulasan[i]) baris.push(`Reviewer: ${tanda[ulasan[i]] ?? ulasan[i]}`);
    return baris.join("\n");
  };
  const indeks = perubahan.map((p, i) => [p, i]);
  const dilaporkan = urutkan(indeks.map(([p]) => p)).map((p) => [p, perubahan.indexOf(p)]).filter(([p]) => p.bukti.status !== "ditolak");
  const ditolak = indeks.filter(([p]) => p.bukti.status === "ditolak");
  const bagian = [`# ${judul}`, `${versiLama} compared with ${versiBaru}`, "## Reported changes", ...dilaporkan.map(([p, i]) => blok(p, i))];
  if (ditolak.length) bagian.push("## Rejected", ...ditolak.map(([p, i]) => blok(p, i)));
  return bagian.join("\n\n") + "\n";
}
