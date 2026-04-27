"""
Build EasyR1-style train/test JSON from question_analyses/*_analysis.json.

Output (per split):
  problem.json  — list of objects: question, organization, conditions, key_rationale
  answer.json   — list of strings: position label (same order as problem.json)

Split: 90% train / 10% test, shuffled with fixed seed for reproducibility.
"""

from __future__ import annotations

import json
import random
import re
from pathlib import Path


def _bullets_to_text(items: list | None) -> str:
    if not items:
        return "NONE"
    parts: list[str] = []
    for x in items:
        if isinstance(x, str) and x.strip():
            parts.append(x.strip())
        elif x is not None:
            parts.append(str(x).strip())
    return "\n".join(parts) if parts else "NONE"


def load_records(analyses_dir: Path) -> list[dict]:
    records: list[dict] = []
    pattern = re.compile(r"q(\d+)_analysis\.json$")
    paths = sorted(
        analyses_dir.glob("q*_analysis.json"),
        key=lambda p: int(pattern.search(p.name).group(1)),
    )
    for path in paths:
        m = pattern.search(path.name)
        if not m:
            continue
        qnum = m.group(1)
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        qmeta = data["question"]
        qtext = qmeta["question"].strip()
        question_field = f"[Question {qnum}] {qtext}"
        for row in data["classifications"]:
            records.append(
                {
                    "problem": {
                        "question": question_field,
                        "organization": row["org_name"],
                        "conditions": _bullets_to_text(row.get("conditions")),
                        "key_rationale": _bullets_to_text(row.get("key_rationale")),
                    },
                    "position": row["position"],
                }
            )
    return records


def main() -> None:
    root = Path(__file__).resolve().parent
    analyses = root / "question_analyses"
    train_dir = root / "train_set"
    test_dir = root / "test_set"
    train_dir.mkdir(parents=True, exist_ok=True)
    test_dir.mkdir(parents=True, exist_ok=True)

    records = load_records(analyses)
    rng = random.Random(42)
    rng.shuffle(records)

    n = len(records)
    n_test = max(1, int(round(n * 0.1)))
    test_recs = records[:n_test]
    train_recs = records[n_test:]

    def write_split(out_dir: Path, subset: list[dict]) -> None:
        problems = [r["problem"] for r in subset]
        answers = [r["position"] for r in subset]
        (out_dir / "problem.json").write_text(
            json.dumps(problems, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (out_dir / "answer.json").write_text(
            json.dumps(answers, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    write_split(train_dir, train_recs)
    write_split(test_dir, test_recs)

    print(f"Total records: {n}")
    print(f"train_set: {len(train_recs)} -> {train_dir}")
    print(f"test_set:  {len(test_recs)} -> {test_dir}")


if __name__ == "__main__":
    main()
