from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from html.parser import HTMLParser
import json
import ssl

URL = "https://service.moea.gov.tw/EE521/common/Common.aspx?code=B&no=1"
OUTPUT_DIR = Path("data/raw/pestel/economic")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class PageInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.forms = []
        self.current_form = None
        self.controls = []
        self.links = []
        self.capture_link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "form":
            self.current_form = {
                "action": attrs.get("action", ""),
                "method": attrs.get("method", "get").lower(),
                "id": attrs.get("id"),
                "controls": []
            }
            self.forms.append(self.current_form)

        if tag in ("input", "select", "textarea", "button"):
            item = {
                "tag": tag,
                "name": attrs.get("name"),
                "id": attrs.get("id"),
                "type": attrs.get("type"),
                "value": attrs.get("value"),
                "onclick": attrs.get("onclick")
            }
            if self.current_form is not None:
                self.current_form["controls"].append(item)
            self.controls.append(item)

        if tag == "a":
            self.capture_link = {
                "href": attrs.get("href"),
                "onclick": attrs.get("onclick"),
                "text": ""
            }

        if tag == "option" and self.controls:
            # Option values are captured in handle_data via the active select.
            pass

    def handle_data(self, data):
        if self.capture_link is not None:
            self.capture_link["text"] += data.strip()

    def handle_endtag(self, tag):
        if tag == "a" and self.capture_link is not None:
            if self.capture_link["text"] or self.capture_link["href"]:
                self.links.append(self.capture_link)
            self.capture_link = None
        elif tag == "form":
            self.current_form = None


def main():
    request = Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    context = ssl.create_default_context()
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT

    with urlopen(request, context=context, timeout=30) as response:
        html_bytes = response.read()
        charset = response.headers.get_content_charset() or "utf-8"
        html = html_bytes.decode(charset, errors="replace")
        print(f"HTTP 狀態：{response.status}")
        print(f"網頁編碼：{charset}")
        print(f"HTML 大小：{len(html_bytes):,} bytes")

    parser = PageInspector()
    parser.feed(html)

    # Save the complete page locally for the next collector step.
    html_path = OUTPUT_DIR / "moea_export_orders_statistics_page.html"
    html_path.write_text(html, encoding="utf-8")

    # Save ASP.NET hidden state values locally, but never print their contents.
    from html.parser import HTMLParser

    class HiddenFieldParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.hidden = {}
        def handle_starttag(self, tag, attrs):
            if tag == "input":
                a = dict(attrs)
                if a.get("type", "").lower() == "hidden" and a.get("name"):
                    self.hidden[a["name"]] = a.get("value", "")

    hidden_parser = HiddenFieldParser()
    hidden_parser.feed(html)
    state_path = OUTPUT_DIR / "moea_export_orders_form_state.json"
    state_path.write_text(
        json.dumps(hidden_parser.hidden, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\n表單資訊：")
    for i, form in enumerate(parser.forms, start=1):
        print(f"表單 {i}: method={form['method']}, action={form['action'] or '(目前頁面)'}")
        print(f"  控制項數量：{len(form['controls'])}")

    print("\n查詢相關控制項（不顯示大型隱藏值）：")
    for item in parser.controls:
        name = item.get("name") or item.get("id") or ""
        if any(key in name.lower() for key in (
            "ddlperiod", "ddldate", "ddlreport", "btnquery",
            "btndownload", "viewstate", "eventvalidation"
        )):
            value = item.get("value")
            if item.get("type") == "hidden":
                value_summary = f"[已保存在本機；長度 {len(value or '')}]"
            else:
                value_summary = value or ""
            print(f"  {item['tag']} | {name} | type={item.get('type')} | value={value_summary}")

    print("\n與外銷訂單相關的連結：")
    matched = 0
    for link in parser.links:
        text = link["text"]
        if "外銷訂單" in text or "資通訊" in text or "電子產品" in text:
            matched += 1
            print(f"  文字：{text}")
            print(f"  href：{link['href']}")
            if link["onclick"]:
                print(f"  onclick：{link['onclick'][:180]}")
    if matched == 0:
        print("  本頁沒有直接找到相關連結文字。")

    print("\n本機檔案：")
    print(f"  HTML：{html_path}")
    print(f"  表單隱藏狀態：{state_path}")
    print("注意：隱藏狀態檔可能包含網站工作階段資料，不要公開或貼到網路上。")


if __name__ == "__main__":
    main()
