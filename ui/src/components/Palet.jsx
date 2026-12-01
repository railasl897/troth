import { useEffect, useMemo, useRef, useState } from "react";

// Ctrl+K palette: jump to a screen or a pair. Fully keyboard driven.
export default function Palet({ buka, tutup, perintah, judul, petunjuk }) {
  const [q, setQ] = useState("");
  const [i, setI] = useState(0);
  const input = useRef(null);
  const daftar = useMemo(() => perintah.filter((p) => p.nama.toLowerCase().includes(q.trim().toLowerCase())), [perintah, q]);
  useEffect(() => {
    if (buka) {
      setQ("");
      setI(0);
      setTimeout(() => input.current?.focus(), 0);
    }
  }, [buka]);
  useEffect(() => setI(0), [q]);
  if (!buka) return null;
  const tekan = (e) => {
    if (e.key === "Escape") tutup();
    else if (e.key === "ArrowDown") { e.preventDefault(); setI((x) => Math.min(x + 1, daftar.length - 1)); }
    else if (e.key === "ArrowUp") { e.preventDefault(); setI((x) => Math.max(x - 1, 0)); }
    else if (e.key === "Enter" && daftar[i]) { daftar[i].jalan(); tutup(); }
  };
  return (
    <div className="palet-latar" onMouseDown={tutup}>
      <div className="palet" role="dialog" aria-modal="true" aria-label={judul} onMouseDown={(e) => e.stopPropagation()} onKeyDown={tekan}>
        <input ref={input} value={q} onChange={(e) => setQ(e.target.value)} placeholder={petunjuk} aria-label={judul} role="combobox" aria-expanded="true" aria-controls="palet-daftar" />
        <ul id="palet-daftar" role="listbox">
          {daftar.map((p, n) => (
            <li key={p.nama} role="option" aria-selected={n === i} className={n === i ? "on" : ""} onMouseEnter={() => setI(n)} onClick={() => { p.jalan(); tutup(); }}>
              <span>{p.nama}</span>
              <em>{p.grup}</em>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
