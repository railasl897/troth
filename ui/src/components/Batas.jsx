export default function Batas() {
  return (
    <section aria-labelledby="judul-batas">
      <h2 id="judul-batas">Limits and ethics</h2>
      <p className="lede">What Troth does, what it leaves to you, and where it can be wrong.</p>
      <div className="limits">
        <div className="panel">
          <h3>What Troth does not do</h3>
          <ul>
            <li>It does not judge whether a commitment is good, fair or likely to be kept.</li>
            <li>It does not give legal, financial or policy advice.</li>
            <li>It does not guess what an author meant. When wording is unclear, the change is marked Needs review.</li>
          </ul>
        </div>
        <div className="panel">
          <h3>Who decides what</h3>
          <ul>
            <li>The model reads the text and proposes items. It never decides the type of change.</li>
            <li>Code reads numbers and dates, compares them, and picks the type of change.</li>
            <li>Every change carries quotes that code found word for word in the documents. If a quote is missing, the claim is rejected.</li>
          </ul>
        </div>
        <div className="panel">
          <h3>Where it can be wrong</h3>
          <ul>
            <li>It may miss a change when two items are paired wrongly. Read Removed and Added items with that in mind.</li>
            <li>The support check is a model judgement. Verified means the checks agree, not that the claim is certain.</li>
            <li>This build reads plain text in English and Indonesian only. Tables and scans are not read.</li>
          </ul>
        </div>
        <div className="panel">
          <h3>About the example data</h3>
          <ul>
            <li>The Indonesia pair uses short public NDC texts. The city pledge is synthetic and not a real document.</li>
            <li>Items in the examples were written by hand. The comparer and the evidence check are the real code.</li>
            <li>One rejected claim is a hand-made example, marked as such, to show what the evidence check catches.</li>
          </ul>
        </div>
      </div>
    </section>
  );
}
