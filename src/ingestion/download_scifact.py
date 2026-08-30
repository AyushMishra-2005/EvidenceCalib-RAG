import json
import tarfile
import urllib.request
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "benchmarks" / "scifact"
DOWNLOAD_DIR = PROJECT_ROOT / "data" / "benchmarks" / "_downloads"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


URL = "https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz"

ARCHIVE_PATH = DOWNLOAD_DIR / "scifact.tar.gz"


def download_dataset():
    if ARCHIVE_PATH.exists():
        print("SciFact archive already downloaded.")
        return

    print("Downloading SciFact...")

    urllib.request.urlretrieve(
        URL,
        ARCHIVE_PATH
    )

    print(f"Downloaded -> {ARCHIVE_PATH}")


def extract_dataset():
    extract_dir = DOWNLOAD_DIR / "scifact"

    if extract_dir.exists():
        print("SciFact already extracted.")
        return extract_dir

    print("Extracting SciFact...")

    extract_dir.mkdir(parents=True, exist_ok=True)

    with tarfile.open(ARCHIVE_PATH, "r:gz") as tar:
        tar.extractall(extract_dir)

    print(f"Extracted -> {extract_dir}")

    return extract_dir


def find_file(root, filename):
    matches = list(root.rglob(filename))

    if not matches:
        raise FileNotFoundError(
            f"Could not find {filename} inside {root}"
        )

    return matches[0]


def convert_to_jsonl(source_file, output_file):
    records = []

    with open(source_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line:
                records.append(json.loads(line))

    with open(output_file, "w", encoding="utf-8") as f:
        for record in records:
            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                )
                + "\n"
            )

    print(f"Saved {len(records)} records -> {output_file}")


def main():
    download_dataset()

    extracted_dir = extract_dataset()

    # Find original SciFact files
    train_file = find_file(
        extracted_dir,
        "claims_train.jsonl"
    )

    dev_file = find_file(
        extracted_dir,
        "claims_dev.jsonl"
    )

    test_file = find_file(
        extracted_dir,
        "claims_test.jsonl"
    )

    corpus_file = find_file(
        extracted_dir,
        "corpus.jsonl"
    )

    # Convert/copy into project structure
    convert_to_jsonl(
        train_file,
        OUTPUT_DIR / "claims_train.jsonl"
    )

    convert_to_jsonl(
        dev_file,
        OUTPUT_DIR / "claims_dev.jsonl"
    )

    convert_to_jsonl(
        test_file,
        OUTPUT_DIR / "claims_test.jsonl"
    )

    convert_to_jsonl(
        corpus_file,
        OUTPUT_DIR / "corpus.jsonl"
    )

    print("\nSciFact download complete!")


if __name__ == "__main__":
    main()