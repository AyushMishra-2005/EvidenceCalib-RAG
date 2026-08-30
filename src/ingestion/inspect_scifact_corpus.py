import json

FILE = "data/benchmarks/scifact/corpus.jsonl"

with open(FILE, "r", encoding="utf-8") as f:

    for i in range(3):

        line = f.readline()

        if not line:
            break

        document = json.loads(line)

        print("Document:")
        print(document)