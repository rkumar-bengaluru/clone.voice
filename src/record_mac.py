"""Record a Piper training dataset with a Mac's built-in microphone.

Same output as record.py, so split.py and verify.py keep working:
    datasets/<user>/<mode>/wav/utt_XXXXX.wav   48 kHz, 24-bit, mono
    datasets/<user>/<mode>/raw_all.csv         wav|text
plus qc.csv with the quality metrics of every saved take.

Differences from record.py:
  - hands-free stop on trailing silence, and the key click at the start is discarded
  - each take is trimmed to the speech, high-passed, and set to a consistent loudness
  - each take is checked for clipping, level, noise (SNR), speaking rate and UTMOS
  - a room check before recording, and the system default input instead of fixed device ids

UTMOS scoring is optional and needs `pip install torch torchaudio` (first run downloads ~400 MB).

Usage:
    python src/record_mac.py --mode small          # 30 prompts, dry run
    python src/record_mac.py --mode full           # 500 prompts, resumes automatically
    python src/record_mac.py --list-devices
"""
import argparse
import csv
import queue
import select
import sys
import termios
import threading
import time
import tty
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

SAMPLE_RATE = 48000
BLOCK = 1024                 # ~21 ms per audio callback
FRAME_S = 0.01               # analysis frame for levels and speech detection
LEAD_IN_S = 0.3              # discarded at the start: the Enter key click
SILENCE_STOP_S = 1.0         # trailing silence that ends a take
MIN_SPEECH_S = 0.3           # speech needed before silence can end a take
MAX_TAKE_S = 30.0
PAD_HEAD_S = 0.2             # silence kept before / after the speech
PAD_TAIL_S = 0.3
HIGHPASS_HZ = 70             # removes desk/fan rumble, keeps the voice
TARGET_RMS_DBFS = -20.0      # speech loudness of every saved clip
PEAK_CEILING_DBFS = -1.0

# Quality thresholds (raw input)
CLIP_LEVEL = 0.99
MIN_SPEECH_DBFS = -38.0
MIN_SNR_DB = 30.0
MIN_UTMOS = 3.0
CHARS_PER_S = (8.0, 25.0)    # outside this the take was probably cut off or has a long pause
DIGITAL_SILENCE_DBFS = -110  # a real room never gets this quiet: the input is being gated
MAX_GATED_SHARE = 0.02

ROOT = Path(__file__).resolve().parent.parent
PROMPTS_FILE = ROOT / "data" / "prompts.txt"
DATASETS = {"small": 30, "full": 500}
ROOM_CHECK_TEXT = "The quick brown fox jumps over the lazy dog near the riverbank."
QC_FIELDS = ["file", "utmos", "snr_db", "speech_dbfs", "peak_dbfs", "seconds", "chars_per_s", "issues"]


# ------------------------------------------------------------------ audio math

def dbfs(value):
    return 20 * np.log10(max(float(value), 1e-10))


