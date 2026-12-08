
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIRS = [
    PROJECT_ROOT / "data" / "raw" / "mops_balance",
    PROJECT_ROOT / "data" / "raw" / "mops",
]

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "balance_sheets.json"
)

COMPANY_NAMES = {
    "2357": "華碩",
    "2376": "技嘉",
    "2377": "微星",
}


def parse_number(text):
    text = text.strip().replace(",", "").replace(" ", "")
    text = text.replace("△", "-").replace("▲", "-")

    if text in ("", "-", "--", "－"):
        return None

    try:
        return float(text)
    except ValueError:
        return None


def parse_file(file_path):
    match = re.search(
        r"balance_sheet_(\d{4})_(\d{4})Q([1-4])\.html",
        file_path.name,
    )

    if not match:
        raise ValueError("無法從檔名辨識公司代號或季度")

    company_code = match.group(1)
    year = int(match.group(2))
    quarter = int(match.group(3))

    html = file_path.read_text(
        encoding="utf-8"
    )

    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")

    if len(tables) < 2:
        raise ValueError("找不到預期的兩個財報表格")

    label_rows = tables[0].find_all("tr")
    value_rows = tables[1].find_all("tr")

    if len(label_rows) != len(value_rows):
        raise ValueError("科目表與數值表列數不一致")

    items = []

    for index in range(2, len(label_rows)):
        label_cells = label_rows[index].find_all(
            ["td", "th"]
        )
        value_cells = value_rows[index].find_all(
            ["td", "th"]
        )

        if not label_cells or not value_cells:
            continue

        account = label_cells[0].get_text(
            " ",
            strip=True,
        )

        raw_value = value_cells[0].get_text(
            " ",
            strip=True,
        )

        if not account:
            continue

        items.append({
            "account": account,
            "value": parse_number(raw_value),
            "raw_value": raw_value,
            "unit": "新台幣仟元",
        })

    if not items:
        raise ValueError("沒有解析到財務科目")

    return {
        "company_code": company_code,
        "company_name": COMPANY_NAMES.get(
            company_code,
            "",
        ),
        "year": year,
        "quarter": quarter,
        "period": f"{year}Q{quarter}",
        "report_type": "BalanceSheet",
        "statement_scope": "期末時點",
        "source": "MOPS",
        "status": "Parsed",
        "items": items,
    }


def main():
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    files = []

    for input_dir in INPUT_DIRS:
        if input_dir.exists():
            files.extend(
                input_dir.glob("balance_sheet_*.html")
            )

    # 同一檔名只保留一份，避免重複解析
    unique_files = {
        file.name: file
        for file in files
    }

    files = sorted(
        unique_files.values(),
        key=lambda file: file.name,
    )

    records = []
    failures = []

    print(f"找到 {len(files)} 份 HTML 財報")

    for file_path in files:
        try:
            record = parse_file(file_path)
            records.append(record)

            print(
                f"[成功] {record['company_code']} "
                f"{record['period']}"
            )

        except Exception as error:
            failures.append({
                "file": file_path.name,
                "error": str(error),
            })

            print(
                f"[失敗] {file_path.name}: {error}"
            )

    # 維持原本的 list 格式，避免影響後續程式
    OUTPUT_FILE.write_text(
        json.dumps(
            records,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\n========== 解析結果 ==========")
    print(f"成功：{len(records)}")
    print(f"失敗：{len(failures)}")
    print(f"輸出：{OUTPUT_FILE}")

    if failures:
        print("\n失敗明細：")
        for failure in failures:
            print(failure)


if __name__ == "__main__":
    main()
