import { useState } from "react";
import { JENIS, STATUS, hitungJenis, ringkas, urutkan } from "../lib/logika.js";
import Lencana from "./Status.jsx";

function Baris({ p, i, buka, tangan }) {
  return (
    <li>
      <button className={`change s-${p.bukti.status}`} onClick={() => buka(i)} aria-label={`${JENIS[p.jenis]}: ${ringkas(p)}. ${STATUS[p.bukti.status]}. Open evidence.`}>
        <span className="kind">{JENIS[p.jenis]}</span>
        <span className="what">{ringkas(p)}{tangan && <span className="hand-made">hand-made example</span>}</span>
        <Lencana status={p.bukti.status} />
        <span className="excerpt">{p.kutipan_baru ?? p.kutipan_lama}</span>
      </button>
    </li>
  );
}

export default function Hasil({ pasangan, buka }) {
  const [filter, setFilter] = useState(null);
  const semua = pasangan.perubahan.map((p, i) => ({ ...p, i }));
  const diterima = semua.filter((p) => p.bukti.status !== "ditolak");
  const ditolak = semua.filter((p) => p.bukti.status === "ditolak");
  const jumlah = hitungJenis(semua);
  const tampil = urutkan(diterima).filter((p) => !filter || p.jenis === filter);
  const hitung = (s) => diterima.filter((p) => p.bukti.status === s).length;
  const tangan = new Set(pasangan.buatan_tangan);

  return (
    <section aria-labelledby="judul-hasil">
      <h2 id="judul-hasil">{pasangan.judul}</h2>
      <div className="summary">
        <p>
          {diterima.length} {diterima.length === 1 ? "change" : "changes"} reported, {hitung("terverifikasi")} verified
          {hitung("perlu_ditinjau") > 0 && `, ${hitung("perlu_ditinjau")} to review`}.
        </p>
      </div>

      <div className="filters" role="group" aria-label="Filter by type of change">
        <button className="chip" aria-pressed={filter === null} onClick={() => setFilter(null)}>
          All<b>{diterima.length}</b>
        </button>
        {Object.entries(jumlah).map(([jenis, n]) => (
          <button key={jenis} className="chip" aria-pressed={filter === jenis} onClick={() => setFilter(filter === jenis ? null : jenis)}>
            {JENIS[jenis]}<b>{n}</b>
          </button>
        ))}
      </div>

      {tampil.length === 0 ? (
        <p className="empty">No changes of this type. Pick another type or choose All.</p>
      ) : (
        <ul className="changes">
          {tampil.map((p) => (
            <Baris key={p.i} p={p} i={p.i} buka={buka} tangan={tangan.has(p.i)} />
          ))}
        </ul>
      )}

      {ditolak.length > 0 && (
        <details className="rejected">
          <summary>Rejected by the evidence check ({ditolak.length})</summary>
          <div className="inner">
            <p className="note">
              These claims were proposed but failed a check, so Troth does not report them as changes. They stay visible so you can see
              what the check caught.
            </p>
            <ul className="changes">
              {ditolak.map((p) => (
                <Baris key={p.i} p={p} i={p.i} buka={buka} tangan={tangan.has(p.i)} />
              ))}
            </ul>
          </div>
        </details>
      )}
    </section>
  );
}
