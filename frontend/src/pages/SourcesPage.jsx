import { tr } from "../i18n.jsx";
import { useJson, SourceType, SourceLink, PageIntro, Block, formatDate } from "./Shared.jsx";

// Sources behind the financial numbers (collected by backend/collectors, not listed inside the JSON files).
const FINANCIAL_SOURCES = [
  { name: "MOPS 公開資訊觀測站 (income statements, balance sheets)", url: "https://mops.twse.com.tw/", type: "Open data", used: "financial" },
  { name: "TWSE OpenAPI (monthly revenue)", url: "https://openapi.twse.com.tw/", type: "Open data", used: "overview" },
  { name: "Central Bank of the ROC (USD/TWD exchange rate)", url: "https://www.cbc.gov.tw/", type: "Open data", used: "pestel" },
];

const TAB_NAMES = {
  financial: ["財務分析", "Company (Financial)"], overview: ["總覽", "Summary"], pestel: ["總體環境分析", "PESTEL"],
  industry: ["產業與競爭者", "Industry & Competitors"], operation: ["營運分析", "Company (Operational)"], jobs: ["職缺分析", "Jobs"],
};

export function SourcesPage() {
  const ind = useJson("industry_analysis.json");
  const op = useJson("company_operational.json");
  const pes = useJson("pestel_analysis.json");
  const jobs = useJson("job_openings.json");

  const map = new Map();
  const add = (s) => {
    if (!s.url) return;
    const prev = map.get(s.url);
    if (prev) prev.used.add(s.used);
    else map.set(s.url, { ...s, used: new Set([s.used]) });
  };
  FINANCIAL_SOURCES.forEach(add);
  ind.data?.evidence_sources?.forEach((e) => add({ name: e.source_name, url: e.source_url, type: e.source_type, date: e.published_or_updated, quality: e.data_quality, used: "industry" }));
  op.data?.evidence_sources?.forEach((e) => add({ name: e.source_name, url: e.source_url, type: e.source_type, date: e.published_or_updated, quality: e.data_quality, used: "operation" }));
  pes.data?.factors?.forEach((f) => f.items.forEach((i) => i.evidence_refs?.forEach((r) => add({ name: r.source_name, url: r.source_url, type: "Open data", date: r.source_date, used: "pestel" }))));
  jobs.data?.verified_sample_openings?.forEach((j) => add({ name: j.source_name, url: j.source_url, type: j.source_type, date: j.date_found, used: "jobs" }));
  jobs.data?.companies?.forEach((c) => add({ name: c.official_career_name, url: c.official_career_url, type: c.source_type, used: "jobs" }));

  const list = [...map.values()].sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")));
  const checked = [ind, op, pes, jobs].map((s) => s.data?.metadata?.last_checked).filter(Boolean).sort().pop();

  return (
    <>
      <PageIntro updated={checked}>
        {tr("本報告使用的每個來源，附類型標示。公開資料優先；付費或授權資料不會被轉載。", "Every source used in this report, with its type. Open data comes first; paid or licensed data is never republished.")}
      </PageIntro>
      <Block title={`${list.length} ${tr("個來源", "sources")}`}>
        <div className="pg-scroll">
          <table className="pg-table">
            <thead><tr>
              <th>{tr("來源", "Source")}</th><th>{tr("類型", "Type")}</th><th>{tr("日期", "Date")}</th><th>{tr("用於", "Used in")}</th>
            </tr></thead>
            <tbody>
              {list.map((s) => (
                <tr key={s.url}>
                  <td><SourceLink name={s.name} url={s.url} /></td>
                  <td><SourceType value={s.type} /></td>
                  <td>{s.date ? formatDate(s.date) === "—" ? s.date : formatDate(s.date) : <em>{tr("無", "n/a")}</em>}</td>
                  <td>{[...s.used].map((u) => tr(...TAB_NAMES[u])).join(", ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Block>
    </>
  );
}
