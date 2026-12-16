import { tr } from "../i18n.jsx";
import { PageIntro, Block } from "./Shared.jsx";

// Edit this list to change the Team Member tab (and the audio guide reads from it too).
// One profile section per member: names, department & year, role, AI usage & verification, learning journey.
//   fullEn       -> full English name (shown on the front; falls back to `en` if empty)
//   en           -> nickname (keep as is: the audio guide and React keys use it)
//   areas        -> short contribution tags [{ zh, en }]
//   roleZh/roleEn -> detailed contribution (also read by the audio guide)
//   dept / year   -> { zh, en } shown in the profile header
//   video         -> { id, short, url } YouTube video (id = video ID; short = true for vertical Shorts)
//   ai / journey  -> AI Usage & Verification and Learning Journey sections (shapes below)
export const INSTRUCTOR = { zh: "駱世民", en: "Prof. Shihmin Lo" };

// Section data shapes:
//   ai.tools   -> [{ name, zh, en }]   which AI tool, and what it was used for
//   ai.aiDid / ai.iDid (optional) -> { zh: [...], en: [...] }  "who did what" split
//   ai.verify  -> { zh, en }           how the output was checked (optional)
//   journey    -> [{ k, zh, en }]      k = "learned" | "challenge" | "fix" | "takeaway"
//                                      (leave a step or `verify` out to hide it)
export const TEAM = [
  {
    zh: "李則言",
    en: "Jay",
    video: { id: "gGKkKChRJKs", short: true, url: "https://www.youtube.com/shorts/gGKkKChRJKs" },
    fullEn: "",
    areas: [
      { zh: "PRD", en: "PRD" },
      { zh: "專案架構", en: "Repo setup" },
      { zh: "財務分析", en: "Financial pipeline" },
      { zh: "PESTEL", en: "PESTEL" },
      { zh: "前端整合", en: "Frontend integration" },
    ],
    roleZh: "參與小組 PRD、專案儲存庫架構與設定、財務分析流程、年度財務比率計算與驗證、PESTEL 分析、財務資料與前端整合。",
    roleEn:
      "Participated in the group PRD; project repository structure and setup; financial analysis pipeline; annual financial ratio calculation and validation; PESTEL analysis; and financial data integration with the frontend.",
    dept: { zh: "資訊管理", en: "Information Management" },
    year: { zh: "一年級", en: "1st year" },
    ai: {
      tools: [
        {
          name: "ChatGPT",
          zh: "協助 Python 程式設計與除錯、理解財務概念、設計財務分析流程，並改善財務報告的結構",
          en: "Python programming, debugging, understanding financial concepts, designing the financial analysis pipeline, and improving the structure of financial reports",
        },
        {
          name: "Groq API",
          zh: "整合進財務分析流程，用來產生 AI 財務洞察",
          en: "Integrated into the financial analysis pipeline to generate AI-powered financial insights",
        },
      ],
      verify: {
        zh: "將 AI 產出的結果與原始財務資料交叉比對，驗證季度與年度數字，並測試計算出的財務比率。財務流程已通過全部 15 筆年度資料的交叉驗證。我也檢查了產生的洞察內容，並在 React 前端測試匯出的 JSON 資料，確認結果顯示正確。",
        en: "Cross-checked the AI-generated results against the original financial data, validated quarterly and annual figures, and tested the calculated financial ratios. The financial pipeline passed cross-validation for all 15 annual records. Also reviewed the generated insights and tested the exported JSON data on the React frontend to make sure the results displayed correctly.",
      },
    },
    journey: [
      {
        k: "learned",
        zh: "學會使用 Python、API 與 AI 工具建立財務分析流程、計算財務比率，並將資料整合到 React 前端。",
        en: "Learned how to use Python, APIs, and AI tools to build a financial analysis pipeline, calculate financial ratios, and integrate data into a React frontend.",
      },
      {
        k: "challenge",
        zh: "最大的挑戰之一是確保財務資料與 AI 產生之洞察的正確性。",
        en: "One of the biggest challenges was ensuring the accuracy of financial data and AI-generated insights.",
      },
      {
        k: "fix",
        zh: "透過交叉驗證、除錯與人工檢查結果來解決。",
        en: "Addressed through cross-validation, debugging, and manually reviewing the results.",
      },
      {
        k: "takeaway",
        zh: "AI 能讓商業分析更有效率，但要產出可靠的結果，人工驗證、批判性思考與有效的團隊合作不可或缺。",
        en: "AI can make business analysis more efficient, but human verification, critical thinking, and effective teamwork are essential for producing reliable results.",
      },
    ],
  },
  {
    zh: "顏宥菁",
    en: "Gina",
    video: { id: "vd8qYl4Z0U0", short: false, url: "https://youtu.be/vd8qYl4Z0U0" },
    fullEn: "",
    areas: [
      { zh: "PRD", en: "PRD" },
      { zh: "競爭者分析", en: "Competitor analysis" },
      { zh: "技嘉與華碩", en: "GIGABYTE & ASUS" },
    ],
    roleZh: "參與小組 PRD；完成競爭者分析（技嘉與華碩）與初步測試，著重重疊的業務領域。",
    roleEn:
      "Participated in the group PRD; completed the competitor analysis (GIGABYTE and ASUS) and initial tests, with a stronger focus on overlapping business segments.",
    dept: { zh: "社工系", en: "SPSW" },
    year: { zh: "二年級", en: "2nd year (Sophomore)" },
    ai: {
      tools: [
        {
          name: "ChatGPT",
          zh: "用於競爭者分析：協助蒐集與整理資料，主要扮演研究助理的角色",
          en: "Competitor analysis: collecting and organizing information, mainly as a research assistant",
        },
      ],
      verify: {
        zh: "用官方來源查證事實，並修改內容以確保正確。",
        en: "Checked the facts against official sources and revised the content to ensure accuracy.",
      },
    },
    journey: [
      {
        k: "learned",
        zh: "學會如何比較競爭者並分析其經營策略。",
        en: "Learned how to compare competitors and analyze their business strategies.",
      },
      { k: "challenge", zh: "找到可靠的資訊。", en: "Finding reliable information." },
      {
        k: "fix",
        zh: "查看官方網站與其他來源來解決。",
        en: "Solved by checking official websites and other sources.",
      },
      {
        k: "takeaway",
        zh: "團隊合作與清楚的溝通對完成專案很重要。",
        en: "Teamwork and clear communication are important for completing a project.",
      },
    ],
  },
  {
    zh: "李承和",
    en: "Aldrich",
    video: { id: "I7xSgtOzXfg", short: false, url: "https://www.youtube.com/watch?v=I7xSgtOzXfg" },
    fullEn: "",
    areas: [
      { zh: "PRD", en: "PRD" },
      { zh: "自動化", en: "Automation" },
      { zh: "月營收追蹤", en: "Revenue tracking" },
      { zh: "BI 圖表", en: "BI chart" },
    ],
    roleZh: "參與小組 PRD；GitHub Actions 自動化（排程更新資料）、月營收歷史追蹤、商業智慧圖表（微星、華碩、技嘉月營收比較）。",
    roleEn:
      "Participated in the group PRD; GitHub Actions automation (scheduled data updates); monthly revenue history tracking; and the Business Intelligence chart (monthly revenue comparison of MSI, ASUS, and GIGABYTE).",
    dept: { zh: "國企", en: "International Business" },
    year: { zh: "四年級", en: "Senior (4th year)" },
    ai: {
      tools: [
        { name: "ChatGPT", zh: "撰寫 PRD 初稿", en: "Drafting the PRD" },
        {
          name: "Claude",
          zh: "撰寫 GitHub Actions 自動化、月營收歷史與圖表的程式，並指導如何上傳",
          en: "Coding the GitHub Actions automation, revenue history and chart, plus guidance on uploading",
        },
      ],
      aiDid: { zh: ["完成大部分的程式撰寫"], en: ["Wrote most of the code"] },
      iDid: {
        zh: ["提供專案檔案", "上傳變更", "檢查結果"],
        en: ["Provided the project files", "Uploaded the changes", "Reviewed the results"],
      },
    },
    journey: [
      {
        k: "learned",
        zh: "在沒有任何程式基礎的情況下，學會 GitHub、終端機（Terminal）與 GitHub Actions 的基本操作。",
        en: "Learned the basics of GitHub, Terminal and GitHub Actions with no previous coding experience.",
      },
      {
        k: "challenge",
        zh: "最大的困難是常把檔案複製到錯誤的資料夾。",
        en: "My main challenge was copying files into the wrong folder.",
      },
      {
        k: "takeaway",
        zh: "商業分析仰賴資料持續更新與驗證；團隊合作在分工明確、及早溝通時更順暢。",
        en: "Business analysis depends on keeping data updated and verified, and teamwork works better with clear responsibilities and early communication.",
      },
    ],
  },
  {
    zh: "徐美珠",
    en: "Devina Valenti",
    video: { id: "O44JCa40OrA", short: false, url: "https://youtu.be/O44JCa40OrA" },
    fullEn: "Devina Valenti",
    areas: [
      { zh: "PRD", en: "PRD" },
      { zh: "營運與產業分析", en: "Operations & industry" },
      { zh: "職缺分析", en: "Jobs" },
      { zh: "網頁功能", en: "Web features" },
    ],
    roleZh: "參與並完成小組 PRD、營運分析、產業分析、職缺分析與團隊成員頁；網頁功能（雙語、語音導覽、主題切換、頁尾）。",
    roleEn:
      "Participated in and finalized the Group PRD; built the Company (Operational), Industry, Jobs, and Team Member pages; and built the web features (bilingual support, audio guide, theme, and footer).",
    dept: { zh: "國企", en: "International Business" },
    year: { zh: "三年級", en: "Junior (3rd year)" },
    ai: {
      tools: [
        {
          name: "Gemini · Claude · ChatGPT",
          zh: "用於定稿 PRD",
          en: "Finalizing the PRD",
        },
        {
          name: "Claude",
          zh: "整個學期專題（TP）開發過程中主要諮詢的工具",
          en: "The main tool consulted throughout the term project (TP) development",
        },
        {
          name: "Groq API + Gemini",
          zh: "後端自動化整合 AI 產生的營運分析與產業分析，以 Groq API 為主、Gemini 為備援",
          en: "Backend automation: AI-generated Company Operational Analysis and Industry Analysis via the Groq API, with Gemini as a fallback",
        },
      ],
    },
    journey: [
      {
        k: "learned",
        zh: "學到許多從零打造網頁應用的知識——從在 PRD 中定義並定稿規格，到將網站部署到 GitHub Pages。",
        en: "Learned a great deal about building a web application from scratch, from defining and finalizing specifications in the PRD to deploying the site on GitHub Pages.",
      },
      {
        k: "takeaway",
        zh: "除了技術能力，這個專案也教會我如何有效溝通並在團隊中合作。",
        en: "Beyond technical skills, this project also taught me how to communicate effectively and collaborate within a team.",
      },
    ],
  },
  {
    zh: "柯喬安",
    en: "Jo-Anne",
    video: { id: "JwqTXrGrSPo", short: true, url: "https://www.youtube.com/shorts/JwqTXrGrSPo" },
    fullEn: "",
    areas: [
      { zh: "PRD", en: "PRD" },
      { zh: "網站最終檢查", en: "Final website check" },
    ],
    roleZh: "參與小組 PRD（撰寫個人 PRD）；負責網站的最終檢查。",
    roleEn: "Participated in the PRD (wrote an individual PRD) and did the final check of the website.",
    dept: { zh: "外國語文學系（DFLL）", en: "Foreign Languages & Literature (DFLL)" },
    year: { zh: "一年級", en: "Freshman (1st year)" },
    ai: {
      tools: [
        {
          name: "ChatGPT",
          zh: "撰寫個人 PRD，以理解專案需求",
          en: "Developing an individual PRD to understand the project requirements",
        },
      ],
      verify: {
        zh: "對照教授的要求，校對並修改 AI 生成的建議。",
        en: "Proofread and revised the AI-generated suggestions against the professor's requirements.",
      },
    },
    journey: [
      {
        k: "learned",
        zh: "學會如何撰寫 PRD，並把專案構想轉化為結構化的需求。雖然我的個人 PRD 沒有被納入最終的小組版本，但這個過程讓我了解界定專案範圍、找出使用者需求與整理功能需求的重要性。",
        en: "Learned how to develop a PRD and translate project ideas into structured requirements. Although my individual PRD was not incorporated into the final group version, the process helped me understand the importance of defining project scope, identifying user needs, and organizing functional requirements.",
      },
      {
        k: "challenge",
        zh: "因住院，我無法完整參與小組合作的後期階段。",
        en: "Due to hospitalization, I was unable to participate fully in the later stages of group collaboration.",
      },
      {
        k: "takeaway",
        zh: "對專案規劃流程有了更深入的理解。",
        en: "Gained a better understanding of the project planning process.",
      },
    ],
  },
];

