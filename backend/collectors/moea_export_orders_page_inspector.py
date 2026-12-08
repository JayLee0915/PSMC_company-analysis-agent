"""
Inspect the Ministry of Economic Affairs' official export-orders data page.

Official page:
https://service.moea.gov.tw/EE521/common/Common.aspx?code=B&no=1

The page is an interactive statistics table. This script saves its HTML and
prints the visible table text plus form controls, so we can identify the
supported year/month query and download mechanism before building a collector.
"""

import ssl
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
OUT_FILE = OUT_DIR / "moea_export_orders_statistics_page.html"

URL = "https://service.moea.gov.tw/EE521/common/Common.aspx?code=B&no=1"


class PageInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_script = False
        self.in_style = False
        self.in_select = False
        self.select_name = None
        self.select_options = []
        self.controls = []
        self.text_parts = []
        self._capture_text = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script":
            self.in_script = True
        elif tag == "style":
            self.in_style = True
        elif tag == "select":
            self.in_select = True
            self.select_name = attrs.get("name") or attrs.get("id")
            self.select_options = []
        elif tag in ("input", "button"):
            self.controls.append({
                "tag": tag,
                "name": attrs.get("name"),
                "id": attrs.get("id"),
                "value": attrs.get("value"),
                "type": attrs.get("type")
            })
        elif tag in ("td", "th", "option"):
            self._capture_text = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
        elif tag == "style":
            self.in_style = False
        elif tag == "select":
            self.controls.append({
                "tag": "select",
                "name_or_id": self.select_name,
                "options": self.select_options[:30]
            })
            self.in_select = False
            self.select_name = None
        elif tag in ("td", "th", "option"):
            self._capture_text = False

    def handle_data(self, data):
        text = " ".join(data.split())
        if not text or self.in_script or self.in_style:
            return
        if self.in_select:
            if text:
                self.select_options.append(text)
        if self._capture_text:
            self.text_parts.append(text)


def main():
    print("=" * 68)
    print("經濟部外銷訂單統計頁面檢查")
    print("=" * 68)
    print(f"官方頁面：{URL}")

    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT

    request = urllib.request.Request(
        URL,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,*/*"
        }
    )
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=context)
    )

    try:
        with opener.open(request, timeout=45) as response:
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            body = response.read()
            final_url = response.geturl()
    except Exception as exc:
        print(f"下載失敗：{type(exc).__name__}: {exc}")
        raise SystemExit(1)

    html = body.decode("utf-8-sig", errors="replace")
    parser = PageInspector()
    parser.feed(html)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(html, encoding="utf-8")

    print(f"HTTP 狀態：{status}")
    print(f"最後網址：{final_url}")
    print(f"Content-Type：{content_type}")
    print(f"HTML 大小：{len(body)} bytes")

    print("\n頁面表格文字（前 100 項）：")
    for item in parser.text_parts[:100]:
        print(f"- {item}")

    print("\n查詢表單控制項：")
    for item in parser.controls:
        print(item)

    print(f"\n完整 HTML 已保存：{OUT_FILE}")
    print("請把終端機輸出貼給我。這一步只檢查查詢介面，不會產生或猜測統計數字。")
    print("=" * 68)


if __name__ == "__main__":
    main()
