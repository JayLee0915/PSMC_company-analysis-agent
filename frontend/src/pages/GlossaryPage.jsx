import { useState } from "react";
import { tr, getLang } from "../i18n.jsx";
import { PageIntro, Block } from "./Shared.jsx";

// Glossary of terms used across the site.
// To add a term: push one object into GLOSSARY below.
//   id      -> unique, used for React keys and anchors
//   cat     -> one of the ids in CATEGORIES
//   term    -> { zh, en } main name
//   abbr    -> optional short form shown as a badge (e.g. "ROA")
//   def     -> { zh, en } plain-language definition (1-2 sentences)
//   formula -> optional { zh, en } how this site calculates it
//   seen    -> optional list of page ids (see SEEN) where the term shows up
export const CATEGORIES = [
  { id: "finance", zh: "財務指標", en: "Financial metrics" },
  { id: "frameworks", zh: "分析框架", en: "Analysis frameworks" },
  { id: "quality", zh: "資料品質標籤", en: "Data-quality labels" },
  { id: "industry", zh: "產業與產品", en: "Industry & products" },
  { id: "policy", zh: "政策與永續", en: "Policy & sustainability" },
  { id: "sources", zh: "機構與資料來源", en: "Institutions & data sources" },
];

const SEEN = {
  overview: ["總覽", "Summary"],
  pestel: ["總體環境分析", "PESTEL"],
  industry: ["產業與競爭者", "Industry & Competitors"],
  operation: ["營運分析", "Company (Operational)"],
  financial: ["財務分析", "Company (Financial)"],
  insights: ["商業洞察", "Insights"],
  jobs: ["職缺分析", "Jobs"],
  sources: ["資料來源", "Sources"],
};