// Team-level learning journey summary (shown after the Instructor block).
export const TEAM_JOURNEY = {
  zh: [
    "在一個學期中，我們五人小組從零開始打造了一個公司分析網站。我們先撰寫產品需求文件（PRD）來定義網站規格，再逐步完成各個部分：以 Python 建立並交叉驗證年度財務比率的流程、競爭者與產業分析、PESTEL 與營運分析，以及具備雙語、語音導覽與主題切換的 React 前端。我們也使用 GitHub Actions 自動更新資料，並將網站部署到 GitHub Pages。",
    "過程中，我們學會把 AI 工具（ChatGPT、Claude、Gemini 與 Groq API）當作助手，而不是最終答案；每一份 AI 產出都會對照原始財務資料或官方來源驗證。最大的挑戰是資料正確性、尋找可靠資訊，以及在不同程度的成員之間協調分工。我們透過交叉驗證、除錯、明確分工與及早溝通來解決。最大的收穫是：AI 能讓商業分析更有效率，但讓結果可靠的是人工驗證、批判性思考與團隊合作。",
  ],
  en: [
    "Over one term, our five-person team built a full company analysis web application from scratch. We started by writing the Product Requirements Document (PRD) to define what the site should do, then built each piece: a Python financial pipeline that calculates and cross-validates annual ratios, competitor and industry analyses, PESTEL and operational analyses, and a React frontend with bilingual support, an audio guide, and theme switching. We used GitHub Actions to keep data updated automatically and deployed the site on GitHub Pages.",
    "Along the way, we learned to use AI tools (ChatGPT, Claude, Gemini, and the Groq API) as assistants, not as final answers. Every AI output was verified against original financial data or official sources before it was used. Our biggest challenges were data accuracy, finding reliable information, and coordinating work across different skill levels. We solved them through cross-checking, debugging, clear role division, and early communication. Our key takeaway: AI makes business analysis faster, but human verification, critical thinking, and teamwork are what make the results reliable.",
  ],
};

