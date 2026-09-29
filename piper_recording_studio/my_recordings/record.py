from pathlib import Path
import csv
import sys

import sounddevice as sd
import soundfile as sf

SAMPLE_RATE = 48000
OUT = Path("raw")
OUT.mkdir(exist_ok=True)

prompts = [
    line.strip()
    for line in Path("prompts.txt").read_text(encoding="utf-8").splitlines()
    if line.strip()
]

start = int(sys.argv[1]) if len(sys.argv) > 1 else 0

with (OUT / "prompts.csv").open("a", newline="", encoding="utf-8") as meta:
    writer = csv.writer(meta, delimiter="|")

    for i in range(start, len(prompts)):
        text = prompts[i]
        name = f"utt_{i:05d}.wav"

        while True:
            print(f"\n[{i + 1}/{len(prompts)}] {text}")
            input("Press Enter to START recording...")

            chunks = []

            def capture(indata, frames, time_info, status):
                if status:
                    print(status, file=sys.stderr)
                chunks.append(indata.copy())

            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="float32",
                callback=capture,
            ):
                input("Recording. Press Enter to STOP...")

            import numpy as np

            if not chunks:
                print("No audio captured. Please retake.")
                continue

            audio = np.concatenate(chunks, axis=0)
            sf.write(OUT / name, audio, SAMPLE_RATE, subtype="PCM_24")

            choice = input("Enter=keep, r=retake, q=quit: ").strip().lower()
            if choice == "r":
                continue

            writer.writerow([name, text])
            meta.flush()
            print(f"Saved raw/{name}")

            if choice == "q":
                sys.exit(0)
            break