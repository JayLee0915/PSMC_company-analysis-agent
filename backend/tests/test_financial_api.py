
import json
import ssl
from urllib.request import Request, urlopen

COMPANY_CODES = ["2377", "2357", "2376"]

ENDPOINTS = {
    "綜合損益表": "https://openapi.twse.com.tw/v1/opendata/t187ap06_L_ci",
    "資產負債表": "https://openapi.twse.com.tw/v1/opendata/t187ap07_L_ci",
}


def main():
    context = ssl.create_default_context()
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT

    for title, url in ENDPOINTS.items():
        print(f"\n========== {title} ==========")

        request = Request(
            url,
            headers={"User-Agent": "CompanyAnalysisAgent/1.0"}
        )

        try:
            with urlopen(request, timeout=30, context=context) as response:
                data = json.loads(response.read().decode("utf-8"))

            print("API 總筆數：", len(data))

            for record in data:
                code = str(record.get("公司代號", "")).strip()

                if code in COMPANY_CODES:
                    print("\n公司：", code, record.get("公司名稱", ""))
                    print("欄位：", list(record.keys()))
                    print("資料：")
                    print(json.dumps(
                        record,
                        ensure_ascii=False,
                        indent=2
                    ))

        except Exception as error:
            print("讀取失敗：", error)


if __name__ == "__main__":
    main()
