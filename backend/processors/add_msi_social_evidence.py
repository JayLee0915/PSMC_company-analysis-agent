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
        "factor": "Social",
        "topic": "微星員工培訓與人才發展",
        "fact": (
            "微星2025年永續報告指出，2024年員工滿意度調查回覆率為87.6%，"
            "每位員工平均接受17小時訓練，較2023年增加9.6%。"
            "公司透過MSI University、專業訓練、語言課程及職涯發展計畫培養人才。"
        ),
        "published_or_updated": "2025年永續報告；員工資料涵蓋2024年",
        "source_name": "微星科技2025年永續報告",
        "source_url": "https://storage-asset.msi.com/file/pdf/2025_msi_csr_eng.pdf",
        "relevance_to_msi": (
            "電腦硬體與AI產品市場變化快速，員工技能更新與研發、技術、管理人才培育"
            "有助於公司因應產品技術轉型及全球營運需求。"
        ),
        "interpretation_type": "Company workforce and talent development",
        "limitations": (
            "員工平均訓練時數與滿意度調查回覆率不能直接證明訓練成效、員工滿意程度或留任率；"
            "報告所列訓練時數為公司揭露數據，仍需搭配離職率及人才結構觀察。"
        ),
        "quality": "Official company sustainability disclosure"
    },
    {
        "factor": "Social",
        "topic": "微星員工家庭照顧與育嬰留職停薪復職",
        "fact": (
            "微星2025年度股東會年報指出，2025年符合生育／育嬰留職停薪申請資格的員工共211人，"
            "實際申請135人；育嬰留職停薪（含留職停薪）復職率為90.7%。"
            "公司並提供彈性工時、哺乳室、產假及家庭照顧假等措施。"
        ),
        "published_or_updated": "2025年度資料；刊載於2026年股東會年報",
        "source_name": "微星科技2025年度股東會年報",
        "source_url": "https://storage-asset.msi.com/file/pdf/investor/book/2025_2377_5.pdf",
        "relevance_to_msi": (
            "家庭友善措施與復職率可作為公司人才留任、職場包容及員工福利的觀察指標，"
            "對維持研發與全球營運人才具有間接重要性。"
        ),
        "interpretation_type": "Company employee well-being and retention context",
        "limitations": (
            "90.7%是報告年度應復職員工中的復職比例，不是所有員工的留任率；"
            "申請資格人數與實際申請人數也不能解讀為員工生育意願或公司整體人口結構。"
        ),
        "quality": "Official company annual report"
    },
    {
        "factor": "Social",
        "topic": "微星職業安全衛生與員工健康",
        "fact": (
            "微星2025年度股東會年報揭露，2025年員工及承攬商安全衛生相關訓練共139,180.5小時；"
            "公司設有職業安全衛生管理單位、職業安全衛生委員會及醫療照護單位，"
            "並取得ISO 45001職業安全衛生管理系統認證（證書效期2025至2028年）。"
        ),
        "published_or_updated": "2025年度資料；刊載於2026年股東會年報",
        "source_name": "微星科技2025年度股東會年報",
        "source_url": "https://storage-asset.msi.com/file/pdf/investor/book/2025_2377_5.pdf",
        "relevance_to_msi": (
            "職業安全衛生制度有助於降低製造及辦公場所的職業風險，"
            "維持員工健康、營運穩定與雇主責任。"
        ),
        "interpretation_type": "Company occupational health and safety",
        "limitations": (
            "訓練總時數不能直接代表事故率較低；需搭配職災件數、失能傷害頻率及各廠區資料判讀。"
        ),
        "quality": "Official company annual report"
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

print(f"新增 Social 公司層級證據：{added} 筆")
print(f"目前 PESTEL 證據：{len(evidence)} 筆")
for factor in ["Political", "Social", "Technological", "Environmental", "Legal"]:
    print(f"{factor}: {counts.get(factor, 0)} 筆")
print(f"更新檔案：{path}")