def frame_db(audio, sr):
    """RMS level in dBFS of consecutive FRAME_S frames."""
    n = max(1, int(sr * FRAME_S))
    frames = audio[: len(audio) // n * n].reshape(-1, n)
    if len(frames) == 0:
        return np.array([])
    rms = np.sqrt(np.mean(frames.astype(np.float64) ** 2, axis=1))
    return 20 * np.log10(np.maximum(rms, 1e-10))


def noise_floor_db(audio, sr):
    """Level of the quietest stretches (20th percentile of frame levels), ignoring digital silence."""
    levels = frame_db(audio, sr)
    levels = levels[levels > DIGITAL_SILENCE_DBFS]
    return float(np.percentile(levels, 20)) if len(levels) else float(DIGITAL_SILENCE_DBFS)


def gated_share(audio, sr):
    """Share of frames that are digital silence: noise suppression or a noise gate is active."""
    levels = frame_db(audio, sr)
    return float(np.mean(levels < DIGITAL_SILENCE_DBFS)) if len(levels) else 0.0


def speech_threshold(noise_db):
    """Level above which a frame counts as speech, given the room's noise floor."""
    return float(np.clip(noise_db + 15, -55, -30))


def highpass(audio, sr, cutoff=HIGHPASS_HZ):
    """DC removal plus a 2nd-order Butterworth high-pass (12 dB/octave below the cutoff)."""
    x = (audio.astype(np.float64) - np.mean(audio)).tolist()
    w0 = 2 * np.pi * cutoff / sr
    alpha = np.sin(w0) / np.sqrt(2)
    cos = np.cos(w0)
    a0 = 1 + alpha
    b0 = b2 = (1 + cos) / 2 / a0
    b1 = -(1 + cos) / a0
    a1 = -2 * cos / a0
    a2 = (1 - alpha) / a0
    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, xi in enumerate(x):  # ~0.2 s for a 5 s take; avoids a scipy dependency
        yi = b0 * xi + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, xi, y1, yi
        y[i] = yi
    return np.asarray(y, dtype=np.float32)


def speech_bounds(audio, sr, threshold_db):
    """(start, end) sample indices of the speech plus padding, or None if there is no speech."""
    levels = frame_db(audio, sr)
    active = np.flatnonzero(levels > threshold_db)
    if len(active) * FRAME_S < MIN_SPEECH_S / 3:
        return None
    n = int(sr * FRAME_S)
    start = max(0, active[0] * n - int(PAD_HEAD_S * sr))
    end = min(len(audio), (active[-1] + 1) * n + int(PAD_TAIL_S * sr))
    return start, end


def active_rms_db(audio, sr, threshold_db):
    """Loudness of the speech frames only, so pauses don't lower it."""
    levels = frame_db(audio, sr)
    active = levels[levels > threshold_db]
    if len(active) == 0:
        return -100.0
    return float(10 * np.log10(np.mean(10 ** (active / 10))))


def normalize_loudness(audio, sr, threshold_db):
    """Scale so speech sits at TARGET_RMS_DBFS, then pull down if a peak exceeds the ceiling."""
    gain_db = TARGET_RMS_DBFS - active_rms_db(audio, sr, threshold_db)
    out = audio * 10 ** (gain_db / 20)
    peak = np.max(np.abs(out)) if len(out) else 0.0
    ceiling = 10 ** (PEAK_CEILING_DBFS / 20)
    if peak > ceiling:
        out = out * (ceiling / peak)
    return out.astype(np.float32)


class EndpointDetector:
    """Feed audio blocks; returns True once speech was followed by SILENCE_STOP_S of silence."""

    def __init__(self, sr, threshold_db):
        self.sr = sr
        self.threshold_db = threshold_db
        self.speech_s = 0.0
        self.silence_s = 0.0
        self._rest = np.zeros(0, dtype=np.float32)

    def feed(self, block):
        audio = np.concatenate([self._rest, np.asarray(block, dtype=np.float32).reshape(-1)])
        n = int(self.sr * FRAME_S)
        usable = len(audio) // n * n
        self._rest = audio[usable:]
        for level in frame_db(audio[:usable], self.sr):
            if level > self.threshold_db:
                self.speech_s += FRAME_S
                self.silence_s = 0.0
            else:
                self.silence_s += FRAME_S
        return self.speech_s >= MIN_SPEECH_S and self.silence_s >= SILENCE_STOP_S


def process_take(raw, sr, threshold_db, room_noise_db, text, utmos=None, min_utmos=MIN_UTMOS):
    """Clean one take and measure it. Returns (audio or None, metrics with 'issues')."""
    raw = np.asarray(raw, dtype=np.float32).reshape(-1)
    issues = []
    peak = float(np.max(np.abs(raw))) if len(raw) else 0.0
    filtered = highpass(raw, sr)
    bounds = speech_bounds(filtered, sr, threshold_db)
    metrics = {"peak_dbfs": round(dbfs(peak), 1), "issues": issues}
    if bounds is None:
        issues.append("no speech detected")
        return None, metrics

    start, end = bounds
    speech = filtered[start:end]
    outside = np.concatenate([filtered[:start], filtered[end:]])
    noise_db = room_noise_db
    if len(outside) > 0.2 * sr and gated_share(outside, sr) < 0.5:
        noise_db = noise_floor_db(outside, sr)
    speech_db = active_rms_db(speech, sr, threshold_db)
    seconds = (end - start) / sr
    rate = len(text) / max(seconds - PAD_HEAD_S - PAD_TAIL_S, 0.1)
    out = normalize_loudness(speech, sr, threshold_db)

    metrics.update(
        speech_dbfs=round(speech_db, 1),
        snr_db=round(speech_db - noise_db, 1),
        seconds=round(seconds, 2),
        chars_per_s=round(rate, 1),
        out_rms_dbfs=round(active_rms_db(out, sr, threshold_db + (TARGET_RMS_DBFS - speech_db)), 1),
    )
    if gated_share(raw, sr) > MAX_GATED_SHARE:
        issues.append("input is gated (digital silence): turn off Voice Isolation / noise suppression")
    if peak >= CLIP_LEVEL:
        issues.append("clipped: lower the input volume or move back")
    if speech_db < MIN_SPEECH_DBFS:
        issues.append(f"quiet ({speech_db:.0f} dBFS): move closer or raise the input volume")
    if metrics["snr_db"] < MIN_SNR_DB:
        issues.append(f"noisy (SNR {metrics['snr_db']:.0f} dB)")
    if not CHARS_PER_S[0] <= rate <= CHARS_PER_S[1]:
        issues.append(f"speaking rate {rate:.0f} chars/s: cut off or a long pause?")
    if utmos is not None:
        score = utmos.score(out, sr)
        if score is not None:
            metrics["utmos"] = round(score, 2)
            if score < min_utmos:
                issues.append(f"UTMOS {score:.2f}")
    return out, metrics


def pending_indices(out_dir, total, start=0):
    """Prompt indices still to record: no wav file or no raw_all.csv row."""
    out_dir = Path(out_dir)
    listed = set()
    metadata = out_dir / "raw_all.csv"
    if metadata.exists():
        with metadata.open(encoding="utf-8", newline="") as f:
            listed = {row[0] for row in csv.reader(f, delimiter="|") if row}
    done = {name for name in listed if (out_dir / "wav" / name).exists()}
    return [i for i in range(start, total) if f"utt_{i:05d}.wav" not in done]


# ------------------------------------------------------------------ UTMOS

class Utmos:
    """UTMOS naturalness predictor (~1-5), loaded in the background. Optional: needs torch."""

    def __init__(self):
        self.model = None
        self.error = None
        self._ready = threading.Event()
        threading.Thread(target=self._load, daemon=True).start()

    def _load(self):
        try:
            import torch
            self.model = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong",
                                        trust_repo=True, verbose=False).eval()
        except Exception as exc:  # torch missing, offline, ...
            self.error = exc
        finally:
            self._ready.set()

    def score(self, audio, sr):
        self._ready.wait()
        if self.model is None:
            return None
        import torch
        with torch.inference_mode():
            return float(self.model(torch.from_numpy(np.ascontiguousarray(audio)).unsqueeze(0), sr))


