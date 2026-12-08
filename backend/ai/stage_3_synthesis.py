
import json
import os
import time
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from groq import Groq


# ============================================================
# 1. 基本設定
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULT_DIR = PROJECT_ROOT / "backend" / "ai" / "analysis_results"

INPUT_DIR = PROJECT_ROOT / "frontend" / "public" / "data"

MSI_FILE = RESULT_DIR / "stage_1_msi.json"
ASUS_FILE = RESULT_DIR / "stage_2_asus.json"
GIGABYTE_FILE = RESULT_DIR / "stage_2_gigabyte.json"
COMPARISON_FILE = RESULT_DIR / "stage_2_competitors.json"

OUTPUT_FILE = RESULT_DIR / "stage_3_synthesis_v2.json"

MODEL_NAME = "openai/gpt-oss-120b"

REQUIRED_FIELDS = [
    "executive_summary",
    "peer_comparison",
    "msi_strengths",
    "msi_weaknesses",
    "risks",
    "watchlist",
    "limitations"
]


# ============================================================
# 2. Groq API 設定
# ============================================================

load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "找不到 GROQ_API_KEY，請檢查專案根目錄的 .env"
    )

client = Groq(api_key=api_key)


# ============================================================
# 3. JSON 工具
# ============================================================

def load_json(file_path):

    if not file_path.exists():
        raise FileNotFoundError(f"找不到檔案：{file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(file_path, data):

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )


def parse_json_response(response_text):

    if not response_text:
        raise ValueError("Groq 沒有回傳分析內容")

    try:
        return json.loads(response_text)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"AI 回傳的內容不是有效 JSON：{error}"
        )


# ============================================================
# 4. 讀取三家公司分析
# ============================================================

def load_analysis_inputs():

    print("正在讀取三家公司分析結果...")

    msi_data = load_json(MSI_FILE)
    asus_data = load_json(ASUS_FILE)
    gigabyte_data = load_json(GIGABYTE_FILE)
    comparison_data = load_json(COMPARISON_FILE)

    company_files = [
        (msi_data, "MSI"),
        (asus_data, "ASUS"),
        (gigabyte_data, "GIGABYTE")
    ]

    for data, company in company_files:

        if not isinstance(data.get("analysis"), dict):
            raise ValueError(
                f"{company} 的分析資料格式不正確"
            )

    comparison = comparison_data.get("analysis", {})

    if not isinstance(comparison.get("comparison_data"), list):
        raise ValueError("找不到有效的公司比較數據")

    print("三家公司分析資料讀取完成")

    return {
        "MSI": msi_data["analysis"],
        "ASUS": asus_data["analysis"],
        "GIGABYTE": gigabyte_data["analysis"],
        "comparison": comparison
    }


# ============================================================
# 5. 建立第一次綜合分析 Prompt
# ============================================================

def build_initial_prompt(data):

    prompt_data = {
        "company_analyses": {
            "MSI": data["MSI"],
            "ASUS": data["ASUS"],
            "GIGABYTE": data["GIGABYTE"]
        },
        "python_calculated_comparisons": {
            "comparison_data": data["comparison"]["comparison_data"],
            "comparison_method": data["comparison"].get(
                "comparison_method",
                "Not specified"
            )
        }
    }

    serialized_data = json.dumps(
        prompt_data,
        ensure_ascii=False,
        separators=(",", ":")
    )

    system_prompt = """
你是一位專業的企業財務分析師與商業策略顧問。

請綜合分析 MSI（微星科技）、ASUS（華碩）
與 GIGABYTE（技嘉）2021 至 2025 年的財務表現。

嚴格遵守以下原則：

1. 只能使用輸入資料支持分析。
2. 不得創造數字或自行換算比較數據。
3. 不得使用沒有提供的產業平均值。
4. 不得把相關性描述成因果關係。
5. 不得把推測寫成已經發生的事實。
6. 必須完整分析三家公司。
7. 清楚區分數據事實、分析解讀與資料限制。
8. 資料不足時，明確指出不足。

營收單位為億元。
其他數值依照輸入資料原本的單位呈現。
請使用繁體中文。
"""

    user_prompt = f"""
請完成三家公司綜合財務分析。

資料：
{serialized_data}

請輸出有效 JSON，不要使用 Markdown 程式碼區塊。

必須包含以下七個欄位，全部都不能省略：

{{
  "executive_summary": "三家公司整體財務表現摘要",

  "peer_comparison": [
    {{
      "topic": "比較項目",
      "analysis": "比較分析",
      "evidence": "數據證據"
    }}
  ],

  "msi_strengths": [
    {{
      "finding": "MSI 的優勢",
      "evidence": "支持此判斷的證據"
    }}
  ],

  "msi_weaknesses": [
    {{
      "finding": "MSI 的弱點",
      "evidence": "支持此判斷的證據"
    }}
  ],

  "risks": [
    {{
      "finding": "重要風險",
      "affected_company": "受影響公司",
      "evidence": "支持此判斷的證據"
    }}
  ],

  "watchlist": [
    {{
      "item": "未來值得觀察的項目",
      "reason": "值得觀察的原因"
    }}
  ],

  "limitations": [
    "本次分析的資料限制"
  ]
}}

分析內容至少涵蓋：

1. 三家公司營收規模與成長趨勢。
2. 毛利率、營業利益率、淨利率。
3. ROA 與 ROE。
4. 存貨、應收帳款與總資產週轉率。
5. MSI 相對於兩家競爭對手的優勢與弱點。
6. 三家公司值得注意的財務風險。
7. 未來應持續觀察的財務指標。
8. 本次分析的資料限制。

不得遺漏任何一家公司。
"""


    return system_prompt, user_prompt


