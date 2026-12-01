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
const kunci = (token) => token.trim();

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

const angka = (v) => {
  if (v == null) return "none";
  if (Array.isArray(v)) return v.map((x) => (x == null ? "?" : String(x))).join("–");
  return String(v);
};

// One line saying what changed, built from `detail` only.
export function ringkas({ jenis, detail = {} }) {
  switch (jenis) {
    case "nilai_berubah": {
      const satuan = detail.satuan ? ` ${detail.satuan}` : "";
      return `${angka(detail.dari)} → ${angka(detail.ke)}${satuan}`;
    }
    case "tenggat_bergeser": {
      const bulan = typeof detail.selisih_bulan === "number" ? ` (${detail.selisih_bulan > 0 ? "+" : ""}${detail.selisih_bulan} months)` : "";
      return `${detail.dari ?? "none"} → ${detail.ke ?? "none"}${bulan}`;
    }
    case "kewajiban_berubah":
    case "dasar_berubah":
      return `${detail.dari ?? "none"} → ${detail.ke ?? "none"}`;
    case "cakupan_berubah": {
      const tambah = (detail.ditambah ?? []).length;
      const hapus = (detail.dihapus ?? []).length;
      return `${tambah} added, ${hapus} removed`;
    }
    case "dihapus":
      return "Not in the new version";
    case "ditambahkan":
      return "Not in the old version";
    default:
      return "No meaningful change";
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
