"""Safety check before committing AI-written analysis.

Usage: python backend/automation/validate_analysis.py OLD_FILE NEW_FILE

Fails (exit code 1) when the new file is missing fields the website already uses,
so a bad AI answer never replaces a working analysis.
"""
import json
import sys
from pathlib import Path


def missing(old, new, path="analysis"):
    problems = []
    if isinstance(old, dict):
        if not isinstance(new, dict):
            return [f"{path}: expected an object"]
        for key, value in old.items():
            if key not in new:
                problems.append(f"{path}.{key}: missing")
            else:
                problems += missing(value, new[key], f"{path}.{key}")
    elif isinstance(old, list):
        if not isinstance(new, list):
            return [f"{path}: expected a list"]
        if old and not new:
            return [f"{path}: list is empty"]
        if old and new and isinstance(old[0], dict):
            for i, item in enumerate(new):
                problems += missing(old[0], item, f"{path}[{i}]")
    elif isinstance(old, str):
        if not isinstance(new, str):
            problems.append(f"{path}: expected text")
        elif old.strip() and not new.strip():
            problems.append(f"{path}: text is empty")
    return problems


def main():
    old_path, new_path = Path(sys.argv[1]), Path(sys.argv[2])
    old = json.loads(old_path.read_text(encoding="utf-8"))
    new = json.loads(new_path.read_text(encoding="utf-8"))
    problems = missing(old.get("analysis", {}), new.get("analysis", {}))
    if problems:
        print(f"[FAIL] {new_path.name}: {len(problems)} problem(s). The old file is kept.")
        for p in problems[:25]:
            print("  -", p)
        sys.exit(1)
    print(f"[OK] {new_path.name}: structure matches the current file.")


if __name__ == "__main__":
    main()
