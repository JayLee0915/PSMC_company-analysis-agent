
import json
import ssl
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen


# TWSE 官方 OpenAPI
API_URL = (
    "https://openapi.twse.com.tw/v1/"
    "opendata/t187ap05_L"
)

# 本專案需要分析的公司
TARGET_COMPANIES = {
    "2377": "微星科技",
    "2357": "華碩",
    "2376": "技嘉科技",
}


def create_ssl_context():
    """建立 HTTPS 連線環境，保留憑證驗證。"""

    context = ssl.create_default_context()

    # 暫時取消嚴格的 X.509 格式檢查
    # 仍然保留憑證信任驗證與主機名稱驗證
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT

    return context


def fetch_twse_data():
    """向 TWSE API 請求上市公司每月營收資料。"""

    print("正在連線至 TWSE OpenAPI...")

    request = Request(
        API_URL,
        headers={
            "User-Agent": "CompanyAnalysisAgent/1.0"
        }
    )

    ssl_context = create_ssl_context()

    with urlopen(
        request,
        timeout=30,
        context=ssl_context
    ) as response:

        data = json.loads(
            response.read().decode("utf-8")
        )

    if not isinstance(data, list):
        raise ValueError("API 回傳格式不是預期的 JSON 清單")

    print(f"成功取得 {len(data)} 筆資料")

    return data


def filter_companies(data):
    """篩選 MSI、ASUS、GIGABYTE 的資料。"""

    results = []

    for row in data:
        company_code = str(
            row.get("公司代號", "")
        ).strip()

        if company_code in TARGET_COMPANIES:
            results.append(row)

    return results


def save_raw_data(data):
    """將原始資料儲存至 data/raw。"""

    project_root = Path(__file__).resolve().parents[2]

    output_dir = project_root / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output_file = (
        output_dir /
        f"twse_monthly_revenue_{timestamp}.json"
    )

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"資料已儲存：{output_file}")


def main():
    """執行資料蒐集流程。"""

    try:
        raw_data = fetch_twse_data()

        company_data = filter_companies(raw_data)

        print("\n目標公司資料：")

        for row in company_data:
            print(json.dumps(
                row,
                ensure_ascii=False,
                indent=2
            ))

        save_raw_data(company_data)

        print("\n資料蒐集完成！")

    except Exception as error:
        print(f"\n資料蒐集失敗：{error}")


if __name__ == "__main__":
    main()
