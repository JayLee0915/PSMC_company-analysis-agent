"""Helpers that keep AI-written analysis in the exact shape the website expects.

- template_instructions(): turns the current analysis into a structure template for the prompt.
- generate_checked(): calls the AI, checks the answer against the current structure, and retries
  (up to 3 times) with feedback when fields are missing. Raises an error if it never matches,
  so a broken answer never replaces a working analysis.
"""
import json
import re
import time
from pathlib import Path


def load_current(*paths):
    for path in paths:
        path = Path(path)
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8")).get("analysis", {})
            except Exception:  # noqa: BLE001
                continue
    return {}


def _skeleton(value):
    if isinstance(value, dict):
        return {k: _skeleton(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_skeleton(value[0])] if value else []
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return 0
    return "..."


def template_instructions(current_analysis):
    if not current_analysis:
        return ""
    template = json.dumps(_skeleton(current_analysis), ensure_ascii=False, indent=2)
    return (
        "\n\nOUTPUT FORMAT (mandatory): return ONE JSON object that has EXACTLY these keys and nesting. "
        "Replace every \"...\" with real content written ONLY from the evidence above. "
        "Lists may contain as many items as the evidence supports (the template shows one example item). "
        "Never omit a key, and write every _en / _zh pair.\n"
        f"{template}\n"
    )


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


def generate_checked(prompt, generate, current_analysis, attempts=4, wait=65):
    last_problems = []
    for attempt in range(1, attempts + 1):
        try:
            raw, used_model = generate(prompt)
        except Exception as error:  # noqa: BLE001  (rate limit, timeout, network)
            last_problems = [f"AI service error: {error}"]
            print(f"[WARN] Attempt {attempt}/{attempts}: {last_problems[0]}")
            if attempt < attempts:
                print(f"[INFO] Waiting {wait}s before trying again...")
                time.sleep(wait)
            continue
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
        try:
            body = json.loads(cleaned)
            last_problems = missing(current_analysis, body) if current_analysis else []
        except json.JSONDecodeError as error:
            body, last_problems = None, [f"the answer was not valid JSON ({error})"]
        if not last_problems:
            print(f"[OK] AI answer matches the expected structure (attempt {attempt}).")
            return body, used_model
        print(f"[WARN] Attempt {attempt}/{attempts}: {len(last_problems)} problem(s): {last_problems[:6]}")
        prompt += (
            "\n\nYour previous answer was rejected. Problems: "
            + "; ".join(last_problems[:12])
            + ". Return the COMPLETE JSON again, including every required key."
        )
        if attempt < attempts:
            time.sleep(wait)
    raise RuntimeError(f"AI answer never matched the expected structure: {last_problems[:12]}")
