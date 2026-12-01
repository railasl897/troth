import { useState } from "react";

const API = import.meta.env.VITE_API_URL;

export default function Unggah({ pasangan, terpilih, pilih, bandingkan, hidup }) {
  const [lama, setLama] = useState("");
  const [baru, setBaru] = useState("");
  const [bahasa, setBahasa] = useState("auto");
  const [galat, setGalat] = useState(null);
  const [sibuk, setSibuk] = useState(false);

  async function jalankan(e) {
    e.preventDefault();
    setGalat(null);
    setSibuk(true);
    try {
      const res = await fetch(`${API}/compare`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks_lama: lama, teks_baru: baru, bahasa }),
      });
      if (!res.ok) throw new Error(`The server answered ${res.status}.`);
      hidup(await res.json());
    } catch (err) {
      setGalat(`Could not compare: ${err.message}`);
    } finally {
      setSibuk(false);
    }
  }

  const siap = Boolean(API) && lama.trim() && baru.trim() && !sibuk;

  return (
    <section aria-labelledby="judul-unggah">
      <h2 id="judul-unggah">Compare two versions of a commitment</h2>
      <p className="lede">
        Troth lists what changed between an older and a newer text, quotes both sides word for word, and says whether each claim holds up.
      </p>

      <div className="upload-grid">
        <div className="panel">
          <h3>Try an example pair</h3>
          <div className="pairs">
            {pasangan.map((p) => (
              <button key={p.id} className="pair-card" aria-pressed={terpilih === p.id} onClick={() => pilih(p.id)}>
                <strong>{p.judul}</strong>
                <span>{p.perubahan.length} claims checked, {p.bahasa === "en" ? "English" : "Indonesian"} text</span>
              </button>
            ))}
          </div>
          <button className="btn" onClick={bandingkan}>Show the changes</button>
          <p className="note">The example runs the real comparer and evidence check on hand-made items.</p>
        </div>

        <form className="panel" onSubmit={jalankan}>
          <h3>Your own documents</h3>
          <label className="field">
            <span>Old version</span>
            <textarea className="doc" value={lama} onChange={(e) => setLama(e.target.value)} disabled={!API} placeholder="Paste the older text" />
          </label>
          <label className="field" style={{ marginTop: 12 }}>
            <span>New version</span>
            <textarea className="doc" value={baru} onChange={(e) => setBaru(e.target.value)} disabled={!API} placeholder="Paste the newer text" />
          </label>
          <div className="row">
            <label>
              Language{" "}
              <select value={bahasa} onChange={(e) => setBahasa(e.target.value)} disabled={!API}>
                <option value="auto">Detect</option>
                <option value="en">English</option>
                <option value="id">Indonesian</option>
              </select>
            </label>
            <button className="btn" type="submit" disabled={!siap}>{sibuk ? "Comparing" : "Compare"}</button>
          </div>
          {!API && <p className="note warn">Live comparison needs the Troth backend, which this build is not connected to. Use an example pair.</p>}
          {galat && <p className="note warn" role="alert">{galat}</p>}
        </form>
      </div>
    </section>
  );
}
