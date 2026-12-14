import { useEffect, useState } from "react";
import { tr } from "../i18n.jsx";

// Loads one JSON file from public/data. Returns { data, error, loading }.
export function useJson(file) {
  const [state, setState] = useState({ data: null, error: "", loading: true });
  useEffect(() => {
    let alive = true;
    fetch(`${import.meta.env.BASE_URL}data/${file}`)
      .then((r) => {
        if (!r.ok) throw new Error(`${file}: HTTP ${r.status}`);
        return r.json();
      })
      .then((data) => alive && setState({ data, error: "", loading: false }))
      .catch((e) => alive && setState({ data: null, error: e.message, loading: false }));
    return () => {
      alive = false;
    };
  }, [file]);
  return state;
}

export function LoadGate({ state, children }) {
  if (state.loading) return <p className="pg-note">{tr("資料載入中", "Loading data")}…</p>;
  if (state.error || !state.data)
    return (
      <div className="empty-state">
        <h4>{tr("資料讀取失敗", "Could not load this data")}</h4>
        <p>{state.error}</p>
      </div>
    );
  return children(state.data);
}

// Collapses long text blocks behind a "More / Less" toggle button without altering content.
export function ReadMore({ text, maxChars = 260, className = "" }) {
  const [expanded, setExpanded] = useState(false);
  const str = typeof text === "string" ? text : "";
  if (!str) return null;
  if (str.length <= maxChars) {
    return <span className={className}>{str}</span>;
  }

  const cutAt = expanded
    ? str
    : `${str.slice(0, maxChars).replace(/\s+\S*$/, "")}…`;

  return (
    <span className={`read-more-wrap ${className}`}>
      <span>{cutAt} </span>
      <button
        type="button"
        className="more-toggle-btn"
        onClick={() => setExpanded((prev) => !prev)}
        aria-expanded={expanded}
      >
        {expanded ? tr("收合", "Less") : tr("更多", "More")}
      </button>
    </span>
  );
}

const QUALITY = {
  verified: { zh: "已驗證", en: "Verified", mark: "✔" },
  calculated: { zh: "計算值", en: "Calculated", mark: "ƒ" },
  estimated: { zh: "估計值", en: "Estimated", mark: "≈" },
  unavailable: { zh: "查無資料", en: "Unavailable", mark: "∅" },
  unverified: { zh: "未驗證", en: "Unverified", mark: "?" },
};

// Data-quality label (PRD section 8). Shape + text carry the meaning, not color alone.
export function Quality({ value }) {
  const key = String(value || "").toLowerCase();
  const q = QUALITY[key];
  if (!q) return null;
  return (
    <span className={`pg-badge q-${key}`}>
      <span aria-hidden="true">{q.mark}</span> {tr(q.zh, q.en)}
    </span>
  );
}

// Fact vs interpretation (PRD F3).
export function Statement({ type }) {
  const key = String(type || "").toLowerCase().startsWith("f") ? "fact" : "interpretation";
  return (
    <span className={`pg-badge s-${key}`}>
      {key === "fact" ? tr("事實", "Fact") : tr("推論", "Interpretation")}
    </span>
  );
}

const IMPACT = {
  opportunity: { zh: "機會", en: "Opportunity", mark: "▲" },
  threat: { zh: "威脅", en: "Threat", mark: "▼" },
  neutral: { zh: "中性", en: "Neutral", mark: "◆" },
  unclear: { zh: "不明確", en: "Unclear", mark: "◇" },
};
export function Impact({ value }) {
  const key = String(value || "unclear").toLowerCase();
  const m = IMPACT[key] || IMPACT.unclear;
  return (
    <span className={`pg-badge i-${IMPACT[key] ? key : "unclear"}`}>
      <span aria-hidden="true">{m.mark}</span> {tr(m.zh, m.en)}
    </span>
  );
}

const SOURCE_TYPES = {
  "open data": { zh: "開放資料", en: "Open data" },
  "company disclosure": { zh: "公司揭露", en: "Company disclosure" },
  "media / third party": { zh: "媒體／第三方", en: "Media / third party" },
  "manually entered": { zh: "人工輸入", en: "Manually entered" },
};
export function SourceType({ value }) {
  const m = SOURCE_TYPES[String(value || "").toLowerCase()];
  return <span className="pg-badge t-source">{m ? tr(m.zh, m.en) : value || "—"}</span>;
}

export function SourceLink({ name, url }) {
  if (!url) return <span>{name}</span>;
  return (
    <a href={url} target="_blank" rel="noreferrer noopener">
      {name || url}
    </a>
  );
}

export function PageIntro({ children, updated }) {
  return (
    <div className="pg-intro">
      <p>{children}</p>
      {updated && (
        <span className="pg-stamp">
          {tr("最後檢查", "Last checked")}: {formatDate(updated)}
        </span>
      )}
    </div>
  );
}

export function Block({ title, sub, children, id }) {
  return (
    <section className="pg-block" id={id}>
      <div className="pg-block-head">
        <h3>{title}</h3>
        {sub && <p>{sub}</p>}
      </div>
      {children}
    </section>
  );
}

export function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toISOString().slice(0, 10);
}

// Shown when the stored text exists only in Chinese.
export function ZhOnlyNote({ lang }) {
  if (lang !== "en") return null;
  return (
    <p className="pg-note">
      Analysis text in this tab is currently stored in Traditional Chinese only. Source names, links,
      labels and numbers are unchanged. An English version needs the translation step (PRD section 11).
    </p>
  );
}
