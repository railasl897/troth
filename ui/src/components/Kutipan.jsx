// A quote with the words that differ from the other version marked.
export default function Kutipan({ judul, segmen, kosong, kelasMark }) {
  const ada = segmen && segmen.length > 0;
  return (
    <figure className={`quote${ada ? "" : " missing"}`} style={{ margin: 0 }}>
      <h3>{judul}</h3>
      <blockquote>
        {ada
          ? segmen.map((s, i) => {
              if (!s.beda) return <span key={i}>{s.teks}</span>;
              const isi = s.teks.trimEnd();
              return (
                <span key={i}>
                  <mark className={kelasMark}>{isi}</mark>
                  {s.teks.slice(isi.length)}
                </span>
              );
            })
          : kosong}
      </blockquote>
    </figure>
  );
}
