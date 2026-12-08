
from pathlib import Path
from html.parser import HTMLParser
from html import unescape

ROOT = Path(__file__).resolve().parents[2]

FILE = (
    ROOT / "data" / "raw" / "mops_balance"
    / "test_balance_2357_2025Q4.html"
)


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.current_row = []
        self.current_cell = ""
        self.in_cell = False

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.current_row = []
        elif tag in ("td", "th"):
            self.in_cell = True
            self.current_cell = ""

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell += data

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self.current_row.append(self.current_cell.strip())
            self.in_cell = False

        elif tag == "tr":
            if self.current_row:
                self.rows.append(self.current_row)


html = FILE.read_text(encoding="utf-8")

# 取得第一個表格（會計科目名稱）
tables = html.split("</table>")

if not tables:
    raise RuntimeError("找不到 HTML 表格")

parser = TableParser()
parser.feed(tables[0] + "</table>")

print("資產負債表科目清單")
print("=" * 50)

for row in parser.rows:
    text = " ".join(row).strip()

    if text:
        print(text)
