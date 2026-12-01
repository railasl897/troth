import { useRef, useEffect } from "react";

// Pointer driven tilt. Layers inside can use .z1 / .z2 to sit above the card surface.
export default function Tilt({ children, aktif = true, maks = 7, className = "", as: Tag = "div", ...sisa }) {
  const ref = useRef(null);
  const bingkai = useRef(0);
  useEffect(() => {
    const el = ref.current;
    if (!el || !aktif) return undefined;
    if (window.matchMedia("(pointer: coarse)").matches) return undefined;
    const gerak = (e) => {
      cancelAnimationFrame(bingkai.current);
      bingkai.current = requestAnimationFrame(() => {
        const r = el.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width;
        const y = (e.clientY - r.top) / r.height;
        el.style.setProperty("--ry", `${((x - 0.5) * 2 * maks).toFixed(2)}deg`);
        el.style.setProperty("--rx", `${((0.5 - y) * 2 * maks).toFixed(2)}deg`);
        el.style.setProperty("--mx", `${(x * 100).toFixed(1)}%`);
        el.style.setProperty("--my", `${(y * 100).toFixed(1)}%`);
      });
    };
    const pergi = () => {
      cancelAnimationFrame(bingkai.current);
      el.style.setProperty("--ry", "0deg");
      el.style.setProperty("--rx", "0deg");
    };
    el.addEventListener("pointermove", gerak);
    el.addEventListener("pointerleave", pergi);
    return () => {
      cancelAnimationFrame(bingkai.current);
      el.removeEventListener("pointermove", gerak);
      el.removeEventListener("pointerleave", pergi);
    };
  }, [aktif, maks]);
  return (
    <Tag ref={ref} className={`tilt ${aktif ? "tilt-on" : ""} ${className}`} {...sisa}>
      {children}
    </Tag>
  );
}
