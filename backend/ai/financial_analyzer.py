
import os
import json
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from groq import Groq


# ==========================================
# 1. 專案路徑與環境設定
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("找不到 GROQ_API_KEY，請檢查根目錄的 .env")

INPUT_FILE = (
    PROJECT_ROOT / "frontend" / "public" / "data"
    / "annual_financial_data.json"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "financial_insights.json"
)

MODEL_NAME = "openai/gpt-oss-120b"


# ==========================================
# 2. 初始化 Groq
# ==========================================

client = Groq(api_key=API_KEY)


# ==========================================
# 3. 讀取財務資料
# ==========================================

def load_financial_data():
    print("正在讀取年度財務資料...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"找不到財務資料：{INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    records = data.get("records", [])

    if not records:
        raise ValueError("年度財務資料中沒有 records")

    print(f"成功讀取 {len(records)} 筆年度資料")

    return data


# ==========================================
# 4. 整理 AI 所需的資料
# ==========================================

def prepare_financial_data(data):
    print("正在整理財務資料...")

    companies = {}

    for record in data["records"]:
        code = record["company_code"]

        if code not in companies:
            companies[code] = {
                "company_code": code,
                "company_name": record["company_name"],
                "years": []
            }

        performance = record.get("performance", {})
        ratios = record.get("ratios", {})

        year_data = {
            "year": record["year"],
            "performance": performance,
            "ratios": ratios,
            "income_basis": record.get("income_basis"),
            "balance_basis": record.get("balance_basis")
        }

        companies[code]["years"].append(year_data)

    # 年份由早到晚排列
    for company in companies.values():
        company["years"].sort(key=lambda item: item["year"])

    result = list(companies.values())

    print(f"整理完成，共 {len(result)} 家公司")

    return result


# ==========================================
# 5. 建立 AI 分析指令
# ==========================================

def build_prompt(financial_data):
    data_text = json.dumps(
        financial_data,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
你是一位專業的企業財務分析師。

請分析以下三家台灣上市公司的2021年至2025年年度財務資料：

1. 微星科技 MSI（2377）
2. 華碩 ASUS（2357）
3. 技嘉 GIGABYTE（2376）

【分析任務】

一、整體摘要
- 概括三家公司五年間的財務表現。
- 指出值得管理者注意的主要現象。

二、微星自身趨勢
- 分析營收、毛利率、營業利益率、淨利率。
- 分析 ROA、ROE。
- 分析存貨週轉率、應收帳款週轉率、總資產週轉率。
- 指出2021至2025年間的重要變化。

三、同業比較
- 比較微星、華碩、技嘉的獲利能力。
- 比較三家公司的資產使用效率。
- 找出微星相對具有優勢及相對弱勢的指標。

四、風險與觀察
- 指出值得進一步調查的財務現象。
- 提出管理者可以持續觀察的指標。

【重要分析規則】

1. 只能使用提供的數據，不可以自行捏造數字。
2. 不可以把相關性直接當成因果關係。
3. 如果資料不足以支持某個結論，必須明確說明。
4. 比較公司時必須注意不同公司的規模差異。
5. 不要只羅列數字，必須解釋數字代表的意義。
6. 使用繁體中文。
7. 不要將財務數據的單位搞混。
8. 所有百分比與倍數都應保留合理精度。

【輸出格式】

請只輸出合法 JSON，不要使用 Markdown 程式碼區塊。

JSON 必須符合以下結構：

{{
  "executive_summary": "整體財務分析摘要",
  "msi_trends": [
    {{
      "topic": "分析主題",
      "finding": "觀察到的現象",
      "interpretation": "財務意義"
    }}
  ],
  "peer_comparison": [
    {{
      "metric": "比較指標",
      "finding": "三家公司比較結果",
      "msi_position": "微星相對位置"
    }}
  ],
  "strengths": [
    "微星的財務優勢"
  ],
  "risks": [
    "值得注意的風險或弱點"
  ],
  "watchlist": [
    {{
      "indicator": "觀察指標",
      "reason": "持續觀察的理由"
    }}
  ],
  "limitations": [
    "本次分析的限制"
  ]
}}

【財務資料】

{data_text}
"""

    return prompt


# ==========================================
# 6. 呼叫 Groq API
# ==========================================

def analyze_with_ai(prompt):
    print("正在呼叫 Groq API...")
    print(f"使用模型：{MODEL_NAME}")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一位嚴謹的企業財務分析師。"
                    "必須依據提供的數據分析，不得捏造事實。"
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=4000,
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("AI 沒有回傳分析內容")

    result = json.loads(content)

    print("AI 分析完成！")
    print(f"使用 Token：{response.usage.total_tokens}")

    return result, response.usage


# ==========================================
# 7. 儲存分析結果
# ==========================================

def save_result(analysis, usage, source_data):
    print("正在儲存分析結果...")

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output = {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "model": MODEL_NAME,
        "source": "annual_financial_data.json",
        "period": "2021-2025",
        "company_count": len(source_data),
        "analysis": analysis,
        "usage": {
            "prompt_tokens": usage.prompt_tokens,
            "completion_tokens": usage.completion_tokens,
            "total_tokens": usage.total_tokens
        }
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"分析結果已儲存：{OUTPUT_FILE}")


# ==========================================
# 8. 主程式
# ==========================================

def main():
    print("=" * 55)
    print("Company Analysis Agent - Financial Analyzer")
    print("=" * 55)

    try:
        raw_data = load_financial_data()

        financial_data = prepare_financial_data(raw_data)

        prompt = build_prompt(financial_data)

        analysis, usage = analyze_with_ai(prompt)

        save_result(
            analysis,
            usage,
            financial_data
        )

        print("\n" + "=" * 55)
        print("財務分析任務成功完成！")
        print("=" * 55)

    except Exception as error:
        print("\n分析過程發生錯誤：")
        print(type(error).__name__)
        print(error)


if __name__ == "__main__":
    main()
