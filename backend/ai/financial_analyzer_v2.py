
import os
import json
import time
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from groq import Groq


# ==========================================
# 1. 基本設定
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env")

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("找不到 GROQ_API_KEY，請檢查 .env")

MODEL = "openai/gpt-oss-120b"

INPUT_FILE = (
    ROOT / "frontend" / "public" / "data"
    / "annual_financial_data.json"
)

RESULT_DIR = ROOT / "backend" / "ai" / "analysis_results"

OUTPUT_FILE = (
    ROOT / "data" / "processed"
    / "financial_insights.json"
)

REQUEST_INTERVAL = 65

client = Groq(api_key=API_KEY)

COMPANY_NAMES = {
    "2377": "MSI",
    "2357": "ASUS",
    "2376": "GIGABYTE"
}


# ==========================================
# 2. 讀取原始財務資料
# ==========================================

def load_data():
    print("正在讀取年度財務資料...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = data.get("records", [])

    if len(records) != 15:
        raise ValueError(
            f"預期15筆年度資料，目前取得{len(records)}筆"
        )

    print(f"成功讀取 {len(records)} 筆年度資料")

    return records


# ==========================================
# 3. 整理財務資料
# ==========================================

def get_value(section, key):
    item = section.get(key, {})

    if isinstance(item, dict):
        return item.get("value")

    return item


def simplify_record(record):
    performance = record.get("performance", {})
    ratios = record.get("ratios", {})

    return {
        "year": record["year"],

        "revenue_thousand_ntd": get_value(
            performance, "revenue"
        ),

        "gross_profit_thousand_ntd": get_value(
            performance, "gross_profit"
        ),

        "operating_income_thousand_ntd": get_value(
            performance, "operating_income"
        ),

        "net_income_thousand_ntd": get_value(
            performance, "net_income"
        ),

        "basic_eps_ntd": get_value(
            performance, "basic_eps"
        ),

        "gross_margin_percent": get_value(
            performance, "gross_margin_percent"
        ),

        "operating_margin_percent": get_value(
            performance, "operating_margin_percent"
        ),

        "net_margin_percent": get_value(
            performance, "net_margin_percent"
        ),

        "roa_percent": get_value(
            ratios, "roa_percent"
        ),

        "roe_percent": get_value(
            ratios, "roe_percent"
        ),

        "inventory_turnover": get_value(
            ratios, "inventory_turnover"
        ),

        "receivables_turnover": get_value(
            ratios, "receivables_turnover"
        ),

        "total_asset_turnover": get_value(
            ratios, "total_asset_turnover"
        )
    }


def group_companies(records):
    companies = {}

    for record in records:
        code = str(record["company_code"])

        if code not in companies:
            companies[code] = {
                "company_code": code,
                "company_name": record["company_name"],
                "years": []
            }

        companies[code]["years"].append(
            simplify_record(record)
        )

    for company in companies.values():
        company["years"].sort(
            key=lambda item: item["year"]
        )

    required_codes = {"2377", "2357", "2376"}

    if set(companies.keys()) != required_codes:
        raise ValueError(
            f"公司資料不完整，目前取得：{list(companies.keys())}"
        )

    return companies


# ==========================================
# 4. Python 計算跨公司比較數據
# ==========================================

def calculate_comparisons(companies):
    print("\n正在由 Python 計算公司比較數據...")

    metric_definitions = {
        "revenue_100m_ntd": {
            "source": "revenue_thousand_ntd",
            "unit": "億元",
            "higher_is_better": None
        },
        "gross_margin_percent": {
            "source": "gross_margin_percent",
            "unit": "%",
            "higher_is_better": True
        },
        "operating_margin_percent": {
            "source": "operating_margin_percent",
            "unit": "%",
            "higher_is_better": True
        },
        "net_margin_percent": {
            "source": "net_margin_percent",
            "unit": "%",
            "higher_is_better": True
        },
        "roa_percent": {
            "source": "roa_percent",
            "unit": "%",
            "higher_is_better": True
        },
        "roe_percent": {
            "source": "roe_percent",
            "unit": "%",
            "higher_is_better": True
        },
        "inventory_turnover": {
            "source": "inventory_turnover",
            "unit": "次",
            "higher_is_better": True
        },
        "receivables_turnover": {
            "source": "receivables_turnover",
            "unit": "次",
            "higher_is_better": True
        },
        "total_asset_turnover": {
            "source": "total_asset_turnover",
            "unit": "次",
            "higher_is_better": True
        }
    }

    comparisons = []

    for year in range(2021, 2026):
        year_data = {
            "year": year,
            "metrics": {}
        }

        for metric_name, definition in metric_definitions.items():
            values = {}

            for code, company in companies.items():
                record = next(
                    (
                        item for item in company["years"]
                        if item["year"] == year
                    ),
                    None
                )

                if record is None:
                    raise ValueError(
                        f"{company['company_name']} 缺少 {year} 年資料"
                    )

                value = record.get(definition["source"])

                if value is None:
                    values[COMPANY_NAMES[code]] = None
                    continue

                value = float(value)

                # 原始營收單位為新台幣仟元
                # 100,000 仟元 = 1 億元
                if metric_name == "revenue_100m_ntd":
                    value = value / 100000

                values[COMPANY_NAMES[code]] = round(value, 4)

            available_values = {
                name: value
                for name, value in values.items()
                if value is not None
            }

            reverse = definition["higher_is_better"] is True

            ranking = sorted(
                available_values.items(),
                key=lambda item: item[1],
                reverse=reverse
            )

            ranks = {
                name: index + 1
                for index, (name, value) in enumerate(ranking)
            }

            year_data["metrics"][metric_name] = {
                "unit": definition["unit"],
                "values": values,
                "ranking": ranks
            }

        comparisons.append(year_data)

    print("公司比較數據計算完成")

    return comparisons


# ==========================================
# 5. 儲存階段結果
# ==========================================

def save_stage(stage_name, result):
    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    path = RESULT_DIR / f"{stage_name}.json"

    output = {
        "stage": stage_name,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "model": MODEL,
        "analysis": result
    }

    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            output,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(f"已儲存：{path}")

    return output


def read_stage(stage_name):
    path = RESULT_DIR / f"{stage_name}.json"

    if not path.exists():
        return None

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


# ==========================================
# 6. 呼叫 Groq AI
# ==========================================

def call_ai(stage_name, prompt):
    print(f"\n正在執行：{stage_name}")
    print("正在呼叫 Groq...")

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一位專業的企業財務分析師。"
                    "請使用繁體中文回答。"
                    "只能根據提供的資料分析。"
                    "不得捏造數字，不得自行補充不存在的資料。"
                    "請區分客觀數據與分析推論。"
                    "輸出必須是合法 JSON。"
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=1800,
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("AI 沒有回傳內容")

    result = json.loads(content)

    print(f"{stage_name} 完成！")
    print(f"本次 Token：{response.usage.total_tokens}")

    return result


# ==========================================
# 7. 第一階段：MSI 分析
# ==========================================

def stage_1_msi(companies):
    stage_name = "stage_1_msi"

    existing = read_stage(stage_name)

    if existing and existing.get("analysis"):
        print("第一階段已有結果，直接讀取")
        return existing

    msi = companies["2377"]

    prompt = f"""
分析微星科技 MSI 2021至2025年的年度財務資料。

請分析：
1. 營收與獲利趨勢。
2. 毛利率、營業利益率、淨利率變化。
3. ROA、ROE變化。
4. 存貨、應收帳款及總資產週轉效率。
5. 值得管理者注意的現象。

請將客觀數據與推論分開。
沒有產業資料時，不要自行推測市場需求或營運原因。

輸出合法 JSON：
{{
  "company": "MSI",
  "overall_trend": "...",
  "profitability": "...",
  "efficiency": "...",
  "important_findings": ["..."],
  "risks": ["..."],
  "limitations": ["..."]
}}

財務資料：
{json.dumps(msi, ensure_ascii=False, separators=(",", ":"))}
"""

    result = call_ai(stage_name, prompt)

    return save_stage(stage_name, result)


# ==========================================
# 8. 第二階段：競爭對手分析
# ==========================================

def validate_competitor_result(result):
    if not isinstance(result, dict):
        return False

    competitors = result.get("competitors")

    if not isinstance(competitors, list):
        return False

    names = {
        item.get("company")
        for item in competitors
        if isinstance(item, dict)
    }

    required_names = {"ASUS", "GIGABYTE"}

    return required_names.issubset(names)


def stage_2_competitors(companies):
    stage_name = "stage_2_competitors"

    existing = read_stage(stage_name)

    # 舊版結果若缺少 GIGABYTE，就不採用
    if existing and validate_competitor_result(
        existing.get("analysis")
    ):
        print("第二階段已有完整結果，直接讀取")
        return existing

    if existing:
        print("發現舊版競爭對手資料不完整，重新分析")

    competitors = [
        companies["2357"],
        companies["2376"]
    ]

    prompt = f"""
分析華碩 ASUS 與技嘉 GIGABYTE
2021至2025年的年度財務表現。

重要要求：
1. 必須分別分析 ASUS 和 GIGABYTE。
2. competitors 陣列必須剛好包含兩家公司。
3. 不可省略任何一家。
4. 不可自行編造數字。
5. 請使用繁體中文。
6. 只能根據提供的財務資料分析。

請分析：
- 營收與獲利趨勢。
- 毛利率、營業利益率與淨利率。
- ROA、ROE。
- 存貨、應收帳款與總資產週轉效率。
- 各公司的優勢與風險。

輸出合法 JSON，格式如下：
{{
  "competitors": [
    {{
      "company": "ASUS",
      "trend": "...",
      "strengths": ["..."],
      "risks": ["..."]
    }},
    {{
      "company": "GIGABYTE",
      "trend": "...",
      "strengths": ["..."],
      "risks": ["..."]
    }}
  ],
  "comparison": "...",
  "limitations": ["..."]
}}

財務資料：
{json.dumps(competitors, ensure_ascii=False, separators=(",", ":"))}
"""

    result = call_ai(stage_name, prompt)

    if not validate_competitor_result(result):
        raise ValueError(
            "Stage 2 分析不完整：AI 沒有同時回傳 ASUS 與 GIGABYTE。"
            "本次結果不會被儲存，請稍後重新執行。"
        )

    print("完整性檢查通過：ASUS、GIGABYTE 均已分析")

    return save_stage(stage_name, result)


# ==========================================
# 9. 第三階段：Python 數據 + AI 綜合分析
# ==========================================

def stage_3_synthesis(
    msi_result,
    competitor_result,
    comparisons
):
    stage_name = "stage_3_synthesis"

    # 每次重新執行綜合分析，避免沿用舊版錯誤結果
    prompt = f"""
你是一位企業策略與財務分析顧問。

請根據以下三份資料，分析 MSI、ASUS、GIGABYTE。

第一份：微星個別分析
{json.dumps(msi_result["analysis"], ensure_ascii=False, separators=(",", ":"))}

第二份：競爭對手個別分析
{json.dumps(competitor_result["analysis"], ensure_ascii=False, separators=(",", ":"))}

第三份：由 Python 計算的跨公司比較資料
{json.dumps(comparisons, ensure_ascii=False, separators=(",", ":"))}

重要規則：

1. 三家公司都必須納入分析。
2. 不得忽略 GIGABYTE。
3. 比較數字時只能使用 Python 提供的比較資料。
4. 營收單位已統一為「億元」。
5. 不得自行重新計算或改寫比較數字。
6. 百分比差距應使用「百分點」描述，不要與百分比成長率混淆。
7. 排名只能依照 Python 提供的 ranking。
8. 不得將財務數據的變化直接當成已證實的商業原因。
9. 如果資料不足，請明確指出。
10. 全部使用繁體中文。

請整理：
- 三家公司財務表現差異。
- MSI 相對競爭對手的優勢。
- MSI 相對競爭對手的弱勢。
- MSI 的財務風險。
- 管理者未來應觀察的指標。

輸出合法 JSON：
{{
  "executive_summary": "...",
  "peer_comparison": ["..."],
  "msi_strengths": ["..."],
  "msi_weaknesses": ["..."],
  "risks": ["..."],
  "watchlist": ["..."],
  "limitations": ["..."]
}}
"""

    result = call_ai(stage_name, prompt)

    required_fields = [
        "executive_summary",
        "peer_comparison",
        "msi_strengths",
        "msi_weaknesses",
        "risks",
        "watchlist",
        "limitations"
    ]

    missing = [
        field for field in required_fields
        if field not in result
    ]

    if missing:
        raise ValueError(
            f"Stage 3 缺少必要欄位：{missing}"
        )

    return save_stage(stage_name, result)


# ==========================================
# 10. 整合最終報告
# ==========================================

def save_final_report(
    msi,
    competitors,
    synthesis,
    comparisons
):
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output = {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "model": MODEL,

        "period": "2021-2025",

        "companies": ["2377", "2357", "2376"],

        "comparison_data": comparisons,

        "analysis": {
            "msi_analysis": msi["analysis"],
            "competitor_analysis": competitors["analysis"],
            "synthesis": synthesis["analysis"]
        }
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            output,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(f"\n最終報告已儲存：{OUTPUT_FILE}")


# ==========================================
# 11. 主程式
# ==========================================

def main():
    print("=" * 55)
    print("Company Analysis Agent - Financial Analyzer V2")
    print("=" * 55)

    records = load_data()

    companies = group_companies(records)

    comparisons = calculate_comparisons(companies)

    # 第一階段
    msi = stage_1_msi(companies)

    print(f"\n等待 {REQUEST_INTERVAL} 秒...")
    time.sleep(REQUEST_INTERVAL)

    # 第二階段
    competitors = stage_2_competitors(companies)

    print(f"\n等待 {REQUEST_INTERVAL} 秒...")
    time.sleep(REQUEST_INTERVAL)

    # 第三階段
    synthesis = stage_3_synthesis(
        msi,
        competitors,
        comparisons
    )

    # 整合最終報告
    save_final_report(
        msi,
        competitors,
        synthesis,
        comparisons
    )

    print("\n" + "=" * 55)
    print("所有財務分析階段完成！")
    print("=" * 55)


if __name__ == "__main__":
    main()
