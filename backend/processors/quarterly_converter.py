
import json
from pathlib import Path
from collections import defaultdict


# 專案路徑
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "income_statements.json"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "quarterly_income_statements.json"
)


# 只有這個單位的損益表金額才進行累計轉單季
MONEY_UNIT = "新台幣仟元"

# EPS 等每股數據不直接相減
PER_SHARE_UNIT = "元"


def sort_records(records):
    """依公司、年度、季度排序。"""

    return sorted(
        records,
        key=lambda r: (
            r["company_code"],
            r["year"],
            r["quarter"]
        )
    )


def convert_record(current, previous):
    """將一份累計損益表轉換為單季損益表。"""

    current_items = current["items"]

    previous_items = {}

    if previous is not None:
        previous_items = {
            item["account"]: item
            for item in previous["items"]
        }

    quarterly_items = []

    for item in current_items:
        account = item["account"]
        cumulative_value = item["value"]
        unit = item["unit"]

        quarterly_value = None
        conversion_status = "Not Converted"
        note = ""

        if unit == MONEY_UNIT:

            if cumulative_value is None:
                conversion_status = "Missing Current Value"
                note = "本季累計數值缺失"

            elif current["quarter"] == 1:
                quarterly_value = cumulative_value
                conversion_status = "Converted"
                note = "第一季直接使用原始累計數字"

            elif account not in previous_items:
                conversion_status = "Missing Previous Account"
                note = "上一季沒有對應科目，不擅自假設為零"

            elif previous_items[account]["value"] is None:
                conversion_status = "Missing Previous Value"
                note = "上一季科目數值缺失"

            else:
                previous_value = previous_items[account]["value"]

                quarterly_value = (
                    cumulative_value - previous_value
                )

                conversion_status = "Converted"
                note = "本季累計數字減去上一季累計數字"

        elif unit == PER_SHARE_UNIT:
            conversion_status = "Not Converted"
            note = "每股數據不直接使用累計差額推算單季數值"

        else:
            conversion_status = "Not Converted"
            note = "非指定金額單位，保留原始數值"

        quarterly_items.append({
            "account": account,
            "unit": unit,
            "cumulative_value": cumulative_value,
            "quarterly_value": quarterly_value,
            "conversion_status": conversion_status,
            "note": note,
        })

    return {
        "company_code": current["company_code"],
        "company_name": current["company_name"],
        "report_type": current["report_type"],
        "year": current["year"],
        "quarter": current["quarter"],
        "period": current["period"],
        "statement_scope": current["statement_scope"],
        "reported_basis": "年度累計（YTD）",
        "converted_basis": "單季（Quarterly）",
        "source": current["source"],
        "status": "Converted",
        "items": quarterly_items,
    }


def main():
    if not INPUT_FILE.exists():
        print("找不到 income_statements.json")
        print("請先執行 mops_parser.py")
        return

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    records = sort_records(data["records"])

    # 依公司及年度分組
    grouped = defaultdict(list)

    for record in records:
        key = (
            record["company_code"],
            record["year"]
        )
        grouped[key].append(record)

    converted_records = []

    print("開始轉換累計損益表為單季損益表...\n")

    for key, company_records in grouped.items():
        company_records.sort(
            key=lambda r: r["quarter"]
        )

        previous = None

        for current in company_records:
            converted = convert_record(current, previous)

            converted_records.append(converted)

            converted_count = sum(
                1 for item in converted["items"]
                if item["conversion_status"] == "Converted"
            )

            skipped_count = len(converted["items"]) - converted_count

            print(
                f"[完成] {current['company_name']} "
                f"{current['period']} "
                f"| 已轉換 {converted_count} "
                f"| 未轉換 {skipped_count}"
            )

            previous = current

    # 統計結果
    total_items = sum(
        len(record["items"])
        for record in converted_records
    )

    converted_items = sum(
        1
        for record in converted_records
        for item in record["items"]
        if item["conversion_status"] == "Converted"
    )

    unconverted_items = total_items - converted_items

    output = {
        "source_file": "income_statements.json",
        "source_basis": "年度累計（YTD）",
        "output_basis": "單季（Quarterly）",
        "record_count": len(converted_records),
        "total_items": total_items,
        "converted_items": converted_items,
        "unconverted_items": unconverted_items,
        "records": converted_records,
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\n========== 轉換結果 ==========")
    print(f"財報數量：{len(converted_records)}")
    print(f"科目總數：{total_items}")
    print(f"成功轉換科目：{converted_items}")
    print(f"未轉換科目：{unconverted_items}")
    print(f"輸出位置：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
