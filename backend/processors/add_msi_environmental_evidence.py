import json
from pathlib import Path
from datetime import datetime

path = Path("data/processed/pestel_evidence_seed.json")

if not path.exists():
    raise FileNotFoundError(
        f"找不到 {path}。請確認你是在 company-analysis-agent 專案根目錄執行。"
    )

data = json.loads(path.read_text(encoding="utf-8"))
evidence = data.setdefault("evidence", [])

new_items = [
    {
        "factor": "Environmental",
        "topic": "微星集團溫室氣體排放與減碳進度",
        "fact": (
            "微星官方氣候資訊揭露：以總部及主要製造據點口徑，範疇1+2排放量由2022年基準46,724公噸CO2e，"
            "降至2025年的10,656公噸CO2e；另列入合併財務報表全部實體的2025年範疇1+2排放量為12,240公噸CO2e。"
            "官方頁面列示全部合併實體2025年排放量較基準年減少74%。"
        ),
        "published_or_updated": "2025年度數據；官方網站於2026年更新",
        "source_name": "微星科技官方永續網站－Climate Change",
        "source_url": "https://csr.msi.com/global/Climate-Change",
        "relevance_to_msi": (
            "這是微星自身的環境績效，可用來評估公司減碳進度、能源轉型與氣候管理能力；"
            "也可作為面對碳費、客戶供應鏈減碳要求時的公司層級背景。"
        ),
        "interpretation_type": "Company environmental performance",
        "limitations": (
            "必須區分「總部及主要製造據點」與「合併財務報表全部實體」兩種盤查邊界，"
            "不可把不同邊界的數值直接串成同一時間序列。排放下降也不等於已完全消除供應鏈排放。"
        ),
        "quality": "Official company disclosure"
    },
    {
        "factor": "Environmental",
        "topic": "微星再生能源使用與用電趨勢",
        "fact": (
            "微星官方2025年度環境政策資料列示：2025年總用電量84,686.42 MWh，"
            "再生能源用電量68,044.2 MWh，再生能源占總用電量81.52%；"
            "2024年再生能源占比為83.2%，2023年為24.9%。"
        ),
        "published_or_updated": "2025年度數據；官方網站於2026-07-17更新",
        "source_name": "微星科技官方永續網站－Environmental Sustainability Policy",
        "source_url": "https://csr.msi.com/tw/Environmental-Sustainability-Policy",
        "relevance_to_msi": (
            "再生能源使用有助降低營運用電的碳排強度，並回應國際品牌客戶與供應鏈對低碳製造的要求。"
            "同時，總用電量上升代表節能效率與營運規模仍需一起觀察。"
        ),
        "interpretation_type": "Company environmental performance and transition",
        "limitations": (
            "再生能源占比由2024年的83.2%降至2025年的81.52%，但再生能源用電量仍增加；"
            "應同時觀察總用電量、再生能源用電量與占比，不宜只看單一百分比。"
        ),
        "quality": "Official company disclosure"
    },
    {
        "factor": "Environmental",
        "topic": "微星用水與廢棄物管理績效",
        "fact": (
            "微星官方2025年度環境政策資料列示：總用水量較前一年度減少4.93%；"
            "廢棄物總量較前一年度增加17.95%。"
        ),
        "published_or_updated": "2025年度數據；官方網站於2026-07-17更新",
        "source_name": "微星科技官方永續網站－Environmental Sustainability Policy",
        "source_url": "https://csr.msi.com/tw/Environmental-Sustainability-Policy",
        "relevance_to_msi": (
            "用水與廢棄物管理會影響製造據點的資源效率、環境合規與營運管理；"
            "廢棄物增加值得進一步追蹤其來源、分類及是否隨產量變動。"
        ),
        "interpretation_type": "Company environmental performance",
        "limitations": (
            "目前這筆資料只有年度變動率，沒有在本筆證據中列出各類廢棄物絕對量及營運產量基準；"
            "不能單憑廢棄物總量增加就判定管理惡化。"
        ),
        "quality": "Official company disclosure"
    }
]

existing_topics = {item.get("topic") for item in evidence}
added = 0
for item in new_items:
    if item["topic"] not in existing_topics:
        evidence.append(item)
        existing_topics.add(item["topic"])
        added += 1

data["generated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

counts = {}
for item in evidence:
    factor = item.get("factor", "Unknown")
    counts[factor] = counts.get(factor, 0) + 1

print(f"新增 Environmental 公司層級證據：{added} 筆")
print(f"目前 PESTEL 證據：{len(evidence)} 筆")
for factor in ["Political", "Social", "Technological", "Environmental", "Legal"]:
    print(f"{factor}: {counts.get(factor, 0)} 筆")
print(f"更新檔案：{path}")
