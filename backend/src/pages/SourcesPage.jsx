import { tr } from "../i18n.jsx";
import { useJson, SourceType, SourceLink, PageIntro, Block, Quality, formatDate } from "./Shared.jsx";

// Sources behind the financial numbers (collected by backend/collectors, not listed inside the JSON files).
const FINANCIAL_SOURCES = [
  { name: "MOPS 公開資訊觀測站 (income statements, balance sheets)", url: "https://mops.twse.com.tw/", type: "Open data", used: "financial", status: "available" },
  { name: "TWSE OpenAPI (monthly revenue)", url: "https://openapi.twse.com.tw/", type: "Open data", used: "overview", status: "available" },
  { name: "Central Bank of the ROC (USD/TWD exchange rate)", url: "https://www.cbc.gov.tw/", type: "Open data", used: "pestel", status: "available" },
];

const TAB_NAMES = {
  financial: ["財務分析", "Company (Financial)"],
  overview: ["總覽", "Summary"],
  pestel: ["總體環境分析", "PESTEL"],
  industry: ["產業與競爭者", "Industry & Competitors"],
  operation: ["營運分析", "Company (Operational)"],
  insights: ["商業洞察", "Insights"],
  jobs: ["職缺分析", "Jobs"],
};

const DATASET_LABELS = {
  industry: ["產業分析資料", "Industry analysis data"],
  operation: ["營運分析資料", "Operational analysis data"],
  pestel: ["總體環境分析資料", "PESTEL analysis data"],
  jobs: ["職缺資料", "Job openings data"],
  news: ["每日公司新聞資料", "Daily company news data"],
};

function getDatasetStatus(state) {
  if (state?.error) return { code: "error", label: tr("載入失敗", "Error"), quality: "unavailable" };
  if (!state?.data) return { code: "loading", label: tr("載入中或無資料", "Loading / Empty"), quality: "unavailable" };
  return { code: "ok", label: tr("正常", "Available"), quality: "verified" };
}

