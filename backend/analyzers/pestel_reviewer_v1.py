"""
PESTEL Reviewer V1
- Reviews deterministic known issues in pestel_analysis.json.
- Enriches AI findings with provenance copied from pestel_evidence_seed.json.
- Creates a timestamped backup before replacing the analysis file.
- Does NOT invent source URLs or claim legal applicability to MSI.
Run from project root:
    python backend/analyzers/pestel_reviewer_v1.py
"""
from __future__ import annotations

import copy
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = ROOT / "data" / "processed" / "pestel_evidence_seed.json"
ANALYSIS_PATH = ROOT / "data" / "processed" / "pestel_analysis.json"
REPORT_PATH = ROOT / "data" / "processed" / "pestel_review_report.json"

FACTOR_ZH = {
    "Political": "政治", "Economic": "經濟", "Social": "社會",
    "Technological": "科技", "Environmental": "環境", "Legal": "法律",
}

def load_json(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)

def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def as_records(seed: Any) -> list[dict]:
    if isinstance(seed, list):
        return [x for x in seed if isinstance(x, dict)]
    if isinstance(seed, dict):
        for key in ("evidence", "items", "records", "data"):
            value = seed.get(key)
            if isinstance(value, list):
                return [x for x in value if isinstance(x, dict)]
    raise ValueError("無法辨識 pestel_evidence_seed.json 結構：預期為 evidence/items/records/data 陣列。")

def first_value(record: dict, keys: tuple[str, ...]) -> Any:
    for key in keys:
        value = record.get(key)
        if value not in (None, "", [], {}):
            return value
    return None

def norm(value: Any) -> str:
    return re.sub(r"\s+", "", str(value or "")).casefold()

def evidence_topic(record: dict) -> str:
    return str(first_value(record, ("topic", "evidence_topic", "title", "name", "subject")) or "")

def evidence_factor(record: dict) -> str:
    return str(first_value(record, ("factor", "pestel_factor", "category")) or "")

def evidence_id(record: dict, index: int) -> str:
    value = first_value(record, ("evidence_id", "id", "source_id", "record_id", "uid"))
    return str(value) if value is not None else f"seed-{index:03d}"

def provenance(record: dict, index: int) -> dict:
    # Preserve source metadata exactly as stored in the seed. Never synthesize URLs.
    result = {"evidence_id": evidence_id(record, index)}
    for target, keys in {
        "source_name": ("source_name", "source", "publisher", "issuer", "organization"),
        "source_url": ("source_url", "url", "link", "official_url"),
        "source_date": ("source_date", "published_date", "publication_date", "date", "updated_at"),
        "source_title": ("source_title", "document_title", "title"),
    }.items():
        value = first_value(record, keys)
        if value is not None:
            result[target] = value
    return result

def get_factor(factors: list[dict], name: str) -> dict | None:
    return next((x for x in factors if x.get("factor") == name), None)

def match_seed_records(item: dict, records: list[dict]) -> list[dict]:
    topics = item.get("evidence_topics") or []
    matched = []
    for i, record in enumerate(records, start=1):
        topic = evidence_topic(record)
        if not topic:
            continue
        if any(norm(topic) == norm(t) or norm(topic) in norm(t) or norm(t) in norm(topic) for t in topics):
            matched.append(provenance(record, i))
    # Stable de-duplication by evidence_id.
    out, seen = [], set()
    for row in matched:
        if row["evidence_id"] not in seen:
            out.append(row)
            seen.add(row["evidence_id"])
    return out

def set_provenance(factors: list[dict], records: list[dict]) -> tuple[int, int]:
    linked_items = 0
    unmatched_items = 0
    for factor in factors:
        for item in factor.get("items", []):
            refs = match_seed_records(item, records)
            item["evidence_refs"] = refs
            item["evidence_ids"] = [x["evidence_id"] for x in refs]
            item["source_urls"] = list(dict.fromkeys(x["source_url"] for x in refs if x.get("source_url")))
            item["source_dates"] = list(dict.fromkeys(str(x["source_date"]) for x in refs if x.get("source_date")))
            if refs:
                linked_items += 1
            else:
                unmatched_items += 1
    return linked_items, unmatched_items

