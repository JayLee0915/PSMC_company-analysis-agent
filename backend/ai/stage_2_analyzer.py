
import os
import json
import time
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from groq import Groq


# ==================================================
# 1. 基本設定
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env")

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("找不到 GROQ_API_KEY，請檢查專案根目錄的 .env")

MODEL = "openai/gpt-oss-120b"

INPUT_FILE = (
    ROOT / "frontend" / "public" / "data"
    / "annual_financial_data.json"
)

RESULT_DIR = ROOT / "backend" / "ai" / "analysis_results"

REQUEST_INTERVAL = 65

COMPANIES = {
    "2357": "ASUS",
    "2376": "GIGABYTE"
}

client = Groq(api_key=API_KEY)


# ==================================================
# 2. 通用資料處理
# ==================================================

def get_value(section, key):
    """取得財務資料中的數值。"""

    item = section.get(key)

    if isinstance(item, dict):
        return item.get("value")

    return item


def safe_number(value):
    """將數值轉成 float，缺少或無效資料回傳 None。"""

    if value is None:
        return None

    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def round_value(value, digits=2):
    if value is None:
        return None

    return round(value, digits)


def calculate_growth(current, previous):
    """計算年度成長率。"""

    if current is None or previous is None or previous == 0:
        return None

    return round((current - previous) / abs(previous) * 100, 2)


# ==================================================
# 3. 讀取並整理財務資料
# ==================================================