// One accent colour per member (cycled). Tokens are defined in pages.css for light + dark.
const ACCENTS = ["var(--c-2377)", "var(--c-2357)", "var(--c-2376)", "var(--tm-4)", "var(--tm-5)"];

const slug = (m) => "member-" + m.en.toLowerCase().replace(/[^a-z0-9]+/g, "-");

function Part({ num, title, children }) {
  return (
    <div className="tm-part">
      <h4 className="tm-part-title">
        <span className="tm-part-num" aria-hidden="true">
          {num}
        </span>
        {title}
      </h4>
      {children}
    </div>
  );
}

function MemberProfile({ m, index }) {
  const name = m.fullEn || m.en;
  const initial = (m.en || "?").trim().charAt(0).toUpperCase();

  return (
    <section className="tm-profile" id={slug(m)} style={{ "--tm-accent": ACCENTS[index % ACCENTS.length] }}>
      <header className="tm-head">
        <div className="tm-avatar" aria-hidden="true">
          {initial}
        </div>
        <div className="tm-head-text">
          <h3 className="tm-zh">{m.zh}</h3>
          <p className="tm-en">{name}</p>
          {m.fullEn && m.fullEn !== m.en && <p className="tm-nick">{tr(`暱稱：${m.en}`, `Goes by “${m.en}”`)}</p>}
          <div className="tm-chips">
            {m.dept && <span className="tm-chip">{tr(m.dept.zh, m.dept.en)}</span>}
            {m.year && <span className="tm-chip">{tr(m.year.zh, m.year.en)}</span>}
          </div>
        </div>
      </header>

      <Part num={1} title={tr("負責工作", "Role")}>
        {(m.roleZh || m.roleEn) && <p className="tm-text">{tr(m.roleZh, m.roleEn)}</p>}
        {m.areas.length > 0 && (
          <div className="tm-tags">
            {m.areas.map((a) => (
              <span className="tm-tag" key={a.en}>
                {tr(a.zh, a.en)}
              </span>
            ))}
          </div>
        )}
      </Part>

      {m.ai && (
        <Part num={2} title={tr("AI 使用與驗證", "AI Usage & Verification")}>
          <AiPanel m={m} />
        </Part>
      )}

      {m.journey && m.journey.some((st) => st.zh || st.en) && (
        <Part num={3} title={tr("學習歷程", "Learning Journey")}>
          <JourneyPanel m={m} />
        </Part>
      )}

      {m.video && (
        <Part num={4} title={tr("影片", "Video")}>
          <VideoPanel m={m} />
        </Part>
      )}
    </section>
  );
}

