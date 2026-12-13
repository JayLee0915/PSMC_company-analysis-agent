import { tr, pick, getLang } from "../i18n.jsx";
import {
  useJson, LoadGate, Quality, Statement, Impact, SourceType, SourceLink,
  PageIntro, Block, ZhOnlyNote, formatDate,
} from "./Shared.jsx";

const val = (rec, section, key) => {
  const v = rec?.[section]?.[key]?.value;
  return v === null || v === undefined || !Number.isFinite(Number(v)) ? null : Number(v);
};
const latestYear = (records) => Math.max(...records.map((r) => r.year));
const lead = /^\s*(Fact|Interpretation)\s*[:：]\s*|^\s*(事實|推論)\s*[（(][^）)]*[）)]\s*[:：]\s*/;
const stripLead = (t) => (t ? t.replace(lead, "") : t);
const statementOf = (t) => (/^\s*(Interpretation|推論)/.test(t || "") ? "interpretation" : "fact");

/* ───────────── PESTEL ───────────── */

const FACTOR_EN = {
  Political: "Political", Economic: "Economic", Social: "Social",
  Technological: "Technological", Environmental: "Environmental", Legal: "Legal",
};

function PestelSummary({ factors }) {
  return (
    <div className="pestel-grid" role="list">
      {factors.map((f) => {
        const count = (k) => f.items.filter((i) => String(i.impact).toLowerCase() === k).length;
        const parts = [
          ["opportunity", "▲", count("opportunity")],
          ["threat", "▼", count("threat")],
          ["unclear", "◇", f.items.length - count("opportunity") - count("threat")],
        ];
        return (
          <a className="pestel-tile" role="listitem" href={`#pestel-${f.factor}`} key={f.factor}
             onClick={(e) => { e.preventDefault(); document.getElementById(`pestel-${f.factor}`)?.setAttribute("open", ""); document.getElementById(`pestel-${f.factor}`)?.scrollIntoView({ behavior: "smooth", block: "start" }); }}>
            <strong>{tr(f.factor_zh, FACTOR_EN[f.factor] || f.factor)}</strong>
            <span className="pestel-counts">
              {parts.map(([k, mark, n]) => (
                <span key={k} className={`i-${k}`} title={k}>{mark} {n}</span>
              ))}
            </span>
          </a>
        );
      })}
    </div>
  );
}

function PestelItem({ item, lang }) {
  const isEn = lang === "en";
  const title = isEn && item.title_en ? item.title_en : item.title;
  const facts =
    isEn && Array.isArray(item.source_facts_en) && item.source_facts_en.length > 0
      ? item.source_facts_en
      : item.source_facts;
  const implication =
    isEn && item.msi_implication_en ? item.msi_implication_en : item.msi_implication;
  const response =
    isEn && item.strategic_response_en ? item.strategic_response_en : item.strategic_response;
  const uncertainty =
    isEn && item.uncertainty_en ? item.uncertainty_en : item.uncertainty;

  return (
    <article className="pg-item">
      <header>
        <h5>{title}</h5>
        <span className="pg-badges">
          <Impact value={item.impact} />
          <span className="pg-badge">{tr("影響程度", "Impact")}: {item.impact_level}</span>
          <span className="pg-badge">{tr("可能性", "Likelihood")}: {item.likelihood}</span>
        </span>
      </header>
      {facts?.map((f, i) => (
        <p key={i}><Statement type="fact" /> {f}</p>
      ))}
      {implication && (
        <p><Statement type="interpretation" /> {implication}</p>
      )}
      {response && (
        <p><span className="pg-label">{tr("可能的因應", "Possible response")}</span> {response}</p>
      )}
      {uncertainty && (
        <p className="pg-caveat"><span className="pg-label">{tr("不確定性", "Uncertainty")}</span> {uncertainty}</p>
      )}
      <ul className="pg-sources">
        {item.evidence_refs?.map((r) => (
          <li key={r.evidence_id}>
            <SourceLink name={r.source_name} url={r.source_url} />
            <span> · {formatDate(r.source_date)}</span>
          </li>
        ))}
      </ul>
    </article>
  );
}