export function SourcesPage() {
  const ind = useJson("industry_analysis.json");
  const op = useJson("company_operational.json");
  const pes = useJson("pestel_analysis.json");
  const jobs = useJson("job_openings.json");
  const news = useJson("company_news.json");

  const datasets = [
    { key: "industry", file: "industry_analysis.json", state: ind },
    { key: "operation", file: "company_operational.json", state: op },
    { key: "pestel", file: "pestel_analysis.json", state: pes },
    { key: "jobs", file: "job_openings.json", state: jobs },
    { key: "news", file: "company_news.json", state: news },
  ];

  const map = new Map();
  const add = (s) => {
    if (!s.url) return;
    const prev = map.get(s.url);
    if (prev) {
      prev.used.add(s.used);
      if (s.date && (!prev.date || String(s.date) > String(prev.date))) {
        prev.date = s.date;
      }
      if (s.status) prev.status = s.status;
    } else {
      map.set(s.url, {
        ...s,
        status: s.status || "available",
        used: new Set([s.used]),
      });
    }
  };

  FINANCIAL_SOURCES.forEach(add);
  ind.data?.evidence_sources?.forEach((e) =>
    add({
      name: e.source_name,
      url: e.source_url,
      type: e.source_type,
      date: e.published_or_updated,
      quality: e.data_quality,
      used: "industry",
      status: e.source_url ? "available" : "unavailable",
    })
  );
  op.data?.evidence_sources?.forEach((e) =>
    add({
      name: e.source_name,
      url: e.source_url,
      type: e.source_type,
      date: e.published_or_updated,
      quality: e.data_quality,
      used: "operation",
      status: e.source_url ? "available" : "unavailable",
    })
  );
  pes.data?.factors?.forEach((f) =>
    f.items?.forEach((i) =>
      i.evidence_refs?.forEach((r) =>
        add({
          name: r.source_name,
          url: r.source_url,
          type: "Open data",
          date: r.source_date,
          used: "pestel",
          status: r.source_url ? "available" : "unavailable",
        })
      )
    )
  );
  jobs.data?.verified_sample_openings?.forEach((j) =>
    add({
      name: j.source_name,
      url: j.source_url,
      type: j.source_type,
      date: j.date_found,
      used: "jobs",
      status: j.source_url ? "available" : "unavailable",
    })
  );
  jobs.data?.companies?.forEach((c) =>
    add({
      name: c.official_career_name,
      url: c.official_career_url,
      type: c.source_type,
      used: "jobs",
      status: c.official_career_url ? "available" : "unavailable",
    })
  );
  news.data?.items?.forEach((n) =>
    add({
      name: n.source_name,
      url: n.source_url,
      type: n.source_type || "Media / third party",
      date: n.published_date || n.date_found,
      used: "insights",
      status: n.source_url ? "available" : "unavailable",
    })
  );

  const list = [...map.values()].sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")));

  const checkedDates = datasets
    .map((d) => d.state?.data?.metadata?.last_checked)
    .filter(Boolean)
    .sort();
  const checked = checkedDates.pop();

  const rewrittenDates = datasets
    .map((d) => d.state?.data?.metadata?.last_rewritten)
    .filter(Boolean)
    .sort();
  const rewritten = rewrittenDates.pop();

  return (
    <>
      <PageIntro updated={checked}>
        {tr(
          "本報告使用的每個來源，附類型標示。公開資料優先；付費或授權資料不會被轉載。",
          "Every source used in this report, with its type. Open data comes first; paid or licensed data is never republished."
        )}
      </PageIntro>

      <p className="pg-note">
        {tr("最後檢查時間", "Last checked")}: {checked ? formatDate(checked) : <em>{tr("無", "n/a")}</em>}
        {rewritten ? ` · ${tr("最後改寫／更新", "Last rewritten")}: ${formatDate(rewritten)}` : ""}
      </p>

      <Block title={tr("資料集與更新狀態", "Dataset & update status")}>
        <div className="pg-scroll">
          <table className="pg-table">
            <thead>
              <tr>
                <th>{tr("資料集", "Dataset")}</th>
                <th>{tr("狀態", "Status")}</th>
                <th>{tr("最後檢查", "Last checked")}</th>
                <th>{tr("最後改寫", "Last rewritten")}</th>
                <th>{tr("說明", "Notes")}</th>
              </tr>
            </thead>
            <tbody>
              {datasets.map(({ key, file, state }) => {
                const st = getDatasetStatus(state);
                const meta = state?.data?.metadata || {};
                const lc = meta.last_checked;
                const lr = meta.last_rewritten;
                return (
                  <tr key={key}>
                    <td>{tr(...DATASET_LABELS[key])} <code>({file})</code></td>
                    <td>
                      <Quality value={st.quality} /> {st.label}
                    </td>
                    <td>{lc ? (formatDate(lc) === "—" ? lc : formatDate(lc)) : <em>{tr("無", "n/a")}</em>}</td>
                    <td>{lr ? (formatDate(lr) === "—" ? lr : formatDate(lr)) : <em>{tr("無", "n/a")}</em>}</td>
                    <td>
                      {state?.error
                        ? String(state.error?.message || state.error)
                        : st.code === "ok"
                        ? tr("已載入", "Loaded")
                        : tr("尚無資料或未提供", "No data or unavailable")}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </Block>

      <Block title={`${list.length} ${tr("個來源", "sources")}`}>
        <div className="pg-scroll">
          <table className="pg-table">
            <thead>
              <tr>
                <th>{tr("來源", "Source")}</th>
                <th>{tr("類型", "Type")}</th>
                <th>{tr("狀態", "Status")}</th>
                <th>{tr("日期", "Date")}</th>
                <th>{tr("用於", "Used in")}</th>
              </tr>
            </thead>
            <tbody>
              {list.map((s) => (
                <tr key={s.url}>
                  <td><SourceLink name={s.name} url={s.url} /></td>
                  <td><SourceType value={s.type} /></td>
                  <td>
                    {s.status === "available"
                      ? tr("可用", "Available")
                      : <><Quality value="unavailable" /> {tr("無法取得", "Unavailable")}</>}
                  </td>
                  <td>{s.date ? (formatDate(s.date) === "—" ? s.date : formatDate(s.date)) : <em>{tr("無", "n/a")}</em>}</td>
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
