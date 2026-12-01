import { STATUS } from "../lib/logika.js";

const WARNA = { terverifikasi: "#2f9a73", perlu_ditinjau: "#9a78cf", ditolak: "#c94563" };

// A wax seal. The mark inside (check, crescent moon, cracked cross) carries the meaning, colour only helps.
export default function Seal({ status, size = 44, label }) {
  const warna = WARNA[status] ?? "#999";
  const teks = label ?? STATUS[status];
  return (
    <svg className="seal" width={size} height={size} viewBox="0 0 48 48" role="img" aria-label={teks}>
      <title>{teks}</title>
      <defs>
        <radialGradient id={`wax-${status}`} cx="35%" cy="30%" r="80%">
          <stop offset="0" stopColor="#fff" stopOpacity=".38" />
          <stop offset=".45" stopColor={warna} />
          <stop offset="1" stopColor="#000" stopOpacity=".35" />
        </radialGradient>
      </defs>
      <path
        d="M24 2.5c3 0 4.4 2.6 7 3.4s5.6-.6 7.4 1.8-.2 5 .9 7.5 4.3 3.4 4.3 6.4-3 3.8-4.2 6.3.4 5.6-1.6 7.5-4.8.6-7.2 1.8-3.2 4.6-6.6 4.6-4.2-3.3-6.6-4.6-5.2.2-7.2-1.8.7-4.9-.5-7.4-4.3-3.3-4.3-6.3 3.2-3.9 4.3-6.4-.9-5.5.9-7.5 4.7.1 7.4-.7S21 2.5 24 2.5z"
        fill={`url(#wax-${status})`}
      />
      <circle cx="24" cy="24" r="13" fill="none" stroke="#fff" strokeOpacity=".28" strokeWidth="1.2" />
      {status === "terverifikasi" && <path d="M16.5 24.5l5.2 5.2 10-11" fill="none" stroke="#f6efe0" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />}
      {status === "perlu_ditinjau" && <path d="M29.5 14.5a10 10 0 1 0 4 15.5 8.2 8.2 0 0 1-4-15.5z" fill="#f6efe0" />}
      {status === "ditolak" && (
        <g fill="none" stroke="#f6efe0" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
          <path d="M17 17l6 6-2 3 5 5" />
          <path d="M31 17l-5 5" />
          <path d="M17 31l4-4" />
        </g>
      )}
    </svg>
  );
}