# ------------------------------------------------------------------ terminal + recording

@contextmanager
def keys_without_enter():
    """Read single key presses without echo (Ctrl-C still works)."""
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        yield
    finally:
        termios.tcflush(fd, termios.TCIFLUSH)  # drop keys typed while recording
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)


def key_pressed():
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None


def meter(level_db, peak):
    filled = int(np.clip((level_db + 60) / 60 * 30, 0, 30))
    bar = "█" * filled + "░" * (30 - filled)
    clip = "  \033[31mCLIP\033[0m" if peak >= CLIP_LEVEL else "      "
    return f"\r  {bar} {level_db:6.1f} dBFS{clip}"


def record(device, threshold_db=None, seconds=None):
    """Record until trailing silence (or Enter / MAX_TAKE_S), or for a fixed number of seconds.

    The audio callback only queues blocks; metering and endpointing run here, so printing
    can never cause dropouts.
    """
    blocks = queue.Queue()
    status_flags = []

    def callback(indata, frames, time_info, status):
        if status:
            status_flags.append(str(status))
        blocks.put(indata[:, 0].copy())

    detector = EndpointDetector(SAMPLE_RATE, threshold_db) if threshold_db is not None else None
    captured, received, last_draw = [], 0, 0.0
    lead_in = int(LEAD_IN_S * SAMPLE_RATE)
    limit = int((seconds or MAX_TAKE_S) * SAMPLE_RATE) + lead_in
    hit_limit = False

    with keys_without_enter(), sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32",
                                              blocksize=BLOCK, device=device, callback=callback):
        while True:
            try:
                block = blocks.get(timeout=0.5)
            except queue.Empty:
                continue
            received += len(block)
            if received <= lead_in:
                continue
            captured.append(block)
            now = time.monotonic()
            if now - last_draw > 0.1:
                print(meter(dbfs(np.sqrt(np.mean(block ** 2))), np.max(np.abs(block))), end="", flush=True)
                last_draw = now
            if seconds is None:
                if detector.feed(block) or key_pressed() in ("\n", "\r", " "):
                    break
            if received >= limit:
                hit_limit = seconds is None
                break
    print("\r" + " " * 60 + "\r", end="")
    if status_flags:
        print(f"  ⚠️ audio dropouts: {', '.join(sorted(set(status_flags)))}")
    if hit_limit:
        print(f"  ⚠️ stopped at the {MAX_TAKE_S:.0f} s limit")
    return np.concatenate(captured) if captured else np.zeros(0, dtype=np.float32)


