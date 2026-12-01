import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { DEMO } from "./data.js";
import { T } from "./i18n.js";
import { eksporMarkdown } from "./lib/logika.js";
import Bintang from "./components/Bintang.jsx";
import Unggah from "./components/Unggah.jsx";
import Hasil from "./components/Hasil.jsx";
import Bukti from "./components/Bukti.jsx";
import Batas from "./components/Batas.jsx";
import Palet from "./components/Palet.jsx";

const LAYAR = ["upload", "results", "evidence", "limits"];
const SARINGAN_AWAL = { status: null, jenis: null, cari: "", ditolak: false };

const simpan = (k, v) => { try { localStorage.setItem(k, v); } catch { /* storage can be blocked */ } };
const baca = (k, d) => { try { return localStorage.getItem(k) ?? d; } catch { return d; } };

function Lambang() {
  return (
    <svg className="lambang" width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
      <circle cx="15" cy="15" r="13" fill="none" stroke="#c9a24a" strokeWidth="1.2" />
      <path d="M20.5 8.5a8 8 0 1 0 0 13 6.4 6.4 0 0 1 0-13z" fill="#e6c874" />
      <path d="M22 6.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z" fill="#ece6f2" />
    </svg>
  );
}

export default function App() {
  const [bahasa, setBahasa] = useState(() => (baca("troth.bahasa", "en") === "id" ? "id" : "en"));
  const [tenang, setTenang] = useState(() => baca("troth.tenang", "") === "1" || (typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches));
  const [layar, setLayar] = useState("upload");
  const [pilih, setPilih] = useState(DEMO.en.pasangan[0].id);
  const [saringan, setSaringan] = useState(SARINGAN_AWAL);
  const [fokus, setFokus] = useState(0);
  const [indeks, setIndeks] = useState(0);
  const [ulasan, setUlasan] = useState({});
  const [toast, setToast] = useState(null);
  const [palet, setPalet] = useState(false);
  const cariRef = useRef(null);
  const toastTimer = useRef(0);

  const t = T[bahasa];
  const demo = DEMO[bahasa];
  const gerak = !tenang;
  const pasangan = demo.pasangan.find((p) => p.id === pilih) ?? demo.pasangan[0];

  useEffect(() => { document.documentElement.lang = bahasa; document.title = t.docTitle; simpan("troth.bahasa", bahasa); }, [bahasa, t]);
  useEffect(() => { simpan("troth.tenang", tenang ? "1" : ""); }, [tenang]);

  const kabar = useCallback((teks) => {
    setToast(teks);
    clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), 2600);
  }, []);

  const ekspor = useCallback(async () => {
    const tanda = {};
    pasangan.perubahan.forEach((_, i) => { const v = ulasan[`${pasangan.id}:${i}`]; if (v) tanda[i] = v; });
    const md = eksporMarkdown({ judul: pasangan.judul, versiLama: pasangan.versi_lama, versiBaru: pasangan.versi_baru, perubahan: pasangan.perubahan, ulasan: tanda });
    try { await navigator.clipboard.writeText(md); kabar(t.exported); } catch { kabar(md.slice(0, 80)); }
  }, [pasangan, ulasan, kabar, t]);

  const bukaBukti = useCallback((i) => { setIndeks(i); setLayar("evidence"); window.scrollTo?.({ top: 0 }); }, []);
  const keBukti = useCallback((i) => setIndeks(Math.max(0, Math.min(i, pasangan.perubahan.length - 1))), [pasangan]);
  const selesaiUnggah = useCallback((id) => { setPilih(id); setSaringan(SARINGAN_AWAL); setFokus(0); setLayar("results"); }, []);

  useEffect(() => {
    const tekan = (e) => {
      const el = document.activeElement;
      const mengetik = el && (el.tagName === "INPUT" && el.type !== "range" && el.type !== "checkbox" || el.tagName === "TEXTAREA");
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); setPalet((v) => !v); return; }
      if (palet || mengetik) return;
      const bebas = !el || el === document.body || el.closest?.(".kartu-daftar");
      if (layar === "results" && !bebas) return;
      if (layar === "results") {
        if (e.key === "/") { e.preventDefault(); cariRef.current?.focus(); }
        else if (e.key === "j") setFokus((f) => f + 1);
        else if (e.key === "k") setFokus((f) => Math.max(0, f - 1));
      } else if (layar === "evidence") {
        if (e.key === "Escape") setLayar("results");
        else if (e.key === "ArrowRight" && el?.type !== "range") keBukti(indeks + 1);
        else if (e.key === "ArrowLeft" && el?.type !== "range") keBukti(indeks - 1);
      }
    };
    window.addEventListener("keydown", tekan);
    return () => window.removeEventListener("keydown", tekan);
  }, [layar, palet, indeks, keBukti]);

  const perintah = useMemo(() => [
    ...LAYAR.map((k) => ({ nama: t.nav[k], grup: t.palette, jalan: () => setLayar(k) })),
    ...demo.pasangan.map((p) => ({ nama: p.judul, grup: p.id, jalan: () => { setPilih(p.id); setFokus(0); setLayar("results"); } })),
    { nama: t.calm, grup: "·", jalan: () => setTenang((v) => !v) },
    { nama: bahasa === "en" ? "Bahasa Indonesia" : "English", grup: t.lang, jalan: () => setBahasa(bahasa === "en" ? "id" : "en") },
  ], [t, demo, bahasa]);

  return (
    <div className="aplikasi" data-calm={tenang ? "true" : "false"}>
      <Bintang aktif={gerak} />
      <a className="lompat" href="#isi">{t.skip}</a>
      <header className="atas">
        <div className="merek"><Lambang /><span className="logo">{t.brand}</span><span className="merek-tag">{t.tag}</span></div>
        <nav className="menu" aria-label="Main">
          {LAYAR.map((k) => (
            <button key={k} type="button" aria-current={layar === k ? "page" : undefined} onClick={() => setLayar(k)}>{t.nav[k]}</button>
          ))}
        </nav>
        <div className="sakelar">
          <button type="button" className="sakel-tombol" aria-pressed={tenang} onClick={() => setTenang(!tenang)} title={t.calmHint}>{t.calm}</button>
          <button type="button" className="sakel-tombol" onClick={() => setBahasa(bahasa === "en" ? "id" : "en")} aria-label={bahasa === "en" ? "ID, Bahasa Indonesia" : "EN, English"} lang={bahasa === "en" ? "id" : "en"}>{bahasa === "en" ? "ID" : "EN"}</button>
        </div>
      </header>

      <main id="isi" key={layar} className="utama">
        {layar === "upload" && <Unggah t={t} demo={demo} pilih={pilih} setPilih={setPilih} selesai={selesaiUnggah} gerak={gerak} />}
        {layar === "results" && <Hasil t={t} bahasa={bahasa} demo={demo} pilih={pilih} setPilih={setPilih} saringan={saringan} setSaringan={setSaringan} buka={bukaBukti} fokus={fokus} setFokus={setFokus} gerak={gerak} ekspor={ekspor} cariRef={cariRef} />}
        {layar === "evidence" && <Bukti t={t} bahasa={bahasa} pasangan={pasangan} indeks={Math.min(indeks, pasangan.perubahan.length - 1)} ke={keBukti} kembali={() => setLayar("results")} ulasan={ulasan} setUlasan={setUlasan} jumlah={pasangan.perubahan.length} />}
        {layar === "limits" && <Batas t={t} gerak={gerak} />}
      </main>

      <footer className="bawah"><span>{t.footer}</span><span className="tombol-info">{t.keys}</span></footer>
      <div className="toast" role="status" aria-live="polite">{toast}</div>
      <Palet buka={palet} tutup={() => setPalet(false)} perintah={perintah} judul={t.palette} petunjuk={t.paletteHint} />
    </div>
  );
}
