import { useState } from "react";
import { tr, pick, getLang } from "../i18n.jsx";
import {
  useJson, LoadGate, Quality, Statement, SourceType, SourceLink,
  PageIntro, Block, ZhOnlyNote, formatDate,
} from "./Shared.jsx";

const val = (rec, section, key) => {
  const v = rec?.[section]?.[key]?.value;
  return v === null || v === undefined || !Number.isFinite(Number(v)) ? null : Number(v);
};
const fmt = (n, d = 2) =>
  n === null ? "—" : n.toLocaleString(getLang() === "zh" ? "zh-TW" : "en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

/* ───────────── Insights ───────────── */

function CalculatedFacts({ annual }) {
  const msi = annual.filter((r) => r.company_code === "2377").sort((a, b) => a.year - b.year);
  if (msi.length < 2) return null;
  const a = msi[0], b = msi[msi.length - 1];
  const revA = val(a, "performance", "revenue"), revB = val(b, "performance", "revenue");
  const rows = [
    {
      key: "rev",
      label: tr("營收變化", "Revenue change"),
      result: revA && revB ? `${fmt(((revB / revA) - 1) * 100, 1)}%` : "—",
      formula: tr(`(${b.year} 營收 ÷ ${a.year} 營收) − 1`, `(${b.year} revenue ÷ ${a.year} revenue) − 1`),
      inputs: `${fmt(revB / 100000)} / ${fmt(revA / 100000)} ${tr("億元", "NT$ 100M")}`,
    },
    ...[["gross_margin_percent", tr("毛利率", "Gross margin")],
        ["operating_margin_percent", tr("營業利益率", "Operating margin")],
        ["net_margin_percent", tr("淨利率", "Net margin")]].map(([k, label]) => {
      const x = val(a, "performance", k), y = val(b, "performance", k);
      return {
        key: k, label,
        result: x !== null && y !== null ? `${fmt(x)}% → ${fmt(y)}%` : "—",
        formula: tr(`${a.year} → ${b.year}（百分比）`, `${a.year} → ${b.year} (percent)`),
        inputs: x !== null && y !== null ? `${fmt(y - x, 2)} ${tr("個百分點", "pp")}` : "—",
      };
    }),
  ];
  return (
    <Block title={tr("以數據為依據的事實", "Facts from the data")}
           sub={tr(`微星 ${a.year}–${b.year}，由程式計算，非 AI 推論。`, `MSI ${a.year}–${b.year}. Calculated by code, not written by AI.`)}>
      <div className="pg-scroll">
        <table className="pg-table">
          <thead><tr>
            <th>{tr("項目", "Item")}</th><th>{tr("結果", "Result")}</th>
            <th>{tr("算式", "Formula")}</th><th>{tr("底層數字", "Numbers used")}</th><th>{tr("標示", "Label")}</th>
          </tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.key}>
                <td>{r.label}</td><td><strong>{r.result}</strong></td><td>{r.formula}</td><td>{r.inputs}</td>
                <td><Statement type="fact" /> <Quality value="calculated" /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Block>
  );
}

function List({ items }) {
  if (!items?.length) return <p className="pg-note"><Quality value="unavailable" /> {tr("無資料", "None found")}</p>;
  return <ul>{items.map((x) => <li key={x}>{x}</li>)}</ul>;
}

