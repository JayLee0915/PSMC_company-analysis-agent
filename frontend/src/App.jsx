
import { useEffect, useState } from "react";
import "./App.css";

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

const years = [2021, 2022, 2023, 2024, 2025];

const performanceMetrics = [
  { key: "revenue", label: "營業收入", unit: "億元", format: "revenue" },
  { key: "gross_profit", label: "營業毛利", unit: "億元", format: "revenue" },
  { key: "operating_income", label: "營業利益", unit: "億元", format: "revenue" },
  { key: "net_income", label: "本期淨利", unit: "億元", format: "revenue" },
  { key: "basic_eps", label: "基本每股盈餘 EPS", unit: "元", format: "number" },
  { key: "gross_margin_percent", label: "毛利率", unit: "%", format: "percent" },
  { key: "operating_margin_percent", label: "營業利益率", unit: "%", format: "percent" },
  { key: "net_margin_percent", label: "淨利率", unit: "%", format: "percent" },
];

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

  return (Number(value) / 10000).toLocaleString("zh-TW", {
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

function formatPerformanceValue(metric, value) {
  if (value === null || value === undefined) return "—";

  if (metric.format === "revenue") {
    return `${formatRevenue(value)} 億`;
  }

  if (metric.format === "percent") {
    return formatPercent(value);
  }

  return `${formatNumber(value)} 元`;
}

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
        <div className="chart-empty">尚無可用資料</div>
      </section>
    );
  }

  const chartValues =
    format === "revenue"
      ? values.map((value) => value / 10000)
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

  const displayValue = (value) =>
    format === "revenue"
      ? value.toFixed(1)
      : value.toFixed(1);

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
          aria-label={`${title} 2021 至 2025 年趨勢圖`}
        >
          {gridValues.map((value, index) => (
            <g key={index}>
              <line
                x1={left}
                y1={yPosition(value)}
                x2={chartWidth - right}
                y2={yPosition(value)}
                stroke="#e9edf2"
                strokeDasharray="4 4"
              />
              <text
                x={left - 9}
                y={yPosition(value) + 4}
                textAnchor="end"
                fontSize="10"
                fill="#9299a6"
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
              fill="#858d9a"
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
              return format === "revenue" ? value / 10000 : value;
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
                      stroke="white"
                      strokeWidth="1.5"
                    >
                      <title>
                        {company.name} {years[index]}：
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
            {company.name}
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
    { label: "年度營業收入", section: "performance", key: "revenue", format: "revenue" },
    { label: "年度本期淨利", section: "performance", key: "net_income", format: "revenue" },
    { label: "基本每股盈餘", section: "performance", key: "basic_eps", format: "number" },
    { label: "資產報酬率 ROA", section: "ratios", key: "roa_percent", format: "percent" },
    { label: "股東權益報酬率 ROE", section: "ratios", key: "roe_percent", format: "percent" },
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
            <h3>年度財務摘要</h3>
            <p>微星科技 MSI · 2025 年財務表現</p>
          </div>
          <span className="data-label">年度資料已整合</span>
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
              display = value === null ? "—" : `${formatRevenue(value)} 億`;
            } else if (metric.format === "percent") {
              display = formatPercent(value);
            } else {
              display = value === null ? "—" : `${formatNumber(value)} 元`;
            }

            return (
              <article className="financial-summary-card" key={metric.key}>
                <span>{metric.label}</span>
                <strong>{display}</strong>
                <p>MSI · 2025 年</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>營收與獲利趨勢</h3>
            <p>比較三家公司的年度營收與獲利規模</p>
          </div>
        </div>

        <div className="chart-grid">
          <MetricLineChart
            title="營業收入"
            description="年度營業收入比較"
            metricKey="revenue"
            section="performance"
            unit="億元"
            format="revenue"
            records={records}
          />

          <MetricLineChart
            title="本期淨利"
            description="年度本期淨利比較"
            metricKey="net_income"
            section="performance"
            unit="億元"
            format="revenue"
            records={records}
          />

          <MetricLineChart
            title="營業利益"
            description="年度營業利益比較"
            metricKey="operating_income"
            section="performance"
            unit="億元"
            format="revenue"
            records={records}
          />

          <MetricLineChart
            title="基本每股盈餘 EPS"
            description="年度基本每股盈餘比較"
            metricKey="basic_eps"
            section="performance"
            unit="元"
            records={records}
          />
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>獲利能力分析</h3>
            <p>比較三家公司創造利潤的能力</p>
          </div>
        </div>

        <div className="chart-grid">
          <MetricLineChart
            title="毛利率"
            description="營業毛利 ÷ 營業收入"
            metricKey="gross_margin_percent"
            section="performance"
            unit="%"
            records={records}
          />

          <MetricLineChart
            title="營業利益率"
            description="營業利益 ÷ 營業收入"
            metricKey="operating_margin_percent"
            section="performance"
            unit="%"
            records={records}
          />

          <MetricLineChart
            title="淨利率"
            description="本期淨利 ÷ 營業收入"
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
            <h3>財務比率分析</h3>
            <p>觀察資產報酬、股東權益報酬及營運效率</p>
          </div>
        </div>

        <div className="chart-grid">
          {ratioMetrics.map((metric) => (
            <MetricLineChart
              key={metric.key}
              title={metric.label}
              description={metric.description}
              metricKey={metric.key}
              section={metric.section}
              unit={metric.unit}
              records={records}
            />
          ))}
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <h3>年度財務比較表</h3>
            <p>選擇年度，查看三家公司的財務績效與比率</p>
          </div>

          <select
            className="year-select"
            value={selectedYear}
            onChange={(event) => setSelectedYear(Number(event.target.value))}
          >
            {years.map((year) => (
              <option key={year} value={year}>
                {year} 年
              </option>
            ))}
          </select>
        </div>

        <div className="financial-table-wrapper">
          <table className="financial-table">
            <thead>
              <tr>
                <th>企業</th>
                <th>營收（億元）</th>
                <th>營業利益（億元）</th>
                <th>本期淨利（億元）</th>
                <th>EPS（元）</th>
                <th>毛利率</th>
                <th>營業利益率</th>
                <th>淨利率</th>
                <th>ROA</th>
                <th>ROE</th>
              </tr>
            </thead>

            <tbody>
              {selectedRecords.map(({ company, record }) => (
                <tr key={company.code}>
                  <td>
                    <strong>{company.name}</strong>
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
            <h3>營運效率比較</h3>
            <p>{selectedYear} 年度三家公司的資產運用效率</p>
          </div>
        </div>

        <div className="financial-table-wrapper">
          <table className="financial-table">
            <thead>
              <tr>
                <th>企業</th>
                <th>存貨週轉率</th>
                <th>應收帳款週轉率</th>
                <th>總資產週轉率</th>
              </tr>
            </thead>
            <tbody>
              {selectedRecords.map(({ company, record }) => (
                <tr key={company.code}>
                  <td>
                    <strong>{company.name}</strong>
                    <small>{company.code}</small>
                  </td>
                  <td>{formatNumber(getValue(record, "ratios", "inventory_turnover"))} 次</td>
                  <td>{formatNumber(getValue(record, "ratios", "receivables_turnover"))} 次</td>
                  <td>{formatNumber(getValue(record, "ratios", "total_asset_turnover"))} 次</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="methodology-card">
        <h3>計算基礎與資料品質</h3>
        <p>
          本頁財務指標由原始財務報表計算產生，並非 AI 預測值。
          年度損益項目採用四季單季損益加總；
          ROA、ROE、存貨週轉率、應收帳款週轉率及總資產週轉率，
          使用年初與年末餘額平均值計算。
        </p>
        <div className="methodology-tags">
          <span>資料狀態：Calculated</span>
          <span>年度：2021–2025</span>
          <span>公司：3 家</span>
          <span>績效指標：8 項</span>
          <span>財務比率：5 項</span>
        </div>
      </section>
    </div>
  );
}

function App() {
  const [activePage, setActivePage] = useState("overview");
  const [revenueData, setRevenueData] = useState([]);
  const [annualData, setAnnualData] = useState([]);
  const [selectedYear, setSelectedYear] = useState(2025);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [annualLoading, setAnnualLoading] = useState(true);
  const [annualError, setAnnualError] = useState("");

  useEffect(() => {
    fetch("/data/monthly_revenue.json")
      .then((response) => {
        if (!response.ok) throw new Error("無法讀取月營收資料");
        return response.json();
      })
      .then((data) => setRevenueData(data))
      .catch((error) => {
        console.error("營收資料讀取失敗：", error);
        setLoadError(error.message);
      })
      .finally(() => setLoading(false));

    fetch("/data/annual_financial_data.json")
      .then((response) => {
        if (!response.ok) throw new Error("無法讀取整合年度財務資料");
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
      label: "最新月營收",
      value: msi ? `${formatRevenue(msi.monthly_revenue)} 億` : "—",
      unit: "新台幣・億元",
      description: "MSI 最新月份營業收入",
    },
    {
      label: "月增率",
      value: msi ? formatPercent(msi.month_growth_percent) : "—",
      unit: "Month over Month",
      description: "與上個月相比",
    },
    {
      label: "年增率",
      value: msi ? formatPercent(msi.year_growth_percent) : "—",
      unit: "Year over Year",
      description: "與去年同月相比",
    },
    {
      label: "年度累計營收",
      value: msi ? `${formatRevenue(msi.year_to_date_revenue)} 億` : "—",
      unit: "新台幣・億元",
      description: "當年度截至目前累計營收",
    },
  ];

  return (
    <div className="app">
      <aside className="sidebar">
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
              onClick={() => setActivePage(item.id)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="data-status">
            <span className="status-dot"></span>
            <span>資料儲存狀態</span>
            <strong>
              {revenueData.length > 0 && annualData.length > 0
                ? "已載入"
                : "載入中"}
            </strong>
          </div>
          <p>Company Analysis Agent</p>
          <p>Version 1.0.0</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Company Analysis</span>
            <span>/</span>
            <strong>{currentPage.label}</strong>
          </div>

          <div className="topbar-actions">
            <span className="market-tag">TWSE 上市公司</span>
            <button className="language-button">繁體中文⌄</button>
          </div>
        </header>

        <section className="page-content">
          <div className="page-heading">
            <div>
              <p className="eyebrow">COMPANY ANALYSIS PLATFORM</p>
              <h2>{currentPage.label}</h2>
              <p className="page-description">
                微星科技（MSI）企業分析與商業情報平台
              </p>
            </div>

            <div className="date-info">
              <span>
                {activePage === "financial" ? "年度分析期間" : "目前營收資料年月"}
              </span>
              <strong>
                {activePage === "financial" ? "2021–2025" : dataPeriod}
              </strong>
            </div>
          </div>

          <section className="company-section">
            <div className="section-heading">
              <div>
                <h3>分析企業</h3>
                <p>本平台目前固定分析以下三家台灣上市公司</p>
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
                    <span className="company-role">{company.role}</span>
                  </div>
                  <h4>{company.name}</h4>
                  <p>台灣證券交易所 · {company.code}</p>
                </article>
              ))}
            </div>
          </section>

          {activePage === "overview" ? (
            <div className="dashboard">
              <section className="dashboard-section">
                <div className="section-heading">
                  <div>
                    <h3>財務概況</h3>
                    <p>MSI 最新月營收資料</p>
                  </div>
                  <span className="data-label">
                    {loading ? "資料載入中" : msi ? "TWSE 資料已載入" : "尚無資料"}
                  </span>
                </div>

                {loadError && (
                  <p className="page-description">資料讀取失敗：{loadError}</p>
                )}

                <div className="kpi-grid">
                  {financialKPIs.map((item) => (
                    <article className="kpi-card" key={item.label}>
                      <span className="kpi-label">{item.label}</span>
                      <strong className="kpi-value">
                        {loading ? "載入中" : item.value}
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
                    <h3>營收趨勢</h3>
                    <p>月營收資料與後續歷史趨勢分析</p>
                  </div>
                  <span className="data-label">
                    {revenueData.length > 0 ? "已取得單月資料" : "尚無資料"}
                  </span>
                </div>

                <div className="chart-placeholder">
                  <div className="chart-placeholder-icon">▥</div>
                  <h4>營收趨勢圖</h4>
                  <p>
                    目前只有 {dataPeriod} 的月營收資料。
                    蒐集完整歷史資料後，將在此呈現營收趨勢。
                  </p>
                </div>
              </section>

              <section className="dashboard-section">
                <div className="section-heading">
                  <div>
                    <h3>競爭者概況</h3>
                    <p>三家台灣上市公司的最新月營收比較</p>
                  </div>
                  <span className="data-label">TWSE 月營收</span>
                </div>

                <div className="comparison-table">
                  <div className="comparison-row comparison-header">
                    <span>企業名稱</span>
                    <span>股票代號</span>
                    <span>最新月營收</span>
                    <span>年增率</span>
                  </div>

                  {companies.map((company) => {
                    const record = revenueData.find(
                      (item) => item.company_code === company.code
                    );

                    return (
                      <div className="comparison-row" key={company.code}>
                        <strong>{company.name}</strong>
                        <span>{company.code}</span>
                        <span>
                          {loading
                            ? "載入中"
                            : record
                              ? `${formatRevenue(record.monthly_revenue)} 億`
                              : "—"}
                        </span>
                        <span>
                          {loading
                            ? "載入中"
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
                    <h3>資料狀態</h3>
                    <p>平台資料蒐集與更新狀況</p>
                  </div>
                </div>

                <div className="data-status-grid">
                  <div className="data-status-card">
                    <span>月營收資料</span>
                    <strong>{loading ? "載入中" : revenueData.length > 0 ? "已取得" : "尚未取得"}</strong>
                  </div>
                  <div className="data-status-card">
                    <span>年度財務資料</span>
                    <strong>{annualLoading ? "載入中" : annualData.length > 0 ? "已取得" : "尚未取得"}</strong>
                  </div>
                  <div className="data-status-card">
                    <span>產業資料</span>
                    <strong>尚未取得</strong>
                  </div>
                  <div className="data-status-card">
                    <span>職缺資料</span>
                    <strong>尚未取得</strong>
                  </div>
                </div>
              </section>
            </div>
          ) : activePage === "financial" ? (
            annualLoading ? (
              <div className="empty-state">
                <h4>年度財務資料載入中</h4>
              </div>
            ) : annualError ? (
              <div className="empty-state">
                <h4>年度財務資料讀取失敗</h4>
                <p>{annualError}</p>
              </div>
            ) : annualData.length === 0 ? (
              <div className="empty-state">
                <h4>沒有年度財務資料</h4>
                <p>請確認 annual_financial_data.json 是否存在於 public/data 資料夾。</p>
              </div>
            ) : (
              <FinancialPage
                records={annualData}
                selectedYear={selectedYear}
                setSelectedYear={setSelectedYear}
              />
            )
          ) : (
            <div className="empty-state">
              <div className="empty-icon">✧</div>
              <h4>{currentPage.label}模組</h4>
              <p>此模組尚未建置，將依照開發計畫逐步完成。</p>
            </div>
          )}

          <footer className="page-footer">
            <span>COMPANY ANALYSIS AGENT</span>
            <span>Data-driven · AI-powered</span>
          </footer>
        </section>
      </main>
    </div>
  );
}

export default App;
