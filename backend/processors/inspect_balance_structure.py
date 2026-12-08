
from pathlib import Path
from html.parser import HTMLParser

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILE_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "mops_balance"
    / "balance_sheet_2377_2025Q4.html"
)


class TableInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.current_table = None
        self.current_row = None
        self.current_cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.current_table = []

        elif tag == "tr" and self.current_table is not None:
            self.current_row = []

        elif tag in ("td", "th") and self.current_row is not None:
            self.current_cell = ""

    def handle_data(self, data):
        if self.current_cell is not None:
            self.current_cell += data

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.current_cell is not None:
            self.current_row.append(self.current_cell.strip())
            self.current_cell = None

        elif tag == "tr" and self.current_row is not None:
            self.current_table.append(self.current_row)
            self.current_row = None

        elif tag == "table" and self.current_table is not None:
            self.tables.append(self.current_table)
            self.current_table = None


html = FILE_PATH.read_text(encoding="utf-8")

parser = TableInspector()
parser.feed(html)

print(f"找到 {len(parser.tables)} 個表格")

for table_index, table in enumerate(parser.tables[:2], start=1):
    print(f"\n===== 表格 {table_index} =====")
    print(f"列數：{len(table)}")

    for row_index, row in enumerate(table[:8], start=1):
        print(f"{row_index}: {row}")