function CompanyNewsSection() {
  const newsState = useJson("company_news.json");
  const [companyFilter, setCompanyFilter] = useState("ALL");

  if (newsState.loading) {
    return (
      <Block title={tr("每日公司新聞", "Company news")}>
        <p className="pg-note">{tr("資料載入中", "Loading data")}…</p>
      </Block>
    );
  }

  if (newsState.error || !newsState.data) {
    return (
      <Block title={tr("每日公司新聞", "Company news")}>
        <p className="pg-note">
          <Quality value="unavailable" />{" "}
          {tr("尚無每日公司新聞資料，或資料尚未產生。", "Daily company news is not available yet.")}
        </p>
      </Block>
    );
  }

  const d = newsState.data;
  const meta = d.metadata || {};
  const cmp = d.comparison_with_previous || {};
  const allItems = Array.isArray(d.items) ? d.items : [];
  const filteredItems =
    companyFilter === "ALL"
      ? allItems
      : allItems.filter((it) => String(it.company_code) === companyFilter);

  const filterButtons = [
    { code: "ALL", label: tr("全部公司", "All") },
    { code: "2377", label: tr("微星 MSI (2377)", "MSI (2377)") },
    { code: "2376", label: tr("技嘉 GIGABYTE (2376)", "GIGABYTE (2376)") },
    { code: "2357", label: tr("華碩 ASUS (2357)", "ASUS (2357)") },
  ];

  return (
    <Block
      title={tr("每日公司新聞", "Company news")}
      sub={tr(
        "追蹤目標公司與兩家競爭者的公開新聞標題、日期與來源連結。",
        "Recent public headlines, dates, and source links for MSI and its two competitors."
      )}
    >
      <p className="pg-note">
        {tr("最後檢查", "Last checked")}: {meta.last_checked ? formatDate(meta.last_checked) : "—"}
        {" · "}
        {tr("快照日期", "Snapshot")}: {meta.snapshot_date || "—"}
        {" · "}
        {tr("較前次新增", "Newly added")}: <strong>{cmp.newly_added_count ?? 0}</strong>
        {cmp.previous_snapshot_date && cmp.previous_snapshot_date !== "Unavailable"
          ? ` (${tr("前次快照", "Previous")}: ${cmp.previous_snapshot_date})`
          : ""}
      </p>
      {meta.compliance_note && <p className="pg-note">{pick(meta, "compliance_note")}</p>}

      <div className="pg-chips" style={{ marginBottom: 12 }}>
        {filterButtons.map((btn) => (
          <button
            key={btn.code}
            type="button"
            className={`pg-chip ${companyFilter === btn.code ? "active" : ""}`}
            onClick={() => setCompanyFilter(btn.code)}
          >
            {btn.label}
          </button>
        ))}
      </div>

      {filteredItems.length === 0 ? (
        <p className="pg-note">
          <Quality value="unavailable" />{" "}
          {tr("此篩選條件下查無新聞項目。", "No news items found for this filter.")}
        </p>
      ) : (
        filteredItems.map((item, idx) => (
          <article className="pg-item" key={item.id || `${item.company_code}-${idx}`}>
            <header>
              <h5>
                <a href={item.source_url} target="_blank" rel="noreferrer noopener">
                  {pick(item, "title")}
                </a>
              </h5>
              <span className="pg-badges">
                <span className="pg-badge">{pick(item, "company")}</span>
                <Quality value={item.data_quality || "verified"} />
              </span>
            </header>
            <p>{pick(item, "summary")}</p>
            <p className="pg-src">
              <SourceType value={item.source_type || "Media / third party"} />{" "}
              <SourceLink name={item.source_name} url={item.source_url} />
              <span> · {formatDate(item.published_date || item.date_found)}</span>
            </p>
          </article>
        ))
      )}
    </Block>
  );
}

