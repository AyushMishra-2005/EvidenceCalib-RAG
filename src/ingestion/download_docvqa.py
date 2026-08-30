from datasets import load_dataset
from pathlib import Path

OUTPUT_DIR = Path("data/benchmarks/docvqa")
IMAGE_DIR = OUTPUT_DIR / "images"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)

dataset = load_dataset(
    "pixparse/docvqa-single-page-questions",
    split="train",
    streaming=True
)

MAX_SAMPLES = 2000

for i, example in enumerate(dataset):

    if i >= MAX_SAMPLES:
        break

    image = example["image"]

    image_path = IMAGE_DIR / f"docvqa_{i}.png"

    image.save(image_path)

    print(f"Saved {i + 1}/{MAX_SAMPLES}")

print("DocVQA 2000-image subset downloaded.")