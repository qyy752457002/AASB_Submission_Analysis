"""
Upload train_set / test_set to Hugging Face Hub as a Dataset.

Prerequisites:
  pip install datasets huggingface_hub

Authentication (pick one):
  - huggingface-cli login
  - export HF_TOKEN=hf_...   (or HUGGING_FACE_HUB_TOKEN)

Default repo: qyy752457002/AASB_Climate_Dataset

Example:
  python upload_to_huggingface.py
  python upload_to_huggingface.py --repo-id qyy752457002/AASB_Climate_Dataset --private
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


def load_split(root: Path, split_name: str) -> dict[str, list]:
    base = root / split_name
    prob_path = base / "problem.json"
    ans_path = base / "answer.json"
    if not prob_path.is_file() or not ans_path.is_file():
        raise FileNotFoundError(
            f"Missing {prob_path.name} or {ans_path.name} under {base}. "
            "Run: node build_easyr1_dataset.mjs"
        )
    problems: list[dict] = json.loads(prob_path.read_text(encoding="utf-8"))
    answers: list[str] = json.loads(ans_path.read_text(encoding="utf-8"))
    if len(problems) != len(answers):
        raise ValueError(
            f"{split_name}: problem.json ({len(problems)}) and answer.json ({len(answers)}) length mismatch."
        )
    # One JSON blob per row (matches EasyR1 / aasb.jinja `content` injection).
    problem_strings = [
        json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in problems
    ]
    return {"problem": problem_strings, "answer": answers}


def main() -> int:
    parser = argparse.ArgumentParser(description="Push AASB Climate train/test JSON to Hugging Face.")
    parser.add_argument(
        "--repo-id",
        default="qyy752457002/AASB_Climate_Dataset",
        help="Hub dataset repo id (namespace/name).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Folder containing train_set/ and test_set/.",
    )
    parser.add_argument(
        "--private",
        action="store_true",
        help="If set, create/use a private dataset repo.",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="HF API token. Defaults to HF_TOKEN or HUGGING_FACE_HUB_TOKEN env.",
    )
    args = parser.parse_args()

    try:
        from datasets import Dataset, DatasetDict
    except ImportError:
        print("Missing dependency. Install with: pip install datasets huggingface_hub", file=sys.stderr)
        return 1

    root: Path = args.root
    token = args.token or os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")

    train_dict = load_split(root, "train_set")
    test_dict = load_split(root, "test_set")

    ds = DatasetDict(
        {
            "train": Dataset.from_dict(train_dict),
            "test": Dataset.from_dict(test_dict),
        }
    )

    print(f"Pushing to https://huggingface.co/datasets/{args.repo_id}")
    print(f"  train: {ds['train'].num_rows} rows")
    print(f"  test:  {ds['test'].num_rows} rows")

    ds.push_to_hub(
        args.repo_id,
        private=args.private,
        token=token,
    )
    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