def play(audio):
    try:
        sd.play(audio, SAMPLE_RATE)
        sd.wait()
    except Exception as exc:
        print(f"  playback failed: {exc}")


def describe(metrics):
    parts = []
    if "utmos" in metrics:
        parts.append(f"UTMOS {metrics['utmos']:.2f}")
    if "snr_db" in metrics:
        parts.append(f"SNR {metrics['snr_db']:.0f} dB")
        parts.append(f"speech {metrics['speech_dbfs']:.0f} dBFS")
        parts.append(f"{metrics['seconds']:.1f} s")
    verdict = "✅" if not metrics["issues"] else "⚠️ " + "; ".join(metrics["issues"])
    return f"  {' | '.join(parts)}   {verdict}"


# ------------------------------------------------------------------ session

def room_check(device, utmos, min_utmos):
    """Measure the noise floor, then a test sentence. Returns the noise floor in dBFS."""
    print("\n=== Room check ===")
    print("Stay silent for 3 seconds ...")
    time.sleep(0.5)
    silence = record(device, seconds=3)
    if len(silence) == 0 or np.max(np.abs(silence)) == 0.0:
        sys.exit("The microphone returns pure silence. Allow your terminal app in\n"
                 "System Settings > Privacy & Security > Microphone, then restart the terminal.")
    if gated_share(silence, SAMPLE_RATE) > 0.5:
        print("  ⚠️ the input is digitally silent between sounds: some noise suppression is on.\n"
              "     Control Center > Mic Mode > Standard (not Voice Isolation), and close apps that\n"
              "     process the microphone (Krisp, Zoom, Teams). Recordings will sound processed otherwise.")
    floor = noise_floor_db(highpass(silence, SAMPLE_RATE), SAMPLE_RATE)
    rating = "excellent" if floor < -65 else "good" if floor < -55 else "noisy: find a quieter room"
    print(f"  noise floor {floor:.0f} dBFS ({rating})")

    while True:
        print(f"\nRead this at your normal recording distance (~20-30 cm from the keyboard area):\n  \"{ROOM_CHECK_TEXT}\"")
        input("Press Enter, then speak. It stops by itself after you finish ...")
        raw = record(device, threshold_db=speech_threshold(floor))
        _, metrics = process_take(raw, SAMPLE_RATE, speech_threshold(floor), floor, ROOM_CHECK_TEXT,
                                  utmos, min_utmos)
        print(describe(metrics))
        if metrics["issues"]:
            print("  Tips: System Settings > Sound > Input > input level ~70-80%; face the screen;\n"
                  "        a small room with soft furnishings (curtains, sofa, bed) beats a bare one;\n"
                  "        turn off fans/AC; keep the same distance for every take.")
        if input("Enter = start recording, r = repeat the check: ").strip().lower() != "r":
            return floor


