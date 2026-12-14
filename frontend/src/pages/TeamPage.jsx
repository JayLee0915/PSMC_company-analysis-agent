import { tr } from "../i18n.jsx";
import { PageIntro, Block } from "./Shared.jsx";

// Edit this list to change the Team Member tab (and the audio guide reads from it too).
export const INSTRUCTOR = { zh: "駱世民", en: "Prof. Shihmin Lo" };

export const TEAM = [
  {
    zh: "李則言",
    en: "Jay",
    roleZh: "專案儲存庫架構與設定、財務分析流程、年度財務比率計算與驗證、PESTEL 分析、財務資料與前端整合。",
    roleEn:
      "Project repository structure and setup; financial analysis pipeline; annual financial ratio calculation and validation; PESTEL analysis; and financial data integration with the frontend.",
  },
  {
    zh: "顏宥菁",
    en: "Gina",
    roleZh: "完成競爭者分析（技嘉與華碩）與初步測試，著重重疊的業務領域。",
    roleEn:
      "Completed the competitor analysis (GIGABYTE and ASUS) and initial tests, with a stronger focus on overlapping business segments.",
  },
  {
    zh: "李承和",
    en: "Aldrich",
    roleZh: "GitHub Actions 自動化（排程更新資料）、月營收歷史追蹤、商業智慧圖表（微星、華碩、技嘉月營收比較）。",
    roleEn:
      "GitHub Actions automation (scheduled data updates); monthly revenue history tracking; and the Business Intelligence chart (monthly revenue comparison of MSI, ASUS, and GIGABYTE).",
  },
  {
    zh: "徐美珠",
    en: "Devina Valenti",
    roleZh: "完成小組 PRD、營運分析、產業分析、職缺分析與團隊成員頁；網頁功能（雙語、語音導覽、主題切換、頁尾）。",
    roleEn:
      "Finalized the Group PRD and the Company (Operational), Industry & Competitors, Jobs, and Team Member pages; built the web features (bilingual support, audio guide, theme, and footer).",
  },
  {
    zh: "柯喬安",
    en: "Jo-Anne",
    roleZh: "",
    roleEn: "",
  },
];

export function TeamPage() {
  return (
    <>
      <PageIntro>
        {tr(
          "本專案的指導老師與小組成員，以及每位成員負責的工作。",
          "The instructor and group members of this project, and each member's role."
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

      <Block title={tr("小組成員", "Group Members")}>
        <div className="pg-scroll">
          <table className="pg-table">
            <thead>
              <tr>
                <th>{tr("中文姓名", "Chinese Name")}</th>
                <th>{tr("英文姓名", "English Name")}</th>
                <th>{tr("負責工作", "Role")}</th>
              </tr>
            </thead>
            <tbody>
              {TEAM.map((m) => (
                <tr key={m.en}>
                  <td>{m.zh}</td>
                  <td>{m.en}</td>
                  <td>{tr(m.roleZh || "—", m.roleEn || "—")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Block>
    </>
  );
}
