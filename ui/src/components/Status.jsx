import { STATUS } from "../lib/logika.js";

// Each status has its own shape as well as its own colour, so it reads without colour.
export function Ikon({ jenis, kelas }) {
  const umum = { viewBox: "0 0 20 20", "aria-hidden": "true", className: kelas, fill: "none", stroke: "currentColor", strokeWidth: 1.8 };
  if (jenis === "terverifikasi")
    return (
      <svg {...umum}>
        <circle cx="10" cy="10" r="8.5" fill="currentColor" stroke="none" />
        <path d="M6 10.3l2.6 2.6L14 7.4" stroke="#fff" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    );
  if (jenis === "perlu_ditinjau")
    return (
      <svg {...umum}>
        <circle cx="10" cy="10" r="8.5" />
        <path d="M10 1.5a8.5 8.5 0 0 1 0 17z" fill="currentColor" stroke="none" />
      </svg>
    );
  if (jenis === "ditolak")
    return (
      <svg {...umum}>
        <circle cx="10" cy="10" r="8.5" />
        <path d="M6.8 6.8l6.4 6.4M13.2 6.8l-6.4 6.4" strokeLinecap="round" />
      </svg>
    );
  return (
    <svg {...umum}>
      <circle cx="10" cy="10" r="8.5" strokeDasharray="3 3" />
    </svg>
  );
}

export default function Lencana({ status }) {
  return (
    <span className={`badge ${status}`}>
      <Ikon jenis={status} />
      {STATUS[status]}
    </span>
  );
}
