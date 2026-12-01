import Tilt from "./Tilt.jsx";

export default function Batas({ t, gerak }) {
  return (
    <section className="layar" aria-labelledby="bt-judul">
      <header className="kepala">
        <h1 id="bt-judul">{t.limTitle}</h1>
        <p>{t.limLead}</p>
      </header>
      <div className="jalur">
        {t.lanes.map((l) => (
          <Tilt key={l.who} aktif={gerak} maks={6} className={`jalur-kartu ${l.tone}`}>
            <h2 className="z2">{l.who}</h2>
            <ul className="z1">
              {l.items.map((x) => (<li key={x}>{x}</li>))}
            </ul>
          </Tilt>
        ))}
      </div>
      <div className="batas-daftar">
        <h2 className="kecil">{t.limsHead}</h2>
        <ul>{t.lims.map((x) => (<li key={x}>{x}</li>))}</ul>
      </div>
    </section>
  );
}
