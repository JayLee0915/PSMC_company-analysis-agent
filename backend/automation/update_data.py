"""Refresh TWSE revenue, news and jobs data, and keep a monthly revenue history."""
import json, runpy, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "backend" / "collectors"), str(ROOT / "backend" / "processors")]
PROCESSED = ROOT / "data" / "processed"
PUBLIC = ROOT / "frontend" / "public" / "data"

def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

def write(name, data):
    for folder in (PROCESSED, PUBLIC):
        (folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def previous_month(period):
    y, m = map(int, period.split("-"))
    return f"{y - (m == 1)}-{(m - 2) % 12 + 1:02d}"

def update_history(latest):
    history = {(r["company_code"], r["period"]): r["revenue"] for r in read(PROCESSED / "monthly_revenue_history.json")}
    for r in latest:
        code, period = r["company_code"], r["period"]
        year, month = period.split("-")
        # Each TWSE record also reports last month and the same month last year.
        history[code, f"{int(year) - 1}-{month}"] = r["same_month_last_year_revenue"]
        history[code, previous_month(period)] = r["previous_month_revenue"]
        history[code, period] = r["monthly_revenue"]
    write("monthly_revenue_history.json",
          [{"company_code": c, "period": p, "revenue": v} for (c, p), v in sorted(history.items())])

def revenue():
    import twse_collector as twse, revenue_processor
    records = twse.filter_companies(twse.fetch_twse_data())
    if len(records) != 3:
        raise ValueError(f"Expected 3 companies, got {len(records)}")
    twse.save_raw_data(records)
    revenue_processor.process_revenue_data()
    latest = read(PROCESSED / "monthly_revenue.json")
    write("monthly_revenue.json", latest)
    update_history(latest)

if __name__ == "__main__":
    if "--history-only" in sys.argv:
        update_history(read(PROCESSED / "monthly_revenue.json"))
        sys.exit()
    failed = []
    steps = {"revenue": revenue}
    for name in ("company_news", "job_openings"):
        script = ROOT / "backend" / "collectors" / f"{name}_collector.py"
        steps[name] = lambda s=script: runpy.run_path(str(s), run_name="__main__")
    for name, step in steps.items():
        try:
            step()
        except Exception as error:
            print(f"::error::{name} failed: {error}")
            failed.append(name)
    sys.exit(1 if failed else 0)