export function PestelPage({ lang }) {
  const state = useJson("pestel_analysis.json");
  const isEn = lang === "en";
  return (
    <LoadGate state={state}>
      {(d) => {
        const m = d.metadata || {};
        const hasEnAll =
          Array.isArray(d.factors) &&
          d.factors.length > 0 &&
          d.factors.every(
            (f) =>
              Boolean(f.executive_summary_en) &&
              Array.isArray(f.items) &&
              f.items.every((it) => Boolean(it.title_en) && Array.isArray(it.source_facts_en) && it.source_facts_en.length > 0)
          );

        return (
          <>
            <PageIntro updated={m.reviewed_at || m.generated_at}>
              {tr(
                "六大面向的總體環境因素，每項皆附說明、影響方向與來源。",
                "Six outside factors that shape MSI's business. Each one shows what it means, whether it helps or hurts, and where the information comes from."
              )}
            </PageIntro>
            {!hasEnAll && <ZhOnlyNote lang={lang} />}
            <p className="pg-note">
              {tr("AI 撰寫：", "AI-written: ")}{m.model} · {tr("產生於", "generated")} {formatDate(m.generated_at)} ·{" "}
              {tr("內容為推論，來源事實另行標示。", "Text is interpretation; source facts are labeled separately.")}
            </p>
            <Block title={tr("PESTEL 總覽", "PESTEL at a glance")}
                   sub={tr("▲機會 ▼威脅 ◇不明確（項目數）", "▲ opportunities, ▼ threats, ◇ unclear (number of items)")}>
              <PestelSummary factors={d.factors} />
            </Block>
            {d.factors.map((f) => {
              const summary =
                isEn && f.executive_summary_en ? f.executive_summary_en : f.executive_summary;
              const indicators =
                isEn && Array.isArray(f.overall_assessment?.key_monitoring_indicators_en) &&
                f.overall_assessment.key_monitoring_indicators_en.length > 0
                  ? f.overall_assessment.key_monitoring_indicators_en
                  : f.overall_assessment?.key_monitoring_indicators;
              const gaps =
                isEn && Array.isArray(f.data_gaps_en) && f.data_gaps_en.length > 0
                  ? f.data_gaps_en
                  : f.data_gaps;

              return (
                <details className="pg-fold" id={`pestel-${f.factor}`} key={f.factor}>
                  <summary>
                    <span>{tr(f.factor_zh, FACTOR_EN[f.factor] || f.factor)}</span>
                    <span className="pg-fold-meta">{f.items.length} {tr("項", "items")}</span>
                  </summary>
                  <p>{summary}</p>
                  {f.items.map((it) => <PestelItem item={it} lang={lang} key={it.title} />)}
                  {indicators?.length > 0 && (
                    <>
                      <h5>{tr("持續追蹤的指標", "What to keep watching")}</h5>
                      <ul>{indicators.map((x) => <li key={x}>{x}</li>)}</ul>
                    </>
                  )}
                  {gaps?.length > 0 && (
                    <>
                      <h5><Quality value="unavailable" /> {tr("資料缺口", "Data gaps")}</h5>
                      <ul>{gaps.map((x) => <li key={x}>{x}</li>)}</ul>
                    </>
                  )}
                </details>
              );
            })}
          </>
        );
      }}
    </LoadGate>
  );
}

/* ───────────── Industry & competitors ───────────── */

const COMPETITORS = [
  {
    code: "2377", zh: "微星科技 MSI", en: "MSI", role: "target",
    why_zh: "目標公司：主機板、顯示卡、電競筆電與 AIoT／伺服器。",
    why_en: "Target company: motherboards, graphics cards, gaming laptops, AIoT and servers.",
  },
  {
    code: "2376", zh: "技嘉 GIGABYTE", en: "GIGABYTE", role: "peer",
    why_zh: "主機板、顯示卡與電競筆電最接近的對手。",
    why_en: "Closest match in motherboards, graphics cards and gaming laptops.",
    limit_zh: "伺服器業務較大，應比較相關業務區塊而非整間公司。",
    limit_en: "Has a larger server business, so compare the overlapping segments, not the whole company.",
  },
  {
    code: "2357", zh: "華碩 ASUS", en: "ASUS", role: "peer",
    why_zh: "主機板、顯示卡與電競筆電的主要對手。",
    why_en: "Major rival in motherboards, graphics cards and gaming laptops.",
    limit_zh: "規模較大且業務更多元，應比較相關業務區塊。",
    limit_en: "Larger and more diversified, so compare relevant segments, not the whole company.",
  },
];

