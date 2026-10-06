"""Run from project root: python src/split.py --user rupak --mode small
Now works with datasets/{user}/{mode}/metadata.csv
"""
import csv
import random
import shutil
import argparse
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def read_rows(path: Path):
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="|"))
    for i, row in enumerate(rows, 1):
        if len(row)!= 2:
            raise ValueError(f"{path.name} row {i}: expected filename|text")
    return rows

def main():
    p = argparse.ArgumentParser(description="Split Piper dataset")
    p.add_argument("--user", default="rupak")
    p.add_argument("--mode", choices=["small", "full"], default="small")
    p.add_argument("--data-root", default="datasets")
    p.add_argument("--eval-count", type=int, default=None, help="override eval count (default 3 for small, 15 for full)")
    args = p.parse_args()

    # NEW STRUCTURE: datasets/rupak/small
    DATASET = ROOT / args.data_root / args.user / args.mode
    MASTER_CSV = DATASET / "raw_all.csv"

    if args.eval_count is not None:
        EVAL_COUNT = args.eval_count
    else:
        EVAL_COUNT = 3 if args.mode == "small" else 15

    EXPECTED_COUNT = 30 if args.mode == "small" else 500

    print(f"Dataset: {DATASET}")
    print(f"Master: {MASTER_CSV}")

    if not MASTER_CSV.is_file():
        raise FileNotFoundError(f"Missing master {MASTER_CSV}. Record first!")

    # wav can be in DATASET/ or DATASET/wav/
    wav_dir = DATASET / "wav" if (DATASET / "wav").is_dir() else DATASET
    print(f"WAV dir: {wav_dir}")

    rows = read_rows(MASTER_CSV)
    by_name = {}
    for name, text in rows:
        if name in by_name:
            raise ValueError(f"Duplicate: {name}")
        if Path(name).name!= name or not name.endswith(".wav"):
            raise ValueError(f"Invalid filename: {name}")
        if not text.strip() or any(c in text for c in "|\r\n"):
            raise ValueError(f"Invalid text for {name}")
        if not (wav_dir / name).is_file():
            raise FileNotFoundError(f"Missing audio: {wav_dir / name}")
        by_name[name] = text

    if len(rows)!= EXPECTED_COUNT:
        print(f"WARNING: Expected {EXPECTED_COUNT} for {args.mode}, found {len(rows)} - continuing anyway")

    val_path, test_path = DATASET / "val.csv", DATASET / "test.csv"

    if val_path.exists()!= test_path.exists():
        raise ValueError("Only one eval CSV exists, restore missing file")

    if val_path.exists():
        val_names = [n for n, _ in read_rows(val_path)]
        test_names = [n for n, _ in read_rows(test_path)]
        for label, names in (("val", val_names), ("test", test_names)):
            if len(names)!= EVAL_COUNT or len(set(names))!= EVAL_COUNT:
                raise ValueError(f"Existing {label} must have {EVAL_COUNT} unique files")
            missing = set(names) - by_name.keys()
            if missing:
                raise ValueError(f"{label} missing: {missing}")
        if set(val_names) & set(test_names):
            raise ValueError("val and test overlap")
        print(f"Preserving existing val/test: {EVAL_COUNT}/{EVAL_COUNT}")
    else:
        if len(by_name) < EVAL_COUNT * 2:
            raise ValueError(f"Need at least {EVAL_COUNT*2} files for split, have {len(by_name)}")
        names = list(by_name)
        random.Random(1234).shuffle(names)
        test_names = names[:EVAL_COUNT]
        val_names = names[EVAL_COUNT:2*EVAL_COUNT]
        print(f"Created new val/test: {EVAL_COUNT}/{EVAL_COUNT}")

    reserved = set(val_names) | set(test_names)
    train = [(name, text) for name, text in rows if name not in reserved]
    random.Random(1234).shuffle(train)

    # Backup existing splits
    splits = {
        "train.csv": train,
        "val.csv": [(name, by_name[name]) for name in val_names],
        "test.csv": [(name, by_name[name]) for name in test_names],
        # Keep metadata.csv as train for Piper compatibility
        "metadata.csv": train,
    }

    existing = [DATASET / fn for fn in splits if (DATASET / fn).exists()]
    if existing:
        backup = DATASET / f"split_backup_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        backup.mkdir()
        for path in existing:
            shutil.copy2(path, backup / path.name)
        print(f"Backed up old CSVs to {backup}")

  

    heldout = DATASET / "heldout"
    heldout.mkdir(exist_ok=True)
    for name in test_names:
        shutil.copy2(wav_dir / name, heldout / name)

    for filename, data in splits.items():
        path = DATASET / filename
        tmp = path.with_suffix(".csv.tmp")
        with tmp.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="|", quoting=csv.QUOTE_NONE).writerows(data)
        tmp.replace(path)

    print(f"DONE: train={len(train)} val={len(val_names)} test={len(test_names)}")
    print(f"Piper train file: {DATASET / 'metadata.csv'}")

## python .\src\split.py --user rupak --mode small
if __name__ == "__main__":
    main()