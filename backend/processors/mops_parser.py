
import json
import re
from html.parser import HTMLParser
from pathlib import Path


# 專案根目錄
PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "mops"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "income_statements.json"


# 公司代號與名稱
COMPANIES = {
    "2377": "微星",
    "2357": "華碩",
    "2376": "技嘉",
}


# EPS 相關科目。
# 注意：這些科目雖然有些名稱包含「淨利」，
# 但它們代表每股金額，單位應為「元」。
EPS_ACCOUNTS = {
    "繼續營業單位淨利（淨損）",
    "停業單位淨利（淨損）",
    "基本每股盈餘",
    "稀釋每股盈餘",
}


def normalize_account(account):
    """統一科目名稱格式，減少空白與換行造成的判斷錯誤。"""
    return re.sub(r"\s+", "", account or "")


class MOPSHTMLParser(HTMLParser):
    """從 MOPS HTML 中擷取表格資料。"""

    def __init__(self):
        super().__init__()
        self.tables = []
        self.table_depth = 0
        self.current_table = None
        self.current_row = None
        self.current_cell = None

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()

        if tag == "table":
            if self.table_depth == 0:
                self.current_table = []
            self.table_depth += 1

        elif self.table_depth == 1:
            if tag == "tr":
                self.current_row = []

            elif tag in ("td", "th"):
                self.current_cell = []

    def handle_data(self, data):
        if self.table_depth == 1 and self.current_cell is not None:
            self.current_cell.append(data)

    def handle_endtag(self, tag):
        tag = tag.lower()

        if self.table_depth == 1:
            if tag in ("td", "th") and self.current_cell is not None:
                cell_text = "".join(self.current_cell).strip()
                self.current_row.append(cell_text)
                self.current_cell = None

            elif tag == "tr" and self.current_row is not None:
                if self.current_row:
                    self.current_table.append(self.current_row)
                self.current_row = None

        if tag == "table" and self.table_depth > 0:
            self.table_depth -= 1

            if self.table_depth == 0 and self.current_table is not None:
                self.tables.append(self.current_table)
                self.current_table = None


def parse_number(raw_value):
    """將財報數字轉換為數值。"""

    if raw_value is None:
        return None

    value = str(raw_value).strip()
    value = value.replace(",", "").replace(" ", "")

    if value in ("", "-", "--", "－", "—", "NA", "N/A"):
        return None

    # 處理括號負數，例如 (1,234)
    if value.startswith("(") and value.endswith(")"):
        value = "-" + value[1:-1]

    try:
        number = float(value)

        if number.is_integer():
            return int(number)

        return number

    except ValueError:
        return None


def parse_report(file_path):
    """解析單份 MOPS 損益表 HTML。"""

    filename = file_path.name

    match = re.match(
        r"income_statement_(\d{4})_(\d{4})Q([1-4])\.html",
        filename
    )

    if not match:
        raise ValueError(f"檔名格式不正確：{filename}")

    company_code, year, quarter = match.groups()

    if company_code not in COMPANIES:
        raise ValueError(f"未知公司代號：{company_code}")

    html = file_path.read_text(encoding="utf-8", errors="replace")

    # 確認不是網站安全驗證或錯誤頁面
    blocked_keywords = [
        "Access Denied",
        "安全驗證",
        "驗證碼",
        "系統忙碌中",
    ]

    if any(keyword in html for keyword in blocked_keywords):
        raise ValueError("HTML 可能是安全驗證或錯誤頁面")

    parser = MOPSHTMLParser()
    parser.feed(html)

    if len(parser.tables) < 2:
        raise ValueError(
            f"表格數量不足，目前找到 {len(parser.tables)} 個"
        )

    account_table = parser.tables[0]
    value_table = parser.tables[1]

    if len(account_table) != len(value_table):
        raise ValueError(
            f"兩個表格列數不同："
            f"{len(account_table)} vs {len(value_table)}"
        )

    # 確認公司代號存在於 HTML
    if company_code not in html:
        raise ValueError("HTML 中找不到指定公司代號")

    # 確認報表期間
    period = f"{year}Q{quarter}"

    if period not in html:
        raise ValueError(f"HTML 中找不到報表期間：{period}")

    items = []

    # 前兩列為表格標題，從第三列開始配對
    for index in range(2, len(account_table)):

        account_row = account_table[index]
        value_row = value_table[index]

        if not account_row or not value_row:
            continue

        account = account_row[0].strip()
        raw_value = value_row[0].strip()

        if not account:
            continue

        value = parse_number(raw_value)

        # 明確判斷 EPS 科目
        normalized_account = normalize_account(account)

        if normalized_account in {
            normalize_account(item)
            for item in EPS_ACCOUNTS
        }:
            unit = "元"
        else:
            unit = "新台幣仟元"

        items.append({
            "account": account,
            "raw_value": raw_value,
            "value": value,
            "unit": unit,
        })

    if not items:
        raise ValueError("沒有解析到任何財務科目")

    return {
        "company_code": company_code,
        "company_name": COMPANIES[company_code],
        "report_type": "IncomeStatement",
        "year": int(year),
        "quarter": int(quarter),
        "period": period,
        "statement_scope": "Consolidated",
        "reported_basis": "尚待確認單季或累計口徑",
        "source": "MOPS Financial Comparison Portal",
        "status": "Parsed",
        "items": items,
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    files = sorted(RAW_DIR.glob("income_statement_*.html"))

    records = []
    failures = []

    print(f"找到 {len(files)} 份 HTML 財報")
    print("開始解析...\n")

    for file_path in files:
        try:
            record = parse_report(file_path)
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

            print(f"[失敗] {file_path.name}: {error}")

    output = {
        "source": "MOPS Financial Comparison Portal",
        "record_count": len(records),
        "success_count": len(records),
        "failure_count": len(failures),
        "failures": failures,
        "records": records,
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\n========== 解析結果 ==========")
    print(f"總檔案數：{len(files)}")
    print(f"成功解析：{len(records)}")
    print(f"解析失敗：{len(failures)}")
    print(f"輸出位置：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