export const GLOSSARY = [
  /* ---------------- Financial metrics ---------------- */
  {
    id: "revenue",
    cat: "finance",
    term: { zh: "營業收入", en: "Revenue" },
    def: {
      zh: "公司銷售商品與服務所取得的收入總額，尚未扣除成本與費用。",
      en: "Total income from selling products and services, before any costs or expenses are deducted.",
    },
    seen: ["overview", "financial"],
  },
  {
    id: "gross-profit",
    cat: "finance",
    term: { zh: "營業毛利", en: "Gross profit" },
    def: {
      zh: "營業收入減去營業成本，代表產品本身賺到多少錢。",
      en: "Revenue minus the direct cost of the goods sold. It shows how much the products themselves earn.",
    },
    formula: { zh: "營業收入 − 營業成本", en: "Revenue − cost of goods sold" },
    seen: ["financial"],
  },
  {
    id: "operating-income",
    cat: "finance",
    term: { zh: "營業利益", en: "Operating income" },
    def: {
      zh: "營業毛利再扣除研發、行銷與管理等營業費用後的利潤，反映本業的獲利能力。",
      en: "Gross profit minus operating expenses such as R&D, marketing and administration. It shows how profitable the core business is.",
    },
    seen: ["financial"],
  },
  {
    id: "net-income",
    cat: "finance",
    term: { zh: "本期淨利", en: "Net income" },
    def: {
      zh: "扣除所有成本、費用、業外損益與稅負之後剩下的最終利潤。",
      en: "The profit left after all costs, non-operating items and taxes.",
    },
    seen: ["financial"],
  },
  {
    id: "eps",
    cat: "finance",
    abbr: "EPS",
    term: { zh: "基本每股盈餘", en: "Basic earnings per share" },
    def: {
      zh: "歸屬於普通股股東的淨利，除以流通在外的加權平均股數，單位為新台幣元。",
      en: "Net income attributable to ordinary shareholders divided by the weighted average number of shares outstanding, in NT$ per share.",
    },
    seen: ["financial"],
  },
  {
    id: "gross-margin",
    cat: "finance",
    term: { zh: "毛利率", en: "Gross margin" },
    def: {
      zh: "每 1 元營收中，扣除營業成本後剩下的比例。數字越高，代表產品本身的賺錢空間越大。",
      en: "The share of each dollar of revenue left after the cost of goods sold. A higher figure means more room to earn on the products themselves.",
    },
    formula: { zh: "營業毛利 ÷ 營業收入", en: "Gross profit ÷ revenue" },
    seen: ["financial"],
  },
  {
    id: "operating-margin",
    cat: "finance",
    term: { zh: "營業利益率", en: "Operating margin" },
    def: {
      zh: "每 1 元營收中，扣除成本與營業費用後仍留下的本業利潤比例。",
      en: "The share of each dollar of revenue that remains as profit from the core business after costs and operating expenses.",
    },
    formula: { zh: "營業利益 ÷ 營業收入", en: "Operating income ÷ revenue" },
    seen: ["financial"],
  },
  {
    id: "net-margin",
    cat: "finance",
    term: { zh: "淨利率", en: "Net margin" },
    def: {
      zh: "每 1 元營收最終轉成淨利的比例，已包含業外損益與稅負。",
      en: "The share of each dollar of revenue that ends up as net income, after non-operating items and taxes.",
    },
    formula: { zh: "本期淨利 ÷ 營業收入", en: "Net income ÷ revenue" },
    seen: ["financial"],
  },
  {
    id: "roa",
    cat: "finance",
    abbr: "ROA",
    term: { zh: "資產報酬率", en: "Return on assets" },
    def: {
      zh: "衡量公司運用資產創造獲利的能力。本站使用年初與年末的平均總資產計算。",
      en: "How well the company turns its assets into profit. This site uses the average of opening and closing total assets.",
    },
    formula: { zh: "全年淨利 ÷ 平均總資產", en: "Full-year net income ÷ average total assets" },
    seen: ["financial"],
  },
  {
    id: "roe",
    cat: "finance",
    abbr: "ROE",
    term: { zh: "股東權益報酬率", en: "Return on equity" },
    def: {
      zh: "衡量公司運用股東出資與累積盈餘創造獲利的能力。本站使用年初與年末的平均權益計算。",
      en: "How well the company turns shareholders' equity into profit. This site uses the average of opening and closing equity.",
    },
    formula: { zh: "全年淨利 ÷ 平均權益", en: "Full-year net income ÷ average equity" },
    seen: ["financial"],
  },
  {
    id: "inventory-turnover",
    cat: "finance",
    term: { zh: "存貨週轉率", en: "Inventory turnover" },
    def: {
      zh: "存貨一年內被賣出並補充的次數。次數越高，通常代表存貨賣得越快、積壓風險越低。",
      en: "How many times inventory is sold and replaced in a year. A higher number usually means stock sells faster and is less likely to pile up.",
    },
    formula: { zh: "全年營業成本 ÷ 平均存貨", en: "Full-year cost of goods sold ÷ average inventory" },
    seen: ["financial"],
  },
  {
    id: "receivables-turnover",
    cat: "finance",
    term: { zh: "應收帳款週轉率", en: "Receivables turnover" },
    def: {
      zh: "公司一年內收回應收帳款的次數，反映客戶付款的速度與收款效率。",
      en: "How many times a year the company collects what customers owe. It reflects how quickly customers pay.",
    },
    formula: { zh: "全年營收 ÷ 平均應收帳款", en: "Full-year revenue ÷ average accounts receivable" },
    seen: ["financial"],
  },
  {
    id: "asset-turnover",
    cat: "finance",
    term: { zh: "總資產週轉率", en: "Total asset turnover" },
    def: {
      zh: "每 1 元資產一年能創造多少營收，用來看資產的運用效率。",
      en: "How much revenue each dollar of assets produces in a year. It shows how efficiently assets are used.",
    },
    formula: { zh: "全年營收 ÷ 平均總資產", en: "Full-year revenue ÷ average total assets" },
    seen: ["financial"],
  },
  {
    id: "average-balance",
    cat: "finance",
    term: { zh: "平均餘額", en: "Average balance" },
    def: {
      zh: "年初與年末資產負債表餘額的平均值。資產負債表只反映某一天的狀態，取平均可以避免年底的單日數字讓比率失真。",
      en: "The average of the opening and closing balance-sheet figures. A balance sheet is a snapshot of one day, so averaging keeps a single year-end number from distorting the ratio.",
    },
    seen: ["financial"],
  },
  {
    id: "annual-basis",
    cat: "finance",
    term: { zh: "四季單季損益加總", en: "Sum of four quarters" },
    def: {
      zh: "本站的年度損益項目（營收、毛利、淨利等）由四個單季數字相加而成，而不是直接引用年報的單一數字。",
      en: "Annual income items on this site (revenue, gross profit, net income and so on) are the sum of the four single-quarter figures rather than one number copied from an annual report.",
    },
    seen: ["financial"],
  },
  {
    id: "mom",
    cat: "finance",
    abbr: "MoM",
    term: { zh: "月增率", en: "Month-over-month" },
    def: {
      zh: "與上個月相比的變動百分比。",
      en: "The percentage change compared with the previous month.",
    },
    seen: ["overview"],
  },
  {
    id: "yoy",
    cat: "finance",
    abbr: "YoY",
    term: { zh: "年增率", en: "Year-over-year" },
    def: {
      zh: "與去年同期（例如去年同月）相比的變動百分比，可排除季節性因素。",
      en: "The percentage change compared with the same period last year, which removes seasonal effects.",
    },
    seen: ["overview"],
  },
  {
    id: "ytd",
    cat: "finance",
    abbr: "YTD",
    term: { zh: "年度累計", en: "Year-to-date" },
    def: {
      zh: "從當年 1 月 1 日累計到最新一個月的數字。",
      en: "The running total from 1 January of the current year up to the latest month.",
    },
    seen: ["overview"],
  },
  {
    id: "units",
    cat: "finance",
    term: { zh: "新台幣仟元與億元", en: "NT$ thousand vs. NT$ 100M" },
    def: {
      zh: "公開財報以「新台幣仟元」表示；為了方便閱讀，本站圖表與表格改用「億元」。1 億元 = 1 億元新台幣 = 100,000 仟元。",
      en: "Public filings report in NT$ thousands. For readability, charts and tables here use NT$ 100 million (億元). 1 億元 = NT$ 100,000,000 = 100,000 thousand.",
    },
    seen: ["overview", "financial"],
  },

  /* ---------------- Analysis frameworks ---------------- */
  {
    id: "pestel",
    cat: "frameworks",
    abbr: "PESTEL",
    term: { zh: "總體環境分析", en: "PESTEL analysis" },
    def: {
      zh: "從政治、經濟、社會、科技、環境、法律六個面向，檢視公司所處的外部大環境，找出機會與威脅。",
      en: "A framework that scans the outside environment of a company across six areas (Political, Economic, Social, Technological, Environmental, Legal) to find opportunities and threats.",
    },
    seen: ["pestel"],
  },
  {
    id: "political",
    cat: "frameworks",
    term: { zh: "政治（P）", en: "Political (P)" },
    def: {
      zh: "政府政策與國際關係對公司的影響，例如貿易政策、出口管制與地緣政治。",
      en: "How government policy and international relations affect the company, such as trade policy, export controls and geopolitics.",
    },
    seen: ["pestel"],
  },
  {
    id: "economic",
    cat: "frameworks",
    term: { zh: "經濟（E）", en: "Economic (E)" },
    def: {
      zh: "景氣與金融環境，例如匯率、通膨、利率與外銷訂單。",
      en: "The business and financial climate, such as exchange rates, inflation, interest rates and export orders.",
    },
    seen: ["pestel"],
  },
  {
    id: "social",
    cat: "frameworks",
    term: { zh: "社會（S）", en: "Social (S)" },
    def: {
      zh: "消費者行為、人口、人才與生活型態的變化，例如電競文化與人才供給。",
      en: "Shifts in consumer behavior, demographics, talent and lifestyle, such as gaming culture and the supply of skilled workers.",
    },
    seen: ["pestel"],
  },
  {
    id: "technological",
    cat: "frameworks",
    term: { zh: "科技（T）", en: "Technological (T)" },
    def: {
      zh: "技術變革帶來的機會與衝擊，例如 AI PC、AI 伺服器與新一代記憶體與晶片。",
      en: "Opportunities and disruption from technology change, such as AI PCs, AI servers and new generations of memory and chips.",
    },
    seen: ["pestel"],
  },
  {
    id: "environmental",
    cat: "frameworks",
    term: { zh: "環境（E）", en: "Environmental (E)" },
    def: {
      zh: "氣候與資源相關的議題，例如碳排放、電子廢棄物與綠色產品要求。",
      en: "Climate and resource issues, such as carbon emissions, electronic waste and green-product requirements.",
    },
    seen: ["pestel"],
  },
  {
    id: "legal",
    cat: "frameworks",
    term: { zh: "法律（L）", en: "Legal (L)" },
    def: {
      zh: "公司必須遵守的法規，例如歐盟的有害物質與電子廢棄物規範。",
      en: "Rules the company has to follow, such as EU restrictions on hazardous substances and electronic waste.",
    },
    seen: ["pestel"],
  },
  {
    id: "impact-labels",
    cat: "frameworks",
    term: { zh: "影響標籤：機會／威脅", en: "Impact labels: Opportunity / Threat" },
    def: {
      zh: "每個外部因素對微星的可能影響：▲ 機會（可能有利）、▼ 威脅（可能不利）、◆ 中性、◇ 不明確（證據不足以判斷）。",
      en: "How each outside factor may affect MSI: ▲ Opportunity (could help), ▼ Threat (could hurt), ◆ Neutral, ◇ Unclear (not enough evidence to tell).",
    },
    seen: ["pestel"],
  },
  {
    id: "fact-vs-interpretation",
    cat: "frameworks",
    term: { zh: "事實與推論", en: "Fact vs. interpretation" },
    def: {
      zh: "「事實」是來源明確寫出或由資料直接算出的內容；「推論」是 AI 或分析者根據事實做出的判斷。本站把兩者分開標示，避免混淆。",
      en: "A fact is stated by a source or calculated directly from data. An interpretation is a judgement an AI or analyst draws from the facts. The site labels them separately so they are not confused.",
    },
    seen: ["pestel", "industry", "operation", "insights"],
  },
  {
    id: "peer-comparison",
    cat: "frameworks",
    term: { zh: "同業比較", en: "Peer comparison" },
    def: {
      zh: "用相同的指標與期間，把微星和華碩、技嘉並排比較，看出各自的強弱。",
      en: "Putting MSI side by side with ASUS and GIGABYTE on the same measures and periods to see where each is stronger or weaker.",
    },
    seen: ["industry", "financial", "insights"],
  },

  /* ---------------- Data-quality labels ---------------- */
  {
    id: "q-verified",
    cat: "quality",
    term: { zh: "✔ 已驗證", en: "✔ Verified" },
    def: {
      zh: "已和官方或原始來源核對過的資料。",
      en: "Data that has been checked against an official or primary source.",
    },
    seen: ["sources", "industry", "jobs"],
  },
  {
    id: "q-calculated",
    cat: "quality",
    term: { zh: "ƒ 計算值", en: "ƒ Calculated" },
    def: {
      zh: "由程式依原始財務報表計算出來的數字，不是 AI 預測值。",
      en: "A number computed by code from the original financial statements. It is not an AI prediction.",
    },
    seen: ["financial", "sources"],
  },
  {
    id: "q-estimated",
    cat: "quality",
    term: { zh: "≈ 估計值", en: "≈ Estimated" },
    def: {
      zh: "並非來源直接公布，而是依其他資料推估的數字，使用時需留意誤差。",
      en: "A figure the source does not report directly but that was approximated from other data. Treat it with some caution.",
    },
    seen: ["sources"],
  },
  {
    id: "q-unavailable",
    cat: "quality",
    term: { zh: "∅ 查無資料", en: "∅ Unavailable" },
    def: {
      zh: "已經找過但沒有找到可用的資料，本站不會用猜測來填補。",
      en: "No usable data was found. The site does not fill the gap with guesses.",
    },
    seen: ["sources"],
  },
  {
    id: "q-unverified",
    cat: "quality",
    term: { zh: "? 未驗證", en: "? Unverified" },
    def: {
      zh: "已經蒐集到，但尚未和原始來源核對。",
      en: "Collected, but not yet checked against the original source.",
    },
    seen: ["sources"],
  },

  /* ---------------- Industry & products ---------------- */
  {
    id: "oem-odm",
    cat: "industry",
    abbr: "OEM / ODM",
    term: { zh: "代工與委託設計製造", en: "Contract manufacturing" },
    def: {
      zh: "OEM（原廠委託製造）依客戶提供的設計生產；ODM（委託設計製造）連設計也由製造商負責，成品再以客戶品牌銷售。",
      en: "An OEM (original equipment manufacturer) builds to a customer's design; an ODM (original design manufacturer) also does the design. The finished product is sold under the customer's brand.",
    },
    seen: ["industry", "operation"],
  },
  {
    id: "own-brand",
    cat: "industry",
    term: { zh: "自有品牌業務", en: "Own-brand business" },
    def: {
      zh: "以公司自己的品牌直接銷售產品，與替他人代工相對。毛利通常較高，但需要自行投入行銷與通路。",
      en: "Selling products under the company's own brand, as opposed to making them for others. Margins are often higher, but the company has to fund its own marketing and distribution.",
    },
    seen: ["industry", "operation"],
  },
  {
    id: "gpu",
    cat: "industry",
    abbr: "GPU",
    term: { zh: "圖形處理器（顯示卡）", en: "Graphics processing unit (graphics card)" },
    def: {
      zh: "負責繪圖運算的晶片，也被大量用於 AI 運算。裝在電路板上、可插入電腦的成品稱為顯示卡。",
      en: "A chip built for graphics work that is also widely used for AI computing. Mounted on a board that plugs into a PC, it is sold as a graphics card.",
    },
    seen: ["industry", "pestel", "insights"],
  },
  {
    id: "motherboard",
    cat: "industry",
    term: { zh: "主機板", en: "Motherboard" },
    def: {
      zh: "電腦的主電路板，連接處理器、記憶體、顯示卡與儲存裝置。微星、華碩與技嘉都是主要的主機板品牌。",
      en: "The main circuit board of a PC that connects the processor, memory, graphics card and storage. MSI, ASUS and GIGABYTE are all major motherboard brands.",
    },
    seen: ["industry", "operation"],
  },
  {
    id: "gaming",
    cat: "industry",
    term: { zh: "電競／遊戲硬體", en: "Gaming & eSports hardware" },
    def: {
      zh: "為高效能遊戲設計的產品，例如電競筆電、顯示卡、主機板與顯示器。電競是指以電子遊戲進行的競賽。",
      en: "Products built for high-performance gaming, such as gaming laptops, graphics cards, motherboards and monitors. eSports are organized competitions played on video games.",
    },
    seen: ["industry", "operation", "pestel"],
  },
  {
    id: "diy",
    cat: "industry",
    abbr: "DIY",
    term: { zh: "自組電腦市場", en: "DIY PC market" },
    def: {
      zh: "愛好者自行挑選零組件、親手組裝電腦的市場，是主機板與顯示卡的重要客群。",
      en: "The market of enthusiasts who pick components and build their own PCs. They are an important customer group for motherboards and graphics cards.",
    },
    seen: ["industry"],
  },
  {
    id: "ai-pc",
    cat: "industry",
    term: { zh: "AI PC", en: "AI PC" },
    def: {
      zh: "具備專用硬體（通常是 NPU 神經網路處理器），能在本機執行 AI 功能的電腦。",
      en: "A PC with dedicated hardware, usually an NPU (neural processing unit), that can run AI features locally.",
    },
    seen: ["pestel", "industry", "insights"],
  },
  {
    id: "ai-server",
    cat: "industry",
    term: { zh: "AI 伺服器", en: "AI server" },
    def: {
      zh: "為 AI 訓練與推論最佳化的伺服器，通常搭載多顆 GPU 或其他加速器。",
      en: "A server optimized for AI training and inference, typically fitted with several GPUs or other accelerators.",
    },
    seen: ["industry", "pestel"],
  },
  {
    id: "dram-nand",
    cat: "industry",
    abbr: "DRAM / NAND",
    term: { zh: "記憶體與快閃記憶體", en: "Memory and flash storage" },
    def: {
      zh: "DRAM 是電腦運作時使用的主記憶體；NAND Flash 用於 SSD 等儲存裝置。兩者價格會週期性漲跌，進而影響電腦、顯示卡與伺服器的成本。",
      en: "DRAM is the main working memory of a computer; NAND flash is used in storage such as SSDs. Their prices rise and fall in cycles, which can change the cost of PCs, graphics cards and servers.",
    },
    seen: ["industry"],
  },
  {
    id: "semiconductor",
    cat: "industry",
    term: { zh: "半導體", en: "Semiconductor" },
    def: {
      zh: "用來製造晶片的材料與產業。處理器、GPU 與記憶體都屬於半導體產品，是電腦硬體最核心的零組件。",
      en: "The material and industry behind chips. Processors, GPUs and memory are all semiconductor products and the core components of computer hardware.",
    },
    seen: ["pestel"],
  },
  {
    id: "chip-vendors",
    cat: "industry",
    abbr: "NVIDIA · AMD · Intel",
    term: { zh: "主要晶片供應商", en: "Key chip suppliers" },
    def: {
      zh: "NVIDIA 與 AMD 設計 GPU，AMD 與 Intel 設計處理器（CPU）。微星等硬體品牌採用這些晶片製造顯示卡、主機板與筆電。",
      en: "NVIDIA and AMD design GPUs; AMD and Intel design processors (CPUs). Hardware brands such as MSI build graphics cards, motherboards and laptops around these chips.",
    },
    seen: ["industry", "pestel"],
  },
  {
    id: "supply-chain",
    cat: "industry",
    term: { zh: "供應鏈", en: "Supply chain" },
    def: {
      zh: "從零組件採購、生產組裝到出貨給客戶的整個流程與合作夥伴網路。",
      en: "The whole network of suppliers and steps, from buying components through assembly to delivery to customers.",
    },
    seen: ["pestel"],
  },
  {
    id: "channel",
    cat: "industry",
    term: { zh: "通路", en: "Sales channel" },
    def: {
      zh: "產品送到消費者手上的管道，例如經銷商、零售店與電商平台。",
      en: "The routes a product takes to reach buyers, such as distributors, retail stores and e-commerce platforms.",
    },
    seen: ["operation"],
  },
  {
    id: "b2b",
    cat: "industry",
    abbr: "B2B",
    term: { zh: "企業對企業", en: "Business-to-business" },
    def: {
      zh: "客戶是企業而非一般消費者的銷售模式，例如伺服器與商用電腦。",
      en: "Selling to companies rather than to individual consumers, for example servers and business PCs.",
    },
    seen: ["operation"],
  },
  {
    id: "computex",
    cat: "industry",
    term: { zh: "台北國際電腦展", en: "Computex" },
    def: {
      zh: "每年在台北舉行的電腦與資通訊展覽，各家硬體品牌常在此發表新品。",
      en: "An annual computing and ICT trade show in Taipei where hardware brands often launch new products.",
    },
    seen: ["pestel"],
  },
  {
    id: "win10",
    cat: "industry",
    term: { zh: "Windows 10 終止支援", en: "Windows 10 end of support" },
    def: {
      zh: "微軟於 2025 年 10 月 14 日停止為 Windows 10 提供一般安全性更新，可能促使個人與企業汰換舊電腦，帶動換機需求。",
      en: "Microsoft stopped providing regular security updates for Windows 10 on 14 October 2025. This can push people and companies to replace older PCs and lift demand.",
    },
    seen: ["industry"],
  },
  {
    id: "entry-level",
    cat: "industry",
    term: { zh: "入門級職缺", en: "Entry-level opening" },
    def: {
      zh: "適合社會新鮮人或工作經驗很少的人申請的職位。",
      en: "A position suited to new graduates or people with little work experience.",
    },
    seen: ["jobs"],
  },

  /* ---------------- Policy & sustainability ---------------- */
  {
    id: "export-controls",
    cat: "policy",
    term: { zh: "出口管制", en: "Export controls" },
    def: {
      zh: "政府對特定技術或產品（例如先進晶片）輸往某些國家或對象所設的限制，可能影響銷售與供應鏈布局。",
      en: "Government limits on sending certain technologies or products, such as advanced chips, to particular countries or buyers. They can affect sales and supply-chain choices.",
    },
    seen: ["pestel", "insights"],
  },
  {
    id: "fx",
    cat: "policy",
    abbr: "FX",
    term: { zh: "匯率", en: "Exchange rate" },
    def: {
      zh: "兩種貨幣的兌換比率。許多電子產品以美元計價出口，新台幣升值時，這些收入換算成新台幣會變少。",
      en: "The rate at which one currency trades for another. Many electronics exports are priced in US dollars, so when the NT$ strengthens, that revenue is worth less in NT$.",
    },
    seen: ["pestel", "insights"],
  },
  {
    id: "inflation",
    cat: "policy",
    term: { zh: "通貨膨脹", en: "Inflation" },
    def: {
      zh: "整體物價持續上漲的現象，會推高成本，也可能削弱消費者的購買力。",
      en: "A sustained rise in overall prices. It raises costs and can weaken consumers' buying power.",
    },
    seen: ["industry"],
  },
  {
    id: "rohs",
    cat: "policy",
    abbr: "RoHS",
    term: { zh: "有害物質限制指令", en: "Restriction of Hazardous Substances" },
    def: {
      zh: "歐盟規範，限制電子電機產品中鉛、汞等特定有害物質的含量。",
      en: "An EU directive that limits certain hazardous substances, such as lead and mercury, in electrical and electronic products.",
    },
    seen: ["pestel"],
  },
  {
    id: "weee",
    cat: "policy",
    abbr: "WEEE",
    term: { zh: "廢電機電子設備指令", en: "Waste Electrical and Electronic Equipment" },
    def: {
      zh: "歐盟規範，要求電子產品的生產與銷售業者負責回收與處理廢棄產品。",
      en: "An EU directive that makes producers and sellers of electronics responsible for collecting and recycling discarded products.",
    },
    seen: ["pestel"],
  },
  {
    id: "epeat",
    cat: "policy",
    abbr: "EPEAT",
    term: { zh: "電子產品環境評估工具", en: "Electronic Product Environmental Assessment Tool" },
    def: {
      zh: "針對電子產品的環境績效評級制度，常被政府與企業採購時用作參考。",
      en: "An environmental rating system for electronics that governments and companies often use as a reference when buying.",
    },
    seen: ["pestel", "operation"],
  },
  {
    id: "esg",
    cat: "policy",
    abbr: "ESG",
    term: { zh: "環境、社會與公司治理", en: "Environmental, Social and Governance" },
    def: {
      zh: "評估公司永續表現的三個面向：對環境的影響、對員工與社會的責任，以及董事會與管理制度是否健全。",
      en: "Three lenses for judging a company's sustainability: its impact on the environment, its responsibility to people and society, and how well it is governed.",
    },
    seen: ["operation", "insights"],
  },
  {
    id: "carbon",
    cat: "policy",
    term: { zh: "碳排放", en: "Carbon emissions" },
    def: {
      zh: "公司活動或產品所產生的溫室氣體，通常換算成二氧化碳當量來比較。",
      en: "Greenhouse gases produced by a company's activities or products, usually compared in CO₂-equivalent terms.",
    },
    seen: ["pestel"],
  },
  {
    id: "scope-1",
    cat: "policy",
    term: { zh: "範疇一排放", en: "Scope 1 emissions" },
    def: {
      zh: "公司自己擁有或控制的設施直接排放的溫室氣體，例如自有鍋爐或車輛。範疇二是外購電力等能源的間接排放，範疇三則是供應鏈與產品使用等其他間接排放。",
      en: "Greenhouse gases released directly from sources the company owns or controls, such as its own boilers or vehicles. Scope 2 covers purchased energy such as electricity; Scope 3 covers other indirect emissions across the supply chain and product use.",
    },
    seen: ["pestel"],
  },
  {
    id: "sbti",
    cat: "policy",
    abbr: "SBTi",
    term: { zh: "科學基礎減碳目標", en: "Science Based Targets initiative" },
    def: {
      zh: "一個審查企業減碳目標的倡議組織，確認目標是否符合氣候科學所需的減排幅度。",
      en: "An initiative that reviews corporate emissions targets to check whether they match the cuts climate science calls for.",
    },
    seen: ["operation"],
  },

  /* ---------------- Institutions & data sources ---------------- */
  {
    id: "twse",
    cat: "sources",
    abbr: "TWSE",
    term: { zh: "臺灣證券交易所", en: "Taiwan Stock Exchange" },
    def: {
      zh: "臺灣的上市股票交易所。本站的月營收資料來自 TWSE 的開放資料 API。",
      en: "Taiwan's exchange for listed shares. The monthly revenue on this site comes from the TWSE open-data API.",
    },
    seen: ["overview", "sources"],
  },
  {
    id: "mops",
    cat: "sources",
    abbr: "MOPS",
    term: { zh: "公開資訊觀測站", en: "Market Observation Post System" },
    def: {
      zh: "上市櫃公司依法公告財務報表與重大訊息的平台，本站的損益表與資產負債表由此取得。",
      en: "The platform where listed companies file financial statements and material announcements. The income statements and balance sheets here come from it.",
    },
    seen: ["financial", "sources"],
  },
  {
    id: "moea",
    cat: "sources",
    abbr: "MOEA",
    term: { zh: "經濟部", en: "Ministry of Economic Affairs" },
    def: {
      zh: "臺灣負責經濟與產業政策的政府機關，定期發布外銷訂單等統計。",
      en: "The Taiwan government ministry for economic and industrial policy. It regularly publishes statistics such as export orders.",
    },
    seen: ["pestel", "industry"],
  },
  {
    id: "export-orders",
    cat: "sources",
    term: { zh: "外銷訂單", en: "Export orders" },
    def: {
      zh: "臺灣廠商接到、預計交貨到海外的訂單金額。因為訂單先於出貨，常被當作觀察未來出口與景氣的參考。",
      en: "The value of orders Taiwan-based firms have received for delivery abroad. Orders come before shipments, so they are often used as a hint of future exports and the economy.",
    },
    seen: ["industry"],
  },
  {
    id: "cbc",
    cat: "sources",
    abbr: "CBC",
    term: { zh: "中央銀行", en: "Central Bank of the Republic of China (Taiwan)" },
    def: {
      zh: "臺灣的中央銀行，本站的美元兌新台幣匯率資料來自該機構。",
      en: "Taiwan's central bank. The USD/TWD exchange-rate data on this site comes from it.",
    },
    seen: ["pestel", "sources"],
  },
  {
    id: "usd-twd",
    cat: "sources",
    abbr: "USD/TWD",
    term: { zh: "美元兌新台幣匯率", en: "US dollar to NT dollar rate" },
    def: {
      zh: "1 美元可兌換多少新台幣。數字上升代表新台幣貶值，下降代表新台幣升值。",
      en: "How many NT dollars one US dollar buys. A rising number means the NT$ is weakening; a falling number means it is strengthening.",
    },
    seen: ["pestel"],
  },
  {
    id: "stock-codes",
    cat: "sources",
    term: { zh: "股票代號", en: "Stock codes" },
    def: {
      zh: "在 TWSE 掛牌的公司編號：2377 微星（MSI）、2357 華碩（ASUS）、2376 技嘉（GIGABYTE）。",
      en: "The company identifiers on TWSE: 2377 MSI, 2357 ASUS, 2376 GIGABYTE.",
    },
    seen: ["overview"],
  },
];

