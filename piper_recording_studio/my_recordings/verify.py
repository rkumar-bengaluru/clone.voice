import csv
from pathlib import Path

import jiwer
import whisper
from whisper.normalizers import EnglishTextNormalizer

model = whisper.load_model("small.en")
normalize = EnglishTextNormalizer()

with Path("raw/prompts.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="|"))

flagged = []
for name, text in rows:
    audio_path = Path("dataset/wav") / name
    result = model.transcribe(str(audio_path), language="en", fp16=False)
    heard = result["text"].strip()

    expected_normalized = normalize(text)
    heard_normalized = normalize(heard)
    error = jiwer.cer(expected_normalized, heard_normalized) if expected_normalized else 1.0

    print(f"{name}: CER={error:.2f}")
    if error > 0.15:
        flagged.append((name, f"{error:.3f}", text, heard))

with Path("flagged.csv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(("file", "cer", "prompt", "heard"))
    writer.writerows(flagged)

print(f"\nFlagged {len(flagged)} of {len(rows)} recordings. Review flagged.csv.")