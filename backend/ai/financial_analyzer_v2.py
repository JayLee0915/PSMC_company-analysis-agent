import os
import json
import time
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from groq import Groq


# ============================================================
# 1. 基本設定
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env")

API_KEY = os.getenv("GROQ_API_KEY")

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

# True：只測試資料讀取、分組與 Python 比較，不呼叫 AI。
# 確認資料正確後，才改成 False 執行三階段 AI 分析。
DATA_ONLY_TEST = False

COMPANY_NAMES = {
    "2377": "MSI",
    "2357": "ASUS",
    "2376": "GIGABYTE"
}

client = Groq(api_key=API_KEY) if API_KEY else None


# ============================================================
# 2. 讀取原始財務資料
# ============================================================

def load_data():
    print("正在讀取年度財務資料...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"找不到年度財務資料：{INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = data.get("records", [])

    if len(records) != 15:
        raise ValueError(
            f"預期 15 筆年度資料，目前取得 {len(records)} 筆"
        )

    print(f"成功讀取 {len(records)} 筆年度資料")
    return records


# ============================================================
# 3. 整理財務資料
# ============================================================

def get_value(section, key):
    item = section.get(key, {})

    if isinstance(item, dict):
        return item.get("value")

    return item


def simplify_record(record):
    performance = record.get("performance", {})
    ratios = record.get("ratios", {})

    # 原始財務金額單位為新台幣千元。
    # 100,000 千元 = 1 億元，因此除以 100,000。
    def to_100m_ntd(value):
        if value is None:
            return None
        return round(float(value) / 100000, 4)

    return {
        "year": record["year"],

        "revenue_100m_ntd": to_100m_ntd(
            get_value(performance, "revenue")
        ),
        "gross_profit_100m_ntd": to_100m_ntd(
            get_value(performance, "gross_profit")
        ),
        "operating_income_100m_ntd": to_100m_ntd(
            get_value(performance, "operating_income")
        ),
        "net_income_100m_ntd": to_100m_ntd(
            get_value(performance, "net_income")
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
            key=lambda item: int(item["year"])
        )

    required_codes = {"2377", "2357", "2376"}

    if set(companies.keys()) != required_codes:
        raise ValueError(
            f"公司資料不完整，目前取得：{list(companies.keys())}"
        )

    expected_years = {2021, 2022, 2023, 2024, 2025}

    for code, company in companies.items():
        actual_years = {
            int(item["year"]) for item in company["years"]
        }

        if actual_years != expected_years:
            raise ValueError(
                f"{company['company_name']} 年度資料不完整："
                f"{sorted(actual_years)}"
            )

    return companies


# ============================================================
# 4. Python 計算跨公司比較數據
# ============================================================

def calculate_comparisons(companies):
    print("\n正在由 Python 計算公司比較數據...")

    metric_definitions = {
        "revenue_100m_ntd": {
            "source": "revenue_100m_ntd",
            "unit": "億元",
            "higher_is_better": None
        },
        "gross_profit_100m_ntd": {
            "source": "gross_profit_100m_ntd",
            "unit": "億元",
            "higher_is_better": None
        },
        "operating_income_100m_ntd": {
            "source": "operating_income_100m_ntd",
            "unit": "億元",
            "higher_is_better": None
        },
        "net_income_100m_ntd": {
            "source": "net_income_100m_ntd",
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
                        if int(item["year"]) == year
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

                values[COMPANY_NAMES[code]] = round(
                    float(value), 4
                )

            available_values = {
                name: value
                for name, value in values.items()
                if value is not None
            }

            # 金額規模排名與績效指標排名分開保存：
            # 營收／獲利金額只代表規模，不代表經營效率或獲利能力。
            ordered = sorted(
                available_values.items(),
                key=lambda item: item[1],
                reverse=True
            )

            scale_ranking = {}
            for name, value in ordered:
                scale_ranking[name] = 1 + sum(
                    other_value > value
                    for other_value in available_values.values()
                )

            if definition["higher_is_better"] is None:
                ranks = {}
            else:
                ranks = scale_ranking.copy()

            year_data["metrics"][metric_name] = {
                "unit": definition["unit"],
                "values": values,
                "ranking": ranks,
                "scale_ranking": (
                    scale_ranking
                    if definition["higher_is_better"] is None
                    else None
                )
            }

        comparisons.append(year_data)

    print("公司比較數據計算完成")
    return comparisons


# ============================================================
# 5. 儲存各階段分析結果
# ============================================================

def save_stage(stage_name, result):
    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = RESULT_DIR / f"{stage_name}.json"

    data = {
        "stage": stage_name,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "model": MODEL,
        "analysis": result
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(f"已儲存階段結果：{output_path}")


# ============================================================
# 6. 呼叫 Groq AI
# ============================================================

def call_ai(stage_name, prompt):
    if client is None:
        raise RuntimeError(
            "找不到 GROQ_API_KEY，請確認專案根目錄的 .env"
        )

    print(f"\n正在執行 {stage_name} AI 分析...")

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一位專業的企業財務分析師。"
                        "請嚴格依據提供的資料進行分析，"
                        "不可捏造數字或自行補充不存在的資料。"
                        "請只輸出合法 JSON，不要輸出 Markdown。"
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_completion_tokens=3500
        )

        if not response.choices:
            raise ValueError("AI 沒有回傳任何分析結果")

        content = response.choices[0].message.content

        if not content:
            raise ValueError("AI 回傳的內容是空的")

        result = json.loads(content)

        if not isinstance(result, dict):
            raise ValueError("AI 回傳的 JSON 格式不是物件")

        usage = response.usage

        if usage:
            print(
                f"Token 使用量："
                f"Prompt {usage.prompt_tokens} / "
                f"Completion {usage.completion_tokens}"
            )

        print(f"{stage_name} 分析完成")

        return result

    except json.JSONDecodeError as e:
        print(f"{stage_name} JSON 解析失敗：{e}")
        raise

    except Exception as e:
        print(f"{stage_name} 執行失敗：{e}")
        raise
    # ============================================================
# 7. 第一階段：MSI 財務分析
# ============================================================

def stage_1_msi(companies):
    msi = companies["2377"]

    prompt = f"""
請分析 MSI（微星科技）2021 至 2025 年的財務表現。

以下是經過 Python 整理的財務資料：

{json.dumps(msi, ensure_ascii=False, indent=2)}

【重要：資料單位】

所有金額均已由 Python 轉換為新台幣「億元」：

- revenue_100m_ntd：營業收入，單位為億元
- gross_profit_100m_ntd：毛利，單位為億元
- operating_income_100m_ntd：營業利益，單位為億元
- net_income_100m_ntd：稅後淨利，單位為億元
- basic_eps_ntd：每股盈餘，單位為新台幣元

比率資料：

- gross_margin_percent：毛利率，單位為百分比
- operating_margin_percent：營業利益率，單位為百分比
- net_margin_percent：稅後淨利率，單位為百分比
- roa_percent：資產報酬率，單位為百分比
- roe_percent：股東權益報酬率，單位為百分比
- inventory_turnover：存貨週轉率，單位為次
- receivables_turnover：應收帳款週轉率，單位為次
- total_asset_turnover：總資產週轉率，單位為次

【分析要求】

1. 分析 MSI 五年間的營收與獲利變化。
2. 分析毛利率、營業利益率及稅後淨利率的變化。
3. 分析 ROA、ROE 與資產運用效率。
4. 分析存貨週轉率與應收帳款週轉率。
5. 找出 MSI 的財務優勢與弱點。
6. 指出值得注意的年度變化。
7. 不可自行創造財務數字。
8. 不可將億元誤認為千元或元。
9. 若資料不足，請明確指出限制。

【輸出格式】

請輸出合法 JSON，包含以下欄位。
每個文字欄位控制在 150 字以內，每個陣列最多 4 項。

{{
    "company": "MSI",
    "period": "2021-2025",
    "executive_summary": "",
    "revenue_analysis": "",
    "profitability_analysis": "",
    "efficiency_analysis": "",
    "strengths": [],
    "weaknesses": [],
    "risks": [],
    "watchlist": [],
    "limitations": []
}}
"""

    result = call_ai("stage_1_msi", prompt)

    save_stage("stage_1_msi", result)

    return result


# ============================================================
# 8. 第二階段：競爭對手財務分析
# ============================================================

def validate_competitor_result(result):
    competitors = result.get("competitors")

    if not isinstance(competitors, list):
        raise ValueError(
            "第二階段分析結果缺少 competitors 陣列"
        )

    names = {
        item.get("company")
        for item in competitors
        if isinstance(item, dict)
    }

    expected_names = {"ASUS", "GIGABYTE"}

    if names != expected_names:
        raise ValueError(
            f"競爭對手資料不完整，取得：{names}"
        )


def stage_2_competitors(companies):
    asus = companies["2357"]
    gigabyte = companies["2376"]

    competitor_data = {
        "ASUS": asus,
        "GIGABYTE": gigabyte
    }

    prompt = f"""
請分析 MSI 的兩家台灣競爭對手：

1. ASUS（華碩）
2. GIGABYTE（技嘉）

以下是兩家公司 2021 至 2025 年的財務資料：

{json.dumps(competitor_data, ensure_ascii=False, indent=2)}

【重要：資料單位】

所有金額均已由 Python 轉換為新台幣「億元」：

- revenue_100m_ntd：營業收入，單位為億元
- gross_profit_100m_ntd：毛利，單位為億元
- operating_income_100m_ntd：營業利益，單位為億元
- net_income_100m_ntd：稅後淨利，單位為億元
- basic_eps_ntd：每股盈餘，單位為新台幣元

比率資料：

- gross_margin_percent：毛利率，單位為百分比
- operating_margin_percent：營業利益率，單位為百分比
- net_margin_percent：稅後淨利率，單位為百分比
- roa_percent：資產報酬率，單位為百分比
- roe_percent：股東權益報酬率，單位為百分比
- inventory_turnover：存貨週轉率，單位為次
- receivables_turnover：應收帳款週轉率，單位為次
- total_asset_turnover：總資產週轉率，單位為次

【分析要求】

1. 分別分析 ASUS 與 GIGABYTE 的財務表現。
2. 分析兩家公司五年間的營收與獲利變化。
3. 分析兩家公司的獲利能力及營運效率。
4. 找出兩家公司的主要財務優勢與弱點。
5. 說明兩家公司與 MSI 的競爭關係。
6. 不可捏造數字。
7. 不可將億元誤認為千元或元。
8. 資料不足時必須指出限制。

【輸出格式】

請輸出 JSON，包含：

{{
    "period": "2021-2025",
    "competitors": [
        {{
            "company": "ASUS",
            "executive_summary": "",
            "financial_analysis": "",
            "strengths": [],
            "weaknesses": [],
            "risks": []
        }},
        {{
            "company": "GIGABYTE",
            "executive_summary": "",
            "financial_analysis": "",
            "strengths": [],
            "weaknesses": [],
            "risks": []
        }}
    ],
    "limitations": []
}}
"""

    result = call_ai("stage_2_competitors", prompt)

    validate_competitor_result(result)

    save_stage("stage_2_competitors", result)

    return result


# ============================================================
# 9. 第三階段：綜合分析
# ============================================================

def build_python_peer_comparison(comparisons):
    """
    只用 Python 計算結果產生比較文字，避免 AI 自行編造排名。
    金額使用 scale_ranking；比率與週轉率使用 ranking。
    """

    latest = next(
        (item for item in comparisons if item["year"] == 2025),
        None
    )

    if latest is None:
        raise ValueError("比較資料缺少 2025 年")

    metrics = latest["metrics"]

    def ranked_names(metric_key, ranking_key):
        metric = metrics[metric_key]
        ranking = metric.get(ranking_key) or {}
        return sorted(ranking, key=ranking.get)

    def fmt(metric_key, company):
        metric = metrics[metric_key]
        value = metric["values"].get(company)

        if value is None:
            return "無資料"

        return f'{value}{metric["unit"]}'

    revenue_order = ranked_names(
        "revenue_100m_ntd", "scale_ranking"
    )
    gross_profit_order = ranked_names(
        "gross_profit_100m_ntd", "scale_ranking"
    )
    op_income_order = ranked_names(
        "operating_income_100m_ntd", "scale_ranking"
    )
    net_income_order = ranked_names(
        "net_income_100m_ntd", "scale_ranking"
    )

    margin_orders = {
        key: ranked_names(key, "ranking")
        for key in (
            "gross_margin_percent",
            "operating_margin_percent",
            "net_margin_percent",
            "roa_percent",
            "roe_percent",
            "inventory_turnover",
            "receivables_turnover",
            "total_asset_turnover"
        )
    }

    def order_text(names):
        return " > ".join(names) if names else "資料不足"

    return (
        "【2025 年 Python 計算比較事實】\n"
        f"營收規模（由大至小）：{order_text(revenue_order)}。\n"
        f"毛利金額規模（由大至小）：{order_text(gross_profit_order)}。\n"
        f"營業利益金額規模（由大至小）：{order_text(op_income_order)}。\n"
        f"稅後淨利金額規模（由大至小）：{order_text(net_income_order)}。\n"
        f"毛利率（由高至低）：{order_text(margin_orders['gross_margin_percent'])}；"
        f"數值：MSI {fmt('gross_margin_percent', 'MSI')}、"
        f"ASUS {fmt('gross_margin_percent', 'ASUS')}、"
        f"GIGABYTE {fmt('gross_margin_percent', 'GIGABYTE')}。\n"
        f"營業利益率（由高至低）：{order_text(margin_orders['operating_margin_percent'])}。\n"
        f"淨利率（由高至低）：{order_text(margin_orders['net_margin_percent'])}。\n"
        f"ROA（由高至低）：{order_text(margin_orders['roa_percent'])}。\n"
        f"ROE（由高至低）：{order_text(margin_orders['roe_percent'])}。\n"
        f"存貨週轉率（數值由高至低）：{order_text(margin_orders['inventory_turnover'])}。\n"
        f"應收帳款週轉率（數值由高至低）：{order_text(margin_orders['receivables_turnover'])}。\n"
        f"總資產週轉率（數值由高至低）：{order_text(margin_orders['total_asset_turnover'])}。\n"
        "注意：週轉率排名僅表示數值高低，不可直接等同於經營表現一定較好；"
        "金額排名代表規模，不代表利潤率或效率。"
    )
# ============================================================
# 9. 第三階段：綜合分析
# ============================================================


def stage_3_synthesis(msi_result, competitor_result, comparisons):

    if not msi_result:
        raise ValueError("缺少 MSI 分析結果")

    if not competitor_result:
        raise ValueError("缺少競爭對手分析結果")

    if not comparisons or len(comparisons) != 5:
        raise ValueError("缺少 2021 至 2025 年的比較資料")

    # Stage 3 的跨公司排名由 Python 負責計算，
    # AI 不需要接收完整 comparisons，避免浪費 Token。

    # 將前兩階段的分析結果轉換成精簡 JSON
    msi_compact = json.dumps(
        msi_result,
        ensure_ascii=False,
        separators=(",", ":")
    )

    competitor_compact = json.dumps(
        competitor_result,
        ensure_ascii=False,
        separators=(",", ":")
    )

    prompt = f"""
你是一位專業的企業財務分析師。

請根據前兩階段的分析結果，撰寫 MSI 最終財務分析報告。

注意：
跨公司比較與排名由 Python 程式計算，
你不需要自行撰寫 peer_comparison，
請將該欄位留空字串即可。
程式稍後會以 Python 計算結果覆蓋此欄位。

【第一階段：MSI 分析】
{msi_compact}

【第二階段：競爭對手分析】
{competitor_compact}

【資料單位】
- 所有金額均為新台幣億元。
- EPS 單位為新台幣元。
- 百分比資料以 % 表示。
- 週轉率單位為次。

【最高優先級：數據正確性】

1. 不得自行計算、修改或猜測任何財務數字。
2. 不得自行推導公司排名。
3. 不得將不同年度的數據混在一起比較。
4. 不得將億元誤認為千元或元。
5. 不得將營收規模大直接解釋為獲利能力較好。
6. 如果第一、二階段的分析與原始數據衝突，必須以原始數據為準。
7. 如果資料不足，必須明確指出，不得自行補足。
8. 如果無法確認某項結論，請不要寫出該結論。

【分析要求】

1. 綜合分析 MSI、ASUS、GIGABYTE 的財務表現。
2. 比較三家公司的營收規模與獲利能力。
3. 比較毛利率、營業利益率及淨利率。
4. 比較 ROA、ROE 與營運效率。
5. 指出 MSI 相較於競爭對手的優勢。
6. 指出 MSI 相較於競爭對手的弱點。
7. 分析 MSI 未來可能面臨的財務風險。
8. 提出值得持續追蹤的財務指標。
9. 分析時必須清楚區分數據事實與分析推論。

【輸出格式】

只輸出合法 JSON，不要使用 Markdown 程式碼區塊。

{{
    "executive_summary": "",
    "peer_comparison": "",
    "msi_strengths": [],
    "msi_weaknesses": [],
    "risks": [],
    "watchlist": [],
    "limitations": []
}}
"""

    result = call_ai("stage_3_synthesis", prompt)

    required_keys = [
        "executive_summary",
        "peer_comparison",
        "msi_strengths",
        "msi_weaknesses",
        "risks",
        "watchlist",
        "limitations"
    ]

    for key in required_keys:
        if key not in result:
            raise ValueError(
                f"第三階段分析缺少必要欄位：{key}"
            )

    # 檢查 JSON 欄位型態
    for key in [
        "msi_strengths",
        "msi_weaknesses",
        "risks",
        "watchlist",
        "limitations"
    ]:
        if not isinstance(result[key], list):
            raise ValueError(
                f"第三階段欄位 {key} 必須是 list"
            )

    if not isinstance(result["executive_summary"], str):
        raise ValueError("executive_summary 必須是文字")

    if not isinstance(result["peer_comparison"], str):
        raise ValueError("peer_comparison 必須是文字")

    # 跨公司比較文字由 Python 產生，不採用 AI 自由生成的內容
    result["peer_comparison"] = build_python_peer_comparison(comparisons)

    save_stage("stage_3_synthesis", result)

    return result


# ============================================================
# 10. 儲存最終報告
# ============================================================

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

    report = {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "model": MODEL,

        "period": "2021-2025",

        "companies": [
            "MSI",
            "ASUS",
            "GIGABYTE"
        ],

        "comparison_data": comparisons,

        "analysis": {
            "msi": msi,
            "competitors": competitors,
            "synthesis": synthesis
        }
    }

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            report,
            f,
            ensure_ascii=False,
            indent=2
        )

    print("\n最終財務分析報告已儲存！")
    print(f"輸出位置：{OUTPUT_FILE}")


# ============================================================
# 11. 僅測試資料，不呼叫 AI
# ============================================================

def run_data_only_test():
    print("\n========== 資料測試模式 ==========")

    records = load_data()

    companies = group_companies(records)

    comparisons = calculate_comparisons(companies)

    print("\n公司代碼：")
    print(list(companies.keys()))

    print("\nMSI 年度資料：")
    for record in companies["2377"]["years"]:
        print(record)

    print("\n2025 年三家公司比較：")

    result_2025 = next(
        item for item in comparisons
        if item["year"] == 2025
    )

    print(
        json.dumps(
            result_2025,
            ensure_ascii=False,
            indent=2
        )
    )

    print("\n========== 資料測試完成 ==========")
    print("目前沒有呼叫 Groq API，也沒有覆寫最終報告。")


# ============================================================
# 12. 主程式
# ============================================================

def main():

    if DATA_ONLY_TEST:
        run_data_only_test()
        return

    if client is None:
        raise RuntimeError(
            "找不到 GROQ_API_KEY，請確認 .env 設定"
        )

    print("\n========== Financial Analyzer V2 ==========")

    records = load_data()

    companies = group_companies(records)

    comparisons = calculate_comparisons(companies)

    # 第一階段：MSI 分析
    msi_result = stage_1_msi(companies)

    print(f"\n等待 {REQUEST_INTERVAL} 秒...")
    time.sleep(REQUEST_INTERVAL)

    # 第二階段：競爭對手分析
    competitor_result = stage_2_competitors(companies)

    print(f"\n等待 {REQUEST_INTERVAL} 秒...")
    time.sleep(REQUEST_INTERVAL)

    # 第三階段：綜合分析
    synthesis_result = stage_3_synthesis(
        msi_result,
        competitor_result,
        comparisons
    )

    # 儲存最終報告
    save_final_report(
        msi_result,
        competitor_result,
        synthesis_result,
        comparisons
    )

    print("\n========== 分析全部完成 ==========")


# ============================================================
# 13. 程式執行入口
# ============================================================

if __name__ == "__main__":
    main()