function Bars({ rows, unit, digits = 1 }) {
  const max = Math.max(...rows.map((r) => r.value ?? 0), 0.0001);
  return (
    <ul className="bars">
      {rows.map((r) => (
        <li key={r.code}>
          <span className="bars-name">{r.name}</span>
          <span className="bars-track">
            {r.value === null ? (
              <em>{tr("查無資料", "Not found")}</em>
            ) : (
              <span className={`bars-fill bf-${r.code}`} style={{ width: `${Math.max(2, (Math.max(r.value, 0) / max) * 100)}%` }} />
            )}
          </span>
          <span className="bars-value">
            {r.value === null ? "—" : `${r.value.toLocaleString(getLang() === "zh" ? "zh-TW" : "en-US", { maximumFractionDigits: digits, minimumFractionDigits: digits })}${unit}`}
          </span>
        </li>
      ))}
    </ul>
  );
}

function CompetitorComparison({ annual }) {
  if (!annual?.length) return null;
  const year = latestYear(annual);
  const rows = (section, key, scale = 1) =>
    COMPETITORS.map((c) => {
      const rec = annual.find((r) => r.company_code === c.code && r.year === year);
      const v = val(rec, section, key);
      return { code: c.code, name: tr(c.zh, c.en), value: v === null ? null : v / scale };
    });
  const panels = [
    [tr("營收", "Revenue"), rows("performance", "revenue", 100000), tr(" 億", " ×100M"), 1],
    [tr("毛利率", "Gross margin"), rows("performance", "gross_margin_percent"), "%", 2],
    [tr("營業利益率", "Operating margin"), rows("performance", "operating_margin_percent"), "%", 2],
    [tr("淨利率", "Net margin"), rows("performance", "net_margin_percent"), "%", 2],
    ["ROE", rows("ratios", "roe_percent"), "%", 2],
  ];
  return (
    <Block title={tr(`${year} 年三家公司比較`, `${year} side by side`)}
           sub={tr("合併報表、IFRS、新台幣；數值由程式從財報計算。", "Consolidated, IFRS, NT$. Numbers are calculated by code from the financial statements.")}>
      <Quality value="calculated" />
      <div className="pg-two">
        {panels.map(([title, data, unit, digits]) => (
          <div className="pg-card" key={title}>
            <h5>{title}</h5>
            <Bars rows={data} unit={unit} digits={digits} />
          </div>
        ))}
      </div>
    </Block>
  );
}