function VideoPanel({ m }) {
  const v = m.video;
  if (!v) return null;
  return (
    <div className={"tm-video" + (v.short ? " tm-video-short" : "")}>
      <div className="tm-video-frame">
        <iframe
          src={`https://www.youtube.com/embed/${v.id}`}
          title={tr(`${m.zh} 的影片`, `${m.fullEn || m.en}'s video`)}
          loading="lazy"
          allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
          referrerPolicy="strict-origin-when-cross-origin"
          allowFullScreen
        />
      </div>
      <a className="tm-video-link" href={v.url} target="_blank" rel="noopener noreferrer">
        ▶ {tr("在 YouTube 觀看", "Watch on YouTube")}
      </a>
    </div>
  );
}

function AiPanel({ m }) {
  const ai = m.ai;
  if (!ai) return null;
  const hasSplit = ai.aiDid && ai.iDid;
  return (
    <div className="tm-panel">
      <div className="tm-tools">
        {ai.tools.map((t) => (
          <div className="tm-tool" key={t.name + t.en}>
            <span className="tm-tool-name">{t.name}</span>
            <p>{tr(t.zh, t.en)}</p>
          </div>
        ))}
      </div>

      {hasSplit && (
        <div className="tm-split">
          <div className="tm-split-col tm-split-ai">
            <h5>{tr("AI 負責", "What AI did")}</h5>
            <ul>
              {ai.aiDid.zh.map((_, i) => (
                <li key={i}>{tr(ai.aiDid.zh[i], ai.aiDid.en[i])}</li>
              ))}
            </ul>
          </div>
          <div className="tm-split-col tm-split-me">
            <h5>{tr("我負責", "What I did")}</h5>
            <ul>
              {ai.iDid.zh.map((_, i) => (
                <li key={i}>{tr(ai.iDid.zh[i], ai.iDid.en[i])}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {ai.verify && (ai.verify.zh || ai.verify.en) && (
        <div className="tm-verify">
          <h5>✓ {tr("我如何驗證 AI 的結果", "How I verified the output")}</h5>
          <p>{tr(ai.verify.zh, ai.verify.en)}</p>
        </div>
      )}
    </div>
  );
}

const STEP_LABELS = {
  learned: { zh: "我學到", en: "What I learned" },
  challenge: { zh: "挑戰", en: "Challenge" },
  fix: { zh: "如何解決", en: "How I fixed it" },
  takeaway: { zh: "最大收穫", en: "Key takeaway" },
};

function JourneyPanel({ m }) {
  const steps = (m.journey || []).filter((st) => st.zh || st.en);
  if (!steps.length) return null;
  return (
    <ol className="tm-steps">
      {steps.map((st, i) => (
        <li className="tm-step" key={st.k}>
          <span className="tm-step-num" aria-hidden="true">
            {i + 1}
          </span>
          <h5>{tr(STEP_LABELS[st.k].zh, STEP_LABELS[st.k].en)}</h5>
          <p>{tr(st.zh, st.en)}</p>
        </li>
      ))}
    </ol>
  );
}

export function TeamPage() {
  return (
    <>
      <PageIntro>
        {tr(
          "本專案由駱世民教授指導，以下為五位小組成員。每位成員都列出負責工作、AI 使用與驗證，以及學習歷程。",
          "This project is supervised by Prof. Shihmin Lo; below are the five group members. Each member lists their role, AI usage & verification, and learning journey."
        )}
      </PageIntro>

      <Block title={tr("指導老師", "Instructor")}>
        <div className="pg-card">
          <h5>
            {tr(INSTRUCTOR.zh, INSTRUCTOR.en)}
            <span className="pg-code">{tr(INSTRUCTOR.en, INSTRUCTOR.zh)}</span>
          </h5>
          <p>{tr("1151 PMCS-EMI · 第 1 組指導教授", "1151 PMCS-EMI · Group 1 Instructor")}</p>
        </div>
      </Block>

      <Block title={tr("團隊學習歷程", "Our Team Learning Journey")}>
        <div className="tm-team-journey">
          {TEAM_JOURNEY.zh.map((_, i) => (
            <p key={i}>{tr(TEAM_JOURNEY.zh[i], TEAM_JOURNEY.en[i])}</p>
          ))}
        </div>
      </Block>

      <nav className="tm-nav" aria-label={tr("跳到成員", "Jump to a member")}>
        {TEAM.map((m, i) => (
          <a key={m.en} href={`#${slug(m)}`} className="tm-nav-link" style={{ "--tm-accent": ACCENTS[i % ACCENTS.length] }}>
            {tr(m.zh, m.fullEn || m.en)}
          </a>
        ))}
      </nav>

      {TEAM.map((m, i) => (
        <MemberProfile key={m.en} m={m} index={i} />
      ))}
    </>
  );
}
