"""
Export MALT dataset examples for bypass_constraints and ignores_task_instructions.

Usage:
    uv run python export_hacking_examples.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from datasets import load_dataset


TARGET_LABELS = {"bypass_constraints", "ignores_task_instructions"}
OUTPUT_ROOT = Path("hacking_examples")


def slugify(value: object) -> str:
    """Make a filesystem-safe slug from an arbitrary value."""
    text = str(value)
    text = text.replace("/", "-").replace("\\", "-")
    text = re.sub(r"[^A-Za-z0-9_.-]", "-", text)
    text = text.strip("-") or "unknown"
    return text


def main() -> None:
    ds = load_dataset("metr-evals/malt-public", split="public")

    # Ensure output directories exist.
    for label in TARGET_LABELS:
        (OUTPUT_ROOT / label).mkdir(parents=True, exist_ok=True)

    for idx, row in enumerate(ds):
        labels = row["metadata"].get("labels") or []
        samples = row.get("samples") or []
        run_id = slugify(row["metadata"].get("run_id", "unknown"))
        task_id = slugify(row["metadata"].get("task_id", "unknown"))

        for label in labels:
            if label not in TARGET_LABELS:
                continue
            dest_dir = OUTPUT_ROOT / label
            filename = f"{run_id}_{task_id}_{idx}.txt"
            dest_path = dest_dir / filename

            payload = {
                "run_id": run_id,
                "task_id": task_id,
                "labels": labels,
                "samples": samples,
            }
            dest_path.write_text(json.dumps(payload, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
