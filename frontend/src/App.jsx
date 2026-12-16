import { useEffect, useRef, useState } from "react";
import "./App.css";
import "./pages.css";
import { tr, locale, usePrefs } from "./i18n.jsx";
import { ReadMore } from "./pages/Shared.jsx";
import "./theme-dark.css";
import "./redesign.css";
import NavIcon from "./NavIcon.jsx";
import HeroArt from "./HeroArt.jsx";
import { PestelPage, IndustryPage, OperationPage } from "./pages/AnalysisPages.jsx";
import { InsightsPage, JobsPage } from "./pages/InsightsJobs.jsx";
import { SourcesPage } from "./pages/SourcesPage.jsx";
import { TeamPage, TEAM, INSTRUCTOR, TEAM_JOURNEY } from "./pages/TeamPage.jsx";
import { GlossaryPage, GLOSSARY, CATEGORIES as GLOSSARY_CATEGORIES } from "./pages/GlossaryPage.jsx";
import RevenueChart from "./RevenueChart.jsx";

const navigation = [
  { id: "overview", label: "總覽", icon: "▦" },
  { id: "pestel", label: "總體環境分析", icon: "◈" },
  { id: "industry", label: "產業與競爭者", icon: "◇" },
  { id: "operation", label: "營運分析", icon: "▤" },
  { id: "financial", label: "財務分析", icon: "▥" },
  { id: "insights", label: "商業洞察", icon: "✧" },
  { id: "jobs", label: "職缺分析", icon: "♙" },
  { id: "sources", label: "資料來源", icon: "▧" },
  { id: "glossary", label: "名詞解釋", en: "Glossary", icon: "§" },
  { id: "team", label: "團隊成員", en: "Team Member", icon: "☺" },
];

const navLabel = (item) => tr(item.label, item.en);

const companies = [
  { name: "微星科技 MSI", code: "2377", role: "目標公司" },
  { name: "華碩 ASUS", code: "2357", role: "競爭者" },
  { name: "技嘉科技 GIGABYTE", code: "2376", role: "競爭者" },
];

const companyColors = {
  "2377": "var(--c-2377)",
  "2357": "var(--c-2357)",
  "2376": "var(--c-2376)",
};

const lineDash = { "2377": undefined, "2357": "7 4", "2376": "2 4" };

const years = [2021, 2022, 2023, 2024, 2025];

const ratioMetrics = [
  {
    key: "roa_percent",
    label: "資產報酬率 ROA",
    unit: "%",
    description: "衡量企業運用資產創造獲利的能力",
    section: "ratios",
  },
  {
    key: "roe_percent",
    label: "股東權益報酬率 ROE",
    unit: "%",
    description: "衡量企業運用股東權益創造獲利的能力",
    section: "ratios",
  },
  {
    key: "inventory_turnover",
    label: "存貨週轉率",
    unit: "次",
    description: "衡量企業存貨轉換為銷售成本的速度",
    section: "ratios",
  },
  {
    key: "receivables_turnover",
    label: "應收帳款週轉率",
    unit: "次",
    description: "衡量企業收回應收帳款的效率",
    section: "ratios",
  },
  {
    key: "total_asset_turnover",
    label: "總資產週轉率",
    unit: "次",
    description: "衡量企業運用總資產創造營收的效率",
    section: "ratios",
  },
];

function getValue(record, section, key) {
  const value = record?.[section]?.[key]?.value;
  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return null;
  }
  return Number(value);
}

