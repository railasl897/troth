import { useEffect, useState } from "react";

// Counts from 0 up to `target`. With motion off it returns the target at once.
export function useCountUp(target, aktif, ms = 900) {
  const [nilai, setNilai] = useState(aktif ? 0 : target);
  useEffect(() => {
    if (!aktif) { setNilai(target); return undefined; }
    let id = 0;
    const mulai = performance.now();
    const langkah = (t) => {
      const p = Math.min((t - mulai) / ms, 1);
      setNilai(Math.round(target * (1 - Math.pow(1 - p, 3))));
      if (p < 1) id = requestAnimationFrame(langkah);
    };
    id = requestAnimationFrame(langkah);
    return () => cancelAnimationFrame(id);
  }, [target, aktif, ms]);
  return nilai;
}
