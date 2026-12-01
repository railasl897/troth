import { useMemo, useState } from "react";
import demo from "../../data/demo/demo.json";
import Unggah from "./components/Unggah.jsx";
import Hasil from "./components/Hasil.jsx";
import Bukti from "./components/Bukti.jsx";
import Batas from "./components/Batas.jsx";

const TAB = [
  ["unggah", "Upload"],
  ["hasil", "Results"],
  ["bukti", "Evidence"],
  ["batas", "Limits and ethics"],
];

export default function App() {
  const [tab, setTab] = useState("unggah");
  const [idPasangan, setIdPasangan] = useState(demo.pasangan[0].id);
  const [indeks, setIndeks] = useState(0);
  const [hidup, setHidup] = useState(null);

  const daftar = useMemo(() => (hidup ? [hidup, ...demo.pasangan] : demo.pasangan), [hidup]);
  const pasangan = daftar.find((p) => p.id === idPasangan) ?? daftar[0];

  const pilih = (id) => {
    setIdPasangan(id);
    setIndeks(0);
  };
  const terima = (data) => {
    setHidup({ buatan_tangan: [], ...data, id: "live" });
    setIdPasangan("live");
    setIndeks(0);
    setTab("hasil");
  };
  const buka = (i) => {
    setIndeks(i);
    setTab("bukti");
  };

  return (
    <div className="app">
      <header className="top">
        <h1 className="wordmark">Troth</h1>
        <p className="tagline">What changed between two versions of a commitment, with the exact words to prove it.</p>
      </header>
      <nav className="tabs" role="tablist" aria-label="Screens">
        {TAB.map(([k, nama]) => (
          <button key={k} role="tab" className="tab" aria-selected={tab === k} onClick={() => setTab(k)}>
            {nama}
          </button>
        ))}
      </nav>
      <main>
        {tab === "unggah" && <Unggah pasangan={daftar} terpilih={pasangan.id} pilih={pilih} bandingkan={() => setTab("hasil")} hidup={terima} />}
        {tab === "hasil" && <Hasil pasangan={pasangan} buka={buka} />}
        {tab === "bukti" && <Bukti pasangan={pasangan} indeks={indeks} buatanTangan={pasangan.buatan_tangan.includes(indeks)} />}
        {tab === "batas" && <Batas />}
      </main>
    </div>
  );
}
