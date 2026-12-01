import { JENIS, ringkas, diffKata } from "../lib/logika.js";
import Lencana, { Ikon } from "./Status.jsx";
import Kutipan from "./Kutipan.jsx";

function langkahBukti(p) {
  const b = p.bukti;
  const perlu = p.detail?.perlu_ditinjau;
  const kutipanOk = b.kutipan_ada;
  const hakim = !kutipanOk
    ? { ikon: "lewati", judul: "Support check skipped", isi: "A quote that is not in the document is not worth judging." }
    : b.dukungan === "mendukung"
    ? { ikon: "terverifikasi", judul: "The judge says the quotes support the claim", isi: null }
    : b.dukungan === "tidak_mendukung"
    ? { ikon: "ditolak", judul: "The judge says the quotes do not support the claim", isi: null }
    : { ikon: "perlu_ditinjau", judul: "The judge is not sure", isi: null };
  const aturan = !kutipanOk || b.dukungan === "tidak_mendukung"
    ? { ikon: "lewati", judul: "Rule check not needed", isi: "The claim already failed an earlier check." }
    : perlu
    ? { ikon: "perlu_ditinjau", judul: "The code rules could not decide", isi: perlu }
    : { ikon: "terverifikasi", judul: "The code rules agree", isi: "The values were read and compared by code, not by the model." };
  return [
    {
      ikon: kutipanOk ? "terverifikasi" : "ditolak",
      judul: kutipanOk ? "The quotes appear word for word in the documents" : "A quote does not appear word for word in the document",
      isi: "Checked by code after tidying spaces, line-end hyphens and curly quotes.",
    },
    hakim,
    aturan,
  ];
}

function Sorot({ teks, kutipan }) {
  const i = kutipan ? teks.indexOf(kutipan) : -1;
  if (i < 0) return <>{teks}</>;
  return (
    <>
      {teks.slice(0, i)}
      <mark>{kutipan}</mark>
      {teks.slice(i + kutipan.length)}
    </>
  );
}

const KALIMAT = {
  terverifikasi: "Verified",
  perlu_ditinjau: "Needs a human look",
  ditolak: "Rejected, not reported as a change",
};

export default function Bukti({ pasangan, indeks, buatanTangan }) {
  const p = pasangan?.perubahan?.[indeks];
  if (!p) return <p className="empty">Pick a change on the Results screen to see its evidence.</p>;
  const { lama, baru } = diffKata(p.kutipan_lama, p.kutipan_baru);
  const rantai = langkahBukti(p);
  return (
    <section aria-labelledby="judul-bukti">
      <div className="ev-head">
        <div>
          <h2 id="judul-bukti">{JENIS[p.jenis]}</h2>
          <p className="what">{ringkas(p)}</p>
        </div>
        <div>
          <Lencana status={p.bukti.status} />
          {buatanTangan && <span className="hand-made">hand-made example</span>}
        </div>
      </div>

      <div className="quotes">
        <Kutipan judul={`Old version (${pasangan.versi_lama})`} segmen={lama} kosong="Nothing in this version." kelasMark="old" />
        <Kutipan judul={`New version (${pasangan.versi_baru})`} segmen={baru} kosong="Nothing in this version." kelasMark="new" />
      </div>

      <div className="two">
        <div className="panel">
          <h3>How the claim was checked</h3>
          <ol className="chain reveal" key={`${pasangan.id}-${indeks}`}>
            {rantai.map((l, i) => (
              <li key={i}>
                <Ikon jenis={l.ikon} kelas={`dot ${l.ikon}`} />
                <div className="ttl">{l.judul}</div>
                {l.isi && <p className="why">{l.isi}</p>}
              </li>
            ))}
          </ol>
          <div className={`verdict ${p.bukti.status}`}>
            {KALIMAT[p.bukti.status]}
            <small>{p.bukti.alasan}</small>
          </div>
        </div>

        <div className="panel">
          <h3>How the code worked it out</h3>
          <ol className="steps">
            {p.langkah.map((l, i) => (
              <li key={i}>{l}</li>
            ))}
          </ol>
          <p className="note">The model only reads the quotes. Types, dates and numbers come from code.</p>
        </div>
      </div>

      <details className="source">
        <summary>Show the quotes in the full documents</summary>
        <div className="two">
          <div>
            <h3>Old version</h3>
            <p className="source-text"><Sorot teks={pasangan.teks_lama} kutipan={p.kutipan_lama} /></p>
          </div>
          <div>
            <h3>New version</h3>
            <p className="source-text"><Sorot teks={pasangan.teks_baru} kutipan={p.kutipan_baru} /></p>
          </div>
        </div>
      </details>
    </section>
  );
}