def load_financial_data():

    print("正在讀取年度財務資料...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"找不到年度財務資料：{INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = data.get("records", [])

    companies = {
        code: {
            "company_code": code,
            "company_name": name,
            "years": []
        }
        for code, name in COMPANIES.items()
    }

    for record in records:

        code = str(record.get("company_code"))

        if code not in companies:
            continue

        performance = record.get("performance", {})
        ratios = record.get("ratios", {})

        revenue_thousand = safe_number(
            get_value(performance, "revenue")
        )

        # 新台幣仟元換算成億元
        revenue_billion_ntd = (
            revenue_thousand / 100000
            if revenue_thousand is not None
            else None
        )

        year_data = {
            "year": int(record["year"]),

            # 營收統一使用億元
            "revenue_billion_ntd": round_value(
                revenue_billion_ntd
            ),

            # 其他損益資料仍保留原始仟元
            "gross_profit_thousand_ntd": safe_number(
                get_value(performance, "gross_profit")
            ),

            "operating_income_thousand_ntd": safe_number(
                get_value(performance, "operating_income")
            ),

            "net_income_thousand_ntd": safe_number(
                get_value(performance, "net_income")
            ),

            "basic_eps_ntd": safe_number(
                get_value(performance, "basic_eps")
            ),

            "gross_margin_percent": safe_number(
                get_value(performance, "gross_margin_percent")
            ),

            "operating_margin_percent": safe_number(
                get_value(performance, "operating_margin_percent")
            ),

            "net_margin_percent": safe_number(
                get_value(performance, "net_margin_percent")
            ),

            "roa_percent": safe_number(
                get_value(ratios, "roa_percent")
            ),

            "roe_percent": safe_number(
                get_value(ratios, "roe_percent")
            ),

            "inventory_turnover": safe_number(
                get_value(ratios, "inventory_turnover")
            ),

            "receivables_turnover": safe_number(
                get_value(ratios, "receivables_turnover")
            ),

            "total_asset_turnover": safe_number(
                get_value(ratios, "total_asset_turnover")
            )
        }

        companies[code]["years"].append(year_data)

    for code, company in companies.items():

        company["years"].sort(
            key=lambda item: item["year"]
        )

        if len(company["years"]) != 5:
            raise ValueError(
                f"{company['company_name']} 年度資料不完整，"
                f"目前只有 {len(company['years'])} 年"
            )

        expected_years = [2021, 2022, 2023, 2024, 2025]
        actual_years = [
            item["year"] for item in company["years"]
        ]

        if actual_years != expected_years:
            raise ValueError(
                f"{company['company_name']} 年度範圍錯誤："
                f"{actual_years}"
            )

        # 成長率由 Python 計算，不交給 AI
        for index, year_data in enumerate(company["years"]):

            if index == 0:
                year_data["revenue_growth_percent"] = None
                year_data["net_income_growth_percent"] = None
                continue

            previous = company["years"][index - 1]

            year_data["revenue_growth_percent"] = calculate_growth(
                year_data["revenue_billion_ntd"],
                previous["revenue_billion_ntd"]
            )

            year_data["net_income_growth_percent"] = calculate_growth(
                year_data["net_income_thousand_ntd"],
                previous["net_income_thousand_ntd"]
            )

    print("資料整理完成：")

    for company in companies.values():
        print(
            f"  {company['company_name']}："
            f"{len(company['years'])} 年資料"
        )

    return companies


# ==================================================
# 4. 建立 AI 分析資料
# ==================================================

def build_analysis_input(company):

    return {
        "company": company["company_name"],
        "period": "2021-2025",
        "currency": "新台幣",
        "revenue_unit": "億元",
        "profit_unit": "新台幣仟元",
        "ratio_unit": "%",
        "turnover_unit": "次",
        "annual_data": company["years"],
        "analysis_rules": [
            "所有營收數字已由 Python 換算為億元。",
            "不得再次換算或改變輸入數字。",
            "年度成長率已由 Python 計算。",
            "不得自行計算未提供的財務指標。",
            "不得宣稱高於同業平均，因為本階段沒有提供同業平均值。",
            "只能使用 2021 至 2025 年的資料，不得宣稱超出此期間的歷史新高。",
            "不得將財務數字直接解釋成市場需求、成本原因或管理決策的證據。",
            "每項優勢和風險都必須指出對應年度及資料數值。",
            "如果資料不足以支持某項結論，必須明確說明。"
        ]
    }


# ==================================================
# 5. AI 分析單一公司
# ==================================================

def analyze_company(code, company):

    company_name = COMPANIES[code]

    stage_name = f"stage_2_{company_name.lower()}"

    output_path = RESULT_DIR / f"{stage_name}.json"

    print(f"\n開始分析：{company_name}")

    analysis_input = build_analysis_input(company)

    prompt = f"""
你是一位嚴謹的企業財務分析師。

請分析 {company_name} 在 2021 至 2025 年的財務表現。

請使用繁體中文。

請分析以下項目：

1. 營收與獲利趨勢
2. 毛利率、營業利益率、淨利率
3. ROA、ROE
4. 存貨、應收帳款、總資產週轉效率
5. 公司財務優勢
6. 公司財務風險
7. 資料限制

分析規則：

- 只能使用提供的資料。
- 營收單位為億元。
- 損益金額單位為新台幣仟元。
- 百分比使用 %。
- 週轉率使用次。
- 不得自行換算數字。
- 不得捏造任何數值。
- 不得宣稱高於同業平均。
- 不得宣稱超出 2021-2025 期間的歷史新高。
- 不得把財務數據直接當成市場需求或管理決策的證據。
- 每項優勢和風險都要指出具體年度及數值。
- 如果缺少資料，請直接說明無法判斷。
- 不要分析其他公司。

請輸出 JSON，格式如下：

{{
  "company": "{company_name}",
  "trend": "營收與獲利趨勢分析",
  "profitability": "獲利能力分析",
  "efficiency": "營運效率分析",
  "strengths": [
    {{
      "finding": "具體優勢",
      "evidence": "支持此結論的年度與數據"
    }}
  ],
  "risks": [
    {{
      "finding": "具體風險",
      "evidence": "支持此結論的年度與數據"
    }}
  ],
  "limitations": [
    "資料限制"
  ]
}}

財務資料：

{json.dumps(analysis_input, ensure_ascii=False, separators=(",", ":"))}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是嚴謹的財務分析師。"
                    "請使用繁體中文。"
                    "不得捏造數據。"
                    "必須遵守使用者提供的 JSON 格式。"
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=2400,
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError(f"{company_name} 沒有回傳分析內容")

    result = json.loads(content)

    # ----------------------------------------------
    # AI 輸出結構檢查
    # ----------------------------------------------

    if result.get("company") != company_name:
        raise ValueError(
            f"{company_name} 分析結果的公司名稱不正確"
        )

    required_fields = [
        "trend",
        "profitability",
        "efficiency",
        "strengths",
        "risks",
        "limitations"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(
                f"{company_name} 分析缺少欄位：{field}"
            )

    if not isinstance(result["strengths"], list):
        raise ValueError("strengths 必須是清單")

    if not isinstance(result["risks"], list):
        raise ValueError("risks 必須是清單")

    for item in result["strengths"] + result["risks"]:
        if not isinstance(item, dict):
            raise ValueError(
                "優勢與風險必須包含 finding 和 evidence"
            )

        if not item.get("finding") or not item.get("evidence"):
            raise ValueError(
                "優勢或風險缺少 finding / evidence"
            )

    # ----------------------------------------------
    # 儲存結果
    # ----------------------------------------------

    output = {
        "stage": stage_name,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "model": MODEL,
        "input_period": "2021-2025",
        "analysis": result,
        "usage": {
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens
        }
    }

    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            output,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(f"{company_name} 分析成功")
    print(f"Token 使用量：{response.usage.total_tokens}")
    print(f"已儲存：{output_path}")

    return output


# ==================================================
# 6. Python 建立公司比較資料
# ==================================================

def calculate_comparison_data(companies):

    print("\n正在由 Python 計算比較資料...")

    comparison = []

    for index in range(5):

        asus = companies["2357"]["years"][index]
        gigabyte = companies["2376"]["years"][index]

        year = asus["year"]

        metrics = [
            "revenue_billion_ntd",
            "gross_margin_percent",
            "operating_margin_percent",
            "net_margin_percent",
            "roa_percent",
            "roe_percent",
            "inventory_turnover",
            "receivables_turnover",
            "total_asset_turnover"
        ]

        year_comparison = {
            "year": year,
            "companies": {}
        }

        for code, data in [
            ("2357", asus),
            ("2376", gigabyte)
        ]:

            year_comparison["companies"][
                COMPANIES[code]
            ] = {
                metric: data.get(metric)
                for metric in metrics
            }

        comparison.append(year_comparison)

    return comparison


# ==================================================
# 7. 合併兩家公司分析
# ==================================================

def merge_results(asus, gigabyte, comparison):

    print("\n正在檢查兩家公司分析結果...")

    asus_analysis = asus["analysis"]
    gigabyte_analysis = gigabyte["analysis"]

    if asus_analysis["company"] != "ASUS":
        raise ValueError("ASUS 分析結果錯誤")

    if gigabyte_analysis["company"] != "GIGABYTE":
        raise ValueError("GIGABYTE 分析結果錯誤")

    merged = {
        "stage": "stage_2_competitors",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "model": MODEL,
        "analysis": {
            "competitors": [
                asus_analysis,
                gigabyte_analysis
            ],
            "comparison_data": comparison,
            "comparison_method": (
                "跨公司數值由 Python 根據年度財務資料計算，"
                "AI 不負責自行計算比較數字。"
            )
        }
    }

    output_path = RESULT_DIR / "stage_2_competitors.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            merged,
            f,
            ensure_ascii=False,
            indent=2
        )

    print("完整性檢查通過！")
    print("ASUS：完成")
    print("GIGABYTE：完成")
    print(f"合併結果已儲存：{output_path}")

    return merged


# ==================================================
# 8. 主程式
# ==================================================

def main():

    print("=" * 55)
    print("Company Analysis Agent - Stage 2 Analyzer")
    print("=" * 55)

    companies = load_financial_data()

    # Python 先建立比較數據
    comparison = calculate_comparison_data(companies)

    # 分析 ASUS
    asus = analyze_company(
        "2357",
        companies["2357"]
    )

    print(f"\n等待 {REQUEST_INTERVAL} 秒...")
    time.sleep(REQUEST_INTERVAL)

    # 分析 GIGABYTE
    gigabyte = analyze_company(
        "2376",
        companies["2376"]
    )

    # Python 合併
    merge_results(
        asus,
        gigabyte,
        comparison
    )

    print("\n" + "=" * 55)
    print("Stage 2 全部完成！")
    print("=" * 55)


if __name__ == "__main__":
    main()
