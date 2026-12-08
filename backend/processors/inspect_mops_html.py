
from html.parser import HTMLParser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

HTML_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "mops"
    / "income_statement_2377_2025Q4.html"
)


class TableInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.table_depth = 0
        self.table_number = 0
        self.row = None
        self.cell = None
        self.tables = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "table":
            self.table_depth += 1

            if self.table_depth == 1:
                self.table_number += 1
                self.tables.append([])

        elif tag == "tr" and self.table_depth == 1:
            self.row = []

        elif tag in ("td", "th") and self.table_depth == 1:
            self.cell = {
                "text": [],
                "attrs": attrs
            }

    def handle_data(self, data):
        if self.cell is not None:
            value = data.strip()
            if value:
                self.cell["text"].append(value)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            text = " ".join(self.cell["text"])
            self.row.append({
                "text": text,
                "attrs": self.cell["attrs"]
            })
            self.cell = None

        elif tag == "tr" and self.row is not None:
            if self.row:
                self.tables[-1].append(self.row)
            self.row = None

        elif tag == "table":
            self.table_depth -= 1


def main():
    if not HTML_FILE.exists():
        print("找不到 HTML 檔案")
        return

    html = HTML_FILE.read_text(encoding="utf-8")

    parser = TableInspector()
    parser.feed(html)

    print(f"檔案：{HTML_FILE.name}")
    print(f"找到表格數量：{len(parser.tables)}")
    print("=" * 70)

    for table_index, table in enumerate(parser.tables, start=1):
        print(f"\n【表格 {table_index}】")
        print(f"列數：{len(table)}")

        for row_index, row in enumerate(table[:12], start=1):
            cells = [
                cell["text"]
                for cell in row
            ]

            print(f"第 {row_index} 列：{cells}")

    print("\n檢查完成。")


if __name__ == "__main__":
    main()