export function InsightsPage({ annual, lang }) {
  const ins = useJson("financial_insights.json");
  const pes = useJson("pestel_analysis.json");
  return (
    <LoadGate state={ins}>
      {(d) => {
        const s = d.analysis.synthesis;
        const ot = (pes.data?.factors || []).reduce(
          (acc, f) => {
            acc.o.push(...(f.overall_assessment?.opportunities || []));
            acc.t.push(...(f.overall_assessment?.threats || []));
            return acc;
          },
          { o: [], t: [] }
        );
        return (
          <>
            <PageIntro updated={d.generated_at}>{s.executive_summary}</PageIntro>
            <ZhOnlyNote lang={lang} />
            <p className="pg-note">
              <Statement type="interpretation" /> {tr("AI 撰寫", "Written by AI")}: {d.model} · {tr("產生於", "generated")} {formatDate(d.generated_at)} ·{" "}
              {tr("依據", "based on")} {d.period} {tr("年度財務資料", "annual financial data")}
            </p>

            <CalculatedFacts annual={annual} />

            <CompanyNewsSection />

            <div className="pg-two">
              <Block title={tr("優勢", "Strengths")}><Statement type="interpretation" /><List items={s.msi_strengths} /></Block>
              <Block title={tr("劣勢", "Weaknesses")}><Statement type="interpretation" /><List items={s.msi_weaknesses} /></Block>
              <Block title={tr("機會", "Opportunities")}>
                <Statement type="interpretation" /><List items={ot.o} />
                <p className="pg-src">{tr("取自「總體環境分析」頁。", "Taken from the PESTEL tab.")}</p>
              </Block>
              <Block title={tr("威脅", "Threats")}>
                <Statement type="interpretation" /><List items={ot.t} />
                <p className="pg-src">{tr("取自「總體環境分析」頁。", "Taken from the PESTEL tab.")}</p>
              </Block>
            </div>

            <Block title={tr("主要風險", "Key risks")}><Statement type="interpretation" /><List items={s.risks} /></Block>
            <Block title={tr("與同業比較", "Compared with competitors")}><Statement type="interpretation" /><List items={s.peer_comparison} /></Block>
            <Block title={tr("持續觀察", "What to watch")}><List items={s.watchlist} /></Block>
            <Block title={tr("限制", "Limitations")}
                   sub={tr("這份分析的已知缺口。", "Known gaps in this analysis.")}>
              <List items={s.limitations} />
            </Block>
          </>
        );
      }}
    </LoadGate>
  );
}

/* ───────────── Jobs ───────────── */

