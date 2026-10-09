import csv
import argparse
from pathlib import Path

import jiwer
import whisper
from whisper.normalizers import EnglishTextNormalizer

ROOT = Path(__file__).resolve().parent.parent

def find_master_rows(dataset_dir: Path):
    """Find all recordings to validate."""
    # Prefer raw_all.csv (full master saved by split.py)
    # else combine train+val+test, else fallback to metadata.csv
    raw_all = dataset_dir / "raw_all.csv"
    if raw_all.exists():
        print(f"Using master: {raw_all}")
        with raw_all.open(encoding="utf-8", newline="") as f:
            return list(csv.reader(f, delimiter="|"))

    train = dataset_dir / "train.csv"
    val = dataset_dir / "val.csv"
    test = dataset_dir / "test.csv"
    metadata = dataset_dir / "metadata.csv"

    if train.exists():
        rows = []
        for p in [train, val, test]:
            if p.exists():
                with p.open(encoding="utf-8", newline="") as f:
                    rows.extend(list(csv.reader(f, delimiter="|")))
        print(f"Using combined train+val+test: {len(rows)} rows")
        return rows

    print(f"Using: {metadata}")
    with metadata.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter="|"))

def main():
    p = argparse.ArgumentParser(description="Validate recordings with Whisper")
    p.add_argument("--user", default="rupak")
    p.add_argument("--mode", choices=["small", "full"], default="small")
    p.add_argument("--data-root", default="datasets")
    p.add_argument("--model", default="small.en", help="whisper model: tiny.en, base.en, small.en, medium.en")
    p.add_argument("--threshold", type=float, default=0.15, help="CER threshold to flag")
    p.add_argument("--language", default="en")
    args = p.parse_args()

    DATASET = ROOT / args.data_root / args.user / args.mode
    wav_dir = DATASET / "wav" if (DATASET / "wav").is_dir() else DATASET

    if not DATASET.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET}")

    print(f"Loading Whisper {args.model}...")
    model = whisper.load_model(args.model)
    normalize = EnglishTextNormalizer()

    rows = find_master_rows(DATASET)
    print(f"WAV dir: {wav_dir}")
    print(f"Validating {len(rows)} files...\n")

    flagged = []
    for name, text in rows:
        audio_path = wav_dir / name
        if not audio_path.is_file():
            print(f"SKIP {name} - missing wav")
            flagged.append((name, "MISSING", text, ""))
            continue

        result = model.transcribe(str(audio_path), language=args.language, fp16=False)
        heard = result["text"].strip()

        expected_norm = normalize(text)
        heard_norm = normalize(heard)
        error = jiwer.cer(expected_norm, heard_norm) if expected_norm else 1.0

        print(f"{name}: CER={error:.2f} | exp: {text[:60]}")
        if error > args.threshold:
            flagged.append((name, f"{error:.3f}", text, heard))

    flagged_path = DATASET / "flagged.csv"
    with flagged_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("file", "cer", "prompt", "heard"))
        writer.writerows(flagged)

    print(f"\nFlagged {len(flagged)} of {len(rows)} recordings (CER > {args.threshold})")
    print(f"Review: {flagged_path}")

##
# python .\src\verify.py --user rupak --mode full
if __name__ == "__main__":
    main()