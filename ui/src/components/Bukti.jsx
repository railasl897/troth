import { useEffect, useRef, useState } from "react";
import Seal from "./Seal.jsx";
import { Ringkas } from "./Panah.jsx";
import { bagiTeks, diffKata, gulirDalam, kekuatan, namaSatuan, ringkas, selisihNilai, tahunDari } from "../lib/logika.js";
import { ARAH_L, JENIS_L } from "../i18n.js";

function Tanda({ segmen, kelas }) {
  return segmen.map((s, i) => (s.beda ? <mark key={i} className={kelas}>{s.teks}</mark> : <span key={i}>{s.teks}</span>));
}

// Two quotes stacked, the newer one revealed by a draggable edge.
function Geser({ p, t }) {
  const [x, setX] = useState(100);
  const d = diffKata(p.kutipan_lama, p.kutipan_baru);
  const ada = p.kutipan_lama != null && p.kutipan_baru != null;
  if (!ada) {
    const satu = p.kutipan_lama != null ? d.lama : d.baru;
    return (
      <figure className="geser tunggal">
        <blockquote className="garamond"><Tanda segmen={satu} kelas={p.kutipan_lama != null ? "m-lama" : "m-baru"} /></blockquote>
        <figcaption>{t.evOnly[p.jenis] ?? ""}</figcaption>
      </figure>
    );
  }
  return (
    <figure className="geser" style={{ "--x": `${x}%` }}>
      <div className="geser-tumpuk">
        <blockquote className="garamond lama" aria-label={t.old}><small>{t.old}</small><Tanda segmen={d.lama} kelas="m-lama" /></blockquote>
        <blockquote className="garamond baru" aria-label={t.new}><small>{t.new}</small><Tanda segmen={d.baru} kelas="m-baru" /></blockquote>
        <span className="geser-garis" aria-hidden="true"><i /></span>
      </div>
      <input type="range" min="0" max="100" value={x} onChange={(e) => setX(Number(e.target.value))} aria-label={t.evWipe} />
      <figcaption>{t.evWipe}</figcaption>
    </figure>
  );
}

function VisualNilai({ p, t, bahasa }) {
  const s = selisihNilai(p.detail);
  if (!s) return null;
  const maks = Math.max(Math.abs(p.detail.dari), Math.abs(p.detail.ke), 1);
  const lebar = (v) => `${(Math.abs(v) / maks) * 100}%`;
  return (
    <div className="viz nilai">
      <div className="batang"><span>{t.old}</span><div><i className="lama" style={{ "--w": lebar(p.detail.dari) }} /></div><b>{p.detail.dari}</b></div>
      <div className="batang"><span>{t.new}</span><div><i className="baru" style={{ "--w": lebar(p.detail.ke) }} /></div><b>{p.detail.ke}</b></div>
      <p className="selisih">
        <span className={`chip-s ${s.arah}`}>{s.delta > 0 ? "+" : ""}{s.delta} {namaSatuan(p.detail.satuan, bahasa)}</span>
        {s.persen != null && <span className={`chip-s ${s.arah}`}>{s.persen > 0 ? "+" : ""}{s.persen}%</span>}
        <span className="arah">{ARAH_L[bahasa][s.arah]}</span>
      </p>
    </div>
  );
}

function VisualTenggat({ p, t }) {
  const a = tahunDari(p.detail.dari);
  const b = tahunDari(p.detail.ke);
  if (a == null || b == null) return null;
  const lo = Math.min(a, b) - 1;
  const hi = Math.max(a, b) + 1;
  const pos = (y) => `${((y - lo) / (hi - lo)) * 100}%`;
  const tahun = [];
  for (let y = Math.ceil(lo); y <= hi; y += hi - lo > 8 ? 2 : 1) tahun.push(y);
  return (
    <div className="viz garis-waktu">
      <div className="sumbu">
        <span className="rentang" style={{ left: pos(Math.min(a, b)), width: `${(Math.abs(b - a) / (hi - lo)) * 100}%` }} />
        {tahun.map((y) => (<em key={y} style={{ left: pos(y) }}>{y}</em>))}
        <b className="tanda lama" style={{ left: pos(a) }}><i />{t.old} {a}</b>
        <b className="tanda baru" style={{ left: pos(b) }}><i />{t.new} {b}</b>
      </div>
    </div>
  );
}

function VisualKewajiban({ p, t }) {
  const a = kekuatan(p.detail.dari);
  const b = kekuatan(p.detail.ke);
  if (a == null || b == null) return null;
  return (
    <div className="viz skala" aria-label={t.scaleLabel}>
      <p className="skala-judul">{t.scaleLabel}</p>
      <div className="skala-garis">
        {[0, 1, 2].map((n) => (
          <span key={n} className="langkah"><i />{t.scale[n]}</span>
        ))}
        <b className="penanda lama" style={{ "--n": a }}>{t.old}</b>
        <b className="penanda baru" style={{ "--n": b }}>{t.new}</b>
      </div>
    </div>
  );
}

