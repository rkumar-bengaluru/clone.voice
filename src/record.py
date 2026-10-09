from pathlib import Path
import csv
import sys
import argparse
import numpy as np
import sounddevice as sd
import soundfile as sf

# --- YOUR FIXES ---
SAMPLE_RATE = 48000
TARGET_PEAK = 0.89 # -1dB for Piper
DEFAULT_GAIN = 4.0 # Boost, increase to 5.0 or 6.0 if still low
INPUT_DEVICE_ID = 9 # Microphone Array (Realtek) WASAPI
OUTPUT_DEVICE_ID = 8
INPUT_DEVICE = 9
OUTPUT_DEVICE = 12

# Project root is one level up from src/
ROOT = Path(__file__).resolve().parent.parent
PROMPTS_FILE = ROOT / "data" / "prompts.txt"

DATASETS = {
    "small": {"size": 30, "desc": "dryrun"},
    "full": {"size": 500, "desc": "full piper dataset"},
}

def normalize_audio(audio: np.ndarray):
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio * (TARGET_PEAK / peak)
    return audio

def record_once(gain: float):
    chunks = []
    def capture(indata, frames, time_info, status):
        if status:
            print(status, file=sys.stderr)
        # live meter
        vol = np.linalg.norm(indata) * 10
        bar = "#" * int(np.clip(vol * 3, 0, 30))
        print(f"\rLevel: {bar:<30} peak={np.max(np.abs(indata)):.3f}", end="")
        chunks.append(indata.copy())

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=INPUT_DEVICE_ID,
        callback=capture
    ):
        input("\nRecording... Press Enter to STOP ")

    print()
    if not chunks:
        return None

    audio = np.concatenate(chunks, axis=0)
    audio = audio * gain # manual boost

    rms = np.sqrt(np.mean(audio**2))
    print(f"Raw RMS: {rms:.4f} - {'TOO QUIET! Move closer' if rms < 0.02 else 'OK'}")

    audio = normalize_audio(audio)
    return audio

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("start_idx", nargs="?", type=int, default=0)
    p.add_argument("--user", default="rupak")
    p.add_argument("--mode", choices=["small", "full"], default="small")
    p.add_argument("--gain", type=float, default=DEFAULT_GAIN, help="microphone boost")
    p.add_argument("--list-devices", action="store_true")
    return p.parse_args()

def main():
    args = parse_args()

    if args.list_devices:
        print(sd.query_devices())
        return

    sd.default.device = (INPUT_DEVICE_ID, OUTPUT_DEVICE_ID)
    print(f"Using device {INPUT_DEVICE_ID}: {sd.query_devices(INPUT_DEVICE_ID)['name']}")
    print(f"Gain: {args.gain}x | Target Peak: {TARGET_PEAK}")

    config = DATASETS[args.mode]
    num_to_record = config["size"]

    out_dir = ROOT / f"datasets/{args.user}/{args.mode}"
    out_dir.mkdir(parents=True, exist_ok=True)

    wav_dir = out_dir / "wav"
    wav_dir.mkdir(parents=True, exist_ok=True)

    if not PROMPTS_FILE.exists():
        print(f"ERROR: Not found {PROMPTS_FILE}")
        sys.exit(1)

    all_prompts = [l.strip() for l in PROMPTS_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]

    # --- RESUME LOGIC ONLY - START ---
    metadata_path = out_dir / "raw_all.csv"
    existing = set()
    last_idx = -1

    if metadata_path.exists():
        with metadata_path.open("r", encoding="utf-8") as f:
            for row in csv.reader(f, delimiter="|"):
                if not row:
                    continue
                existing.add(row[0])
                try:
                    n = int(Path(row[0]).stem.split("_")[1])
                    last_idx = max(last_idx, n)
                except:
                    pass

    # also check wav folder directly
    for wav in wav_dir.glob("utt_*.wav"):
        try:
            n = int(wav.stem.split("_")[1])
            last_idx = max(last_idx, n)
            existing.add(wav.name)
        except:
            pass

    # auto-resume if user didn't give explicit start index
    if args.start_idx == 0 and last_idx >= 0:
        auto_start = last_idx + 1
        if auto_start < num_to_record:
            print(f"Found {len(existing)} existing files, last was utt_{last_idx:05d}.wav")
            print(f"Auto-resuming from {auto_start}")
            args.start_idx = auto_start

    if args.start_idx >= num_to_record:
        print(f"All {num_to_record} already done for {args.mode}!")
        return
    # --- RESUME LOGIC ONLY - END ---

    end_idx = min(args.start_idx + num_to_record, len(all_prompts))
    print(f"Mode: {args.mode} | Out: {out_dir} | Prompts: {args.start_idx} to {end_idx}")

    with metadata_path.open("a", newline="", encoding="utf-8") as meta:
        writer = csv.writer(meta, delimiter="|")
        for offset, text in enumerate(all_prompts[args.start_idx:end_idx]):
            idx = args.start_idx + offset
            if idx >= num_to_record:
                break
            wav_name = f"utt_{idx:05d}.wav"
            if wav_name in existing and (wav_dir / wav_name).exists():
                print(f"Skip {wav_name} - exists")
                continue

            while True:
                print(f"\n[{idx+1}/{num_to_record}] {text}")
                input("Press Enter to START...")
                audio = record_once(args.gain)
                if audio is None:
                    continue

                print(f"Playing back {len(audio)/SAMPLE_RATE:.1f}s...")
                try:
                    sd.play(audio, SAMPLE_RATE, device=OUTPUT_DEVICE_ID)
                    sd.wait()
                except Exception as e:
                    print(f"Playback failed ({e}), file still saved")

                choice = input("Enter=keep, r=retake, q=quit: ").lower().strip()
                if choice == "r":
                    continue

                sf.write(wav_dir / wav_name, audio, SAMPLE_RATE, subtype="PCM_24")
                writer.writerow([wav_name, text])
                meta.flush()
                print(f"Saved {wav_name}")
                if choice == "q":
                    print(f"Stopped at {idx}. Run same command to resume.")
                    sys.exit(0)
                break

if __name__ == "__main__":
    main()