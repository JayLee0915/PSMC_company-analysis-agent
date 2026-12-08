"""
Summarize CBC monthly-average NTD/USD exchange-rate observations by year.

Input:
  data/processed/cbc_usd_twd_2021_2025.json

Output:
  data/processed/cbc_usd_twd_annual_summary.json

Important methodology:
  The annual figure below is the arithmetic mean of the 12 monthly-average
  observations. It is a derived annual summary, not an official CBC annual
  average series. Monthly observations themselves are CBC-published values.
"""

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = ROOT / "data" / "processed" / "cbc_usd_twd_2021_2025.json"
OUTPUT_FILE = ROOT / "data" / "processed" / "cbc_usd_twd_annual_summary.json"


def main():
    if not INPUT_FILE.exists():
        print(f"找不到輸入檔案：{INPUT_FILE}")
        raise SystemExit(1)

    payload = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    records = payload.get("records", [])

    grouped = defaultdict(list)
    for row in records:
        grouped[int(row["year"])].append(row)

    annual = []
    previous_value = None

    for year in sorted(grouped):
        rows = sorted(grouped[year], key=lambda x: x["period"])
        months = {int(row["month"]) for row in rows}

        if len(rows) != 12 or months != set(range(1, 13)):
            print(f"警告：{year} 年資料不完整（{len(rows)}/12 個月），不計算年度摘要。")
            continue

        values = [float(row["ntd_per_usd"]) for row in rows]
        annual_mean = sum(values) / len(values)

        yoy_percent = None
        if previous_value is not None:
            yoy_percent = (annual_mean / previous_value - 1) * 100

        annual.append({
            "year": year,
            "monthly_observation_count": len(rows),
            "annual_mean_of_monthly_averages": round(annual_mean, 4),
            "yoy_change_percent": (
                round(yoy_percent, 4) if yoy_percent is not None else None
            ),
            "unit": "TWD per USD",
            "calculation": "Arithmetic mean of 12 CBC monthly-average observations",
            "status": "Calculated",
            "source_status": "Monthly observations are CBC-published data",
            "interpretation_note": (
                "數值上升代表每美元需要更多新臺幣，即新臺幣相對美元走貶；"
                "數值下降代表新臺幣相對美元走升。"
            )
        })
        previous_value = annual_mean

    output = {
        "metadata": {
            "source_file": str(INPUT_FILE.relative_to(ROOT)),
            "source": "中央銀行月平均匯率資料（dataset 7232）",
            "period": "2021-2025",
            "method_note": (
                "年度摘要為12個月平均匯率的算術平均，屬本專案計算值；"
                "不可標示為央行官方年度平均匯率。"
            ),
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds")
        },
        "records": annual
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("=" * 68)
    print("CBC 匯率年度摘要處理器")
    print("=" * 68)
    print(f"輸入月資料：{len(records)} 筆")
    print(f"完成年度：{len(annual)} 年")
    print("\n年度摘要（新臺幣／美元）：")
    for row in annual:
        yoy = (
            f"{row['yoy_change_percent']:+.2f}%"
            if row["yoy_change_percent"] is not None
            else "—"
        )
        print(
            f"{row['year']}：{row['annual_mean_of_monthly_averages']:.4f} "
            f"({yoy})"
        )

    print(f"\n輸出：{OUTPUT_FILE}")
    print("注意：年度數字是本專案計算的月平均算術平均，不是央行官方年度平均。")
    print("=" * 68)


if __name__ == "__main__":
    main()
