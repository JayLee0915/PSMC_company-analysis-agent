"""
PESTEL Reviewer V2
Fixes V1 provenance matching:
1) Economic evidence is stored separately in cbc_usd_twd_annual_summary.json.
2) REACH topic wording differs between the seed and generated analysis.
Run from project root:
    python backend/analyzers/pestel_reviewer_v2.py
"""
from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = ROOT / "data" / "processed" / "pestel_evidence_seed.json"
CBC_PATH = ROOT / "data" / "processed" / "cbc_usd_twd_annual_summary.json"
ANALYSIS_PATH = ROOT / "data" / "processed" / "pestel_analysis.json"
REPORT_PATH = ROOT / "data" / "processed" / "pestel_review_report_v2.json"

REACH_ALIASES = {
    "歐盟reach化學物質管理要求",
    "歐盟reach化學物質管理規範",
    "歐盟reach化學物質管理",
    "reach化學物質管理",
}

def load_json(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)

def save_json(path: Path, data: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def norm(value: Any) -> str:
    return "".join(str(value or "").casefold().split()).replace("（", "(").replace("）", ")")

def seed_records(seed: Any) -> list[dict]:
    if isinstance(seed, list):
        return [x for x in seed if isinstance(x, dict)]
    if isinstance(seed, dict):
        for key in ("evidence", "items", "records", "data"):
            if isinstance(seed.get(key), list):
                return [x for x in seed[key] if isinstance(x, dict)]
    raise ValueError("無法辨識 pestel_evidence_seed.json 的 evidence 陣列。")

def first(record: dict, keys: tuple[str, ...]) -> Any:
    for key in keys:
        value = record.get(key)
        if value not in (None, "", [], {}):
            return value
    return None

def seed_ref(record: dict, index: int) -> dict:
    ref = {
        "evidence_id": str(first(record, ("evidence_id", "id", "source_id", "record_id")) or f"seed-{index:03d}"),
        "topic": first(record, ("topic", "evidence_topic", "title", "name")),
    }
    mapping = {
        "source_name": ("source_name", "source", "publisher", "issuer", "organization"),
        "source_url": ("source_url", "url", "link", "official_url"),
        "source_date": ("published_or_updated", "source_date", "published_date", "publication_date", "date", "updated_at"),
        "source_title": ("source_title", "document_title", "title"),
    }
    for out_key, keys in mapping.items():
        value = first(record, keys)
        if value is not None:
            ref[out_key] = value
    if isinstance(record.get("additional_sources"), list):
        ref["additional_sources"] = record["additional_sources"]
    return ref

def collect_strings(obj: Any, keys: set[str]) -> list[Any]:
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.casefold() in keys and v not in (None, "", [], {}):
                found.append(v)
            found.extend(collect_strings(v, keys))
    elif isinstance(obj, list):
        for v in obj:
            found.extend(collect_strings(v, keys))
    return found

def cbc_ref(cbc: Any) -> dict:
    # Copy only metadata actually present in the CBC summary file.
    ref = {
        "evidence_id": "cbc-usd-twd-annual-summary",
        "topic": "中央銀行美元兌新臺幣月平均匯率（2021–2025）",
        "source_name": "中央銀行匯率資料（專案獨立資料檔）",
    }
    url_values = collect_strings(cbc, {"source_url", "url", "api_url", "source"})
    date_values = collect_strings(cbc, {"published_or_updated", "updated_at", "source_date", "date"})
    if url_values:
        ref["source_url"] = url_values[0]
    if date_values:
        ref["source_date"] = str(date_values[0])
    ref["note"] = "此證據引用專案中的 cbc_usd_twd_annual_summary.json；若該檔未附來源URL，請在資料收集階段補入中央銀行原始資料連結。"
    return ref

def refs_for_item(factor: str, item: dict, records: list[dict], cbc: Any | None) -> list[dict]:
    topics = [norm(x) for x in (item.get("evidence_topics") or [])]
    refs = []
    for i, rec in enumerate(records, start=1):
        topic = norm(rec.get("topic"))
        if not topic:
            continue
        match = any(topic == t or topic in t or t in topic for t in topics if t)
        # Explicit semantic alias for REACH topic wording.
        if factor == "Legal" and "reach" in topic and any("reach" in t for t in topics):
            match = True
        if match:
            refs.append(seed_ref(rec, i))

    # The Economic evidence is maintained in a separate official-CBC-derived file,
    # not in the 21-row PESTEL seed. Link both Economic findings to that same dataset.
    if factor == "Economic" and cbc is not None:
        refs.append(cbc_ref(cbc))

    # Stable de-duplication.
    unique, seen = [], set()
    for ref in refs:
        rid = ref["evidence_id"]
        if rid not in seen:
            unique.append(ref)
            seen.add(rid)
    return unique

def main() -> None:
    seed = load_json(SEED_PATH)
    analysis = load_json(ANALYSIS_PATH)
    cbc = load_json(CBC_PATH) if CBC_PATH.exists() else None
    records = seed_records(seed)
    factors = analysis.get("factors")
    if not isinstance(factors, list):
        raise ValueError("pestel_analysis.json 缺少 factors 陣列。")

    linked = unmatched = 0
    unmatched_items = []
    for factor_obj in factors:
        factor = str(factor_obj.get("factor", ""))
        for item in factor_obj.get("items", []):
            refs = refs_for_item(factor, item, records, cbc)
            item["evidence_refs"] = refs
            item["evidence_ids"] = [r["evidence_id"] for r in refs]
            item["source_urls"] = list(dict.fromkeys(r["source_url"] for r in refs if r.get("source_url")))
            item["source_dates"] = list(dict.fromkeys(str(r["source_date"]) for r in refs if r.get("source_date")))
            if refs:
                linked += 1
            else:
                unmatched += 1
                unmatched_items.append({
                    "factor": factor,
                    "title": item.get("title", ""),
                    "evidence_topics": item.get("evidence_topics", []),
                })

    analysis.setdefault("metadata", {})
    analysis["metadata"]["reviewer"] = "PESTEL Reviewer V2 (provenance matching)"
    analysis["metadata"]["reviewed_at"] = datetime.now(timezone.utc).isoformat()
    analysis["metadata"]["provenance_linked_items"] = linked
    analysis["metadata"]["provenance_unmatched_items"] = unmatched

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = ANALYSIS_PATH.with_name(f"pestel_analysis.pre_v2_{stamp}.json")
    shutil.copy2(ANALYSIS_PATH, backup)
    save_json(ANALYSIS_PATH, analysis)

    report = {
        "reviewer": "PESTEL Reviewer V2",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "seed_evidence_count": len(records),
        "cbc_summary_loaded": cbc is not None,
        "total_items": sum(len(x.get("items", [])) for x in factors),
        "provenance_linked_items": linked,
        "provenance_unmatched_items": unmatched,
        "unmatched_items": unmatched_items,
        "fixes": [
            "Economic items now link to the separate CBC annual summary file.",
            "REACH topic aliases now match the original seed topic."
        ],
        "warnings": [
            "CBC URL/date are copied only if present in cbc_usd_twd_annual_summary.json; no URL is fabricated.",
            "Check that the CBC summary file itself retains its original Central Bank source URL and collection date."
        ],
        "backup_file": str(backup.relative_to(ROOT)),
        "output_file": str(ANALYSIS_PATH.relative_to(ROOT)),
    }
    save_json(REPORT_PATH, report)

    print("PESTEL Reviewer V2 完成")
    print(f"原始證據：{len(records)} 筆")
    print(f"CBC 匯率摘要：{'已載入' if cbc is not None else '未找到'}")
    print(f"分析項目：{report['total_items']}")
    print(f"成功連結：{linked}")
    print(f"未配對：{unmatched}")
    for row in unmatched_items:
        print(f"- {row['factor']} | {row['title']} | {row['evidence_topics']}")
    print(f"備份：{backup.relative_to(ROOT)}")
    print(f"輸出：{ANALYSIS_PATH.relative_to(ROOT)}")
    print(f"報告：{REPORT_PATH.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