function formatRevenue(value) {
  if (value === null || value === undefined) return "—";

  return (Number(value) / 100000).toLocaleString(locale(), {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

function formatNumber(value, decimals = 2) {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return "—";
  }
  return Number(value).toFixed(decimals);
}

function formatPercent(value) {
  if (value === null || value === undefined) return "—";
  return `${Number(value).toFixed(2)}%`;
}

/* ---------- Audio Guide ---------- */

const DOC_FILES = {
  pestel: "pestel_analysis.json",
  industry: "industry_analysis.json",
  operation: "company_operational.json",
  insights: "financial_insights.json",
  jobs: "job_openings.json",
  news: "company_news.json",
};

const SHORT_NAMES = {
  "2377": { zh: "微星", en: "MSI" },
  "2357": { zh: "華碩", en: "ASUS" },
  "2376": { zh: "技嘉", en: "GIGABYTE" },
};

function pickVoice(lang, voices) {
  if (!voices || !voices.length) return null;

  if (lang === "en") {
    // Preset: British-Male (e.g. "Google UK English Male", Microsoft George / Ryan, Apple Daniel)
    const enGbVoices = voices.filter((v) => /en[-_]GB/i.test(v.lang));
    const maleHints = /(\bmale\b|daniel|george|arthur|oliver|ryan|thomas|james|alfie|noah|rishi)/i;
    const femaleHints = /(female|sonia|libby|hazel|kate|serena|martha|amy|emma|susan|maisie|mia|stephanie)/i;

    const britMale =
      enGbVoices.find((v) => /uk english male/i.test(v.name)) ||
      enGbVoices.find((v) => maleHints.test(v.name) && !femaleHints.test(v.name)) ||
      enGbVoices.find((v) => !femaleHints.test(v.name));
    if (britMale) return britMale;
    if (enGbVoices[0]) return enGbVoices[0];

    return (
      voices.find((v) => maleHints.test(v.name) && !femaleHints.test(v.name) && /^en/i.test(v.lang)) ||
      voices.find((v) => /^en/i.test(v.lang)) ||
      voices[0]
    );
  }

  // Preset: Taiwan-Yating (Microsoft Yating on Edge/Windows). Falls back to other zh-TW voices.
  const zhTwVoices = voices.filter((v) => /zh[-_](TW|Hant)/i.test(v.lang));
  const yating =
    zhTwVoices.find((v) => /yating/i.test(v.name)) ||
    voices.find((v) => /yating/i.test(v.name)) ||
    zhTwVoices.find((v) => /(hsin-yi|mei-jia|taiwan)/i.test(v.name));
  if (yating) return yating;
  if (zhTwVoices[0]) return zhTwVoices[0];

  return voices.find((v) => /^zh/i.test(v.lang)) || voices[0];
}

/* Split text into sentences (keeps decimals such as 2301.9 intact). */
function splitSentences(text) {
  return String(text || "")
    .replace(/\b(U\.S|e\.g|i\.e|vs|Inc|Co|Ltd|No|St)\./g, "$1\u0001")
    .replace(/([。！？；])/g, "$1\n")
    .replace(/([.!?])\s+/g, "$1\n")
    .split("\n")
    .map((s) => s.replace(/\u0001/g, ".").trim())
    .filter(Boolean);
}

/* Make source labels sound natural when read aloud. */
function speakable(text, L) {
  let s = String(text || "");
  s = s.replace(/(事實|推論)（(Fact|Interpretation)）：?/g, (m, zh) => (zh === "推論" ? "推論：" : ""));
  s = s.replace(/\bFact:\s*/g, "").replace(/\bInterpretation:\s*/g, "Interpretation: ");
  s = s.replace(/\bUnavailable\b/g, L ? "unavailable" : "無資料");
  // Chinese voices read "AI" as one syllable ("ai"); say the full word instead.
  if (!L) s = s.replace(/\bAI\b/g, "人工智慧");
  return s;
}

/* Pack sentences into chunks, because browsers cut off long utterances. */
function chunkText(text, maxLen) {
  const chunks = [];
  let current = "";
  const pieces = splitSentences(text).flatMap((sentence) =>
    sentence.length > maxLen
      ? sentence
          .replace(/([,;，；、])\s*/g, "$1\n")
          .split("\n")
          .map((x) => x.trim())
          .filter(Boolean)
      : [sentence]
  );
  for (const sentence of pieces) {
    if (current && (current + " " + sentence).length > maxLen) {
      chunks.push(current);
      current = sentence;
    } else {
      current = current ? `${current} ${sentence}` : sentence;
    }
  }
  if (current) chunks.push(current);
  return chunks;
}

/* Shorten a long paragraph at a sentence boundary. */
function brief(text, max = 360) {
  const clean = String(text || "").replace(/\s+/g, " ").trim();
  if (clean.length <= max) return clean;
  let out = "";
  for (const sentence of splitSentences(clean)) {
    if (out && (out + " " + sentence).length > max) break;
    out = out ? `${out} ${sentence}` : sentence;
  }
  return out || clean.slice(0, max);
}

function buildNarrations({ L, docs, annual, revenue, period }) {
  const T = (zh, en) => (L ? en : zh);
  const pk = (obj, base) =>
    obj ? (L ? obj[`${base}_en`] ?? obj[`${base}_zh`] : obj[`${base}_zh`] ?? obj[`${base}_en`]) : undefined;
  const cn = (code) => SHORT_NAMES[code]?.[L ? "en" : "zh"] || code;
  const ensureEnd = (s) => (/[。.!?！？]$/.test(s) ? s : s + T("。", "."));
  const joinList = (items) =>
    (items || []).filter(Boolean).map((s) => ensureEnd(String(s).trim())).join(" ");

  // Money: values are in NT$ thousands.
  const money = (v) =>
    v === null || v === undefined
      ? T("無資料", "not available")
      : T(`${(v / 100000).toFixed(1)} 億元`, `${(v / 1000000).toFixed(1)} billion NT dollars`);
  const chg = (v, zhWord) =>
    v === null || v === undefined
      ? T("無資料", "n/a")
      : T(
          `${zhWord}${Number(v) < 0 ? "減" : "增"} ${Math.abs(Number(v)).toFixed(2)}%`,
          `${Number(v) < 0 ? "down" : "up"} ${Math.abs(Number(v)).toFixed(2)}%`
        );
  const pct = (v) => (v === null || v === undefined ? T("無資料", "n/a") : `${Number(v).toFixed(2)}%`);
  const num = (v) => (v === null || v === undefined ? T("無資料", "n/a") : Number(v).toFixed(2));
  const val = (code, year, section, key) =>
    getValue(
      annual.find((r) => r.company_code === code && Number(r.year) === year),
      section,
      key
    );
  const hasAnnual = annual.length > 0;

  /* ----- shared calculated facts about the annual data ----- */
  const financialFacts = () => {
    if (!hasAnnual) return "";
    const parts = [];
    const r21 = val("2377", 2021, "performance", "revenue");
    const r25 = val("2377", 2025, "performance", "revenue");
    const yearsRev = years
      .map((y) => ({ y, v: val("2377", y, "performance", "revenue") }))
      .filter((x) => x.v !== null);
    const low = yearsRev.reduce((a, b) => (b.v < a.v ? b : a), yearsRev[0] || { v: Infinity });
    parts.push(
      T(
        `微星 2021 年營收為 ${money(r21)}，2025 年為 ${money(r25)}。${yearsRev.length ? `期間營收低點出現在 ${low.y} 年，為 ${money(low.v)}。` : ""}`,
        `MSI revenue was ${money(r21)} in 2021 and ${money(r25)} in 2025.${yearsRev.length ? ` The low point was ${low.y}, at ${money(low.v)}.` : ""}`
      )
    );
    parts.push(
      T(
        `毛利率從 ${pct(val("2377", 2021, "performance", "gross_margin_percent"))} 變為 ${pct(val("2377", 2025, "performance", "gross_margin_percent"))}；營業利益率從 ${pct(val("2377", 2021, "performance", "operating_margin_percent"))} 變為 ${pct(val("2377", 2025, "performance", "operating_margin_percent"))}；淨利率從 ${pct(val("2377", 2021, "performance", "net_margin_percent"))} 變為 ${pct(val("2377", 2025, "performance", "net_margin_percent"))}。`,
        `Gross margin moved from ${pct(val("2377", 2021, "performance", "gross_margin_percent"))} to ${pct(val("2377", 2025, "performance", "gross_margin_percent"))}, operating margin from ${pct(val("2377", 2021, "performance", "operating_margin_percent"))} to ${pct(val("2377", 2025, "performance", "operating_margin_percent"))}, and net margin from ${pct(val("2377", 2021, "performance", "net_margin_percent"))} to ${pct(val("2377", 2025, "performance", "net_margin_percent"))}.`
      )
    );
    parts.push(
      T(
        `2025 年微星基本每股盈餘為 ${num(val("2377", 2025, "performance", "basic_eps"))} 元，資產報酬率 ROA 從 ${pct(val("2377", 2021, "ratios", "roa_percent"))} 變為 ${pct(val("2377", 2025, "ratios", "roa_percent"))}，股東權益報酬率 ROE 從 ${pct(val("2377", 2021, "ratios", "roe_percent"))} 變為 ${pct(val("2377", 2025, "ratios", "roe_percent"))}。`,
        `MSI basic EPS in 2025 was ${num(val("2377", 2025, "performance", "basic_eps"))} NT dollars. Return on assets moved from ${pct(val("2377", 2021, "ratios", "roa_percent"))} to ${pct(val("2377", 2025, "ratios", "roa_percent"))}, and return on equity from ${pct(val("2377", 2021, "ratios", "roe_percent"))} to ${pct(val("2377", 2025, "ratios", "roe_percent"))}.`
      )
    );
    return parts.join(" ");
  };

  const narrate = {};

  /* ----- Overview ----- */
  narrate.overview = () => {
    const rec = (code) => revenue.find((r) => r.company_code === code);
    const projectNarration = () => {
      const pc = getProjectContent(T);
      return [
        T("專案簡介。", "Project summary."),
        ...pc.paragraphs,
        T("基本設定：", "Key settings: ") +
          pc.facts.map((f) => `${f.label}${T("：", ": ")}${f.value}`).join(T("；", "; ")) +
          T("。", "."),
        T("本平台涵蓋：", "The platform covers: ") + pc.covers.join(T("、", ", ")) + T("。", "."),
        T(
          `目標使用者共有 ${pc.users.length} 類。`,
          `There are ${pc.users.length} target user groups.`
        ),
        ...pc.users.map((u, i) =>
          T(`第 ${i + 1} 類，${u.title}：${u.text}`, `Number ${i + 1}, ${u.title}: ${u.text}`)
        ),
      ].join(" ");
    };
    const msi = rec("2377");
    const lines = [
      T(
        "這是微星科技，股票代號 2377 的企業分析與商業情報平台，並與同業華碩及技嘉進行比較。",
        "This is a company analysis and business intelligence platform for MSI, stock code 2377, compared with its peers ASUS and GIGABYTE."
      ),
      projectNarration(),
      T(`目前顯示的月營收資料年月為 ${period}。`, `The monthly revenue data shown is for ${period}.`),
    ];
    if (msi) {
      lines.push(
        T(
          `微星最新月營收為 ${money(msi.monthly_revenue)}，較上月${chg(msi.month_growth_percent, "")}，較去年同月${chg(msi.year_growth_percent, "")}，今年累計營收 ${money(msi.year_to_date_revenue)}。`,
          `MSI's latest monthly revenue is ${money(msi.monthly_revenue)}, ${chg(msi.month_growth_percent)} from the previous month and ${chg(msi.year_growth_percent)} from a year earlier, with year-to-date revenue of ${money(msi.year_to_date_revenue)}.`
        )
      );
    }
    const peers = ["2357", "2376"].map(rec).filter(Boolean);
    peers.forEach((p) =>
      lines.push(
        T(
          `${cn(p.company_code)}最新月營收為 ${money(p.monthly_revenue)}，較去年同月${chg(p.year_growth_percent, "")}。`,
          `${cn(p.company_code)} reported ${money(p.monthly_revenue)}, ${chg(p.year_growth_percent)} from a year earlier.`
        )
      )
    );
    const all = ["2377", "2357", "2376"].map(rec).filter(Boolean);
    if (all.length > 1) {
      const top = all.reduce((a, b) => (b.monthly_revenue > a.monthly_revenue ? b : a));
      lines.push(
        T(
          `三家公司中，最新月營收最高的是${cn(top.company_code)}。`,
          `Among the three companies, ${cn(top.company_code)} had the highest monthly revenue.`
        )
      );
    }
    lines.push(
      T(
        "營收趨勢圖可以看到三家公司的月營收走勢。這個網站依序涵蓋：總體環境分析、產業與競爭者、營運分析、財務分析、商業洞察、職缺分析與資料來源。",
        "The revenue trend chart shows the monthly revenue path of all three companies. This site covers, in order: PESTEL, industry and competitors, operations, financials, business insights, jobs, and data sources."
      )
    );
    return lines.join(" ");
  };

  /* ----- PESTEL ----- */
  narrate.pestel = () => {
    const d = docs.pestel;
    if (!d) return T("總體環境分析資料尚未載入。", "The PESTEL data has not loaded yet.");
    const lines = [
      T(
        `總體環境分析採用 PESTEL 架構，從政治、經濟、社會、科技、環境與法律六個面向，評估外部環境對微星的影響。${d.metadata?.input_evidence_count ? `本分析共使用 ${d.metadata.input_evidence_count} 筆輸入證據，` : ""}AI 只依據證據解釋，不自行補造事實。`,
        `The PESTEL analysis looks at six outside forces on MSI: political, economic, social, technological, environmental, and legal.${d.metadata?.input_evidence_count ? ` It uses ${d.metadata.input_evidence_count} pieces of input evidence,` : ""} and the AI only interprets the evidence rather than inventing facts.`
      ),
    ];
    const tally = { Opportunity: 0, Threat: 0, Unclear: 0 };
    const perFactor = [];
    (d.factors || []).forEach((f) => {
      const own = { Opportunity: 0, Threat: 0 };
      (f.items || []).forEach((i) => {
        if (tally[i.impact] !== undefined) tally[i.impact] += 1;
        if (own[i.impact] !== undefined) own[i.impact] += 1;
      });
      perFactor.push({ name: T(f.factor_zh, f.factor), ...own });
      const summary = L ? f.executive_summary_en : f.executive_summary;
      lines.push(
        T(`${f.factor_zh}面向。`, `${f.factor} factor.`) +
          " " +
          brief(summary || f.executive_summary || f.executive_summary_en, 430)
      );
    });
    const topThreat = perFactor.reduce((x, y) => (y.Threat > x.Threat ? y : x), perFactor[0] || { Threat: 0, name: "" });
    const topOpp = perFactor.reduce((x, y) => (y.Opportunity > x.Opportunity ? y : x), perFactor[0] || { Opportunity: 0, name: "" });
    lines.push(
      T(
        `整體來看，共有 ${tally.Opportunity} 項機會、${tally.Threat} 項威脅，另有 ${tally.Unclear} 項影響方向不明確。${topThreat.Threat ? `威脅最集中在${topThreat.name}面向，共 ${topThreat.Threat} 項；` : ""}${topOpp.Opportunity ? `機會最多的是${topOpp.name}面向，共 ${topOpp.Opportunity} 項。` : ""}`,
        `Overall, there are ${tally.Opportunity} opportunities, ${tally.Threat} threats, and ${tally.Unclear} items with an unclear direction. ${topThreat.Threat ? `Threats are most concentrated in the ${topThreat.name} factor, with ${topThreat.Threat}. ` : ""}${topOpp.Opportunity ? `Opportunities are most numerous in the ${topOpp.name} factor, with ${topOpp.Opportunity}.` : ""}`
      )
    );
    return lines.join(" ");
  };

  /* ----- Industry ----- */
  narrate.industry = () => {
    const a = docs.industry?.analysis;
    if (!a) return T("產業分析資料尚未載入。", "The industry data has not loaded yet.");
    const lines = [brief(pk(a, "executive_summary"), 520)];
    const def = pk(a.industry_definition, "summary");
    if (def) lines.push(T("產業定義：", "Industry definition: ") + brief(def, 260));
    (a.market_size_and_growth?.metrics || []).forEach((m) =>
      lines.push(`${pk(m, "metric_name")}${T("：", ": ")}${pk(m, "value")}${T("。", ".")}`)
    );
    const trends = a.key_industry_trends || [];
    if (trends.length) {
      const dir = { opportunity: T("機會", "an opportunity"), threat: T("威脅", "a threat"), mixed: T("利弊參半", "mixed") };
      lines.push(T(`三項主要產業趨勢：`, `Key industry trends:`));
      trends.forEach((t) =>
        lines.push(
          T(
            `${pk(t, "trend_title")}，對微星而言屬於${dir[t.impact_direction] || t.impact_direction}。${brief(pk(t, "interpretation_for_msi"), 220)}`,
            `${pk(t, "trend_title")}, which is ${dir[t.impact_direction] || t.impact_direction} for MSI. ${brief(pk(t, "interpretation_for_msi"), 220)}`
          )
        )
      );
    }
    const forces = a.porters_five_forces?.forces || [];
    if (forces.length) {
      lines.push(
        T("波特五力分析：", "Porter's five forces: ") +
          forces.map((f) => `${pk(f, "force")} ${T("強度", "is")} ${L ? f.intensity : f.intensity_zh || f.intensity}`).join(T("；", "; ")) +
          T("。", ".")
      );
      lines.push(brief(pk(a.porters_five_forces, "plain_language_summary"), 380));
    }
    if (hasAnnual) {
      lines.push(
        T(
          `從 2025 年營收規模來看，微星為 ${money(val("2377", 2025, "performance", "revenue"))}，華碩為 ${money(val("2357", 2025, "performance", "revenue"))}，技嘉為 ${money(val("2376", 2025, "performance", "revenue"))}。`,
          `By 2025 revenue, MSI had ${money(val("2377", 2025, "performance", "revenue"))}, ASUS ${money(val("2357", 2025, "performance", "revenue"))}, and GIGABYTE ${money(val("2376", 2025, "performance", "revenue"))}.`
        )
      );
    }
    return lines.join(" ");
  };

  /* ----- Operations ----- */
  narrate.operation = () => {
    const a = docs.operation?.analysis;
    if (!a) return T("營運分析資料尚未載入。", "The operations data has not loaded yet.");
    const lines = [brief(pk(a, "executive_summary"), 520)];
    [
      ["history_and_overview", "公司沿革與概況", "History and overview"],
      ["products_and_services", "產品與服務", "Products and services"],
      ["segment_and_geographic_breakdown", "業務與地區分布", "Segment and geographic breakdown"],
      ["major_customers", "客戶與銷售通路", "Customers and sales channels"],
      ["assets_rd_and_resources", "資產、研發與資源", "Assets, R and D, and resources"],
      ["recent_developments_and_strategy", "近期發展與策略", "Recent developments and strategy"],
    ].forEach(([key, zh, en]) => {
      const text = pk(a[key], "summary");
      if (text) lines.push(`${T(zh, en)}${T("：", ": ")}${brief(text, 320)}`);
    });
    return lines.join(" ");
  };

  /* ----- Financial ----- */
  narrate.financial = () => {
    if (!hasAnnual) return T("年度財務資料尚未載入。", "The annual financial data has not loaded yet.");
    const lines = [
      T(
        "財務分析涵蓋 2021 到 2025 年，比較微星、華碩與技嘉的獲利與經營效率。這些指標由財報原始數據計算而來，不是 AI 預測值。",
        "The financial analysis covers 2021 to 2025 and compares MSI, ASUS, and GIGABYTE on profitability and efficiency. The figures are calculated from the original financial statements, not predicted by AI."
      ),
      financialFacts(),
    ];
    const peerLine = (code) =>
      T(
        `${cn(code)} 2025 年營收 ${money(val(code, 2025, "performance", "revenue"))}，毛利率 ${pct(val(code, 2025, "performance", "gross_margin_percent"))}，淨利率 ${pct(val(code, 2025, "performance", "net_margin_percent"))}，ROE ${pct(val(code, 2025, "ratios", "roe_percent"))}。`,
        `${cn(code)} in 2025: revenue ${money(val(code, 2025, "performance", "revenue"))}, gross margin ${pct(val(code, 2025, "performance", "gross_margin_percent"))}, net margin ${pct(val(code, 2025, "performance", "net_margin_percent"))}, and ROE ${pct(val(code, 2025, "ratios", "roe_percent"))}.`
      );
    lines.push(T("同業比較。", "Peer comparison."), peerLine("2357"), peerLine("2376"));
    lines.push(
      T(
        `在營運效率方面，微星 2025 年存貨週轉率為 ${num(val("2377", 2025, "ratios", "inventory_turnover"))} 次，應收帳款週轉率 ${num(val("2377", 2025, "ratios", "receivables_turnover"))} 次，總資產週轉率 ${num(val("2377", 2025, "ratios", "total_asset_turnover"))} 次。`,
        `On efficiency, MSI's 2025 inventory turnover was ${num(val("2377", 2025, "ratios", "inventory_turnover"))} times, receivables turnover ${num(val("2377", 2025, "ratios", "receivables_turnover"))} times, and total asset turnover ${num(val("2377", 2025, "ratios", "total_asset_turnover"))} times.`
      ),
      T(
        "年度損益採用四季單季損益加總；ROA、ROE 與各項週轉率則使用年初與年末餘額的平均值計算。你可以用頁面下方的年度選單，切換查看不同年度的比較表。",
        "Annual income is the sum of four quarters. ROA, ROE, and the turnover ratios use the average of opening and closing balances. You can use the year selector near the bottom to compare other years."
      )
    );
    return lines.join(" ");
  };

  /* ----- Insights ----- */
  narrate.insights = () => {
    const s = docs.insights?.analysis?.synthesis;
    const pestel = docs.pestel?.factors || [];
    const opp = pestel.reduce((n, f) => n + (f.overall_assessment?.opportunities?.length || 0), 0);
    const thr = pestel.reduce((n, f) => n + (f.overall_assessment?.threats?.length || 0), 0);
    const news = docs.news?.items || [];
    const lines = [
      T(
        "商業洞察整合財務數據、PESTEL 與新聞，歸納微星的優勢、劣勢、機會、威脅與風險。",
        "Business insights combine the financial data, the PESTEL analysis, and company news into strengths, weaknesses, opportunities, threats, and risks for MSI."
      ),
    ];
    if (s) {
      const list = (key) => joinList(s[L ? `${key}_en` : `${key}_zh`] || s[key]);
      lines.push(brief(pk(s, "executive_summary") || s.executive_summary, 600));
      lines.push(T("優勢。", "Strengths. ") + list("msi_strengths"));
      lines.push(T("劣勢。", "Weaknesses. ") + list("msi_weaknesses"));
      if (opp || thr)
        lines.push(T(`機會與威脅取自總體環境分析頁，共有 ${opp} 項機會與 ${thr} 項威脅。`,
          `${opp} opportunities and ${thr} threats are taken from the PESTEL tab.`));
      lines.push(T("主要風險。", "Key risks. ") + list("risks"));
      lines.push(T("與同業比較。", "Compared with competitors. ") + list("peer_comparison"));
      lines.push(T("後續需要持續觀察的項目。", "What to watch. ") + list("watchlist"));
      lines.push(T("這份分析的限制。", "Limitations of this analysis. ") + list("limitations"));
    }
    if (news.length) {
      const msiNews = news.filter((n) => n.company_code === "2377");
      lines.push(
        T(
          `最近蒐集到 ${news.length} 則三家公司的新聞，其中 ${msiNews.length} 則與微星有關。${msiNews.length ? "微星相關新聞包括：" + msiNews.slice(0, 3).map((n) => n.title_zh).join("；") + "。" : ""}`,
          `${news.length} recent news items were collected across the three companies, ${msiNews.length} of them about MSI. The headlines are in Chinese.`
        )
      );
    }
    return lines.join(" ");
  };

  /* ----- Jobs ----- */
  narrate.jobs = () => {
    const d = docs.jobs;
    if (!d) return T("職缺資料尚未載入。", "The jobs data has not loaded yet.");
    const openings = d.verified_sample_openings || [];
    const byCompany = {};
    openings.forEach((o) => {
      byCompany[o.company_code] = (byCompany[o.company_code] || 0) + 1;
    });
    const roles = (d.metadata?.target_roles || []).join(T("、", ", "));
    const lines = [
      T(
        `職缺分析追蹤微星、華碩與技嘉在${d.metadata?.region === "Taiwan" ? "台灣" : d.metadata?.region || ""}的招募訊號，鎖定 ${roles} 等職務類別。最近一次快照日期是 ${d.metadata?.snapshot_date || "—"}。`,
        `The jobs analysis tracks hiring signals at MSI, ASUS, and GIGABYTE in ${d.metadata?.region || "the region"}, focusing on roles such as ${roles}. The latest snapshot is dated ${d.metadata?.snapshot_date || "unknown"}.`
      ),
      T(
        `目前已驗證的職缺範例共 ${openings.length} 筆：` +
          Object.entries(byCompany).map(([c, n]) => `${cn(c)} ${n} 筆`).join("、") +
          "。",
        `There are ${openings.length} verified sample openings: ` +
          Object.entries(byCompany).map(([c, n]) => `${n} at ${cn(c)}`).join(", ") +
          "."
      ),
    ];
    openings.slice(0, 5).forEach((o) =>
      lines.push(
        `${cn(o.company_code)}${T("：", ": ")}${[pk(o, "job_title"), pk(o, "location")].filter(Boolean).join(T("，", ", "))}${T("。", ".")}`
      )
    );
    lines.push(
      T(
        "職缺只包含公開資訊，頁面也提供各公司官方徵才網站與職務搜尋連結，方便進一步查詢。",
        "Only public information is included, and the page links to each company's official career site and role searches for further lookup."
      )
    );
    return lines.join(" ");
  };

  /* ----- Sources ----- */
  narrate.sources = () => {
    const ind = docs.industry?.evidence_sources?.length || 0;
    const ops = docs.operation?.evidence_sources?.length || 0;
    const pes = docs.pestel?.metadata?.input_evidence_count || 0;
    const news = docs.news?.items?.length || 0;
    const jobs = docs.jobs?.verified_sample_openings?.length || 0;
    return T(
      `資料來源頁整理了平台所有資料的出處。目前包含產業分析 ${ind} 筆證據、營運分析 ${ops} 筆證據、總體環境分析 ${pes} 筆證據、${news} 則新聞，以及 ${jobs} 筆已驗證職缺。月營收來自臺灣證券交易所，財務指標由公開財報計算。每筆資料都會標示品質狀態，包括已驗證、計算值、估計值、查無資料與未驗證。AI 撰寫的內容會標示為解釋，與事實分開。月營收、新聞與職缺每天自動檢查更新；產業、營運與商業洞察的 AI 文字每週一重寫；年度財務數字與總體環境分析則固定不變。本網頁僅供學習用途，不構成投資或求職建議。以上就是整個平台的完整導覽。`,
      `The sources page lists where every piece of data comes from. It currently holds ${ind} evidence items for industry, ${ops} for operations, ${pes} for PESTEL, ${news} news items, and ${jobs} verified job openings. Monthly revenue comes from the Taiwan Stock Exchange, and financial metrics are calculated from public filings. Each item carries a quality label: verified, calculated, estimated, unavailable, or unverified. AI-written text is marked as interpretation and kept separate from fact. Revenue, news and job data are checked automatically every day; the AI-written industry, operations and insights text is rewritten every Monday; the annual financial figures and the PESTEL analysis stay fixed. This site is for educational purposes only and is not investment or career advice. That completes the full tour of the platform.`
    );
  };

  /* ----- Team ----- */
  narrate.team = () =>
    T(
      `團隊成員頁列出指導老師${INSTRUCTOR.zh}教授。團隊學習歷程：${TEAM_JOURNEY.zh.join("")}以下是五位小組成員。` +
        TEAM.map((m) => `${m.zh}，${m.en}${m.roleZh ? "，負責" + m.roleZh : ""}`).join("。") +
        "。",
      `The team page lists the instructor, ${INSTRUCTOR.en}. Our team learning journey: ${TEAM_JOURNEY.en.join(" ")} Here are the five group members. ` +
        TEAM.map((m) => `${m.en}${m.roleEn ? ": " + m.roleEn : ""}`).join(". ") +
        "."
    );

  /* ----- Glossary ----- */
  narrate.glossary = () =>
    T(
      `名詞解釋頁收錄 ${GLOSSARY.length} 個平台常用的用語，分成${GLOSSARY_CATEGORIES.map((c) => c.zh).join("、")}共 ${GLOSSARY_CATEGORIES.length} 類。可以用搜尋框輸入中文、英文或縮寫，也可以用分類按鈕快速篩選。每個財務比率都附上本站實際使用的算法，並標示該用語出現在哪些頁面。`,
      `The glossary page explains ${GLOSSARY.length} terms used across the platform, in ${GLOSSARY_CATEGORIES.length} groups: ${GLOSSARY_CATEGORIES.map((c) => c.en).join(", ")}. Use the search box with Chinese, English or an abbreviation, or the category buttons to filter. Each financial ratio shows the formula this site actually uses, and every term links to the pages where it appears.`
    );

  const cleaned = {};
  Object.keys(narrate).forEach((key) => {
    cleaned[key] = () => speakable(narrate[key](), L);
  });
  return cleaned;
}

function AudioGuide({ activePage, lang, revenueData, annualData, dataPeriod, onNavigate }) {
  const [mode, setMode] = useState(null); // null | "page" | "tour"
  const [nowPage, setNowPage] = useState(null);
  const [voices, setVoices] = useState([]);
  const [docs, setDocs] = useState({});
  const runRef = useRef(0);
  const modeRef = useRef(null);
  const utteranceRef = useRef(null);

  const supported =
    typeof window !== "undefined" && "speechSynthesis" in window;

  useEffect(() => {
    if (!supported) return;
    const loadVoices = () => {
      const list = window.speechSynthesis.getVoices();
      if (list && list.length) setVoices(list);
    };
    loadVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;
    return () => {
      runRef.current += 1;
      window.speechSynthesis.onvoiceschanged = null;
      window.speechSynthesis.cancel();
    };
  }, [supported]);

  // Load the datasets the narration reads from.
  useEffect(() => {
    let alive = true;
    Promise.all(
      Object.entries(DOC_FILES).map(([key, file]) =>
        fetch(`${import.meta.env.BASE_URL}data/${file}`)
          .then((r) => (r.ok ? r.json() : null))
          .catch(() => null)
          .then((data) => [key, data])
      )
    ).then((entries) => {
      if (alive) setDocs(Object.fromEntries(entries));
    });
    return () => {
      alive = false;
    };
  }, []);

  // Manual page change stops a single-page reading (a tour changes pages itself).
  useEffect(() => {
    if (!supported || modeRef.current === "tour") return;
    runRef.current += 1;
    modeRef.current = null;
    window.speechSynthesis.cancel();
    setMode(null);
  }, [activePage, supported]);

  // Changing language always stops reading.
  useEffect(() => {
    if (!supported) return;
    runRef.current += 1;
    modeRef.current = null;
    window.speechSynthesis.cancel();
    setMode(null);
  }, [lang, supported]);

  if (!supported) return null;

  const selectedVoice = pickVoice(lang, voices);
  const voicePresetLabel =
    lang === "en"
      ? tr("語音：英式男聲", "Voice: British-Male")
      : tr("語音：台灣雅婷", "Voice: Taiwan-Yating");

  const stopAll = () => {
    runRef.current += 1;
    modeRef.current = null;
    window.speechSynthesis.cancel();
    setMode(null);
    setNowPage(null);
  };

  const startQueue = (nextMode, segments) => {
    window.speechSynthesis.cancel();
    const run = ++runRef.current;
    modeRef.current = nextMode;

    const maxLen = lang === "en" ? 190 : 80;
    const queue = segments.flatMap((segment) =>
      chunkText(segment.text, maxLen).map((text) => ({ page: segment.page, text }))
    );
    if (queue.length === 0) {
      modeRef.current = null;
      return;
    }
    setMode(nextMode);

    let lastPage = null;
    const speakAt = (index) => {
      if (runRef.current !== run) return;
      if (index >= queue.length) {
        modeRef.current = null;
        setMode(null);
        setNowPage(null);
        return;
      }
      const item = queue[index];
      if (item.page !== lastPage) {
        lastPage = item.page;
        setNowPage(item.page);
        if (nextMode === "tour" && onNavigate) onNavigate(item.page);
      }
      const utter = new SpeechSynthesisUtterance(item.text);
      utter.lang = lang === "en" ? "en-GB" : "zh-TW";
      utter.voice = selectedVoice || null;
      utter.rate = 1;
      utter.pitch = lang === "en" ? 0.92 : 1.04;
      utter.onend = () => speakAt(index + 1);
      utter.onerror = (event) => {
        if (runRef.current !== run) return;
        if (event.error === "interrupted" || event.error === "canceled") return;
        stopAll();
      };
      utteranceRef.current = utter;
      window.speechSynthesis.speak(utter);
    };
    speakAt(0);
  };

  const narrations = () =>
    buildNarrations({
      L: lang === "en",
      docs,
      annual: annualData || [],
      revenue: revenueData || [],
      period: dataPeriod,
    });

  const playPage = () => {
    const built = narrations();
    const item = navigation.find((n) => n.id === activePage);
    const label = item ? navLabel(item) : "";
    const body = built[activePage] ? built[activePage]() : "";
    startQueue("page", [{ page: activePage, text: `${label}。 ${body}` }]);
  };

  const nowLabel = nowPage
    ? navLabel(navigation.find((n) => n.id === nowPage) || { label: "" })
    : "";

  return (
    <div className="audio-guide-bar" aria-label={tr("語音導覽", "Audio Guide")}>
      <button
        type="button"
        className={`audio-guide-btn ${mode === "page" ? "playing" : ""}`}
        onClick={mode === "page" ? stopAll : playPage}
      >
        <span aria-hidden="true">{mode === "page" ? "■" : "▶"}</span>
        <span>
          {mode === "page"
            ? tr("停止導覽", "Stop Audio Guide")
            : tr("語音導覽", "Audio Guide")}
        </span>
      </button>
      {mode && nowLabel && (
        <span className="audio-guide-status" aria-live="polite">
          {tr("正在說明：", "Now explaining: ")}
          {nowLabel}
        </span>
      )}
      <span
        className="audio-guide-voice"
        title={selectedVoice ? `${selectedVoice.name} (${selectedVoice.lang})` : voicePresetLabel}
      >
        {voicePresetLabel}
        {selectedVoice ? ` · ${selectedVoice.name}` : ""}
      </span>
    </div>
  );
}

/* ---------- Company logo + project introduction (Overview) ---------- */

// Logo files live in frontend/public. Several common names/formats are tried in order;
// if none exists, a text badge is shown instead.
const LOGO_CANDIDATES = {
  "2377": [
    "msi-logo.png",
    "Msi%20Logo.png",
    "Msi%20logo.png",
    "MSI%20Logo.png",
    "msi-logo.svg",
    "msi-logo.jpg",
    "msi-logo.jpeg",
    "msi-logo.webp",
    "msi_logo.png",
    "msi.png",
    "MSI.png",
  ],
};

function CompanyLogo({ code, size = "md" }) {
  const [attempt, setAttempt] = useState(0);
  const candidates = LOGO_CANDIDATES[code] || [];
  const file = candidates[attempt];
  const short = SHORT_NAMES[code]?.en || code;

  return (
    <span className={`logo-tile logo-${size}`}>
      {file ? (
        <img
          key={file}
          src={`${import.meta.env.BASE_URL}${file}`}
          alt={`${short} logo`}
          onError={() => setAttempt((n) => n + 1)}
        />
      ) : (
        <span className="logo-fallback" aria-label={`${short} logo`}>
          {short}
        </span>
      )}
    </span>
  );
}

/* Single source of truth for the project summary: used by the page AND the audio guide. */
function getProjectContent(T) {
  return {
    paragraphs: [
      T(
        "Company Analysis Agent 是一套 AI 研究工具，專門分析微星科技（MSI，股票代號 2377）以及兩家競爭者技嘉（2376）與華碩（2357）。由於三家公司皆為固定設定，訪客不需要輸入或選擇公司。AI 撰寫的分析內容皆為事先產生並定期更新，訪客瀏覽時不會即時呼叫 AI。",
        "The Company Analysis Agent is an AI research tool that analyzes MSI (Micro-Star International, stock code 2377) alongside two competitors: GIGABYTE (2376) and ASUS (2357). Because these three companies are fixed, visitors do not need to pick or type in a company name. The AI-written analysis is generated in advance and refreshed on a schedule; no AI runs when a visitor opens a page."
      ),
      T(
        "系統會蒐集開放資料及其他合法取得的來源，標示每筆資料的來源類型，並從總體環境、產業與競爭者、公司本身三個層次進行分析，最後以圖表、商業洞察（Insights）以及新鮮人職缺呈現。",
        "The tool gathers open data and other legally accessible sources, labels where each piece of information comes from, and breaks down the analysis across three levels: the macro environment, the industry and competitors, and MSI itself. Results are presented through charts, business insights (Insights), and entry-level job openings."
      ),
      T(
        "本網站為託管於 GitHub Pages 的靜態網站：資料檔由 GitHub Actions 排程更新後重新部署，瀏覽時不會即時運算。月營收（TWSE）、公司新聞與華碩職缺每天上午 9:00（台北時間）自動更新（月營收數字每月才會出現新資料）。AI 產生的產業分析、營運分析與商業洞察（Insights）支援中英雙語，每週一上午 10:00（台北時間）依固定證據及最新月營收與新聞重新撰寫。2021–2025 年財務數據由公開財報計算而來，總體環境（PESTEL）則依固定證據整理，這兩項為手動更新。華碩職缺取自官方校園徵才頁面（若讀取失敗則改用人工整理清單）；微星與技嘉的官方徵才頁面及人力銀行會封鎖自動讀取，因此職缺採用人工整理的靜態清單。",
        "This is a static site hosted on GitHub Pages: scheduled GitHub Actions refresh the data files and redeploy the site, so nothing is computed while you browse. Monthly revenue (TWSE), company news, and ASUS job openings update automatically every day at 9:00 a.m. (Taipei time); new revenue figures appear only once a month. The AI-generated Industry Analysis, Company Operational Analysis, and Business Insights (Insights) are bilingual and are rewritten every Monday at 10:00 a.m. (Taipei time) from fixed evidence plus the latest revenue and news. The 2021–2025 financials are calculated from public filings and the PESTEL analysis is built from a fixed evidence set; both are updated manually. ASUS openings come from its official campus recruitment page (with a manual list as fallback if the fetch fails); MSI and GIGABYTE block automated access on their career pages and job boards, so their openings are manually curated static lists."
      ),
    ],
    facts: [
      {
        label: T("分析對象", "Target company"),
        value: T("微星科技 MSI · 2377", "MSI (Micro-Star) · 2377"),
      },
      {
        label: T("比較對象", "Compared with"),
        value: T("技嘉、華碩", "GIGABYTE, ASUS"),
      },
      {
        label: T("分析期間", "Analysis period"),
        value: T("近 5 個會計年度（2021–2025）", "Last 5 fiscal years (2021–2025)"),
      },
      {
        label: T("資料更新", "Updates"),
        value: T("每日：月營收、新聞、華碩職缺 · 每週：AI 分析與 Insights · 手動：財務數據、PESTEL", "Daily: revenue, news, ASUS jobs · Weekly: AI analysis & Insights · Manual: financials, PESTEL"),
      },
    ],
    covers: [
      T("總體環境（PESTEL）", "Macro environment (PESTEL)"),
      T("產業與競爭者", "Industry and competitors"),
      T("公司營運與財務", "Company operations and finance"),
      T("每週更新的商業洞察與圖表", "Weekly-refreshed business insights and charts"),
      T("新鮮人職缺", "Entry-level job openings"),
    ],
    users: [
      {
        title: T("大專院校學生", "University and college students"),
        text: T(
          "正在準備課程報告、個案研究或求職面試，需要快速掌握微星與同業的營運背景、財務表現與產業脈絡。",
          "Students preparing coursework, case studies, or interviews who want a quick, structured view of MSI, its peers, and the broader hardware industry."
        ),
      },
      {
        title: T("求職者與新鮮人", "Job seekers and entry-level applicants"),
        text: T(
          "想了解微星、華碩與技嘉的徵才方向與職缺線索，並搭配營運與策略背景做面試準備。",
          "Applicants exploring hiring clues at MSI, ASUS, and GIGABYTE alongside operational and strategic context for interview prep."
        ),
      },
      {
        title: T("產業與投資研究者", "Industry and equity researchers"),
        text: T(
          "需要整合財報指標、月營收走勢、PESTEL 與最新動態的清楚起點，方便追蹤後續驗證。",
          "Researchers looking for a clear starting point that connects financial ratios, monthly revenue trends, PESTEL, and recent updates."
        ),
      },
    ],
  };
}

function ProjectIntro() {
  const { paragraphs, facts, covers, users } = getProjectContent(tr);

  return (
    <section className="project-intro" aria-labelledby="project-intro-title">
      <HeroArt />
      <div className="project-intro-main">
        <CompanyLogo code="2377" size="lg" />
        <div className="project-intro-text">
          <p className="eyebrow">{tr("關於本專案", "ABOUT THIS PROJECT")}</p>
          <h3 id="project-intro-title">{tr("專案簡介", "Project summary")}</h3>
          {paragraphs.map((text, idx) => (
            <p key={text.slice(0, 24)}>
              {idx === 2 ? <ReadMore text={text} maxChars={260} /> : text}
            </p>
          ))}
        </div>
      </div>

      <div className="project-facts">
        {facts.map((fact) => (
          <div className="project-fact" key={fact.label}>
            <span>{fact.label}</span>
            <strong>{fact.value}</strong>
          </div>
        ))}
      </div>

      <div className="project-covers">
        <span className="project-covers-label">{tr("涵蓋內容", "What it covers")}</span>
        <div className="project-tags">
          {covers.map((item) => (
            <span key={item}>{item}</span>
          ))}
        </div>
      </div>

      <div className="section-heading project-users-heading">
        <div>
          <h3>{tr("目標使用者", "Target users")}</h3>
          <p>{tr("本平台是為以下讀者設計", "This platform is designed for the following readers")}</p>
        </div>
        <span className="company-count">{users.length} {tr("類使用者", "USER GROUPS")}</span>
      </div>

      <div className="user-grid">
        {users.map((user, index) => (
          <article className="user-card" key={user.title}>
            <span className="user-number">0{index + 1}</span>
            <h4>{user.title}</h4>
            <p>{user.text}</p>
          </article>
        ))}
      </div>

    </section>
  );
}

/* ---------- Charts ---------- */

function MetricLineChart({
  title,
  description,
  metricKey,
  section,
  unit,
  records,
  format = "number",
}) {
  const values = companies.flatMap((company) =>
    years
      .map((year) => {
        const record = records.find(
          (item) =>
            item.company_code === company.code &&
            Number(item.year) === year
        );
        return getValue(record, section, metricKey);
      })
      .filter((value) => value !== null)
  );

  if (values.length === 0) {
    return (
      <section className="chart-card">
        <h3>{title}</h3>
        <p>{description}</p>
        <div className="chart-empty">{tr("尚無可用資料")}</div>
      </section>
    );
  }

  const chartValues =
    format === "revenue"
      ? values.map((value) => value / 100000)
      : values;

  const minValue = Math.min(0, ...chartValues);
  const maxValue = Math.max(...chartValues);
  const range = maxValue - minValue || 1;
  const padding = range * 0.15;
  const chartMin = minValue - padding;
  const chartMax = maxValue + padding;

  const chartWidth = 620;
  const chartHeight = 230;
  const left = 55;
  const right = 20;
  const top = 20;
  const bottom = 35;
  const plotWidth = chartWidth - left - right;
  const plotHeight = chartHeight - top - bottom;

  const xPosition = (index) =>
    left + (index / (years.length - 1)) * plotWidth;

  const yPosition = (value) =>
    top + ((chartMax - value) / (chartMax - chartMin)) * plotHeight;

  const gridValues = [0, 1, 2, 3, 4].map(
    (index) => chartMin + ((chartMax - chartMin) * index) / 4
  );

  const displayValue = (value) => value.toFixed(1);

  return (
    <section className="chart-card">
      <div className="chart-card-heading">
        <div>
          <h3>{title}</h3>
          <p>{description}</p>
        </div>
        <span className="chart-unit">{unit}</span>
      </div>

      <div className="chart-scroll">
        <svg
          viewBox={`0 0 ${chartWidth} ${chartHeight}`}
          className="line-chart"
          role="img"
          aria-label={`${title} 2021–2025`}
        >
          {gridValues.map((value, index) => (
            <g key={index}>
              <line
                x1={left}
                y1={yPosition(value)}
                x2={chartWidth - right}
                y2={yPosition(value)}
                className="chart-grid-line"
                strokeDasharray="4 4"
              />
              <text
                x={left - 9}
                y={yPosition(value) + 4}
                textAnchor="end"
                fontSize="10"
                className="chart-axis-text"
              >
                {value.toFixed(1)}
              </text>
            </g>
          ))}

          {years.map((year, index) => (
            <text
              key={year}
              x={xPosition(index)}
              y={chartHeight - 9}
              textAnchor="middle"
              fontSize="11"
              className="chart-axis-text"
            >
              {year}
            </text>
          ))}

          {companies.map((company) => {
            const companyRecords = years.map((year) => {
              const record = records.find(
                (item) =>
                  item.company_code === company.code &&
                  Number(item.year) === year
              );

              const value = getValue(record, section, metricKey);

              if (value === null) return null;
              return format === "revenue" ? value / 100000 : value;
            });

            const points = companyRecords
              .map((value, index) =>
                value === null
                  ? null
                  : `${xPosition(index)},${yPosition(value)}`
              )
              .filter(Boolean);

            return (
              <g key={company.code}>
                {points.length > 1 && (
                  <polyline
                    points={points.join(" ")}
                    fill="none"
                    stroke={companyColors[company.code]}
                    strokeWidth="2.5"
                    strokeDasharray={lineDash[company.code]}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                )}

                {companyRecords.map((value, index) =>
                  value === null ? null : (
                    <circle
                      key={years[index]}
                      cx={xPosition(index)}
                      cy={yPosition(value)}
                      r="4"
                      fill={companyColors[company.code]}
                      className="chart-dot"
                      strokeWidth="1.5"
                    >
                      <title>
                        {tr(company.name)} {years[index]}：
                        {displayValue(value)} {unit}
                      </title>
                    </circle>
                  )
                )}
              </g>
            );
          })}
        </svg>
      </div>

      <div className="chart-legend">
        {companies.map((company) => (
          <span key={company.code}>
            <i style={{ background: companyColors[company.code] }} />
            {tr(company.name)}
          </span>
        ))}
      </div>
    </section>
  );
}

function FinancialPage({ records, selectedYear, setSelectedYear }) {
  const latestMsi = records.find(
    (item) =>
      item.company_code === "2377" &&
      Number(item.year) === 2025
  );

  const summaryMetrics = [
    { label: tr("年度營業收入"), section: "performance", key: "revenue", format: "revenue" },
    { label: tr("年度本期淨利"), section: "performance", key: "net_income", format: "revenue" },
    { label: tr("基本每股盈餘"), section: "performance", key: "basic_eps", format: "number" },
    { label: tr("資產報酬率 ROA"), section: "ratios", key: "roa_percent", format: "percent" },
    { label: tr("股東權益報酬率 ROE"), section: "ratios", key: "roe_percent", format: "percent" },
  ];

  const selectedRecords = companies.map((company) => ({
    company,
    record: records.find(
      (item) =>
        item.company_code === company.code &&
        Number(item.year) === Number(selectedYear)
    ),
  }));

  return (
    <div className="financial-page">
      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>{tr("年度財務摘要")}</h3>
            <p>{tr("微星科技 MSI · 2025 年財務表現")}</p>
          </div>
          <span className="data-label">{tr("年度資料已整合")}</span>
        </div>

        <div className="financial-summary-grid">
          {summaryMetrics.map((metric) => {
            const value = getValue(
              latestMsi,
              metric.section,
              metric.key
            );

            let display = "—";

            if (metric.format === "revenue") {
              display = value === null ? "—" : `${formatRevenue(value)}${tr(" 億")}`;
            } else if (metric.format === "percent") {
              display = formatPercent(value);
            } else {
              display = value === null ? "—" : `${formatNumber(value)}${tr(" 元")}`;
            }

            return (
              <article className="financial-summary-card" key={metric.key}>
                <span>{tr(metric.label)}</span>
                <strong>{display}</strong>
                <p>{tr("MSI · 2025 年")}</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>{tr("營收與獲利趨勢")}</h3>
            <p>{tr("比較三家公司的年度營收與獲利規模")}</p>
          </div>
        </div>

        <div className="chart-grid">
          <MetricLineChart
            title={tr("營業收入")}
            description={tr("年度營業收入比較")}
            metricKey="revenue"
            section="performance"
            unit={tr("億元")}
            format="revenue"
            records={records}
          />

          <MetricLineChart
            title={tr("本期淨利")}
            description={tr("年度本期淨利比較")}
            metricKey="net_income"
            section="performance"
            unit={tr("億元")}
            format="revenue"
            records={records}
          />

          <MetricLineChart
            title={tr("營業利益")}
            description={tr("年度營業利益比較")}
            metricKey="operating_income"
            section="performance"
            unit={tr("億元")}
            format="revenue"
            records={records}
          />

          <MetricLineChart
            title={tr("基本每股盈餘 EPS")}
            description={tr("年度基本每股盈餘比較")}
            metricKey="basic_eps"
            section="performance"
            unit={tr("元")}
            records={records}
          />
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>{tr("獲利能力分析")}</h3>
            <p>{tr("比較三家公司創造利潤的能力")}</p>
          </div>
        </div>

        <div className="chart-grid">
          <MetricLineChart
            title={tr("毛利率")}
            description={tr("營業毛利 ÷ 營業收入")}
            metricKey="gross_margin_percent"
            section="performance"
            unit="%"
            records={records}
          />

          <MetricLineChart
            title={tr("營業利益率")}
            description={tr("營業利益 ÷ 營業收入")}
            metricKey="operating_margin_percent"
            section="performance"
            unit="%"
            records={records}
          />

          <MetricLineChart
            title={tr("淨利率")}
            description={tr("本期淨利 ÷ 營業收入")}
            metricKey="net_margin_percent"
            section="performance"
            unit="%"
            records={records}
          />
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>{tr("財務比率分析")}</h3>
            <p>{tr("觀察資產報酬、股東權益報酬及營運效率")}</p>
          </div>
        </div>

        <div className="chart-grid">
          {ratioMetrics.map((metric) => (
            <MetricLineChart
              key={metric.key}
              title={tr(metric.label)}
              description={tr(metric.description)}
              metricKey={metric.key}
              section={metric.section}
              unit={tr(metric.unit)}
              records={records}
            />
          ))}
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>{tr("年度財務比較表")}</h3>
            <p>{tr("選擇年度，查看三家公司的財務績效與比率")}</p>
          </div>

          <select
            className="year-select"
            value={selectedYear}
            onChange={(event) => setSelectedYear(Number(event.target.value))}
          >
            {years.map((year) => (
              <option key={year} value={year}>
                {tr(`${year} 年`, `${year}`)}
              </option>
            ))}
          </select>
        </div>

        <div className="financial-table-wrapper">
          <table className="financial-table">
            <thead>
              <tr>
                <th>{tr("企業")}</th>
                <th>{tr("營收（億元）")}</th>
                <th>{tr("營業利益（億元）")}</th>
                <th>{tr("本期淨利（億元）")}</th>
                <th>{tr("EPS（元）")}</th>
                <th>{tr("毛利率")}</th>
                <th>{tr("營業利益率")}</th>
                <th>{tr("淨利率")}</th>
                <th>ROA</th>
                <th>ROE</th>
              </tr>
            </thead>

            <tbody>
              {selectedRecords.map(({ company, record }) => (
                <tr key={company.code}>
                  <td>
                    <strong>{tr(company.name)}</strong>
                    <small>{company.code}</small>
                  </td>
                  <td>{formatRevenue(getValue(record, "performance", "revenue"))}</td>
                  <td>{formatRevenue(getValue(record, "performance", "operating_income"))}</td>
                  <td>{formatRevenue(getValue(record, "performance", "net_income"))}</td>
                  <td>{formatNumber(getValue(record, "performance", "basic_eps"))}</td>
                  <td>{formatPercent(getValue(record, "performance", "gross_margin_percent"))}</td>
                  <td>{formatPercent(getValue(record, "performance", "operating_margin_percent"))}</td>
                  <td>{formatPercent(getValue(record, "performance", "net_margin_percent"))}</td>
                  <td>{formatPercent(getValue(record, "ratios", "roa_percent"))}</td>
                  <td>{formatPercent(getValue(record, "ratios", "roe_percent"))}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>{tr("營運效率比較")}</h3>
            <p>{tr(`${selectedYear} 年度三家公司的資產運用效率`, `How efficiently the three companies used their assets in ${selectedYear}`)}</p>
          </div>
        </div>

        <div className="financial-table-wrapper">
          <table className="financial-table">
            <thead>
              <tr>
                <th>{tr("企業")}</th>
                <th>{tr("存貨週轉率")}</th>
                <th>{tr("應收帳款週轉率")}</th>
                <th>{tr("總資產週轉率")}</th>
              </tr>
            </thead>
            <tbody>
              {selectedRecords.map(({ company, record }) => (
                <tr key={company.code}>
                  <td>
                    <strong>{tr(company.name)}</strong>
                    <small>{company.code}</small>
                  </td>
                  <td>{formatNumber(getValue(record, "ratios", "inventory_turnover"))}{tr(" 次", "x")}</td>
                  <td>{formatNumber(getValue(record, "ratios", "receivables_turnover"))}{tr(" 次", "x")}</td>
                  <td>{formatNumber(getValue(record, "ratios", "total_asset_turnover"))}{tr(" 次", "x")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="methodology-card">
        <h3>{tr("計算基礎與資料品質")}</h3>
        <p>{tr("本頁財務指標由原始財務報表計算產生，並非AI預測值。年度損益項目採用四季單季損益加總；ROA、ROE、存貨週轉率、應收帳款週轉率及總資產週轉率，使用年初與年末餘額平均值計算。")}</p>
        <div className="methodology-tags">
          <span>{tr("資料狀態：Calculated")}</span>
          <span>{tr("年度：2021–2025")}</span>
          <span>{tr("公司：3 家")}</span>
          <span>{tr("績效指標：8 項")}</span>
          <span>{tr("財務比率：5 項")}</span>
        </div>
      </section>
    </div>
  );
}

/* Back / Next buttons shown at the bottom of every tab. */
function PageNav({ activePage, onGo }) {
  const idx = navigation.findIndex((n) => n.id === activePage);
  const prev = idx > 0 ? navigation[idx - 1] : null;
  const next = idx >= 0 && idx < navigation.length - 1 ? navigation[idx + 1] : null;
  const row = {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 10,
    flexWrap: "wrap",
    margin: "28px 0 8px",
  };
  return (
    <nav style={row} aria-label={tr("上一頁／下一頁", "Previous / next page")}>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
        {prev && (
          <button type="button" className="audio-guide-btn" onClick={() => onGo(prev.id)}>
            <span aria-hidden="true">←</span>
            <span>{tr("上一頁：", "Back: ")}{navLabel(prev)}</span>
          </button>
        )}
        {activePage !== "overview" && (
          <button type="button" className="audio-guide-btn" onClick={() => onGo("overview")}>
            <span aria-hidden="true">⌂</span>
            <span>{tr("回到總覽", "Back to Summary")}</span>
          </button>
        )}
      </div>
      {next && (
        <button type="button" className="audio-guide-btn" onClick={() => onGo(next.id)}>
          <span>{tr("下一頁：", "Next: ")}{navLabel(next)}</span>
          <span aria-hidden="true">→</span>
        </button>
      )}
    </nav>
  );
}

function App() {
  const { lang, theme, toggleLang, toggleTheme } = usePrefs();
  const [navOpen, setNavOpen] = useState(false);
  const [activePage, setActivePage] = useState(() => {
    const h = window.location.hash.slice(1);
    return navigation.some((n) => n.id === h) ? h : "overview";
  });
  const [revenueData, setRevenueData] = useState([]);
  const [annualData, setAnnualData] = useState([]);
  const [selectedYear, setSelectedYear] = useState(2025);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [annualLoading, setAnnualLoading] = useState(true);
  const [annualError, setAnnualError] = useState("");
  const [industryReady, setIndustryReady] = useState(null);
  const [jobsReady, setJobsReady] = useState(null);

  useEffect(() => {
    fetch(`${import.meta.env.BASE_URL}data/monthly_revenue.json`)
      .then((response) => {
        if (!response.ok) throw new Error(tr("無法讀取月營收資料"));
        return response.json();
      })
      .then((data) => setRevenueData(data))
      .catch((error) => {
        console.error("營收資料讀取失敗：", error);
        setLoadError(error.message);
      })
      .finally(() => setLoading(false));

    fetch(`${import.meta.env.BASE_URL}data/annual_financial_data.json`)
      .then((response) => {
        if (!response.ok) throw new Error(tr("無法讀取整合年度財務資料"));
        return response.json();
      })
      .then((data) => {
        setAnnualData(Array.isArray(data) ? data : data.records || []);
      })
      .catch((error) => {
        console.error("年度財務資料讀取失敗：", error);
        setAnnualError(error.message);
      })
      .finally(() => setAnnualLoading(false));

    fetch(`${import.meta.env.BASE_URL}data/industry_analysis.json`)
      .then((response) => response.ok)
      .then((ok) => setIndustryReady(ok))
      .catch(() => setIndustryReady(false));

    fetch(`${import.meta.env.BASE_URL}data/job_openings.json`)
      .then((response) => response.ok)
      .then((ok) => setJobsReady(ok))
      .catch(() => setJobsReady(false));
  }, []);

  const currentPage = navigation.find(
    (item) => item.id === activePage
  );

  const msi = revenueData.find(
    (item) => item.company_code === "2377"
  );

  const dataPeriod = revenueData[0]?.period || "—";

  const financialKPIs = [
    {
      label: tr("最新月營收"),
      value: msi ? `${formatRevenue(msi.monthly_revenue)}${tr(" 億")}` : "—",
      unit: tr("新台幣・億元"),
      description: tr("MSI 最新月份營業收入"),
    },
    {
      label: tr("月增率"),
      value: msi ? formatPercent(msi.month_growth_percent) : "—",
      unit: "Month over Month",
      description: tr("與上個月相比"),
    },
    {
      label: tr("年增率"),
      value: msi ? formatPercent(msi.year_growth_percent) : "—",
      unit: "Year over Year",
      description: tr("與去年同月相比"),
    },
    {
      label: tr("年度累計營收"),
      value: msi ? `${formatRevenue(msi.year_to_date_revenue)}${tr(" 億")}` : "—",
      unit: tr("新台幣・億元"),
      description: tr("當年度截至目前累計營收"),
    },
  ];

  return (
    <div className="app">
      <aside className={`sidebar ${navOpen ? "open" : ""}`} id="main-nav">
        <div className="brand">
          <div className="brand-icon">A</div>
          <div>
            <h1>Company Agent</h1>
            <p>Business Intelligence</p>
          </div>
        </div>

        <div className="sidebar-label">ANALYSIS</div>

        <nav className="navigation">
          {navigation.map((item) => (
            <button
              key={item.id}
              className={`nav-item ${activePage === item.id ? "active" : ""}`}
              onClick={() => {
                setActivePage(item.id);
                setNavOpen(false);
                window.history.replaceState(null, "", `#${item.id}`);
              }}
              aria-current={activePage === item.id ? "page" : undefined}
            >
              <span className="nav-icon"><NavIcon id={item.id} /></span>
              {navLabel(item)}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="data-status">
            <span className="status-dot"></span>
            <span>{tr("資料儲存狀態")}</span>
            <strong>
              {revenueData.length > 0 && annualData.length > 0
                ? tr("已載入")
                : tr("載入中")}
            </strong>
          </div>
          <p>Company Analysis Agent</p>
          <p>Version 1.0.0</p>
          <p>{tr("本網頁僅供學習用途，不構成投資或求職建議。", "For educational purposes only. This is not investment or career advice.")}</p>
        </div>
      </aside>
      <div className={`nav-backdrop ${navOpen ? "show" : ""}`} onClick={() => setNavOpen(false)} aria-hidden="true"></div>

      <main className="main-content">
        <header className="topbar">
          <button className="nav-toggle" onClick={() => setNavOpen((o) => !o)} aria-expanded={navOpen} aria-controls="main-nav">
            <span aria-hidden="true">☰</span> {tr("選單", "Menu")}
          </button>
          <div className="breadcrumb">
            <span>Company Analysis</span>
            <span>/</span>
            <strong>{navLabel(currentPage)}</strong>
          </div>

          <div className="topbar-actions">
            <span className="market-tag">{tr("TWSE 上市公司")}</span>
            <button
              className="language-button"
              onClick={toggleLang}
              aria-label={lang === "zh" ? "Switch to English" : "切換為繁體中文"}
            >
              <span className={lang === "en" ? "on" : ""}>EN</span>
              {" | "}
              <span className={lang === "zh" ? "on" : ""}>中文</span>
            </button>
            <button
              className="theme-button"
              onClick={toggleTheme}
              aria-label={theme === "dark" ? tr("切換為淺色主題", "Switch to light theme") : tr("切換為深色主題", "Switch to dark theme")}
            >
              <span aria-hidden="true">{theme === "dark" ? "☀" : "☾"}</span>{" "}
              {theme === "dark" ? tr("淺色", "Light") : tr("深色", "Dark")}
            </button>
          </div>
        </header>

        <section className="page-content">
          <div className="page-heading">
            <div>
              <p className="eyebrow">COMPANY ANALYSIS PLATFORM</p>
              <h2>{navLabel(currentPage)}</h2>
              <p className="page-description">{tr("微星科技（MSI）企業分析與商業情報平台")}</p>
              <AudioGuide
                activePage={activePage}
                lang={lang}
                revenueData={revenueData}
                annualData={annualData}
                dataPeriod={dataPeriod}
                onNavigate={(id) => {
                  setActivePage(id);
                  window.history.replaceState(null, "", `#${id}`);
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
              />
            </div>

            {(activePage === "overview" || activePage === "financial") && (
            <div className="date-info">
              <span>
                {activePage === "financial" ? tr("年度分析期間") : tr("目前營收資料年月")}
              </span>
              <strong>
                {activePage === "financial" ? "2021–2025" : dataPeriod}
              </strong>
            </div>
            )}
          </div>

          {activePage === "overview" && <ProjectIntro />}

          {activePage === "overview" && (
          <section className="company-section">
            <div className="section-heading">
              <div>
                <h3>{tr("分析企業")}</h3>
                <p>{tr("本平台目前固定分析以下三家台灣上市公司")}</p>
              </div>
              <span className="company-count">3 COMPANIES</span>
            </div>

            <div className="company-grid">
              {companies.map((company, index) => (
                <article className="company-card" key={company.code}>
                  <div className="company-card-top">
                    <span className={`company-number number-${index + 1}`}>
                      0{index + 1}
                    </span>
                    <span className="company-role">{tr(company.role)}</span>
                  </div>
                  {LOGO_CANDIDATES[company.code] && (
                    <CompanyLogo code={company.code} size="sm" />
                  )}
                  <h4>{tr(company.name)}</h4>
                  <p>{tr("台灣證券交易所", "Taiwan Stock Exchange")} · {company.code}</p>
                </article>
              ))}
            </div>
          </section>
          )}

          {activePage === "overview" ? (
            <div className="dashboard">
              <section className="dashboard-section">
                <div className="section-heading">
                  <div>
                    <h3>{tr("財務概況")}</h3>
                    <p>{tr("MSI 最新月營收資料")}</p>
                  </div>
                  <span className="data-label">
                    {loading ? tr("資料載入中") : msi ? tr("TWSE 資料已載入") : tr("尚無資料")}
                  </span>
                </div>

                {loadError && (
                  <p className="page-description">{tr("資料讀取失敗：", "Could not load data: ")}{loadError}</p>
                )}

                <div className="kpi-grid">
                  {financialKPIs.map((item) => (
                    <article className="kpi-card" key={item.label}>
                      <span className="kpi-label">{item.label}</span>
                      <strong className="kpi-value">
                        {loading ? tr("載入中") : item.value}
                      </strong>
                      <span className="kpi-unit">{item.unit}</span>
                      <p>{item.description}</p>
                    </article>
                  ))}
                </div>
              </section>

              <section className="dashboard-section">
                <div className="section-heading">
                  <div>
                    <h3>{tr("營收趨勢")}</h3>
                    <p>{tr("三家公司月營收比較", "Monthly revenue of the three companies")}</p>
                  </div>
                  <span className="data-label">
                    {tr("TWSE 月營收", "TWSE monthly revenue")}
                  </span>
                </div>

                <RevenueChart />
              </section>

              <section className="dashboard-section">
                <div className="section-heading">
                  <div>
                    <h3>{tr("競爭者概況")}</h3>
                    <p>{tr("三家台灣上市公司的最新月營收比較")}</p>
                  </div>
                  <span className="data-label">{tr("TWSE 月營收")}</span>
                </div>

                <div className="comparison-table">
                  <div className="comparison-row comparison-header">
                    <span>{tr("企業名稱")}</span>
                    <span>{tr("股票代號")}</span>
                    <span>{tr("最新月營收")}</span>
                    <span>{tr("年增率")}</span>
                  </div>

                  {companies.map((company) => {
                    const record = revenueData.find(
                      (item) => item.company_code === company.code
                    );

                    return (
                      <div className="comparison-row" key={company.code}>
                        <strong>{tr(company.name)}</strong>
                        <span>{company.code}</span>
                        <span>
                          {loading
                            ? tr("載入中")
                            : record
                              ? `${formatRevenue(record.monthly_revenue)}${tr(" 億")}`
                              : "—"}
                        </span>
                        <span>
                          {loading
                            ? tr("載入中")
                            : record
                              ? formatPercent(record.year_growth_percent)
                              : "—"}
                        </span>
                      </div>
                    );
                  })}
                </div>
              </section>

              <section className="dashboard-section">
                <div className="section-heading">
                  <div>
                    <h3>{tr("資料狀態")}</h3>
                    <p>{tr("平台資料蒐集與更新狀況")}</p>
                  </div>
                </div>

                <div className="data-status-grid">
                  <div className="data-status-card">
                    <span>{tr("月營收資料")}</span>
                    <strong>{loading ? tr("載入中") : revenueData.length > 0 ? tr("已取得") : tr("尚未取得")}</strong>
                  </div>
                  <div className="data-status-card">
                    <span>{tr("年度財務資料")}</span>
                    <strong>{annualLoading ? tr("載入中") : annualData.length > 0 ? tr("已取得") : tr("尚未取得")}</strong>
                  </div>
                  <div className="data-status-card">
                    <span>{tr("產業資料")}</span>
                    <strong>{industryReady === null ? tr("載入中") : industryReady ? tr("已取得") : tr("尚未取得")}</strong>
                  </div>
                  <div className="data-status-card">
                    <span>{tr("職缺資料")}</span>
                    <strong>{jobsReady === null ? tr("載入中") : jobsReady ? tr("已取得") : tr("尚未取得")}</strong>
                  </div>
                </div>
              </section>
            </div>
          ) : activePage === "financial" ? (
            annualLoading ? (
              <div className="empty-state">
                <h4>{tr("年度財務資料載入中")}</h4>
              </div>
            ) : annualError ? (
              <div className="empty-state">
                <h4>{tr("年度財務資料讀取失敗")}</h4>
                <p>{annualError}</p>
              </div>
            ) : annualData.length === 0 ? (
              <div className="empty-state">
                <h4>{tr("沒有年度財務資料")}</h4>
                <p>{tr("請確認 annual_financial_data.json 是否存在於 public/data 資料夾。")}</p>
              </div>
            ) : (
              <FinancialPage
                records={annualData}
                selectedYear={selectedYear}
                setSelectedYear={setSelectedYear}
              />
            )
          ) : activePage === "pestel" ? (
            <PestelPage lang={lang} />
          ) : activePage === "industry" ? (
            <IndustryPage annual={annualData} lang={lang} />
          ) : activePage === "operation" ? (
            <OperationPage />
          ) : activePage === "insights" ? (
            <InsightsPage annual={annualData} lang={lang} />
          ) : activePage === "jobs" ? (
            <JobsPage />
          ) : activePage === "glossary" ? (
            <GlossaryPage
              onGo={(id) => {
                setActivePage(id);
                window.history.replaceState(null, "", `#${id}`);
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            />
          ) : activePage === "team" ? (
            <TeamPage />
          ) : (
            <SourcesPage />
          )}

          <PageNav
            activePage={activePage}
            onGo={(id) => {
              setActivePage(id);
              window.history.replaceState(null, "", `#${id}`);
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
          />

          <footer className="page-footer">
            <span>
              {tr(
                "1151 PMCS-EMI · [Group 1] · 指導教授：駱世民 (Prof. Shihmin Lo)",
                "1151 PMCS-EMI · [Group 1] · Instructor: Prof. Shihmin Lo (駱世民)"
              )}
            </span>
            <span>
              {tr(
                "本網頁僅供學習用途，不構成投資或求職建議。",
                "For educational purposes only. This is not investment or career advice."
              )}
            </span>
          </footer>
        </section>
      </main>
    </div>
  );
}

export default App;