def fix_economic(economic: dict) -> list[str]:
    changes = []
    economic["executive_summary"] = (
        "2021至2024年新臺幣兌美元年平均匯率逐年上升，代表新臺幣相對美元走弱；"
        "2025年年平均匯率降至31.1916，較2024年下降2.86%，代表新臺幣轉為升值。"
        "匯率變動可能同時影響美元計價零組件成本與海外收入折算，但微星的淨影響仍取決於"
        "外幣曝險、避險安排及收入與成本結構，現有資料不足以量化。"
    )
    changes.append("修正經濟面摘要：明確指出2025年新臺幣升值，不再描述為匯率持續走高。")
    for item in economic.get("items", []):
        title = str(item.get("title", ""))
        if "2025" in title and ("匯率回升" in title or "匯率" in title):
            item["title"] = "2025年新臺幣升值對成本與收入的雙向效應"
            item["impact"] = "Unclear"
            item["source_facts"] = [
                "2025年年平均匯率為31.1916 TWD/USD，較2024年的32.1110下降約2.86%；"
                "以TWD/USD報價而言，代表新臺幣相對美元升值。"
            ]
            item["uncertainty"] = (
                "匯率年平均變動本身不能證明微星實際匯兌損益或毛利變化；"
                "仍缺乏公司外幣曝險、避險部位、收入與成本幣別結構。"
            )
            changes.append("修正2025匯率項目標題、事實敘述及不確定性。")
    assessment = economic.get("overall_assessment", {})
    assessment["opportunities"] = [
        "新臺幣升值可能降低部分美元計價進口零組件的台幣成本；實際效益仍取決於採購幣別與避險安排。"
    ]
    assessment["threats"] = [
        "新臺幣升值可能降低海外收入折算為新臺幣的金額；實際影響取決於營收幣別與避險安排。"
    ]
    assessment["neutral_or_unclear"] = [
        "2025年匯率變動對微星的淨影響尚無法由年平均匯率單獨判定。"
    ]
    economic["overall_assessment"] = assessment
    return changes

def fix_environmental(environmental: dict) -> list[str]:
    changes = []
    environmental["executive_summary"] = (
        "微星公開資料顯示，範疇1+2排放量相較2022年基準有明顯下降，"
        "但目前提供的數據不足以證明2023至2025年每年均持續下降，且不同年度揭露邊界須一致比較。"
        "2025年再生能源用電量增加，但占總用電比例為81.52%，低於2024年的83.2%；"
        "因此應同時觀察用電總量、再生能源用電量與占比。"
    )
    changes.append("修正環境面摘要：避免宣稱排放逐年下降，並如實指出再生能源占比下降。")
    for item in environmental.get("items", []):
        title = str(item.get("title", ""))
        if "再生能源" in title:
            item["title"] = "再生能源用電量增加，但2025年占比略降"
            item["source_facts"] = [
                "2025年總用電量84,686.42 MWh，再生能源用電量68,044.2 MWh，占比81.52%。",
                "2024年再生能源占比為83.2%，2023年為24.9%；2025年占比低於2024年，但仍高於2023年。"
            ]
            item["msi_implication"] = (
                "再生能源用電量與占比仍處高位，有助於能源轉型；"
                "但2025年占比較2024年下降，顯示總用電量成長可能快於再生能源用電量成長。"
            )
            item["uncertainty"] = (
                "未提供各年度完整用電結構與未來採購計畫，不能僅憑占比變化判斷減碳績效或碳成本。"
            )
            changes.append("修正再生能源項目：區分用電量增加與占比下降。")
    assessment = environmental.get("overall_assessment", {})
    assessment["opportunities"] = [
        "2025年再生能源用電量達68,044.2 MWh、占總用電量81.52%，顯示公司已使用相當比例再生能源。",
        "公司揭露的範疇1+2排放量較2022年基準下降；比較不同年度時須確認組織邊界一致。"
    ]
    assessment["neutral_or_unclear"] = list(assessment.get("neutral_or_unclear", []))
    assessment["neutral_or_unclear"].append(
        "2025年再生能源占比81.52%，低於2024年的83.2%；仍需結合總用電量及再生能源絕對用電量判讀。"
    )
    environmental["overall_assessment"] = assessment
    return changes

