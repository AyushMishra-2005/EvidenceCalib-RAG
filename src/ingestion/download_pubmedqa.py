from datasets import load_dataset
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "benchmarks" / "pubmedqa"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

dataset = load_dataset(
    "qiaojin/PubMedQA",
    "pqa_labeled"
)

for split, data in dataset.items():

    output_file = OUTPUT_DIR / f"{split}.jsonl"

    data.to_json(
        str(output_file),
        orient="records",
        lines=True
    )

    print(f"Saved {len(data)} records -> {output_file}")