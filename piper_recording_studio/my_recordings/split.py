import csv
import random
import shutil
from pathlib import Path

dataset = Path("dataset")
(dataset / "heldout").mkdir(parents=True, exist_ok=True)

with Path("raw/prompts.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.reader(f, delimiter="|"))

if len(rows) != 30:
    raise SystemExit(f"Expected 30 transcript rows; found {len(rows)}")

names = [row[0] for row in rows]
if len(set(names)) != len(names):
    raise SystemExit("Duplicate filenames in raw/prompts.csv; resolve them first")

for name, text in rows:
    if not text.strip() or not (dataset / "wav" / name).is_file():
        raise SystemExit(f"Missing audio or transcript: {name}")

random.Random(1234).shuffle(rows)
train, val, test = rows[:24], rows[24:27], rows[27:30]

for filename, split in (
    ("metadata.csv", train),
    ("val.csv", val),
    ("test.csv", test),
):
    with (dataset / filename).open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter="|", quoting=csv.QUOTE_NONE,
                   escapechar="\\").writerows(split)

for name, _ in test:
    shutil.copy2(dataset / "wav" / name, dataset / "heldout" / name)

print(f"train={len(train)}, validation={len(val)}, test={len(test)}")
print("Held-out files:", ", ".join(name for name, _ in test))