def add_reach_item(legal: dict) -> list[str]:
    changes = []
    items = legal.setdefault("items", [])
    if any("REACH" in str(x.get("title", "")).upper() for x in items):
        return changes
    items.append({
        "title": "歐盟REACH化學物質管理與供應鏈資訊義務",
        "impact": "Threat",
        "impact_level": "Medium",
        "likelihood": "Medium",
        "time_horizon": "Ongoing",
        "evidence_topics": ["歐盟REACH化學物質管理規範"],
        "source_facts": [
            "歐盟REACH Regulation (EC) No 1907/2006建立化學物質註冊、評估、授權及限制制度；"
            "對符合條件的高度關注物質（SVHC）及物品，可能產生供應鏈資訊傳遞等義務。"
        ],
        "msi_implication": (
            "微星電子產品及其供應鏈使用的材料、零組件可能涉及REACH要求；"
            "實際義務取決於產品投放市場方式、物質含量、角色及適用條文。"
        ),
        "strategic_response": (
            "要求供應商提供材料成分與SVHC聲明，建立物質清單及更新流程，"
            "並依產品與市場適用要求保存合規文件。"
        ),
        "uncertainty": (
            "目前未取得微星各產品的完整物質組成、SVHC濃度及供應鏈聲明，"
            "因此不能據此判定特定產品違規或已完全合規。"
        ),
        "evidence_strength": "Moderate",
        "confidence": 0.55,
        "reviewer_note": "REACH法規事實摘要為通用法規描述；須以seed中的原始證據來源補齊可追溯連結。",
    })
    legal["evidence_count"] = len(items)
    legal["executive_summary"] = (
        "微星需留意台灣戰略性高科技貨品出口許可、碳費適用門檻，以及歐盟RoHS、WEEE與REACH等"
        "產品環境及化學物質規範。這些規範可能帶來產品測試、供應鏈資料管理、回收責任與出口合規成本；"
        "但是否適用於特定產品及微星的實際合規狀況，仍須依產品、銷售地區、供應鏈角色與法定門檻確認。"
    )
    changes.append("補入原始證據集中已有的REACH主題，並明確標示適用性待產品層級確認。")
    return changes

def main() -> None:
    seed = load_json(SEED_PATH)
    analysis = load_json(ANALYSIS_PATH)
    records = as_records(seed)
    factors = analysis.get("factors")
    if not isinstance(factors, list):
        raise ValueError("pestel_analysis.json 缺少 factors 陣列。")

    changes: list[str] = []
    economic = get_factor(factors, "Economic")
    environmental = get_factor(factors, "Environmental")
    legal = get_factor(factors, "Legal")
    if economic:
        changes.extend(fix_economic(economic))
    if environmental:
        changes.extend(fix_environmental(environmental))
    if legal:
        changes.extend(add_reach_item(legal))

    linked, unmatched = set_provenance(factors, records)

    # Add a compact, machine-readable review summary to the output.
    analysis.setdefault("metadata", {})
    analysis["metadata"]["reviewer"] = "PESTEL Reviewer V1 (deterministic)"
    analysis["metadata"]["reviewed_at"] = datetime.now(timezone.utc).isoformat()
    analysis["metadata"]["provenance_linked_items"] = linked
    analysis["metadata"]["provenance_unmatched_items"] = unmatched

    # Back up the original before replacing it.
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = ANALYSIS_PATH.with_name(f"pestel_analysis.backup_{stamp}.json")
    shutil.copy2(ANALYSIS_PATH, backup)
    save_json(ANALYSIS_PATH, analysis)

    report = {
        "reviewer": "PESTEL Reviewer V1",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "input_evidence_count": len(records),
        "factor_count": len(factors),
        "total_items": sum(len(x.get("items", [])) for x in factors),
        "provenance_linked_items": linked,
        "provenance_unmatched_items": unmatched,
        "changes": changes,
        "warnings": [
            "本工具只複製seed中實際存在的來源欄位；若seed沒有URL或日期，輸出不會自行補造。",
            "REACH項目的法規摘要為通用描述；請核對seed內REACH證據與來源連結。",
            "本Reviewer不是法律意見，也不代表已確認微星產品實際適用或違反相關法規。",
            "未配對到證據的項目仍保留原分析，但會以空的evidence_refs標示，需人工補查。"
        ],
        "backup_file": str(backup.relative_to(ROOT)),
        "output_file": str(ANALYSIS_PATH.relative_to(ROOT)),
    }
    save_json(REPORT_PATH, report)

    print("PESTEL Reviewer V1 完成")
    print(f"證據筆數：{len(records)}")
    print(f"分析面向：{len(factors)}")
    print(f"分析項目：{report['total_items']}")
    print(f"已連結證據的項目：{linked}")
    print(f"未配對證據的項目：{unmatched}")
    print(f"修改事項：{len(changes)}")
    for change in changes:
        print(f"- {change}")
    print(f"備份：{backup.relative_to(ROOT)}")
    print(f"輸出：{ANALYSIS_PATH.relative_to(ROOT)}")
    print(f"檢查報告：{REPORT_PATH.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