function DiffGroup({ label, items, emptyText }) {
  return (
    <div className="pg-card">
      <h5>{label} ({items.length})</h5>
      {items.length === 0 ? (
        <p className="pg-note">{emptyText}</p>
      ) : (
        <ul>
          {items.map((item, idx) => (
            <li key={`${item.id || "job"}-${item.change_status || "diff"}-${idx}`}>
              <strong>{pick(item, "company")}</strong> · {pick(item, "job_title")}{" "}
              <span>({pick(item, "location") || "—"})</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export function JobsPage() {
  const state = useJson("job_openings.json");
  return (
    <LoadGate state={state}>
      {(d) => {
        const m = d.metadata || {};
        const prev = d.comparison_with_previous || {};
        const snapshots = Array.isArray(m.available_snapshots)
          ? m.available_snapshots
          : m.snapshot_date
          ? [m.snapshot_date]
          : [];
        const newItems = Array.isArray(prev.new_items) ? prev.new_items : [];
        const stillOpenItems = Array.isArray(prev.still_open_items) ? prev.still_open_items : [];
        const closedItems = Array.isArray(prev.closed_items) ? prev.closed_items : [];

        const byCompany = (d.companies || []).map((c) => ({
          c,
          jobs: (d.verified_sample_openings || []).filter((j) => j.company_code === c.company_code),
        }));

        return (
          <>
            <PageIntro updated={m.last_checked}>
              {tr("微星與兩家競爭者目前的入門級職缺（台灣）。", "Current entry-level openings at MSI and its two competitors in Taiwan.")}
            </PageIntro>
            <p className="pg-note">
              {tr("最後檢查", "Last checked")}: {m.last_checked ? formatDate(m.last_checked) : "—"}
              {" · "}
              {tr("快照日期", "Snapshot")}: {m.snapshot_date || "—"}
              {m.retention_days !== undefined ? ` · ${tr("保留", "kept for")} ${m.retention_days} ${tr("天", "days")}` : ""}
            </p>
            {snapshots.length > 0 && (
              <p className="pg-note">
                {tr("已保存快照紀錄", "Saved snapshots")}: {snapshots.join(", ")}
              </p>
            )}
            {m.compliance_note && <p className="pg-note">{pick(m, "compliance_note")}</p>}

            <Block title={tr("與前次比較", "Compared with previous check")}>
              <ul className="pg-stats">
                <li><strong>{prev.new_count ?? "—"}</strong> {tr("新增", "new")}</li>
                <li><strong>{prev.still_open_count ?? "—"}</strong> {tr("仍開放", "still open")}</li>
                <li><strong>{prev.closed_count ?? "—"}</strong> {tr("已關閉", "closed")}</li>
              </ul>
              {prev.previous_snapshot_date && (
                <p className="pg-note">
                  {tr("前次快照日期", "Previous snapshot")}: {prev.previous_snapshot_date}
                </p>
              )}
              {prev.note && <p className="pg-note">{pick(prev, "note")}</p>}

              <div className="pg-two">
                <DiffGroup
                  label={tr("新增職缺", "New openings")}
                  items={newItems}
                  emptyText={tr("無新增項目", "No new openings")}
                />
                <DiffGroup
                  label={tr("仍開放職缺", "Still open")}
                  items={stillOpenItems}
                  emptyText={tr("無持續開放項目", "No still-open openings")}
                />
              </div>
              <div style={{ marginTop: 14 }}>
                <DiffGroup
                  label={tr("已關閉職缺", "Closed openings")}
                  items={closedItems}
                  emptyText={tr("無已關閉項目", "No closed openings")}
                />
              </div>
            </Block>

            {byCompany.map(({ c, jobs }) => (
              <Block
                key={c.company_code}
                title={tr(c.company_zh, c.company_en)}
                sub={c.is_target ? tr("目標公司", "Target company") : tr("競爭者", "Competitor")}
              >
                {jobs.length === 0 ? (
                  <p className="pg-note">
                    <Quality value="unavailable" />{" "}
                    {tr(
                      "在已檢查的來源中未找到職缺，不代表其他地方沒有。",
                      "No openings were found in the sources checked. This does not mean none exist elsewhere."
                    )}
                  </p>
                ) : (
                  <div className="pg-scroll">
                    <table className="pg-table">
                      <thead>
                        <tr>
                          <th>{tr("職稱", "Job title")}</th>
                          <th>{tr("類別", "Role")}</th>
                          <th>{tr("地點", "Location")}</th>
                          <th>{tr("經歷要求", "Experience")}</th>
                          <th>{tr("來源", "Source")}</th>
                          <th>{tr("發現日", "Found")}</th>
                        </tr>
                      </thead>
                      <tbody>
                        {jobs.map((j) => (
                          <tr key={j.id}>
                            <td>
                              <a href={j.source_url} target="_blank" rel="noreferrer noopener">
                                {pick(j, "job_title")}
                              </a>
                            </td>
                            <td>{j.role_category}</td>
                            <td>{pick(j, "location")}</td>
                            <td>{pick(j, "experience_requirement")}</td>
                            <td>
                              <SourceType value={j.source_type} /> <Quality value={j.data_quality} />
                              <br />
                              {j.source_name}
                            </td>
                            <td>{j.date_found}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
                <h5>{tr("自行搜尋", "Search it yourself")}</h5>
                <p className="pg-src">
                  <SourceLink name={c.official_career_name} url={c.official_career_url} />
                </p>
                <ul className="pg-chips pg-links">
                  {c.role_search_links?.map((r) => (
                    <li key={r.role_key}>
                      <strong>{r.role_key}</strong>
                      <a href={r["104_prefiltered_url"]} target="_blank" rel="noreferrer noopener">
                        104
                      </a>
                      <a href={r["1111_prefiltered_url"]} target="_blank" rel="noreferrer noopener">
                        1111
                      </a>
                    </li>
                  ))}
                </ul>
              </Block>
            ))}

            <p className="pg-note">
              {tr(
                "職務依職責而非僅依職稱分類。104／1111 若阻擋自動讀取，僅提供預先篩選的搜尋連結。",
                "Roles are grouped by responsibilities, not by title alone. Where 104 or 1111 block automated access, only pre-filtered search links are given."
              )}
            </p>
          </>
        );
      }}
    </LoadGate>
  );
}
