import { useEffect, useRef, useState } from "react";
import { tr } from "./i18n.jsx";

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

export default function AudioGuide({ activePage, lang, msi, dataPeriod }) {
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