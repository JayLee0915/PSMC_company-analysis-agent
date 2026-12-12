// Language + theme state. `tr(zh, en)` returns the text for the current language.
// App re-renders on change, so a module-level variable is enough (no context needed).
import { useEffect, useState } from "react";

const LS_LANG = "caa.lang";
const LS_THEME = "caa.theme";

function read(key) {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return null;
  }
}
function write(key, value) {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    /* storage can be blocked; the choice then lasts for this visit only */
  }
}

function initialLang() {
  const saved = read(LS_LANG);
  if (saved === "en" || saved === "zh") return saved;
  return (navigator.language || "").toLowerCase().startsWith("zh") ? "zh" : "en";
}
function initialTheme() {
  const saved = read(LS_THEME);
  if (saved === "light" || saved === "dark") return saved;
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

let LANG = initialLang();

export const getLang = () => LANG;
export const locale = () => (LANG === "zh" ? "zh-TW" : "en-US");

// Dictionary for strings that already exist in the Chinese UI (key = the Chinese text).
// New code should pass English directly: tr("中文", "English").
const DICT = {
  "總覽": "Summary",
  "總體環境分析": "PESTEL",
  "產業與競爭者": "Industry & Competitors",
  "營運分析": "Company (Operational)",
  "財務分析": "Company (Financial)",
  "商業洞察": "Insights",
  "職缺分析": "Jobs",
  "資料來源": "Sources",
  "微星科技 MSI": "MSI (Micro-Star)",
  "目標公司": "Target company",
  "華碩 ASUS": "ASUS",
  "競爭者": "Competitor",
  "技嘉科技 GIGABYTE": "GIGABYTE",
  "營業收入": "Revenue",
  "億元": "NT$ 100M",
  "營業毛利": "Gross profit",
  "營業利益": "Operating income",
  "本期淨利": "Net income",
  "基本每股盈餘 EPS": "Basic EPS",
  "元": "NT$",
  "毛利率": "Gross margin",
  "營業利益率": "Operating margin",
  "淨利率": "Net margin",
  "資產報酬率 ROA": "Return on assets (ROA)",
  "衡量企業運用資產創造獲利的能力": "How well the company turns its assets into profit",
  "股東權益報酬率 ROE": "Return on equity (ROE)",
  "衡量企業運用股東權益創造獲利的能力": "How well the company turns shareholders' money into profit",
  "存貨週轉率": "Inventory turnover",
  "次": "x",
  "衡量企業存貨轉換為銷售成本的速度": "How fast inventory is sold and replaced",
  "應收帳款週轉率": "Receivables turnover",
  "衡量企業收回應收帳款的效率": "How quickly customers pay what they owe",
  "總資產週轉率": "Total asset turnover",
  "衡量企業運用總資產創造營收的效率": "How much revenue each dollar of assets produces",
  "MSI · 2025 年": "MSI · 2025",
  "微星科技 MSI · 2025 年財務表現": "MSI · 2025 financial results",
  " 億": " ×100M",
  " 元": " NT$",
  "尚無可用資料": "No data available",
  "年度營業收入": "Annual revenue",
  "年度本期淨利": "Annual net income",
  "基本每股盈餘": "Basic EPS",
  "年度財務摘要": "Annual financial summary",
  "年度資料已整合": "Annual data loaded",
  "營收與獲利趨勢": "Revenue and profit trends",
  "比較三家公司的年度營收與獲利規模": "Annual revenue and profit of the three companies",
  "年度營業收入比較": "Annual revenue comparison",
  "年度本期淨利比較": "Annual net income comparison",
  "年度營業利益比較": "Annual operating income comparison",
  "年度基本每股盈餘比較": "Annual basic EPS comparison",
  "獲利能力分析": "Profitability",
  "比較三家公司創造利潤的能力": "How well each company turns sales into profit",
  "營業毛利 ÷ 營業收入": "Gross profit ÷ revenue",
  "營業利益 ÷ 營業收入": "Operating income ÷ revenue",
  "本期淨利 ÷ 營業收入": "Net income ÷ revenue",
  "財務比率分析": "Financial ratios",
  "觀察資產報酬、股東權益報酬及營運效率": "Return on assets, return on equity and operating efficiency",
  "年度財務比較表": "Annual comparison table",
  "選擇年度，查看三家公司的財務績效與比率": "Pick a year to compare the three companies",
  "企業": "Company",
  "營收（億元）": "Revenue (NT$ 100M)",
  "營業利益（億元）": "Operating income (NT$ 100M)",
  "本期淨利（億元）": "Net income (NT$ 100M)",
  "EPS（元）": "EPS (NT$)",
  "營運效率比較": "Operating efficiency",
  "計算基礎與資料品質": "How these numbers are calculated",
  "本頁財務指標由原始財務報表計算產生，並非AI預測值。年度損益項目採用四季單季損益加總；ROA、ROE、存貨週轉率、應收帳款週轉率及總資產週轉率，使用年初與年末餘額平均值計算。":
    "These indicators are calculated by code from the original financial statements. They are not AI predictions. Annual income items are the sum of the four quarters. ROA, ROE and the turnover ratios use the average of the opening and closing balances.",
  "資料狀態：Calculated": "Data status: Calculated",
  "年度：2021–2025": "Years: 2021–2025",
  "公司：3 家": "Companies: 3",
  "績效指標：8 項": "Performance indicators: 8",
  "財務比率：5 項": "Ratios: 5",
  "無法讀取月營收資料": "Could not load monthly revenue data",
  "無法讀取整合年度財務資料": "Could not load annual financial data",
  "最新月營收": "Latest monthly revenue",
  "新台幣・億元": "NT$ 100M",
  "MSI 最新月份營業收入": "MSI revenue for the latest month",
  "月增率": "Month-over-month",
  "與上個月相比": "Compared with last month",
  "年增率": "Year-over-year",
  "與去年同月相比": "Compared with the same month last year",
  "年度累計營收": "Year-to-date revenue",
  "當年度截至目前累計營收": "Revenue so far this year",
  "資料儲存狀態": "Data status",
  "已載入": "Loaded",
  "載入中": "Loading",
  "TWSE 上市公司": "TWSE listed",
  "微星科技（MSI）企業分析與商業情報平台": "Business analysis of Micro-Star International (MSI)",
  "年度分析期間": "Analysis period",
  "目前營收資料年月": "Latest revenue month",
  "分析企業": "Companies analyzed",
  "本平台目前固定分析以下三家台灣上市公司": "This report always compares these three Taiwan-listed companies",
  "財務概況": "Financial overview",
  "MSI 最新月營收資料": "MSI latest monthly revenue",
  "資料載入中": "Loading data",
  "TWSE 資料已載入": "TWSE data loaded",
  "尚無資料": "No data yet",
  "營收趨勢": "Revenue trend",
  "月營收資料與後續歷史趨勢分析": "Monthly revenue; history will build up with each scheduled update",
  "已取得單月資料": "Single month available",
  "營收趨勢圖": "Revenue trend chart",
  "競爭者概況": "Competitor overview",
  "三家台灣上市公司的最新月營收比較": "Latest monthly revenue of the three companies",
  "TWSE 月營收": "TWSE monthly revenue",
  "企業名稱": "Company",
  "股票代號": "Stock code",
  "資料狀態": "Data status",
  "平台資料蒐集與更新狀況": "What has been collected so far",
  "月營收資料": "Monthly revenue",
  "已取得": "Available",
  "尚未取得": "Not available yet",
  "年度財務資料": "Annual financial data",
  "產業資料": "Industry data",
  "職缺資料": "Job openings",
  "年度財務資料載入中": "Loading annual financial data",
  "年度財務資料讀取失敗": "Could not load annual financial data",
  "沒有年度財務資料": "No annual financial data",
  "請確認 annual_financial_data.json 是否存在於 public/data 資料夾。":
    "Check that annual_financial_data.json exists in public/data.",
};

// tr("中文") looks up the dictionary; tr("中文", "English") uses the English you pass.
export function tr(zh, en) {
  if (LANG === "zh") return zh;
  if (en !== undefined) return en;
  return DICT[zh] ?? zh;
}

// Pick bilingual fields from data: pick(obj, "summary") reads summary_en / summary_zh.
export function pick(obj, base) {
  if (!obj) return undefined;
  const en = obj[`${base}_en`];
  const zh = obj[`${base}_zh`];
  return LANG === "en" ? (en ?? zh) : (zh ?? en);
}

export function usePrefs() {
  const [lang, setLangState] = useState(LANG);
  const [theme, setThemeState] = useState(initialTheme);
  LANG = lang; // set before children render

  useEffect(() => {
    document.documentElement.lang = lang === "zh" ? "zh-Hant" : "en";
    document.title =
      lang === "zh" ? "微星科技（2377）企業分析" : "MSI (2377) Company Analysis";
    write(LS_LANG, lang);
  }, [lang]);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    write(LS_THEME, theme);
  }, [theme]);

  return {
    lang,
    theme,
    toggleLang: () => setLangState((l) => (l === "zh" ? "en" : "zh")),
    toggleTheme: () => setThemeState((t) => (t === "dark" ? "light" : "dark")),
  };
}
