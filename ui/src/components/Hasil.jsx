import { useEffect, useMemo, useRef } from "react";
import Seal from "./Seal.jsx";
import Tilt from "./Tilt.jsx";
import { Ringkas } from "./Panah.jsx";
import { useCountUp } from "../hooks.js";
import { diffKata, ringkas, saring, statistik, urutkan, STATUS_URUT } from "../lib/logika.js";
import { JENIS_L } from "../i18n.js";

function Bagian({ segmen, kelas }) {
  return segmen.map((s, i) => (s.beda ? <mark key={i} className={kelas}>{s.teks}</mark> : <span key={i}>{s.teks}</span>));
}

function Angka({ nilai, gerak }) {
  return <>{useCountUp(nilai, gerak)}</>;
}

export default function Hasil({ t, bahasa, demo, pilih, setPilih, saringan, setSaringan, buka, fokus, setFokus, gerak, ekspor, cariRef }) {
  const pasangan = demo.pasangan.find((p) => p.id === pilih) ?? demo.pasangan[0];
  const stat = useMemo(() => statistik(pasangan.perubahan), [pasangan]);
  const jenisAda = useMemo(() => [...new Set(pasangan.perubahan.map((p) => p.jenis))], [pasangan]);
  const bersih = saringan.status || saringan.jenis || saringan.cari;

  const daftar = useMemo(() => {
    let isi = saring(pasangan.perubahan, saringan);
    if (!saringan.ditolak && saringan.status !== "ditolak") isi = isi.filter((p) => p.bukti.status !== "ditolak");
    return urutkan(isi);
  }, [pasangan, saringan]);

  const refKartu = useRef([]);
  useEffect(() => { refKartu.current[fokus]?.focus({ preventScroll: false }); }, [fokus]);
  useEffect(() => { if (fokus >= daftar.length) setFokus(0); }, [daftar.length, fokus, setFokus]);

  const set = (k, v) => setSaringan({ ...saringan, [k]: v });
  const nomorAsli = (p) => pasangan.perubahan.indexOf(p);

  return (
    <section className="layar" aria-labelledby="hs-judul">
      <header className="kepala lebar">
        <div>
          <h1 id="hs-judul">{t.resTitle}</h1>
          <p>{t.resLead(pasangan.versi_lama, pasangan.versi_baru)}</p>
        </div>
        <div className="aksi-kepala">
          <div className="seg" role="group" aria-label="pair">
            {demo.pasangan.map((p) => (
              <button key={p.id} type="button" aria-pressed={p.id === pasangan.id} onClick={() => { setPilih(p.id); setFokus(0); }}>{p.id}</button>
            ))}
          </div>
          <button type="button" className="tombol garis" onClick={ekspor}>{t.export}</button>
        </div>
      </header>

      <h2 className="judul-pasang">{pasangan.judul}</h2>

      <div className="stat-baris">
        {["terverifikasi", "perlu_ditinjau", "ditolak", "total"].map((k) => {
          const klik = k !== "total";
          const aktif = saringan.status === k;
          const isi = (
            <>
              <span className="z2 nomor"><Angka nilai={stat[k]} gerak={gerak} /></span>
              <span className="z1 label">{t.stat[k]}</span>
              {klik && <span className="z1 seal-sudut"><Seal status={k} size={34} /></span>}
            </>
          );
          return (
            <Tilt key={k} aktif={gerak} maks={9} className={`stat ${k} ${aktif ? "aktif" : ""}`}>
              {klik ? <button type="button" aria-pressed={aktif} onClick={() => set("status", aktif ? null : k)}>{isi}</button> : <div className="stat-isi">{isi}</div>}
            </Tilt>
          );
        })}
      </div>

      <div className="alat">
        <label className="cari">
          <span className="sr">{t.search}</span>
          <input ref={cariRef} type="search" value={saringan.cari} onChange={(e) => set("cari", e.target.value)} placeholder={t.search} />
        </label>
        <div className="chip-baris" role="group" aria-label={t.allTypes}>
          <button type="button" className="chip" aria-pressed={!saringan.jenis} onClick={() => set("jenis", null)}>{t.allTypes}</button>
          {jenisAda.map((j) => (
            <button key={j} type="button" className="chip" aria-pressed={saringan.jenis === j} onClick={() => set("jenis", saringan.jenis === j ? null : j)}>{JENIS_L[bahasa][j]}</button>
          ))}
        </div>
        <label className="sakel">
          <input type="checkbox" checked={!!saringan.ditolak} onChange={(e) => set("ditolak", e.target.checked)} />
          <span>{t.showRejected}</span>
        </label>
      </div>

      {daftar.length === 0 ? (
        <div className="kosong">
          <p>{t.noMatch}</p>
          {bersih && <button type="button" className="tombol garis" onClick={() => setSaringan({ status: null, jenis: null, cari: "", ditolak: false })}>{t.clear}</button>}
        </div>
      ) : (
        <ol className="kartu-daftar">
          {daftar.map((p, i) => {
            const d = diffKata(p.kutipan_lama, p.kutipan_baru);
            const ringk = ringkas(p, bahasa);
            return (
              <li key={`${pasangan.id}-${nomorAsli(p)}`} style={{ "--urut": i }}>
                <Tilt as="article" aktif={gerak} maks={4} className={`kartu ${p.bukti.status}`}>
                  <button
                    type="button"
                    className="kartu-tombol"
                    ref={(el) => (refKartu.current[i] = el)}
                    tabIndex={i === fokus ? 0 : -1}
                    onFocus={() => setFokus(i)}
                    onClick={() => buka(nomorAsli(p))}
                    aria-label={`${JENIS_L[bahasa][p.jenis]}: ${ringk}. ${t.stat[p.bukti.status]}. ${t.open}`}
                  >
                    <span className="z2 kartu-kepala">
                      <Seal status={p.bukti.status} size={42} label={t.stat[p.bukti.status]} />
                      <span className="kartu-jenis">{JENIS_L[bahasa][p.jenis]}</span>
                      <span className="kartu-ringkas"><Ringkas teks={ringk} /></span>
                    </span>
                    <span className="z1 kutipan-dua">
                      {d.lama.length > 0 && <q className="lama"><small>{t.old}</small><span className="garamond"><Bagian segmen={d.lama} kelas="m-lama" /></span></q>}
                      {d.baru.length > 0 && <q className="baru"><small>{t.new}</small><span className="garamond"><Bagian segmen={d.baru} kelas="m-baru" /></span></q>}
                    </span>
                    <span className="z1 buka">{t.open}</span>
                  </button>
                </Tilt>
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}
