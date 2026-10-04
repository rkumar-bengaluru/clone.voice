"""Run beside raw/ and dataset/: python3 split.py
Keep existing evaluation assignments; create fixed 15/15 splits if absent.
"""
import csv
import random
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "dataset"
EXPECTED_COUNT = 500
EVAL_COUNT = 15


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file, delimiter="|"))
    for number, row in enumerate(rows, 1):
        if len(row) != 2:
            raise ValueError(f"{path.name}, row {number}: expected filename|text")
    return rows


def main():
    rows = read_rows(ROOT / "raw" / "prompts.csv")
    by_name = {}
    for name, text in rows:
        if name in by_name:
            raise ValueError(f"Duplicate transcript row: {name}; resolve before splitting")
        if Path(name).name != name or not name.endswith(".wav"):
            raise ValueError(f"Invalid WAV filename: {name}")
        if not text.strip() or any(char in text for char in "|\r\n"):
            raise ValueError(f"Empty or invalid transcript: {name}")
        if not (DATASET / "wav" / name).is_file():
            raise FileNotFoundError(f"Missing converted audio: {name}; convert it first")
        by_name[name] = text

    if len(rows) != EXPECTED_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_COUNT} unique recordings; found {len(rows)}. "
            "If that count is intentional, edit EXPECTED_COUNT at the top. "
            "Do not delete recordings just to match this number."
        )

    val_path, test_path = DATASET / "val.csv", DATASET / "test.csv"
    if val_path.exists() != test_path.exists():
        raise ValueError("Only one evaluation CSV exists; restore the missing file first")
    if val_path.exists():
        val_names = [name for name, _ in read_rows(val_path)]
        test_names = [name for name, _ in read_rows(test_path)]
        for label, names in (("validation", val_names), ("test", test_names)):
            if len(names) != EVAL_COUNT or len(set(names)) != EVAL_COUNT:
                raise ValueError(f"Existing {label} split must have 15 unique filenames")
            missing = set(names) - by_name.keys()
            if missing:
                raise ValueError(f"Existing {label} recordings missing: {sorted(missing)}")
        if set(val_names) & set(test_names):
            raise ValueError("Existing validation and test splits overlap")
        print("Preserving existing validation and test assignments.")
    else:
        names = list(by_name)
        random.Random(1234).shuffle(names)
        test_names = names[:EVAL_COUNT]
        val_names = names[EVAL_COUNT:2 * EVAL_COUNT]
        print("Created reproducible validation and test assignments.")

    reserved = set(val_names) | set(test_names)
    train = [(name, text) for name, text in rows if name not in reserved]
    random.Random(1234).shuffle(train)
    splits = {
        "metadata.csv": train,
        "val.csv": [(name, by_name[name]) for name in val_names],
        "test.csv": [(name, by_name[name]) for name in test_names],
    }
    existing = [DATASET / filename for filename in splits if (DATASET / filename).exists()]
    if existing:
        backup = DATASET / ("split_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
        backup.mkdir()
        for path in existing:
            shutil.copy2(path, backup / path.name)
        print("Previous CSVs backed up:", backup)

    heldout = DATASET / "heldout"
    heldout.mkdir(exist_ok=True)
    for name in test_names:
        shutil.copy2(DATASET / "wav" / name, heldout / name)
    for filename, data in splits.items():
        path = DATASET / filename
        temporary = path.with_suffix(".csv.tmp")
        with temporary.open("w", encoding="utf-8", newline="") as file:
            csv.writer(file, delimiter="|", quoting=csv.QUOTE_NONE).writerows(data)
        temporary.replace(path)
    print(f"train={len(train)}, validation={len(val_names)}, test={len(test_names)}")
    print("Master recordings and transcripts unchanged.")


if __name__ == "__main__":
    main()