export function IndustryPage({ annual, lang }) {
  const state = useJson("industry_analysis.json");
  return (
    <LoadGate state={state}>
      {(d) => {
        const a = d.analysis;
        const def = a.industry_definition || {};
        return (
          <>
            <PageIntro updated={d.metadata?.last_checked}>{pick(a, "executive_summary")}</PageIntro>
            <p className="pg-note">
              {tr("文字最後改寫：", "Text last rewritten: ")}{formatDate(d.metadata?.last_rewritten)} · {tr("來源證據", "evidence items")}: {d.metadata?.input_evidence_count}
            </p>

            <Block title={tr("產業定義", "What industry is this?")}>
              <p><Statement type={statementOf(pick(def, "summary"))} /> {stripLead(pick(def, "summary"))}</p>
              <ul className="pg-chips">
                {(lang === "en" ? def.core_segments_en : def.core_segments_zh)?.map((s) => <li key={s}>{s}</li>)}
              </ul>
            </Block>

            <Block title={tr("市場規模與成長", "Market size and growth")}>
              <p>{pick(a.market_size_and_growth, "summary")}</p>
              <div className="pg-scroll">
                <table className="pg-table">
                  <thead><tr>
                    <th>{tr("指標", "Metric")}</th><th>{tr("數值", "Value")}</th><th>{tr("期間", "Period")}</th>
                    <th>{tr("品質", "Quality")}</th><th>{tr("來源", "Source")}</th>
                  </tr></thead>
                  <tbody>
                    {a.market_size_and_growth.metrics?.map((m) => (
                      <tr key={m.metric_name_en}>
                        <td>{pick(m, "metric_name")}</td>
                        <td>{pick(m, "value")}</td>
                        <td>{m.period}</td>
                        <td><Quality value={m.data_quality} /></td>
                        <td><SourceType value={m.source_type} /> <SourceLink name={m.source_name} url={m.source_url} /></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Block>

            <Block title={tr("產業趨勢", "Industry trends")}>
              {a.key_industry_trends?.map((t) => (
                <article className="pg-item" key={t.trend_title_en}>
                  <header>
                    <h5>{pick(t, "trend_title")}</h5>
                    <span className="pg-badges"><Impact value={t.impact_direction} /><Quality value={t.data_quality} /></span>
                  </header>
                  <p><Statement type="fact" /> {pick(t, "fact")}</p>
                  <p><Statement type="interpretation" /> {pick(t, "interpretation_for_msi")}</p>
                  <p className="pg-src"><SourceType value={t.source_type} /> <SourceLink name={t.source_name} url={t.source_url} /></p>
                </article>
              ))}
            </Block>

            <Block title={tr("競爭者", "Competitors")}
                   sub={tr("競爭者為團隊指定；理由與比較限制如下。", "Competitors are chosen by the team. The reason for each and the limits of the comparison are shown below.")}>
              <div className="pg-two">
                {COMPETITORS.map((c) => (
                  <div className="pg-card" key={c.code}>
                    <h5>{tr(c.zh, c.en)} <span className="pg-code">{c.code}</span></h5>
                    <p>{tr(c.why_zh, c.why_en)}</p>
                    {c.limit_zh && <p className="pg-caveat"><span className="pg-label">{tr("比較限制", "Limit")}</span> {tr(c.limit_zh, c.limit_en)}</p>}
                  </div>
                ))}
              </div>
              <p className="pg-note">
                <SourceType value="Manually entered" /> {tr("依產品需求文件第 14 節；股票代號與業務重疊待對照證交所與年報再確認。", "From PRD section 14. Stock codes and business overlap are still to be double-checked against TWSE and the annual reports.")}
              </p>
            </Block>
            <Block title={tr("產品競爭比較", "Competitive Product Comparison")}>
              <div style={{ overflowX: "auto" }}>
                <table>
                  <thead>
                    <tr>
                      <th scope="col">{tr("比較項目", "Product category")}</th>
                      <th scope="col">MSI</th>
                      <th scope="col">GIGABYTE</th>
                      <th scope="col">ASUS</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      ["主機板", "Motherboards"],
                      ["顯示卡", "Graphics cards"],
                      ["電競筆電", "Gaming laptops"],
                    ].map(([zh, en]) => (
                      <tr key={en}>
                        <th scope="row">{tr(zh, en)}</th>
                        <td>{tr("有布局", "Offered")}</td>
                        <td>{tr("有布局", "Offered")}</td>
                        <td>{tr("有布局", "Offered")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="pg-note">
                {tr(
                  "三家公司在這三類產品市場直接競爭。評估 MSI 的產品差異時，可從同晶片組、同板型、相近價位的主機板開始，比較擴充性、連接埠與保固。",
                  "The three companies compete across these categories. To assess MSI's product differences, start with motherboards that share the same chipset and form factor at similar prices, then compare expandability, ports, and warranty."
                )}
              </p>
            </Block>
            <Block title={tr("共同業務案例：B850 主機板", "Shared Segment: B850 Motherboards")}>
  <div style={{ overflowX: "auto" }}>
    <table>
      <thead>
        <tr>
          <th scope="col">{tr("比較項目", "Metric")}</th>
          <th scope="col">MSI</th>
          <th scope="col">GIGABYTE</th>
          <th scope="col">ASUS</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">{tr("型號與官方規格", "Model and official specs")}</th>
          <td><a href="https://tw.msi.com/Motherboard/MAG-B850-TOMAHAWK-MAX-WIFI/Specification">MAG B850 TOMAHAWK MAX WIFI</a></td>
          <td><a href="https://www.gigabyte.com/tw/Motherboard/B850-AORUS-ELITE-WIFI7-rev-1x/sp">B850 AORUS ELITE WIFI7 (Rev. 1.x)</a></td>
          <td><a href="https://www.asus.com/tw/motherboards-components/motherboards/tuf-gaming/tuf-gaming-b850-plus-wifi/techspec/">TUF GAMING B850-PLUS WIFI</a></td>
        </tr>
        <tr>
          <th scope="row">{tr("M.2 SSD 插槽數", "M.2 SSD slots")}</th>
          <td>4</td>
          <td>3</td>
          <td>3</td>
        </tr>
        <tr>
          <th scope="row">{tr("有線網路規格", "Ethernet link speed")}</th>
          <td>5 Gbps</td>
          <td>2.5 Gbps</td>
          <td>2.5 Gbps</td>
        </tr>
      </tbody>
    </table>
  </div>
  <p className="pg-note">
    {tr(
      "三款皆為 AMD B850、ATX。MSI 在本組多一個 M.2 SSD 插槽，並提供 5 GbE，適合有多顆 SSD 或高速區網需求的買家。M.2 可用頻寬受 CPU 與插槽配置影響，請見官方規格。",
      "All three use AMD B850 and ATX. MSI offers one additional M.2 SSD slot and 5 GbE in this comparison, useful for buyers who need multiple SSDs or a faster local network. M.2 bandwidth depends on CPU and slot configuration."
    )}
  </p>
  <p className="pg-note">
    {tr("來源：三家台灣官網，查詢日期 2026-12-13。", "Source: Taiwan manufacturer websites, accessed 2026-12-13.")}
  </p>
</Block>
            <CompetitorComparison annual={annual} />

            <Block title={tr("競爭壓力（白話）", "Competitive pressure in plain words")}>
              <p><Statement type="interpretation" /> {pick(a.porters_five_forces, "plain_language_summary")}</p>
              <div className="pg-two">
                {a.porters_five_forces.forces?.map((f) => (
                  <div className="pg-card" key={f.force_en}>
                    <h5>{pick(f, "force")} <span className="pg-badge">{lang === "en" ? f.intensity : f.intensity_zh}</span></h5>
                    <p>{pick(f, "rationale")}</p>
                  </div>
                ))}
              </div>
            </Block>
          </>
        );
      }}
    </LoadGate>
  );
}

/* ───────────── Company (operational) ───────────── */

const OP_SECTIONS = [
  ["history_and_overview", "公司沿革與概況", "History and overview"],
  ["products_and_services", "主要產品與服務", "Products and services"],
  ["segment_and_geographic_breakdown", "各業務與地區營收", "Revenue by segment and region"],
  ["major_customers", "主要客戶", "Major customers"],
  ["assets_rd_and_resources", "資產、研發與資源", "Assets, R&D and resources"],
  ["recent_developments_and_strategy", "近期發展與策略", "Recent developments and strategy"],
];

export function OperationPage() {
  const state = useJson("company_operational.json");
  return (
    <LoadGate state={state}>
      {(d) => {
        const ev = Object.fromEntries((d.evidence_sources || []).map((e) => [e.id, e]));
        return (
          <>
            <PageIntro updated={d.metadata?.last_checked}>{pick(d.analysis, "executive_summary")}</PageIntro>
            <p className="pg-note">
              {tr("文字最後改寫：", "Text last rewritten: ")}{formatDate(d.metadata?.last_rewritten)}
            </p>
            {OP_SECTIONS.map(([key, zh, en]) => {
              const s = d.analysis[key];
              if (!s) return null;
              const text = pick(s, "summary");
              const missing = String(s.status || s.data_quality).toLowerCase() === "unavailable";
              return (
                <Block title={tr(zh, en)} key={key}>
                  <div className="pg-badges">
                    <Statement type={statementOf(text)} />
                    <Quality value={s.data_quality} />
                  </div>
                  <p>{stripLead(text)}</p>
                  {missing && (
                    <p className="pg-caveat">
                      {tr("公開資料中查無此項，因此不提供數字。", "Not found in the public sources checked, so no figure is shown.")}
                    </p>
                  )}
                  <ul className="pg-sources">
                    {s.evidence_ids?.map((id) => ev[id] && (
                      <li key={id}>
                        <SourceType value={ev[id].source_type} />{" "}
                        <SourceLink name={ev[id].source_name} url={ev[id].source_url} />
                        <span> · {ev[id].published_or_updated}</span>
                      </li>
                    ))}
                  </ul>
                </Block>
              );
            })}
          </>
        );
      }}
    </LoadGate>
  );
}
