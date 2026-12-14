import { useEffect, useRef, useState } from "react";
import "./App.css";
import "./pages.css";
import { tr, locale, usePrefs } from "./i18n.jsx";
import "./theme-dark.css";
import { PestelPage, IndustryPage, OperationPage } from "./pages/AnalysisPages.jsx";
import { InsightsPage, JobsPage } from "./pages/InsightsJobs.jsx";
import { SourcesPage } from "./pages/SourcesPage.jsx";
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
];

const companies = [
  { name: "微星科技 MSI", code: "2377", role: "目標公司" },
  { name: "華碩 ASUS", code: "2357", role: "競爭者" },
  { name: "技嘉科技 GIGABYTE", code: "2376", role: "競爭者" },
];

const companyColors = {
  "2377": "#5479ad",
  "2357": "#d49a54",
  "2376": "#4c9b83",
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

function pickVoice(lang, voices) {
  if (!voices || !voices.length) return null;

  if (lang === "en") {
    const enGbVoices = voices.filter((v) => /en[-_]GB/i.test(v.lang));
    const maleHints = /(male|daniel|george|arthur|oliver|ryan|thomas|james|british)/i;
    const femaleHints = /(female|sonia|libby|hazel|kate|serena|martha|amy|emma)/i;

    const britMale =
      enGbVoices.find((v) => maleHints.test(v.name)) ||
      enGbVoices.find((v) => !femaleHints.test(v.name));
    if (britMale) return britMale;
    if (enGbVoices[0]) return enGbVoices[0];

    return (
      voices.find((v) => maleHints.test(v.name) && /^en/i.test(v.lang)) ||
      voices.find((v) => /^en/i.test(v.lang)) ||
      voices[0]
    );
  }

  const zhTwVoices = voices.filter((v) => /zh[-_](TW|Hant)/i.test(v.lang));
  const yating =
    zhTwVoices.find((v) => /yating/i.test(v.name)) ||
    voices.find((v) => /yating/i.test(v.name)) ||
    zhTwVoices.find((v) => /(hsin-yi|mei-jia|taiwan)/i.test(v.name));
  if (yating) return yating;
  if (zhTwVoices[0]) return zhTwVoices[0];

  return voices.find((v) => /^zh/i.test(v.lang)) || voices[0];
}

function getPageNarration(activePage, lang, msi, dataPeriod) {
  const revBillion =
    msi && msi.monthly_revenue != null
      ? (Number(msi.monthly_revenue) / 100000).toFixed(2)
      : null;
  const mom =
    msi && msi.month_growth_percent != null
      ? `${Number(msi.month_growth_percent).toFixed(2)}%`
      : null;
  const yoy =
    msi && msi.year_growth_percent != null
      ? `${Number(msi.year_growth_percent).toFixed(2)}%`
      : null;

  if (lang === "en") {
    switch (activePage) {
      case "overview":
        return revBillion
          ? `Summary for MSI, stock code 2377, compared with ASUS and Gigabyte. For ${dataPeriod}, MSI monthly revenue is ${revBillion} billion NT dollars, month-over-month change is ${mom}, and year-over-year change is ${yoy}.`
          : "Summary for MSI, stock code 2377, compared with ASUS and Gigabyte across monthly revenue and data readiness.";
      case "pestel":
        return "PESTEL analysis covering Political, Economic, Social, Technological, Environmental, and Legal factors affecting MSI, including opportunities, threats, strategic responses, and data gaps.";
      case "industry":
        return "Industry and competitors analysis comparing MSI against Gigabyte and ASUS across hardware segments, revenue trends, and market positioning.";
      case "operation":
        return "Company operational analysis reviewing MSI's business model, operations, sustainability practices, and operational indicators.";
      case "financial":
        return "Company financial analysis reviewing annual performance from 2021 to 2025, profitability margins, ROA, ROE, turnover ratios, and peer comparisons.";
      case "insights":
        return "Business insights synthesizing cross-sectional findings, strategic opportunities, risks, and analytical limitations for MSI.";
      case "jobs":
        return "Jobs analysis examining hiring trends, role demand, and talent signals related to MSI.";
      case "sources":
        return "Sources page listing official filings, regulatory documents, market datasets, and data provenance.";
      default:
        return "Audio guide for the MSI company analysis dashboard.";
    }
  }

  switch (activePage) {
    case "overview":
      return revBillion
        ? `微星科技（代號 2377）總覽，與華碩及技嘉進行比較。${dataPeriod} 最新月營收為 ${revBillion} 億元，月增率 ${mom}，年增率 ${yoy}。`
        : "微星科技（代號 2377）總覽，比較微星、華碩與技嘉的營收表現與資料狀態。";
    case "pestel":
      return "總體環境 PESTEL 分析，涵蓋政治、經濟、社會、科技、環境與法律六大面向的機會、威脅、因應策略與資料缺口。";
    case "industry":
      return "產業與競爭者分析，比較微星、技嘉與華碩在硬體業務、營收表現與競爭定位上的差異。";
    case "operation":
      return "營運分析，檢視微星的營運模式、永續作為與相關營運指標。";
    case "financial":
      return "財務分析，檢視 2021 至 2025 年年度財務表現、獲利率、ROA、ROE、週轉率與同業比較。";
    case "insights":
      return "商業洞察，彙整各項分析的關鍵發現、潛在風險與資料限制。";
    case "jobs":
      return "職缺分析，檢視人才招募趨勢與相關職位需求訊號。";
    case "sources":
      return "資料來源頁面，列出官方財報、法規公告、統計資料與資料出處。";
    default:
      return "微星企業分析平台語音導覽。";
  }
}

function AudioGuide({ activePage, lang, msi, dataPeriod }) {
  const [speaking, setSpeaking] = useState(false);
  const [voices, setVoices] = useState([]);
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
      window.speechSynthesis.onvoiceschanged = null;
      window.speechSynthesis.cancel();
    };
  }, [supported]);

  useEffect(() => {
    if (!supported) return;
    window.speechSynthesis.cancel();
    setSpeaking(false);
  }, [activePage, lang, supported]);

  if (!supported) return null;

  const selectedVoice = pickVoice(lang, voices);
  const voicePresetLabel =
    lang === "en"
      ? tr("語音：英式男聲", "Voice: British-Male")
      : tr("語音：台灣雅婷", "Voice: Taiwan-Yating");

  const handleToggle = () => {
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }

    const text = getPageNarration(activePage, lang, msi, dataPeriod);
    window.speechSynthesis.cancel();

    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = lang === "en" ? "en-GB" : "zh-TW";
    utter.voice = selectedVoice || null;
    utter.rate = 1;
    utter.pitch = lang === "en" ? 0.92 : 1.04;
    utter.onend = () => setSpeaking(false);
    utter.onerror = () => setSpeaking(false);

    utteranceRef.current = utter;
    setSpeaking(true);
    window.speechSynthesis.speak(utter);
  };

  return (
    <div className="audio-guide-bar" aria-label={tr("語音導覽", "Audio Guide")}>
      <button
        type="button"
        className={`audio-guide-btn ${speaking ? "playing" : ""}`}
        onClick={handleToggle}
      >
        <span aria-hidden="true">{speaking ? "■" : "▶"}</span>
        <span>
          {speaking
            ? tr("停止導覽", "Stop Audio Guide")
            : tr("語音導覽", "Audio Guide")}
        </span>
      </button>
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
              <span className="nav-icon">{item.icon}</span>
              {tr(item.label)}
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
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <button className="nav-toggle" onClick={() => setNavOpen((o) => !o)} aria-expanded={navOpen} aria-controls="main-nav">
            <span aria-hidden="true">☰</span> {tr("選單", "Menu")}
          </button>
          <div className="breadcrumb">
            <span>Company Analysis</span>
            <span>/</span>
            <strong>{tr(currentPage.label)}</strong>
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
              <h2>{tr(currentPage.label)}</h2>
              <p className="page-description">{tr("微星科技（MSI）企業分析與商業情報平台")}</p>
              <AudioGuide
                activePage={activePage}
                lang={lang}
                msi={msi}
                dataPeriod={dataPeriod}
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
          ) : (
            <SourcesPage />
          )}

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