function Visual({ p, t, bahasa }) {
  if (p.jenis === "nilai_berubah") return <VisualNilai p={p} t={t} bahasa={bahasa} />;
  if (p.jenis === "tenggat_bergeser") return <VisualTenggat p={p} t={t} />;
  if (p.jenis === "kewajiban_berubah") return <VisualKewajiban p={p} t={t} />;
  return null;
}

function Konteks({ pasangan, p, t }) {
  const [sisi, setSisi] = useState(p.kutipan_baru != null ? "baru" : "lama");
  const teks = sisi === "baru" ? pasangan.teks_baru : pasangan.teks_lama;
  const kutipan = sisi === "baru" ? p.kutipan_baru : p.kutipan_lama;
  const penanda = useRef(null);
  const kotak = useRef(null);
  useEffect(() => { setSisi(p.kutipan_baru != null ? "baru" : "lama"); }, [p]);
  useEffect(() => { gulirDalam(kotak.current, penanda.current); }, [sisi, p]);
  return (
    <div className="konteks">
      <h2 className="kecil">{t.evContext}</h2>
      <div className="seg" role="tablist">
        <button type="button" role="tab" aria-selected={sisi === "lama"} onClick={() => setSisi("lama")} disabled={p.kutipan_lama == null}>{t.evCtxOld}</button>
        <button type="button" role="tab" aria-selected={sisi === "baru"} onClick={() => setSisi("baru")} disabled={p.kutipan_baru == null}>{t.evCtxNew}</button>
      </div>
      <div className="kertas garamond" role="tabpanel" tabIndex={0} ref={kotak}>
        {bagiTeks(teks, kutipan).map((s, i) => (s.sorot ? <mark key={i} ref={penanda} className={sisi === "baru" ? "m-baru sorot" : "m-lama sorot"}>{s.teks}</mark> : <span key={i}>{s.teks}</span>))}
      </div>
    </div>
  );
}

export default function Bukti({ t, bahasa, pasangan, indeks, ke, kembali, ulasan, setUlasan, jumlah }) {
  const p = pasangan.perubahan[indeks];
  const kunci = `${pasangan.id}:${indeks}`;
  const tanda = ulasan[kunci];
  const ringk = ringkas(p, bahasa);
  return (
    <section className="layar" aria-labelledby="bk-judul">
      <nav className="bk-nav">
        <button type="button" className="tombol garis" onClick={kembali}>{t.evBack}</button>
        <span className="posisi">{t.evOf(indeks + 1, jumlah)}</span>
        <span className="pasang-nav">
          <button type="button" className="tombol garis" onClick={() => ke(indeks - 1)} disabled={indeks === 0}>{t.evPrev}</button>
          <button type="button" className="tombol garis" onClick={() => ke(indeks + 1)} disabled={indeks === jumlah - 1}>{t.evNext}</button>
        </span>
      </nav>

      <header className="bk-kepala">
        <Seal status={p.bukti.status} size={64} label={t.stat[p.bukti.status]} />
        <div>
          <h1 id="bk-judul">{JENIS_L[bahasa][p.jenis]}</h1>
          <p className="besar"><Ringkas teks={ringk} /></p>
          <p className="status-kata">{t.stat[p.bukti.status]}</p>
        </div>
      </header>

      <div className="bk-grid">
        <div className="bk-kiri">
          <Geser key={kunci} p={p} t={t} />
          <Visual p={p} t={t} bahasa={bahasa} />
        </div>
        <div className="bk-kanan">
          <div className="blok">
            <h2 className="kecil">{t.evWhy}</h2>
            <p>{p.bukti.alasan}</p>
          </div>
          {p.langkah?.length > 0 && (
            <div className="blok">
              <h2 className="kecil">{t.evSteps}</h2>
              <ol className="rantai">
                {p.langkah.map((l, i) => (<li key={i} style={{ "--urut": i }}>{l}</li>))}
              </ol>
            </div>
          )}
          <div className="blok tinjau">
            <h2 className="kecil">{t.evReview}</h2>
            {tanda ? (
              <p className="tanda-ulasan">{tanda === "benar" ? t.evMarkedRight : t.evMarkedWrong} <button type="button" className="tautan" onClick={() => setUlasan({ ...ulasan, [kunci]: undefined })}>{t.evClear}</button></p>
            ) : (
              <div className="dua-tombol">
                <button type="button" className="tombol zamrud" onClick={() => setUlasan({ ...ulasan, [kunci]: "benar" })}>{t.evRight}</button>
                <button type="button" className="tombol rubi" onClick={() => setUlasan({ ...ulasan, [kunci]: "salah" })}>{t.evWrong}</button>
              </div>
            )}
          </div>
        </div>
      </div>

      <Konteks pasangan={pasangan} p={p} t={t} />
    </section>
  );
}
