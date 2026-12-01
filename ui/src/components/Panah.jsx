import React from "react";

export function Panah({ lebar = 22 }) {
  return (
    <svg className="panah" width={lebar} height="12" viewBox="0 0 22 12" aria-hidden="true">
      <path d="M1 6h18M14 1.5L19.5 6 14 10.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

// ringkas() writes " → " between the two sides. Garamond has no arrow glyph, so draw it.
export function Ringkas({ teks }) {
  const bagian = teks.split(" → ");
  return (
    <span className="ringkas">
      {bagian.map((b, i) => (
        <React.Fragment key={i}>
          {i > 0 && <Panah />}
          <span>{b}</span>
        </React.Fragment>
      ))}
    </span>
  );
}
