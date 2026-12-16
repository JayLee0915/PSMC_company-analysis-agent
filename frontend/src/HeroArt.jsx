// Original decorative illustration: a chip on a circuit board with moving signals.
const TRACES = [
  "M160 70V34H96L72 10", "M200 70V22h52l18-12", "M240 70V44h66l22-22",
  "M160 170v36H98l-24 24", "M200 170v52h54", "M240 170v30h58l26 26",
  "M130 100H74L46 72H8", "M130 140H62l-24 28H8",
  "M270 100h46l30-30h46", "M270 140h66l22 22h34",
];

export default function HeroArt() {
  return (
    <svg className="hero-art" viewBox="0 0 400 240" aria-hidden="true">
      {TRACES.map((d, i) => (
        <g key={d}>
          <path d={d} className="trace" />
          <path d={d} className="signal" pathLength="100" style={{ animationDelay: `${i * 0.37}s` }} />
        </g>
      ))}
      <g className="chip">
        <rect x="130" y="70" width="140" height="100" rx="14" className="chip-body" />
        <rect x="146" y="86" width="108" height="68" rx="8" className="chip-core" />
        <text x="200" y="118" textAnchor="middle" className="chip-title">MSI</text>
        <text x="200" y="140" textAnchor="middle" className="chip-sub">2377</text>
      </g>
    </svg>
  );
}
