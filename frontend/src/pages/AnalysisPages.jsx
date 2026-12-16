import { tr, pick, getLang } from "../i18n.jsx";
import {
  useJson, LoadGate, Quality, Statement, Impact, SourceType, SourceLink,
  PageIntro, Block, ReadMore, formatDate,
} from "./Shared.jsx";

const val = (rec, section, key) => {
  const v = rec?.[section]?.[key]?.value;
  return v === null || v === undefined || !Number.isFinite(Number(v)) ? null : Number(v);
};
const latestYear = (records) => Math.max(...records.map((r) => r.year));
const lead = /^\s*(Fact|Interpretation)\s*[:：]\s*|^\s*(事實|推論)\s*[（(][^）)]*[）)]\s*[:：]\s*/;
// Also drop a raw leading "Unavailable ..." label: the badge and note already say it.
const unavailLead = /^\s*Unavailable(?:\s+in public seed summary)?\s*[.:：]?\s*(?:[（(][^）)]*[）)])?\s*[。.]?\s*/;
const stripLead = (t) => (t ? t.replace(lead, "").replace(unavailLead, "") : t);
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
      {Array.isArray(facts) && facts.length > 0 && (
        <>
          <h6>{tr("事實依據", "Facts")}</h6>
          <ul>{facts.map((f, idx) => <li key={idx}>{f}</li>)}</ul>
        </>
      )}
      {implication && (
        <>
          <h6>{tr("對微星的影響", "Impact on MSI")}</h6>
          <p><ReadMore text={implication} maxChars={260} /></p>
        </>
      )}
      {response && (
        <>
          <h6>{tr("策略應對", "Strategic response")}</h6>
          <p><ReadMore text={response} maxChars={260} /></p>
        </>
      )}
      {uncertainty && (
        <>
          <h6>{tr("不確定性", "Uncertainties")}</h6>
          <p><ReadMore text={uncertainty} maxChars={260} /></p>
        </>
      )}
      {item.evidence_refs?.length > 0 && (
        <>
          <h6>{tr("資料來源", "Sources")}</h6>
          <ul className="pg-sources">
            {item.evidence_refs.map((r) => (
              <li key={r.evidence_id}>
                <SourceLink name={r.source_name} url={/^https?:/.test(r.source_url) ? r.source_url : ""} />
                {r.source_date && r.source_date !== "None" && <span> · {r.source_date}</span>}
              </li>
            ))}
          </ul>
        </>
      )}
    </article>
  );
}

export function PestelPage({ lang }) {
  const state = useJson("pestel_analysis.json");
  return (
    <LoadGate state={state}>
      {(d) => {
        const factors = d.factors || [];
        return (
          <>
            <PageIntro updated={d.metadata?.generated_at}>
              {tr(
                "檢視影響微星科技（2377）與同業的總體環境因素，區分事實與推論。",
                "Macro-environmental factors affecting MSI (2377) and peers, separating facts from interpretations."
              )}
            </PageIntro>
            <PestelSummary factors={factors} />
            {factors.map((f) => (
              <details className="pg-fold" id={`pestel-${f.factor}`} key={f.factor} open>
                <summary>{tr(f.factor_zh, FACTOR_EN[f.factor] || f.factor)}</summary>
                <div className="pg-fold-body">
                  {(f.items || []).map((item, idx) => (
                    <PestelItem item={item} lang={lang} key={item.id || idx} />
                  ))}
                </div>
              </details>
            ))}
          </>
        );
      }}
    </LoadGate>
  );
}

/* ───────────── Industry & Competitors ───────────── */

const COMPETITORS = [
  {
    code: "2357",
    en: "ASUS",
    zh: "華碩",
    why_en: "Direct competitor in gaming laptops, motherboards, graphics cards, and PC hardware.",
    why_zh: "在電競筆電、主機板、顯示卡與 PC 硬體領域直接競爭。",
    limit_en: "Broader consumer and commercial PC/device footprint.",
    limit_zh: "消費性與商用 PC／裝置布局較廣。",
  },
  {
    code: "2376",
    en: "GIGABYTE",
    zh: "技嘉",
    why_en: "Direct competitor in motherboards, graphics cards, gaming systems, and server hardware.",
    why_zh: "在主機板、顯示卡、電競系統與伺服器硬體領域直接競爭。",
    limit_en: "Different revenue mix across motherboards, GPUs, and servers.",
    limit_zh: "主機板、顯示卡與伺服器之營收結構略有差異。",
  },
];

