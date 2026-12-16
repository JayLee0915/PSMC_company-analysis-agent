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

// How each tab is kept up to date. Keep in sync with .github/workflows (update-data.yml, run-ai-analysis.yml).
//   tabs  -> keys of TAB_NAMES (or use `label` for pages that are not a data tab)
const UPDATE_PLAN = {
  daily: [
    {
      tabs: ["overview"],
      what: ["三家公司的月營收，以及營收趨勢圖", "Monthly revenue of the three companies, and the revenue trend chart"],
      source: ["TWSE OpenAPI（上市公司每月營收）", "TWSE OpenAPI (monthly revenue of listed companies)"],
      note: [
        "每天檢查，但 TWSE 每月才公布一次，所以數字約每月變動一次；趨勢圖會隨新月份累積。",
        "Checked every day, but TWSE publishes once a month, so the numbers change about once a month. The trend chart grows with each new month.",
      ],
    },
    {
      tabs: ["insights"],
      what: ["公司新聞（每家公司最多 3 則）", "Company news (up to 3 headlines per company)"],
      source: ["Google News RSS", "Google News RSS"],
      note: ["每天更新；每日快照保留 30 天。", "Updated every day; daily snapshots are kept for 30 days."],
    },
    {
      tabs: ["jobs"],
      what: ["入門級職缺", "Entry-level job openings"],
      source: [
        "華碩：官方校園徵才頁面（即時擷取）。微星、技嘉：團隊人工整理的清單；另附 104／1111 預先篩選的搜尋連結。",
        "ASUS: official campus-recruitment page (fetched live). MSI and GIGABYTE: a list curated by the team, plus pre-filtered 104 / 1111 search links.",
      ],
      note: [
        "每天檢查；微星與技嘉目前尚無即時擷取，職缺數量不能直接與華碩比較。",
        "Checked every day. MSI and GIGABYTE are not fetched live yet, so their opening counts are not directly comparable with ASUS.",
      ],
    },
  ],
  weekly: [
    {
      tabs: ["industry"],
      what: [
        "AI 撰寫的產業分析文字，以及競爭者的「為何可比／比較限制／差異」說明。頁面上的數字不是 AI 寫的。",
        "AI-written industry analysis text, and the competitor “why comparable / limits / how it differs” text. The numbers on the page are not written by AI.",
      ],
      source: [
        "固定：產業證據清單、中央銀行匯率摘要、年度財務數字。即時：月營收、公司新聞。",
        "Fixed: industry evidence list, central-bank exchange-rate summary, annual financials. Live: monthly revenue, company news.",
      ],
    },
    {
      tabs: ["operation"],
      what: ["AI 撰寫的營運分析文字", "AI-written operational analysis text"],
      source: [
        "固定：營運證據清單。即時：月營收、公司新聞、職缺資料。",
        "Fixed: operational evidence list. Live: monthly revenue, company news, job openings.",
      ],
    },
    {
      tabs: ["insights"],
      what: ["AI 撰寫的商業洞察（中英文）", "AI-written business insights (Chinese and English)"],
      source: [
        "月營收、公司新聞、職缺、營運分析、總體環境分析、年度財務數字。",
        "Monthly revenue, company news, job openings, the operational analysis, PESTEL and the annual financials.",
      ],
    },
  ],
  fixed: [
    {
      tabs: ["financial"],
      what: [
        "2021–2025 年度財務數字與比率（含圖表）",
        "Annual financial figures and ratios for 2021–2025, including the charts",
      ],
      source: [
        "MOPS 公開資訊觀測站的財務報表，由程式計算",
        "Financial statements from MOPS, calculated by code",
      ],
      note: [
        "不在排程內，圖表不會隨每日或每週更新而變動；只有團隊重新執行財務流程時才會改變。「商業洞察」頁的財務文字雖會每週改寫，但依據的就是這組固定數字。",
        "Not on a schedule, so the charts do not move with the daily or weekly updates. They change only when the team re-runs the financial pipeline. The financial text on the Insights tab is rewritten weekly, but it is based on these fixed numbers.",
      ],
    },
    {
      tabs: ["pestel"],
      what: ["總體環境分析", "PESTEL analysis"],
      source: ["公開資料與證據清單（見下方來源表）", "Public data and an evidence list (see the source table below)"],
      note: ["不在排程內。", "Not on a schedule."],
      showDate: "pestel",
    },
    {
      label: ["證據清單與匯率資料", "Evidence lists and exchange rates"],
      what: [
        "產業與營運分析所依據的證據清單；美元兌新台幣匯率（2021–2025）",
        "The evidence lists behind the industry and operational analyses; USD/TWD exchange rates (2021–2025)",
      ],
      source: ["團隊整理的證據清單；中央銀行", "Evidence lists compiled by the team; Central Bank of the ROC"],
      note: [
        "AI 只改寫這些證據之上的文字，不會新增來源。",
        "AI only rewrites the text on top of this evidence; it does not add new sources.",
      ],
    },
    {
      label: ["團隊成員與名詞解釋", "Team Member and Glossary"],
      what: ["團隊介紹與名詞解釋", "Team profiles and glossary"],
      source: ["團隊撰寫", "Written by the team"],
      note: ["內容固定。", "Static content."],
    },
  ],
};

function PlanTable({ rows, dates }) {
  return (
    <div className="pg-scroll">
      <table className="pg-table">
        <thead>
          <tr>
            <th>{tr("分頁", "Tab")}</th>
            <th>{tr("更新內容", "What changes")}</th>
            <th>{tr("來源／輸入", "Source / inputs")}</th>
            <th>{tr("說明", "Notes")}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => {
            const date = r.showDate ? dates[r.showDate] : null;
            return (
              <tr key={i}>
                <td>
                  {r.label
                    ? tr(...r.label)
                    : r.tabs.map((t) => tr(...TAB_NAMES[t])).join(", ")}
                </td>
                <td>{tr(...r.what)}</td>
                <td>{tr(...r.source)}</td>
                <td>
                  {r.note ? tr(...r.note) : "—"}
                  {date ? ` ${tr("最後產生：", "Last generated: ")}${formatDate(date)}` : ""}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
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

      <Block
        title={tr("每日自動抓取（台北時間 09:00）", "Fetched automatically every day (09:00 Taipei)")}
        sub={tr(
          "排程從外部來源重新取得資料，不經過 AI。",
          "A scheduled job pulls fresh data from outside sources. No AI is involved."
        )}
      >
        <PlanTable rows={UPDATE_PLAN.daily} dates={{}} />
      </Block>

      <Block
        title={tr("AI 每週改寫（每週一 10:00 台北時間）", "Rewritten by AI every week (Monday 10:00 Taipei)")}
        sub={tr(
          "AI 只根據提供的證據與上方的即時資料改寫文字，不會自行上網搜尋；格式檢查未通過時，不會取代現有內容。",
          "AI rewrites text only from the evidence and the live data above. It does not browse the web, and output that fails the format check never replaces the current content."
        )}
      >
        <PlanTable rows={UPDATE_PLAN.weekly} dates={{}} />
      </Block>

      <Block
        title={tr("固定內容（不隨排程更新）", "Fixed content (not updated by the schedule)")}
        sub={tr("這些內容只有在團隊手動更新時才會改變。", "These change only when the team updates them by hand.")}
      >
        <PlanTable rows={UPDATE_PLAN.fixed} dates={{ pestel: pes.data?.metadata?.generated_at }} />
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