def save_qc(path, name, metrics):
    new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=QC_FIELDS, extrasaction="ignore")
        if new:
            writer.writeheader()
        writer.writerow({**metrics, "file": name, "issues": "; ".join(metrics["issues"])})


def parse_args():
    p = argparse.ArgumentParser(description="Record a Piper dataset on macOS")
    p.add_argument("start_idx", nargs="?", type=int, default=0, help="first prompt index (default: resume)")
    p.add_argument("--user", default="rupak")
    p.add_argument("--mode", choices=list(DATASETS), default="small")
    p.add_argument("--device", help="input device name (substring) or index; default: system input")
    p.add_argument("--list-devices", action="store_true")
    p.add_argument("--no-utmos", action="store_true", help="skip the UTMOS score per take")
    p.add_argument("--min-utmos", type=float, default=MIN_UTMOS,
                   help=f"warn below this UTMOS (default {MIN_UTMOS}); set it from your room check")
    p.add_argument("--skip-check", action="store_true", help="skip the room check (assumes -60 dBFS floor)")
    return p.parse_args()


def resolve_device(choice):
    if choice is None:
        return sd.default.device[0]
    if choice.isdigit():
        return int(choice)
    for index, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0 and choice.lower() in dev["name"].lower():
            return index
    sys.exit(f"No input device matching '{choice}'. Try --list-devices.")


def main():
    args = parse_args()
    if args.list_devices:
        print(sd.query_devices())
        return

    device = resolve_device(args.device)
    print(f"Input: {sd.query_devices(device)['name']} @ {SAMPLE_RATE} Hz")
    utmos = None if args.no_utmos else Utmos()

    prompts = [l.strip() for l in PROMPTS_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    total = min(DATASETS[args.mode], len(prompts))
    out_dir = ROOT / "datasets" / args.user / args.mode
    wav_dir = out_dir / "wav"
    wav_dir.mkdir(parents=True, exist_ok=True)
    todo = pending_indices(out_dir, total, args.start_idx)
    if not todo:
        print(f"All {total} prompts for '{args.mode}' are recorded.")
        return
    print(f"{args.mode}: {total - len(todo)}/{total} done, next is #{todo[0]} -> {out_dir}")

    floor = -60.0 if args.skip_check else room_check(device, utmos, args.min_utmos)
    if utmos is not None and utmos.model is None and utmos._ready.is_set():
        print(f"  (UTMOS unavailable: {utmos.error}. It needs: pip install torch torchaudio)")
    threshold = speech_threshold(floor)

    print("\nPer take: Enter to start, speak, it stops after 1 s of silence (or press Enter).")
    with (out_dir / "raw_all.csv").open("a", encoding="utf-8", newline="") as meta:
        writer = csv.writer(meta, delimiter="|")
        for idx in todo:
            text, name = prompts[idx], f"utt_{idx:05d}.wav"
            while True:
                print(f"\n[{idx + 1}/{total}] {text}")
                input("  Enter to start ...")
                raw = record(device, threshold_db=threshold)
                audio, metrics = process_take(raw, SAMPLE_RATE, threshold, floor, text, utmos, args.min_utmos)
                print(describe(metrics))
                if audio is None:
                    continue
                play(audio)
                while True:
                    choice = input("  Enter = keep, r = retake, p = replay, q = quit (discard this take): ")
                    choice = choice.strip().lower()
                    if choice != "p":
                        break
                    play(audio)
                if choice == "r":
                    continue
                if choice == "q":
                    print(f"Stopped before #{idx}. Run the same command to resume.")
                    return
                sf.write(wav_dir / name, audio, SAMPLE_RATE, subtype="PCM_24")
                writer.writerow([name, text])
                meta.flush()
                save_qc(out_dir / "qc.csv", name, metrics)
                print(f"  saved {name}")
                break
    print(f"\nDone: all {total} prompts recorded in {out_dir}")


if __name__ == "__main__":
    main()