function CompetitorComparison({ annual }) {
  if (!Array.isArray(annual) || annual.length === 0) return null;
  const yr = latestYear(annual);
  const rows = [2377, 2357, 2376].map((code) => {
    const rec = annual.find((r) => r.company_code === String(code) && Number(r.year) === yr) || {};
    return {
      code,
      name: code === 2377 ? tr("微星 MSI", "MSI") : code === 2357 ? tr("華碩 ASUS", "ASUS") : tr("技嘉 GIGABYTE", "GIGABYTE"),
      rev: val(rec, "performance", "revenue"),
      gm: val(rec, "performance", "gross_margin_percent"),
      opm: val(rec, "performance", "operating_margin_percent"),
    };
  });

  return (
    <Block
      title={tr(`同業財務快照（${yr} 年）`, `Peer snapshot (${yr})`)}
      sub={tr("與年度財務分析使用相同底層資料。", "Uses the same underlying annual dataset as the financial tab.")}
    >
      <div className="pg-scroll">
        <table className="pg-table">
          <thead>
            <tr>
              <th>{tr("公司", "Company")}</th>
              <th>{tr("營收（億元）", "Revenue (NT$ 100M)")}</th>
              <th>{tr("毛利率", "Gross margin")}</th>
              <th>{tr("營業利益率", "Operating margin")}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.code}>
                <td><strong>{r.name}</strong> <span className="pg-code">{r.code}</span></td>
                <td>{r.rev === null ? "—" : (r.rev / 100000).toFixed(2)}</td>
                <td>{r.gm === null ? "—" : `${r.gm.toFixed(2)}%`}</td>
                <td>{r.opm === null ? "—" : `${r.opm.toFixed(2)}%`}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Block>
  );
}

export function IndustryPage({ annual, lang }) {
  const state = useJson("industry_analysis.json");
  // Weekly AI text; until the first successful run the team text above is shown.
  const ai = useJson("competitor_analysis.json").data;
  return (
    <LoadGate state={state}>
      {(d) => {
        const a = d.analysis;
        const def = a.industry_definition || {};
        return (
          <>
            <PageIntro updated={d.metadata?.last_checked}>
              <ReadMore text={pick(a, "executive_summary")} maxChars={280} />
            </PageIntro>
            <p className="pg-note">
              {tr("文字最後改寫：", "Text last rewritten: ")}{formatDate(d.metadata?.last_rewritten)} · {tr("來源證據", "evidence items")}: {d.metadata?.input_evidence_count}
            </p>

            <Block title={tr("產業定義", "What industry is this?")}>
              <p>
                <Statement type={statementOf(pick(def, "summary"))} />{" "}
                <ReadMore text={stripLead(pick(def, "summary"))} maxChars={240} />
              </p>
              <ul className="pg-chips">
                {(lang === "en" ? def.core_segments_en : def.core_segments_zh)?.map((s) => <li key={s}>{s}</li>)}
              </ul>
            </Block>

            <Block title={tr("市場規模與成長", "Market size and growth")}>
              <p><ReadMore text={pick(a.market_size_and_growth, "summary")} maxChars={250} /></p>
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
                  <p><Statement type="fact" /> <ReadMore text={pick(t, "fact")} maxChars={220} /></p>
                  <p><Statement type="interpretation" /> <ReadMore text={pick(t, "interpretation_for_msi")} maxChars={220} /></p>
                  <p className="pg-src"><SourceType value={t.source_type} /> <SourceLink name={t.source_name} url={t.source_url} /></p>
                </article>
              ))}
            </Block>

            <Block title={tr("競爭者", "Competitors")}
                   sub={tr("競爭者為團隊指定；理由與比較限制如下。", "Competitors are chosen by the team. The reason for each and the limits of the comparison are shown below.")}>
              <div className="pg-two">
                {COMPETITORS.map((c) => {
                  const t = { ...c, ...ai?.competitors?.[c.code] };
                  return (
                    <div className="pg-card" key={c.code}>
                      <h5>{tr(c.zh, c.en)} <span className="pg-code">{c.code}</span></h5>
                      <p>{tr(t.why_zh, t.why_en)}</p>
                      {t.comparison_zh && <p>{tr(t.comparison_zh, t.comparison_en)}</p>}
                      <p className="pg-caveat"><span className="pg-label">{tr("比較限制", "Limit")}</span> {tr(t.limit_zh, t.limit_en)}</p>
                    </div>
                  );
                })}
              </div>
              <p className="pg-note">
                {ai ? (
                  <>
                    <Statement type="interpretation" />{" "}
                    {tr("AI 撰寫，每週更新。最後改寫：", "Written by AI, updated weekly. Last rewritten: ")}
                    {formatDate(ai.generated_at)} · {ai.model}
                  </>
                ) : (
                  <>
                    <SourceType value="Manually entered" />{" "}
                    {tr("依產品需求文件第 14 節。", "From PRD section 14.")}
                  </>
                )}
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
              <p><Statement type="interpretation" /> <ReadMore text={pick(a.porters_five_forces, "plain_language_summary")} maxChars={240} /></p>
              <div className="pg-two">
                {a.porters_five_forces.forces?.map((f) => (
                  <div className="pg-card" key={f.force_en}>
                    <h5>{pick(f, "force")} <span className="pg-badge">{lang === "en" ? f.intensity : f.intensity_zh}</span></h5>
                    <p><ReadMore text={pick(f, "rationale")} maxChars={200} /></p>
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
  ["major_customers", "客戶與銷售通路", "Customers and sales channels"],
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
            <PageIntro updated={d.metadata?.last_checked}>
              <ReadMore text={pick(d.analysis, "executive_summary")} maxChars={280} />
            </PageIntro>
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
                  <p><ReadMore text={stripLead(text)} maxChars={260} /></p>
                  {missing && (
                    <p className="pg-caveat">
                      {tr(
                        "此項屬非公開或公開摘要未揭露的資訊，為避免臆測，本站不提供數字。",
                        "This is not disclosed in the public filings we checked. To avoid guessing, no figure is shown."
                      )}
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
