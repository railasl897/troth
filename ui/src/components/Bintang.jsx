import { useEffect, useRef } from "react";

// Slow starfield behind everything. Drawn once per frame, paused when the tab is hidden, off in calm mode.
export default function Bintang({ aktif }) {
  const kanvas = useRef(null);
  useEffect(() => {
    const c = kanvas.current;
    if (!c) return undefined;
    const g = c.getContext("2d");
    let w = 0;
    let h = 0;
    let id = 0;
    let px = 0;
    let py = 0;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const bintang = Array.from({ length: 110 }, (_, i) => ({
      x: Math.random(),
      y: Math.random(),
      r: 0.4 + Math.random() * 1.3,
      f: 0.4 + Math.random() * 1.6,
      p: Math.random() * 6.28,
      z: 0.2 + Math.random() * 0.8,
      emas: i % 9 === 0,
    }));
    const ukur = () => {
      w = window.innerWidth;
      h = window.innerHeight;
      c.width = w * dpr;
      c.height = h * dpr;
      c.style.width = `${w}px`;
      c.style.height = `${h}px`;
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    const gambar = (t) => {
      g.clearRect(0, 0, w, h);
      for (const b of bintang) {
        const kedip = aktif ? 0.55 + 0.45 * Math.sin(t / 1000 * b.f + b.p) : 0.7;
        g.globalAlpha = kedip * (b.emas ? 0.95 : 0.7);
        g.fillStyle = b.emas ? "#e6c874" : "#ece6f2";
        const x = b.x * w + px * b.z * 14;
        const y = b.y * h + py * b.z * 10;
        if (b.emas) {
          g.beginPath();
          g.moveTo(x, y - b.r * 3);
          g.lineTo(x + b.r * 0.8, y - b.r * 0.8);
          g.lineTo(x + b.r * 3, y);
          g.lineTo(x + b.r * 0.8, y + b.r * 0.8);
          g.lineTo(x, y + b.r * 3);
          g.lineTo(x - b.r * 0.8, y + b.r * 0.8);
          g.lineTo(x - b.r * 3, y);
          g.lineTo(x - b.r * 0.8, y - b.r * 0.8);
          g.closePath();
          g.fill();
        } else {
          g.beginPath();
          g.arc(x, y, b.r, 0, 6.283);
          g.fill();
        }
      }
      g.globalAlpha = 1;
    };
    const putar = (t) => {
      gambar(t);
      id = requestAnimationFrame(putar);
    };
    const gerak = (e) => {
      px = e.clientX / w - 0.5;
      py = e.clientY / h - 0.5;
    };
    const lihat = () => {
      cancelAnimationFrame(id);
      if (aktif && !document.hidden) id = requestAnimationFrame(putar);
    };
    ukur();
    gambar(0);
    if (aktif) {
      window.addEventListener("pointermove", gerak);
      document.addEventListener("visibilitychange", lihat);
      id = requestAnimationFrame(putar);
    }
    window.addEventListener("resize", ukur);
    return () => {
      cancelAnimationFrame(id);
      window.removeEventListener("pointermove", gerak);
      window.removeEventListener("resize", ukur);
      document.removeEventListener("visibilitychange", lihat);
    };
  }, [aktif]);
  return <canvas ref={kanvas} className="bintang" aria-hidden="true" />;
}
