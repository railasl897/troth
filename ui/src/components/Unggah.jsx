import { useEffect, useRef, useState } from "react";
import Tilt from "./Tilt.jsx";

const JEDA = 520;

export default function Unggah({ t, demo, pilih, setPilih, selesai, gerak }) {
  const [tahap, setTahap] = useState(-1); // -1 idle, 0..4 running, 5 done
  const [fokus, setFokus] = useState(null);
  const [berkas, setBerkas] = useState([]);
  const [seret, setSeret] = useState(false);
  const timer = useRef(0);
  const jalan = tahap >= 0 && tahap < 5;

  useEffect(() => () => clearTimeout(timer.current), []);

  const mulai = () => {
    if (jalan) return;
    if (!gerak) { selesai(pilih); return; }
    setTahap(0);
    let n = 0;
    const lanjut = () => {
      n += 1;
      setTahap(n);
      if (n < 5) timer.current = setTimeout(lanjut, JEDA);
      else timer.current = setTimeout(() => { selesai(pilih); setTahap(-1); }, 420);
    };
    timer.current = setTimeout(lanjut, JEDA);
  };

  const terima = (daftar) => setBerkas(Array.from(daftar).slice(0, 2).map((f) => f.name));
  const catatan = fokus ?? (tahap >= 0 && tahap < 5 ? tahap : null);

  return (
    <section className="layar" aria-labelledby="up-judul">
      <header className="kepala">
        <h1 id="up-judul">{t.upTitle}</h1>
        <p>{t.upLead}</p>
      </header>

      <div className="up-grid">
        <div className="up-kiri">
          <h2 className="kecil">{t.upPick}</h2>
          <div className="pasang" role="radiogroup" aria-label={t.upPick}>
            {demo.pasangan.map((p) => {
              const n = p.perubahan.length;
              const aktif = p.id === pilih;
              return (
                <Tilt key={p.id} aktif={gerak} maks={6} className={`kartu-pasang ${aktif ? "pilih" : ""}`}>
                  <button type="button" role="radio" aria-checked={aktif} onClick={() => setPilih(p.id)} disabled={jalan}>
                    <span className="z1 judul-p">{p.judul}</span>
                    <span className="z1 ver">
                      <b>{p.versi_lama}</b>
                      <svg width="22" height="10" viewBox="0 0 22 10" aria-hidden="true"><path d="M1 5h18M15 1.5L19.5 5 15 8.5" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" /></svg>
                      <b>{p.versi_baru}</b>
                    </span>
                    <span className="z2 hitung">{n}</span>
                  </button>
                </Tilt>
              );
            })}
          </div>
        </div>

        <div className="up-kanan">
          <div
            className={`taruh ${seret ? "seret" : ""}`}
            onDragOver={(e) => { e.preventDefault(); setSeret(true); }}
            onDragLeave={() => setSeret(false)}
            onDrop={(e) => { e.preventDefault(); setSeret(false); terima(e.dataTransfer.files); }}
          >
            <label>
              <span className="taruh-judul">{t.upDrop}</span>
              <input type="file" multiple accept=".txt,.md,text/plain" onChange={(e) => terima(e.target.files)} />
            </label>
            <div className="taruh-dua">
              <span>{t.up.old}{berkas[0] ? `: ${berkas[0]}` : ""}</span>
              <span>{t.up.new}{berkas[1] ? `: ${berkas[1]}` : ""}</span>
            </div>
            <p className="catatan">{berkas.length ? t.upLoaded(berkas.length) : t.upDropNote}</p>
          </div>
        </div>
      </div>

      <div className="rasi" aria-label="pipeline">
        <ol className="tahap-daftar">
          {t.stages.map((s, i) => {
            const status = tahap > i ? "selesai" : tahap === i ? "kini" : "";
            return (
              <li key={s.k} className={status}>
                <button type="button" onMouseEnter={() => setFokus(i)} onMouseLeave={() => setFokus(null)} onFocus={() => setFokus(i)} onBlur={() => setFokus(null)} aria-describedby="tahap-catatan">
                  <span className="bola"><i /></span>
                  <span className="nama">{s.name}</span>
                  <span className={`siapa ${t.stageWho[s.k].includes("model") ? "llm" : "kode"}`}>{t.stageWho[s.k]}</span>
                </button>
              </li>
            );
          })}
        </ol>
        <p id="tahap-catatan" className="tahap-catatan" aria-live="polite">{catatan != null ? t.stages[catatan].note : " "}</p>
      </div>

      <div className="aksi">
        <button type="button" className="tombol emas" onClick={mulai} disabled={jalan}>
          {jalan ? `${t.upRunning}…` : t.upRun}
        </button>
      </div>
    </section>
  );
}