# ============================================================
# 6. 檢查分析欄位
# ============================================================

def find_missing_fields(result):

    missing = []

    for field in REQUIRED_FIELDS:

        if field not in result:
            missing.append(field)
            continue

        value = result[field]

        if field == "executive_summary":

            if not isinstance(value, str) or not value.strip():
                missing.append(field)

        else:

            if not isinstance(value, list) or len(value) == 0:
                missing.append(field)

    return missing


# ============================================================
# 7. 第一次 AI 分析
# ============================================================

def run_initial_analysis(data):

    system_prompt, user_prompt = build_initial_prompt(data)

    print("\n正在呼叫 Groq API，執行第一次綜合分析...")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=3000,
        response_format={
            "type": "json_object"
        }
    )

    result = parse_json_response(
        response.choices[0].message.content
    )

    return result, response.usage


# ============================================================
# 8. 自動補寫缺漏欄位
# ============================================================

def repair_missing_fields(data, original_result, missing_fields):

    print("\n發現缺漏欄位：")

    for field in missing_fields:
        print(f" - {field}")

    print("\n等待 65 秒，避免短時間內超過 Token 使用限制...")
    time.sleep(65)

    repair_payload = {
        "company_analyses": {
            "MSI": data["MSI"],
            "ASUS": data["ASUS"],
            "GIGABYTE": data["GIGABYTE"]
        },
        "comparison_data": data["comparison"]["comparison_data"],
        "existing_analysis": original_result,
        "missing_fields": missing_fields
    }

    serialized_data = json.dumps(
        repair_payload,
        ensure_ascii=False,
        separators=(",", ":")
    )

    system_prompt = """
你是一位專業的企業財務分析師。

你的工作是補完一份尚未完整的財務分析 JSON。

規則：

1. 只產生指定的缺漏欄位。
2. 不要重新生成已經存在的欄位。
3. 只能使用提供的分析和數據。
4. 不得創造數字、產業平均值或未經證實的事實。
5. 不得把推測寫成事實。
6. 如果資料不足，請明確說明。
7. 使用繁體中文。
8. 必須輸出有效 JSON。
"""

    user_prompt = f"""
以下是原本的分析資料與已經產生的部分結果：

{serialized_data}

請只補寫以下缺漏欄位：

{json.dumps(missing_fields, ensure_ascii=False)}

輸出格式只需要包含這些欄位。

例如：

{{
  "msi_weaknesses": [
    {{
      "finding": "弱點描述",
      "evidence": "支持此判斷的資料"
    }}
  ]
}}

請不要輸出其他已經存在的欄位。
"""

    print("正在呼叫 Groq API，補寫缺漏欄位...")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=1800,
        response_format={
            "type": "json_object"
        }
    )

    repaired_result = parse_json_response(
        response.choices[0].message.content
    )

    # 只合併原本缺漏的欄位
    for field in missing_fields:

        if field in repaired_result:
            original_result[field] = repaired_result[field]

    return original_result, response.usage


# ============================================================
# 9. 主程式
# ============================================================

def main():

    print("=" * 55)
    print("Company Analysis Agent - Stage 3 Synthesis")
    print("=" * 55)

    data = load_analysis_inputs()

    result, first_usage = run_initial_analysis(data)

    missing_fields = find_missing_fields(result)

    total_prompt_tokens = first_usage.prompt_tokens
    total_completion_tokens = first_usage.completion_tokens

    if missing_fields:

        result, repair_usage = repair_missing_fields(
            data,
            result,
            missing_fields
        )

        total_prompt_tokens += repair_usage.prompt_tokens
        total_completion_tokens += repair_usage.completion_tokens

    else:

        print("\n第一次分析已包含全部必要欄位，不需要補寫。")

    # 最後再次檢查
    remaining_missing = find_missing_fields(result)

    if remaining_missing:

        raise ValueError(
            "Stage 3 仍有缺漏欄位，未儲存結果："
            f"{remaining_missing}"
        )

    output = {
        "stage": "stage_3_synthesis",
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "model": MODEL_NAME,
        "input_companies": [
            "MSI",
            "ASUS",
            "GIGABYTE"
        ],
        "analysis": result,
        "usage": {
            "prompt_tokens": total_prompt_tokens,
            "completion_tokens": total_completion_tokens,
            "total_tokens": (
                total_prompt_tokens + total_completion_tokens
            )
        }
    }

    save_json(OUTPUT_FILE, output)

    print("\nStage 3 分析完成！")
    print("=" * 55)
    print(f"輸出檔案：{OUTPUT_FILE}")
    print(f"Prompt Tokens：{total_prompt_tokens}")
    print(f"Completion Tokens：{total_completion_tokens}")
    print(f"Total Tokens：{total_prompt_tokens + total_completion_tokens}")
    print("必要欄位：7 / 7")
    print("=" * 55)


if __name__ == "__main__":
    main()