const norm = (s) => String(s || "").toLowerCase();

function haystack(t) {
  return norm(
    [
      t.term.zh,
      t.term.en,
      t.abbr,
      t.def.zh,
      t.def.en,
      t.formula?.zh,
      t.formula?.en,
    ].join(" ")
  );
}

export function GlossaryPage({ onGo }) {
  const [query, setQuery] = useState("");
  const [cat, setCat] = useState("all");

  const lang = getLang();
  const other = lang === "zh" ? "en" : "zh";
  const q = norm(query).trim();

  const matches = GLOSSARY.filter(
    (t) => (cat === "all" || t.cat === cat) && (!q || haystack(t).includes(q))
  );
  const countFor = (id) =>
    GLOSSARY.filter((t) => (id === "all" || t.cat === id) && (!q || haystack(t).includes(q))).length;

  const itemsFor = (catId) => matches.filter((t) => t.cat === catId);

  const reset = () => {
    setQuery("");
    setCat("all");
  };

  return (
    <div className="gl-page">
      <PageIntro>
        {tr(
          "本頁用白話整理平台中常見的財務、產業、永續與資料來源用語。財務比率的算法與本站實際使用的計算方式一致。內容僅供學習參考。",
          "Plain-language definitions of the finance, industry, sustainability and data-source terms used across this site. Ratio formulas match how this site actually calculates them. For learning only."
        )}
      </PageIntro>

      <Block
        title={tr("查詢用語", "Find a term")}
        sub={tr(
          "可輸入中文、英文或縮寫（例如 ROE、DRAM、關稅）。",
          "Type in Chinese, English or an abbreviation (for example ROE, DRAM, tariff)."
        )}
      >
        <div className="gl-search">
          <label htmlFor="gl-search-input" className="gl-sr">
            {tr("搜尋名詞解釋", "Search the glossary")}
          </label>
          <input
            id="gl-search-input"
            type="search"
            className="gl-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={tr("搜尋用語…", "Search terms…")}
            autoComplete="off"
          />
        </div>

        <div className="gl-chips" role="group" aria-label={tr("依分類篩選", "Filter by category")}>
          {[{ id: "all", zh: "全部", en: "All" }, ...CATEGORIES].map((c) => (
            <button
              key={c.id}
              type="button"
              className={`gl-chip ${cat === c.id ? "on" : ""}`}
              aria-pressed={cat === c.id}
              onClick={() => setCat(c.id)}
            >
              {tr(c.zh, c.en)} <span className="gl-count">{countFor(c.id)}</span>
            </button>
          ))}
        </div>

        <p className="pg-note" aria-live="polite">
          {tr(
            `顯示 ${matches.length} / ${GLOSSARY.length} 個用語`,
            `Showing ${matches.length} of ${GLOSSARY.length} terms`
          )}
        </p>
      </Block>

      {matches.length === 0 && (
        <div className="empty-state">
          <h4>{tr("找不到符合的用語", "No matching terms")}</h4>
          <p>{tr("試試其他關鍵字，或清除篩選條件。", "Try a different keyword, or clear the filters.")}</p>
          <button type="button" className="gl-chip" onClick={reset}>
            {tr("清除篩選", "Clear filters")}
          </button>
        </div>
      )}

      {CATEGORIES.map((c) => {
        const items = itemsFor(c.id);
        if (items.length === 0) return null;
        return (
          <Block key={c.id} id={`gl-cat-${c.id}`} title={tr(c.zh, c.en)}>
            <dl className="gl-list">
              {items.map((t) => (
                <div className="gl-item" key={t.id} id={`gl-${t.id}`}>
                  <dt>
                    <span className="gl-term">{t.term[lang]}</span>
                    {t.abbr && <span className="pg-badge gl-abbr">{t.abbr}</span>}
                    {t.term[other] !== t.term[lang] && (
                      <span className="gl-alt" lang={other === "zh" ? "zh-Hant" : "en"}>
                        {t.term[other]}
                      </span>
                    )}
                  </dt>
                  <dd>
                    <p>{t.def[lang]}</p>
                    {t.formula && (
                      <p className="gl-formula">
                        <span className="gl-formula-label">{tr("算法", "Formula")}</span>
                        <code>{t.formula[lang]}</code>
                      </p>
                    )}
                    {t.seen && onGo && (
                      <div className="gl-seen">
                        <span>{tr("出現於", "Seen in")}</span>
                        {t.seen.map((p) => (
                          <button
                            key={p}
                            type="button"
                            className="gl-link"
                            onClick={() => onGo(p)}
                          >
                            {tr(SEEN[p][0], SEEN[p][1])}
                          </button>
                        ))}
                      </div>
                    )}
                  </dd>
                </div>
              ))}
            </dl>
          </Block>
        );
      })}
    </div>
  );
}
