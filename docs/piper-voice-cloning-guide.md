# Training Piper TTS on Your Own Voice

A complete, end-to-end guide: how much audio to record, how to record it, how to
train, how to measure whether it's actually good, when to stop, and what hardware
to use on the smallest possible budget.

**Written against the current Piper training toolchain** ([`OHF-Voice/piper1-gpl`](https://github.com/OHF-Voice/piper1-gpl)),
which uses `python3 -m piper.train fit`. Most tutorials you'll find online still
document the **deprecated** `python3 -m piper_train` CLI from the old
`rhasspy/piper` repo. The flags are different and incompatible. If a guide tells
you to run `piper_train --dataset-dir ...`, it is out of date.

**Companion file:** [`recording-script.md`](./recording-script.md) — the actual
sentences to read, plus a coverage checker.

---

## Table of contents

1. [How Piper training actually works](#1-how-piper-training-actually-works)
2. [How much audio you need](#2-how-much-audio-you-need)
3. [Recording protocol](#3-recording-protocol)
4. [Preparing the dataset](#4-preparing-the-dataset)
5. [Hardware and cost](#5-hardware-and-cost)
6. [Choosing a base checkpoint](#6-choosing-a-base-checkpoint)
7. [The training command](#7-the-training-command)
8. [Checkpointing and surviving disconnects](#8-checkpointing-and-surviving-disconnects)
9. [Measuring quality](#9-measuring-quality)
10. [When to stop](#10-when-to-stop)
11. [Exporting and using the voice](#11-exporting-and-using-the-voice)
12. [Troubleshooting](#12-troubleshooting)
13. [Consent and responsible use](#13-consent-and-responsible-use)
14. [Sources](#14-sources)

---

## 1. How Piper training actually works

Piper voices are [VITS](https://arxiv.org/abs/2106.06103) models — a single
end-to-end architecture that goes from phonemes straight to a waveform. There is
no separate acoustic model and vocoder to train, which is why Piper training is
simpler than most TTS stacks.

The pipeline at inference time:

```
text → espeak-ng → phonemes (IPA) → phoneme IDs → VITS → 22.05 kHz waveform
```

Three things follow from this that shape everything else in this guide:

**You are fine-tuning, not training from scratch.** A Piper voice trained from
scratch needs roughly 10–20 hours of audio and ~2,000 epochs. Fine-tuning an
existing checkpoint needs a fraction of that, because the model already knows
English phonetics, prosody, and how to generate clean audio — it only has to
learn *your* timbre and speaking style. The official docs recommend fine-tuning
"even if the checkpoint is from a different language."

**Only `medium` quality checkpoints work out of the box.** From the Piper
training docs: *"Only `medium` quality checkpoints are supported without tweaking
other settings."* `medium` means 22,050 Hz output. If you grab an `en_US-lessac-high`
checkpoint and train with the default config, you will get metallic garbage or a
shape-mismatch crash. Use `medium`.

**espeak-ng controls pronunciation, not accent.** This matters for you: espeak-ng
has **no `en-IN` Indian English voice**. Its English variants are `en-us`,
`en-gb`, `en-029` (Caribbean), `en-gb-scotland`, `en-gb-x-rp`, `en-gb-x-gbclan`,
and `en-gb-x-gbcwmd`. That is fine — espeak-ng only decides *which phonemes* a
word maps to (`tomato` → /təˈmeɪtoʊ/ vs /təˈmɑːtəʊ/). The *sound* of those
phonemes — your vowel quality, your rhythm, your accent — is learned entirely
from your recordings. Use `en-us` to match the base checkpoint, and your accent
will come through from the audio.

The one thing the phonemizer choice does affect is **lexical** pronunciation
differences (`schedule`, `privacy`, `route`). Pick the variant whose word-level
choices match how you actually say things, and match your base checkpoint.
`en-us` is the right default.

---

## 2. How much audio you need

Counted as **clean, correctly-transcribed, single-speaker speech**, excluding
silence. Utterance counts assume ~5 seconds average per clip.

| Audio | ≈ Utterances | What you get | Verdict |
|---|---|---|---|
| 10–15 min | 120–180 | Recognisably you on short, simple sentences. Falls apart on long ones, numbers, unusual words. | Proof of concept only |
| 20–30 min | 250–350 | Clearly your voice. Audible artifacts, unstable prosody, occasional mangled words. | Viable floor |
| **45–75 min** | **550–900** | **Solid. Natural on most text. Occasional rough edges on rare words.** | **Recommended minimum** |
| **90–120 min** | **1,100–1,450** | **The sweet spot. Diminishing returns start here.** | **Target this** |
| 3–5 hr | 2,200–3,600 | Marginally better. Mostly buys robustness on hard text. | Only if recording is cheap for you |
| 10–20 hr | 7,000–14,000 | What you'd need to train from scratch. | Don't |

**Target: ~1,300 utterances / ~2 hours.** That is the commonly cited figure for a
good Piper fine-tune, and it's what [`recording-script.md`](./recording-script.md)
is built to deliver. At a realistic 90–120 prompts per hour of recording
(including retakes), that is **11–15 hours of recording time**, which you should
spread over 6–10 sessions.

### Quality beats quantity, decisively

30 minutes of consistent, clean, correctly-transcribed audio will beat 2 hours of
inconsistent audio recorded across different rooms, mics, and energy levels. The
model learns everything in your recordings, including the room reverb, the mic
colouration, and the fact that you got tired and quiet in session 4.

The single highest-leverage rule in this entire document: **record every session
with the same microphone, in the same position, in the same room, at the same
gain.** Put a piece of tape on the floor where your chair goes.

---

## 3. Recording protocol

### 3.1 Hardware

You do not need expensive gear. You need *consistent* gear and a *quiet room*.

| Tier | Gear | Cost | Notes |
|---|---|---|---|
| Free | Existing USB headset or laptop mic | $0 | Laptop mic picks up fan noise and keyboard. Headset is much better. |
| **Recommended** | Any USB condenser/dynamic mic + pop filter | **$50–100** | Samson Q2U, Fifine K669, Audio-Technica ATR2100x. A dynamic mic (Q2U/ATR2100x) is far more forgiving in an untreated room. |
| Overkill | XLR mic + interface | $250+ | Unnecessary for TTS training |

**A dynamic mic in a bad room beats a condenser in a bad room.** Condensers hear
the whole room. If you don't have acoustic treatment, buy a dynamic.

### 3.2 Room

- Smallest carpeted room you have. A walk-in wardrobe with clothes in it is
  genuinely excellent — the clothes are the acoustic treatment.
- Kill continuous noise: AC, fans, fridge, PC fans, phone on silent.
- Avoid hard parallel surfaces. Blanket over a bare wall helps.
- Record a 30-second **room tone** clip (silence) at the start of every session.
  You will use it to verify the noise floor hasn't drifted between sessions.

### 3.3 Recording settings

| Setting | Value | Why |
|---|---|---|
| Sample rate | **48 kHz** (master) | Record high, downsample later. Keeps the masters useful if you ever retrain at `high` quality. |
| Bit depth | 24-bit | Headroom |
| Channels | **Mono** | Piper is mono. Recording stereo just doubles your storage. |
| Format | WAV (uncompressed) | Never record training data to MP3/AAC. Codec artifacts get baked into the model. |
| Peak level | **−12 to −6 dBFS** | Loud enough for good SNR, quiet enough to never clip |
| Mic distance | 15–20 cm, slightly off-axis | Off-axis avoids plosives; consistent distance is what actually matters |
| Gain | **Set once, tape the knob** | Changing gain between sessions is the #1 cause of inconsistent datasets |

Your **training** files will be 22,050 Hz / 16-bit / mono. You produce those in
[§4](#4-preparing-the-dataset) by downsampling the 48 kHz masters. Keep both.

### 3.4 The recording tool: one file per prompt

**Do not record long continuous takes and segment them afterwards.** Manual
segmentation of 1,300 clips is miserable and error-prone. Record one file per
prompt so that segmentation and transcription are free — you already know exactly
what was said in every file.

Use [**piper-recording-studio**](https://github.com/rhasspy/piper-recording-studio),
which is purpose-built for this: it shows a prompt, records one clip, saves it
with the transcript, and moves on.

```bash
git clone https://github.com/rhasspy/piper-recording-studio.git
cd piper-recording-studio
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 -m web                      # opens at http://localhost:8000
```

Drop your prompt list in as a custom prompts file, then just work through it in
the browser.

If you'd rather not use it, a 40-line Python recorder works fine:

```python
# record.py — minimal prompt-by-prompt recorder
import sounddevice as sd, soundfile as sf, pathlib, csv, sys

SR, OUT = 48000, pathlib.Path("raw")
OUT.mkdir(exist_ok=True)
prompts = [l.strip() for l in open("prompts.txt", encoding="utf-8") if l.strip()]
meta = open("raw/prompts.csv", "a", newline="", encoding="utf-8")
writer = csv.writer(meta, delimiter="|", quoting=csv.QUOTE_NONE, escapechar="\\")
start = int(sys.argv[1]) if len(sys.argv) > 1 else 0

for i, text in enumerate(prompts[start:], start=start):
    name = f"utt_{i:05d}.wav"
    print(f"\n[{i+1}/{len(prompts)}] {text}")
    input("  ENTER to record, then ENTER again to stop...")
    rec = sd.rec(int(SR * 30), samplerate=SR, channels=1, dtype="int24" if False else "float32")
    input("  recording... ENTER to stop")
    sd.stop()
    audio = rec[: sd.get_stream().write_available or len(rec)]
    sf.write(OUT / name, rec[: len(rec)], SR, subtype="PCM_24")
    if input("  [ENTER]=keep  r=retake  q=quit: ").lower() == "r":
        continue
    writer.writerow([name, text]); meta.flush()
```

> `pip install sounddevice soundfile`. Trim the trailing silence in §4 — the
> preprocessing step handles it, so don't fuss over stop timing.

### 3.5 Session hygiene — the rules that decide your quality

1. **Max 45–60 minutes per session.** Your voice changes when you tire. Tired
   voice in the dataset = inconsistent model.
2. **Warm up for 5 minutes** before the first *kept* take. Read the warm-up block
   at the top of the recording script and discard it.
3. **Hydrate; no dairy, no coffee immediately before.** Mouth noise is audible
   and the model will learn it.
4. **Read at a consistent, natural pace** — slightly slower and clearer than
   conversation, but *not* robotic. Do not over-enunciate. Whatever you do here
   is what the voice will do forever.
5. **Retake immediately** on: a stumble, a mispronunciation, a cough, a chair
   creak, a phone buzz, or reading text that differs from the prompt. Retakes are
   cheap. Bad data is not.
6. **Consistent emotional register.** Pick "warm, neutral, engaged" and stay
   there. If you record half the data excited and half bored, the model averages
   them into something oddly flat.
7. **Same time of day** if you can. Voices are deeper in the morning.
8. **At session start**, record the room tone clip and re-read the last 3 prompts
   of the previous session. Compare by ear. If it sounds different, fix the setup
   before continuing.

### 3.6 Hold out a test set before you start

Reserve the **last 60 prompts** of the script (Block T in the recording script)
as a **held-out test set**. Record them exactly like the rest, but **never put
them in training.** You need real recordings of held-out text to compute speaker
similarity honestly in [§9](#9-measuring-quality). Without them, every quality
number you compute is guesswork.

---

## 4. Preparing the dataset

Target layout:

```
dataset/
├── wav/                 # 22,050 Hz, 16-bit, mono — TRAINING audio
│   ├── utt_00000.wav
│   └── ...
├── heldout/             # the 60 test-set recordings (same format)
├── metadata.csv         # train split
├── val.csv              # validation split
└── test.csv             # held-out text + reference recordings
```

### 4.1 Convert masters to training format

```bash
mkdir -p dataset/wav
for f in raw/*.wav; do
  ffmpeg -hide_banner -loglevel error -i "$f" \
    -ac 1 -ar 22050 -sample_fmt s16 \
    -af "highpass=f=70,loudnorm=I=-23:TP=-2:LRA=7" \
    "dataset/wav/$(basename "$f")"
done
```

What each filter does:

- `-ac 1 -ar 22050 -sample_fmt s16` — Piper's expected format.
- `highpass=f=70` — removes rumble, HVAC hum, and desk thumps below the speech
  range. Safe for every adult voice.
- `loudnorm=I=-23:TP=-2` — EBU R128 loudness normalisation. **This is the
  important one.** It makes every clip the same perceived loudness, which
  removes the single biggest source of inter-session inconsistency.

> **Don't denoise unless you must.** Spectral denoisers (RNNoise, `afftdn`,
> Audacity's noise reduction) leave artifacts that the model will faithfully
> reproduce as a permanent watery/phasey quality. A quiet room beats any
> denoiser. If you genuinely must, use the gentlest setting that works:
> `-af "afftdn=nf=-25"`.

You don't need to trim silence — Piper's preprocessing does that and caches the
result in `--data.cache_dir`.

### 4.2 Verify every transcript with Whisper

This is the step people skip, and it's the one that quietly ruins models. A
single clip whose text doesn't match its audio teaches the model a wrong
phoneme→sound mapping. Fifty of them make the voice mumble.

```python
# verify.py — flag clips whose audio doesn't match the prompt
import csv, whisper, jiwer
from whisper.normalizers import EnglishTextNormalizer

model, norm = whisper.load_model("small.en"), EnglishTextNormalizer()
rows = list(csv.reader(open("raw/prompts.csv", encoding="utf-8"), delimiter="|"))

bad = []
for name, text in rows:
    hyp = model.transcribe(f"dataset/wav/{name}", language="en")["text"]
    cer = jiwer.cer(norm(text), norm(hyp))
    if cer > 0.15:
        bad.append((name, round(cer, 3), text, hyp.strip()))

print(f"{len(bad)}/{len(rows)} flagged ({100*len(bad)/len(rows):.1f}%)")
with open("flagged.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([("file", "cer", "prompt", "heard")] + bad)
```

> `pip install openai-whisper jiwer`

Listen to everything in `flagged.csv`. Each one is either:
- **You misread the prompt** → fix the transcript to what you actually said, or retake.
- **Whisper misheard** (common on names, technical terms) → keep it, it's fine.
- **The clip is genuinely bad** (noise, clipping, truncation) → delete it.

Expect 3–8% flagged on a well-recorded dataset. If you're above 15%, something is
wrong with your recording setup or your reading.

### 4.3 Normalise the text for how you actually said it

espeak-ng expands abbreviations its own way. If it disagrees with your reading,
the model learns a mismatch. Write the transcript as **the words you spoke**:

| Don't write | Write |
|---|---|
| `Dr. Smith` | `Doctor Smith` |
| `$4.50` | `four dollars and fifty cents` |
| `2026` | `twenty twenty six` (or `two thousand twenty six` — whichever you said) |
| `NASA` | `NASA` (said as a word) — but `N.A.S.A.` if you spelled it out |
| `e.g.` | `for example` |

Check any doubtful case against what espeak-ng will actually produce:

```bash
espeak-ng -v en-us --ipa=3 -q "Doctor Smith paid four dollars and fifty cents."
```

### 4.4 Build the CSV splits

Piper's metadata format is pipe-delimited, no header, no quoting:

```
utt_00000.wav|The birch canoe slid on the smooth planks.
utt_00001.wav|Glue the sheet to the dark blue background.
```

```python
# split.py — 95/5 train/val, test set kept entirely separate
import csv, random
rows = list(csv.reader(open("raw/prompts.csv", encoding="utf-8"), delimiter="|"))
rows = [r for r in rows if r[0] not in set(open("deleted.txt").read().split())]

random.Random(1234).shuffle(rows)
n_val = max(20, int(0.05 * len(rows)))
val, train = rows[:n_val], rows[n_val:]

for path, data in [("dataset/metadata.csv", train), ("dataset/val.csv", val)]:
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter="|", quoting=csv.QUOTE_NONE,
                   escapechar="\\").writerows(data)
print(f"train={len(train)}  val={len(val)}")
```

> Create an empty `deleted.txt` if you didn't delete anything.

**Piper trains on everything in `--data.csv_path`.** It has no separate validation
flag in the current CLI — the reference training scripts used
`--validation-split 0`. So `val.csv` and `test.csv` exist for *your* evaluation
harness in §9, not for the trainer. Keep them out of `metadata.csv` and the
numbers you compute later will actually mean something.

### 4.5 Pre-flight checklist

```python
# preflight.py
import csv, soundfile as sf, pathlib, collections
rows = list(csv.reader(open("dataset/metadata.csv", encoding="utf-8"), delimiter="|"))
dur, problems = [], []
for name, text in rows:
    p = pathlib.Path("dataset/wav") / name
    if not p.exists(): problems.append(f"MISSING {name}"); continue
    info = sf.info(p)
    dur.append(info.duration)
    if info.samplerate != 22050: problems.append(f"SR {info.samplerate} {name}")
    if info.channels != 1:       problems.append(f"CHANNELS {info.channels} {name}")
    if info.duration < 0.7:      problems.append(f"SHORT {info.duration:.2f}s {name}")
    if info.duration > 16:       problems.append(f"LONG {info.duration:.1f}s {name}")
    if not text.strip():         problems.append(f"EMPTY TEXT {name}")

print(f"{len(rows)} clips, {sum(dur)/3600:.2f} h, mean {sum(dur)/len(dur):.1f}s")
print(f"longest {max(dur):.1f}s   shortest {min(dur):.1f}s")
for p in problems[:40]: print(" ", p)
print(f"{len(problems)} problems")
```

Fix everything it reports. Clips over ~16 seconds are the main cause of
out-of-memory crashes on a small GPU — either split them or drop them.

---

## 5. Hardware and cost

### 5.1 What the job actually needs

A `medium` (22.05 kHz) Piper fine-tune on ~1,300 utterances:

- **VRAM:** 8 GB minimum, 16 GB comfortable. Batch size is the lever.
- **Compute:** ~80,000–120,000 training steps for a full fine-tune, though
  useful results arrive far earlier (see §10).
- **Disk:** ~1 GB base checkpoint, ~850 MB per saved checkpoint, ~400 MB dataset,
  ~1 GB preprocessing cache.

Rough throughput, batch size 16:

| GPU | VRAM | ≈ it/s | Time for ~1,000 epochs |
|---|---|---|---|
| T4 (Colab free) | 16 GB | 1.5–2.5 | 10–16 h |
| L4 (Colab Pro) | 24 GB | 3–5 | 5–8 h |
| RTX 3090 | 24 GB | 4–6 | 4–6 h |
| RTX 4090 | 24 GB | 7–10 | 2.5–4 h |
| A100 40 GB | 40 GB | 9–13 | 2–3 h |

Treat these as order-of-magnitude. Your mileage varies with clip length
distribution and dataloader speed.

### 5.2 Cost comparison

Prices are approximate as of **September 2026** — verify before committing.

| Option | Price | Time to a good voice | Total cost | Reality check |
|---|---|---|---|---|
| **Colab free (T4)** | **$0** | 10–16 GPU-hours across **2–4 sessions** | **$0** | 12 h session cap, ~90 min idle timeout, disconnects. Works fine *if* checkpointing is set up correctly (§8). |
| Colab Pro | $10/mo | 5–8 h, usually 1–2 sessions | $10 | L4/A100 access, background execution, far fewer disconnects |
| Vast.ai RTX 3090 | ~$0.18–0.30/hr | 4–6 h | **~$1–2** | Cheapest *paid* option. Spot-style marketplace; instances can be interrupted, so checkpoint to persistent storage. |
| Vast.ai / RunPod RTX 4090 | ~$0.35–0.60/hr | 2.5–4 h | ~$1.50–2.50 | Best time-to-result per dollar |
| RunPod A100 40 GB | ~$1.20–1.90/hr | 2–3 h | ~$3–5 | No reason to pay this for a Piper fine-tune |
| Buy a used RTX 3060 12 GB | ~$200 one-off | 6–9 h | $200 | Only worth it if you'll train many voices |

**Honest read:** free Colab is genuinely free and genuinely works, but the real
cost is your attention — you'll be reconnecting sessions across two or three
days. A rented 3090 finishes the same job in one sitting for roughly the price of
a coffee. Start free; if the session-shuffling annoys you after the first day,
spend the $2.

### 5.3 The free-tier Colab setup

Runtime → Change runtime type → **T4 GPU**.

```python
# Cell 1 — mount Drive and verify GPU
from google.colab import drive
drive.mount('/content/drive')
!nvidia-smi --query-gpu=name,memory.total --format=csv
```

```bash
# Cell 2 — system deps + Piper (~5 min)
!apt-get -qq install -y build-essential cmake ninja-build espeak-ng
!git clone -q https://github.com/OHF-voice/piper1-gpl.git /content/piper1-gpl
%cd /content/piper1-gpl
!pip install -q -e '.[train]'
!./build_monotonic_align.sh
!python3 setup.py build_ext --inplace
```

```bash
# Cell 3 — dataset onto LOCAL disk (fast), not Drive (slow)
!mkdir -p /content/dataset
!tar xzf /content/drive/MyDrive/piper/dataset.tar.gz -C /content/dataset
!ls /content/dataset/wav | wc -l
```

**Put the dataset and the preprocessing cache on `/content` (local SSD), and
checkpoints on `/content/drive` (persistent).** Training reads every clip every
epoch; doing that over the Drive FUSE mount can halve your throughput. Losing the
cache on disconnect costs you ~5 minutes of re-preprocessing. Losing a checkpoint
costs you hours.

Free-tier constraints to plan around:

| Constraint | Value | Mitigation |
|---|---|---|
| Max session | ~12 h (often less) | Checkpoint every epoch to Drive; resume (§8) |
| Idle timeout | ~90 min with no browser interaction | Keep the tab open and visible |
| Drive free quota | 15 GB | Keep only top-2 + last checkpoint ≈ 2.5 GB |
| GPU availability | Not guaranteed | Try off-peak; fall back to CPU-less waiting, not CPU training |

Do **not** use a browser auto-clicker to defeat the idle timeout — it violates
Colab's terms and gets accounts rate-limited.

---

## 6. Choosing a base checkpoint

Get checkpoints from [`rhasspy/piper-checkpoints`](https://huggingface.co/datasets/rhasspy/piper-checkpoints).
Verified `en_US` `medium` options:

| Voice | Path | Checkpoint file | Size | Notes |
|---|---|---|---|---|
| **lessac** | `en/en_US/lessac/medium/` | `epoch=2164-step=1355540.ckpt` | 846 MB | Female, studio-clean, trained from scratch on Blizzard 2013. **The default choice.** |
| ryan | `en/en_US/ryan/medium/` | `epoch=4641-step=3104302.ckpt` | 846 MB | Male, very well trained (3.1M steps) |
| hfc_female | `en/en_US/hfc_female/medium/` | `epoch=2868-step=1575188.ckpt` | 846 MB | Female, alternative timbre |
| libritts_r | `en/en_US/libritts_r/medium/` | (multi-speaker) | — | Multi-speaker; adds complexity, skip it |

**Which to pick:** match your rough vocal range — `ryan` if you have a lower
voice, `lessac` or `hfc_female` if higher. With 1,300+ utterances the base voice
gets almost entirely overwritten and the choice barely matters. With under 400
utterances it matters a lot, because more of the base leaks through.

`lessac/medium` is the safest default: it's the most widely used starting point,
it's studio-clean, and problems with it are well documented.

```bash
pip install -q "huggingface_hub[cli]"

hf download rhasspy/piper-checkpoints --repo-type dataset \
  --include "en/en_US/lessac/medium/*" \
  --local-dir /content/drive/MyDrive/piper/base

BASE_CKPT=/content/drive/MyDrive/piper/base/en/en_US/lessac/medium/epoch=2164-step=1355540.ckpt
ls -la "$BASE_CKPT"
```

> Download once, into Drive. Re-downloading 846 MB at the start of every Colab
> session is a waste of your session time.

> ⚠️ **Note the epoch number in the filename — 2164.** You need it in §7. This is
> the single most common way people break their first training run.

---

## 7. The training command

```bash
cd /content/piper1-gpl

BASE_CKPT="/content/drive/MyDrive/piper/base/en/en_US/lessac/medium/epoch=2164-step=1355540.ckpt"
BASE_EPOCH=2164          # ← read this off the checkpoint filename
EXTRA_EPOCHS=1000        # how much fine-tuning you're budgeting
RUN=/content/drive/MyDrive/piper/runs/myvoice

python3 -m piper.train fit \
  --data.voice_name "myvoice" \
  --data.csv_path /content/dataset/metadata.csv \
  --data.audio_dir /content/dataset/wav \
  --data.cache_dir /content/cache \
  --data.config_path "$RUN/config.json" \
  --data.espeak_voice "en-us" \
  --data.batch_size 16 \
  --model.sample_rate 22050 \
  --trainer.default_root_dir "$RUN" \
  --trainer.max_epochs $((BASE_EPOCH + EXTRA_EPOCHS)) \
  --trainer.precision 32 \
  --trainer.accelerator gpu \
  --trainer.devices 1 \
  --trainer.log_every_n_steps 20 \
  --ckpt_path "$BASE_CKPT"
```

### Every flag, explained

| Flag | Value | Why |
|---|---|---|
| `--data.voice_name` | `myvoice` | Goes into the generated `config.json`. Anything you like. |
| `--data.csv_path` | `metadata.csv` | Your **train split only** — not val, not test |
| `--data.audio_dir` | `dataset/wav` | Where column 1 of the CSV is resolved against |
| `--data.cache_dir` | `/content/cache` | Phonemes + trimmed audio. **Local disk, not Drive.** Delete it if you change the CSV or the audio. |
| `--data.config_path` | `$RUN/config.json` | ⚠️ **Written during training.** You need this file at inference time — it pairs with the exported `.onnx`. Put it on Drive so a disconnect can't lose it. |
| `--data.espeak_voice` | `en-us` | Grapheme→phoneme. Must match the base checkpoint's language. See §1 on accents. |
| `--data.batch_size` | `16` | See the table below |
| `--model.sample_rate` | `22050` | Must match your WAVs **and** the `medium` checkpoint |
| `--trainer.max_epochs` | `3164` | ⚠️ **Absolute, not relative.** See the gotcha below. |
| `--trainer.precision` | `32` | The reference Piper training scripts use fp32. `16-mixed` is ~1.6× faster on a T4 but VITS's adversarial training can go unstable. Try it; fall back to 32 if loss goes NaN. |
| `--ckpt_path` | base checkpoint | Fine-tune source. Also how you resume (§8). |

### ⚠️ The `max_epochs` gotcha

`--ckpt_path` is PyTorch Lightning's **full resume** mechanism. It restores model
weights, optimizer state, LR schedulers, **and the epoch/step counters**.

So when you load `epoch=2164-step=1355540.ckpt`, your run *starts* at epoch 2164.
If you set `--trainer.max_epochs 1000`, Lightning sees 2164 > 1000 and **exits
immediately** having trained nothing. It will look like a silent success.

Always set `max_epochs = base_epoch + how_many_more_you_want`. The
`$((BASE_EPOCH + EXTRA_EPOCHS))` in the command above does this for you. Keep
`BASE_EPOCH` accurate when you switch base checkpoints — `ryan` starts at 4641,
not 2164.

### Batch size vs VRAM

| VRAM | Batch size | Notes |
|---|---|---|
| 8 GB | 8 | Drop clips > 12 s |
| **16 GB (T4)** | **16** | Try 20; back off on OOM |
| 24 GB (3090/4090) | 32 | The reference configuration |
| 40 GB+ | 32–48 | Above 32 buys little for a 1,300-clip dataset |

OOM crashes are almost always caused by your **longest** clips, not your average
one. If batch 16 OOMs at 16 GB, drop clips over 12 seconds before you drop the
batch size — you'll keep more throughput.

### Sanity check before the long run

Confirm the plumbing works before you commit hours:

```bash
python3 -m piper.train fit \
  ... same flags ... \
  --trainer.max_epochs $((BASE_EPOCH + 2)) \
  --trainer.limit_train_batches 10
```

This should finish in a couple of minutes and write a checkpoint. If it does,
your CSV, audio paths, sample rate, and checkpoint all line up. Now start the
real run.

Run `python3 -m piper.train fit --help` for the full flag list — it's a Lightning
CLI, so every `Trainer` argument is available under `--trainer.*`.

---

## 8. Checkpointing and surviving disconnects

On free Colab this section is the difference between success and losing a day.

### 8.1 Checkpoint configuration

Lightning's default `ModelCheckpoint` keeps only the last checkpoint. Configure it
explicitly via a config file — at 846 MB each, you can't keep many in a 15 GB
Drive.

```yaml
# ckpt.yaml
trainer:
  callbacks:
    - class_path: lightning.pytorch.callbacks.ModelCheckpoint
      init_args:
        dirpath: /content/drive/MyDrive/piper/runs/myvoice/checkpoints
        filename: "{epoch}-{step}"
        every_n_epochs: 10        # a save costs ~20 s to Drive
        save_top_k: -1            # see the pruning note below
        save_last: true           # always writes last.ckpt — this is your resume point
```

Add `--config ckpt.yaml` to the training command.

`save_top_k: -1` keeps everything, which will blow past 15 GB. Pair it with a
pruning cell you run occasionally — keep every 100th epoch as an evaluation
milestone, plus the two most recent:

```python
# prune.py — keep every-100th-epoch milestones + 2 most recent + last.ckpt
import re, pathlib
d = pathlib.Path("/content/drive/MyDrive/piper/runs/myvoice/checkpoints")
cks = sorted((int(re.search(r"epoch=(\d+)", p.name)[1]), p)
             for p in d.glob("epoch=*.ckpt"))
keep = {p for e, p in cks if e % 100 == 0} | {p for _, p in cks[-2:]}
freed = sum(p.stat().st_size for _, p in cks if p not in keep)
for _, p in cks:
    if p not in keep: p.unlink()
print(f"kept {len(keep)}, freed {freed/2**30:.1f} GB")
```

**Checkpoint every 10 epochs, not every epoch.** Every-epoch saves to Drive spend
more time writing 846 MB than training. Every 10 epochs on a T4 is roughly every
10 minutes — you'd lose at most 10 minutes of work to a disconnect.

### 8.2 Resuming after a disconnect

Re-run cells 1–3 from §5.3 (deps + dataset), then run **the identical training
command with `--ckpt_path` pointed at your own `last.ckpt`**:

```bash
python3 -m piper.train fit \
  ... all the same flags ... \
  --ckpt_path /content/drive/MyDrive/piper/runs/myvoice/checkpoints/last.ckpt
```

Because `--ckpt_path` is a full resume, this picks up at the exact epoch, step,
optimizer state, and LR schedule where it stopped. `--trainer.max_epochs` stays
the same absolute number you computed originally — don't re-add `EXTRA_EPOCHS`
each session, or you'll keep pushing the finish line away.

The only thing you lose is the preprocessing cache on `/content`, which rebuilds
in a few minutes.

### 8.3 A resume wrapper that just works

Drop this in a Colab cell so every session is one click:

```python
import pathlib, subprocess, os

RUN  = pathlib.Path("/content/drive/MyDrive/piper/runs/myvoice")
BASE = "/content/drive/MyDrive/piper/base/en/en_US/lessac/medium/epoch=2164-step=1355540.ckpt"
BASE_EPOCH, EXTRA = 2164, 1000

last = RUN / "checkpoints" / "last.ckpt"
ckpt = str(last) if last.exists() else BASE
print(("RESUMING from " if last.exists() else "STARTING from base "), ckpt)

subprocess.run([
    "python3", "-m", "piper.train", "fit",
    "--config", "/content/ckpt.yaml",
    "--data.voice_name", "myvoice",
    "--data.csv_path", "/content/dataset/metadata.csv",
    "--data.audio_dir", "/content/dataset/wav",
    "--data.cache_dir", "/content/cache",
    "--data.config_path", str(RUN / "config.json"),
    "--data.espeak_voice", "en-us",
    "--data.batch_size", "16",
    "--model.sample_rate", "22050",
    "--trainer.default_root_dir", str(RUN),
    "--trainer.max_epochs", str(BASE_EPOCH + EXTRA),
    "--trainer.precision", "32",
    "--trainer.accelerator", "gpu",
    "--trainer.devices", "1",
    "--ckpt_path", ckpt,
], cwd="/content/piper1-gpl", check=True)
```

**Back up `config.json` the moment training starts.** It is written once, it is
tiny, and without it your `.onnx` is unusable.

---

## 9. Measuring quality

TTS has no single "accuracy" number. What you actually care about decomposes into
three independent axes, and a model can be excellent on one while failing another:

| Axis | Question | Metric |
|---|---|---|
| **Intelligibility** | Can a listener recover the words? | ASR **WER / CER** |
| **Speaker similarity** | Does it sound like *you*? | Speaker-embedding **cosine similarity** |
| **Naturalness** | Does it sound like a human, not a machine? | **UTMOS** (MOS predictor) + listening tests |

Training loss measures none of these well. Build the harness below — it's ~80
lines and it's what turns "I think it sounds better?" into a decision.

### 9.1 Training losses: what to watch, and what they can't tell you

```bash
tensorboard --logdir /content/drive/MyDrive/piper/runs/myvoice
```

In Colab: `%load_ext tensorboard` then `%tensorboard --logdir <path>`.

| Scalar | Meaning | Healthy behaviour |
|---|---|---|
| `loss_mel` | L1 between generated and real mel-spectrograms | **The most informative one.** Should fall steadily, then plateau. |
| `loss_gen_all` | Total generator loss | Noisy. Broad downward trend at best. |
| `loss_disc_all` | Discriminator loss | Should hover, *not* collapse to 0 |
| `loss_kl` | KL divergence, posterior vs prior | Falls then stabilises |
| `loss_dur` | Duration predictor | Falls quickly, then flat |
| `loss_fm` | Feature matching | Gently downward |

**Why you must not early-stop on loss.** VITS is a GAN. The generator and
discriminator are adversaries, so their losses are *relative* scores in a moving
contest, not absolute quality measures. Generator loss can rise while audio
quality improves (the discriminator just got better). Mel loss can plateau while
prosody keeps improving. And losses are not comparable across runs with different
batch sizes or datasets.

Two failure signatures are worth knowing:

- **`loss_disc_all` → 0** — the discriminator has won completely; the generator
  gets no useful gradient. Output goes buzzy. Lower the learning rate or restart
  from an earlier checkpoint.
- **Any loss → NaN** — usually fp16 instability. Restart from the last good
  checkpoint with `--trainer.precision 32`.

Use TensorBoard to confirm training is *healthy*. Use §9.2–9.4 to decide if it's
*good*.

### 9.2 The evaluation harness

Run this at every 100-epoch milestone checkpoint. It exports the checkpoint,
synthesises your held-out test sentences, and scores all three axes.

```python
# evaluate.py — score one checkpoint on intelligibility, similarity, naturalness
import csv, pathlib, subprocess, json, statistics as st
import torch, torchaudio, whisper, jiwer, numpy as np
from whisper.normalizers import EnglishTextNormalizer
from speechbrain.inference.speaker import EncoderClassifier

CKPT     = pathlib.Path("/content/drive/MyDrive/piper/runs/myvoice/checkpoints/epoch=2500-step=...ckpt")
CONFIG   = "/content/drive/MyDrive/piper/runs/myvoice/config.json"
TEST_CSV = "/content/dataset/test.csv"        # heldout_0001.wav|Text ...
REF_DIR  = pathlib.Path("/content/dataset/heldout")
OUT      = pathlib.Path(f"/content/eval/{CKPT.stem}"); OUT.mkdir(parents=True, exist_ok=True)

rows = list(csv.reader(open(TEST_CSV, encoding="utf-8"), delimiter="|"))

# 1. export this checkpoint to ONNX
onnx = OUT / "model.onnx"
subprocess.run(["python3", "-m", "piper.train.export_onnx",
                "--checkpoint", str(CKPT), "--output-file", str(onnx)], check=True)
subprocess.run(["cp", CONFIG, str(onnx) + ".json"], check=True)

# 2. synthesise every held-out sentence
for name, text in rows:
    subprocess.run(["piper", "-m", str(onnx), "-f", str(OUT / name)],
                   input=text.encode(), check=True)

# 3. intelligibility — WER / CER, with real speech as the control
asr, norm = whisper.load_model("medium.en"), EnglishTextNormalizer()
def transcribe(p): return norm(asr.transcribe(str(p), language="en")["text"])
refs  = [norm(t) for _, t in rows]
syn_h = [transcribe(OUT / n)     for n, _ in rows]
real_h= [transcribe(REF_DIR / n) for n, _ in rows]

wer_syn,  cer_syn  = jiwer.wer(refs, syn_h),  jiwer.cer(refs, syn_h)
wer_real, cer_real = jiwer.wer(refs, real_h), jiwer.cer(refs, real_h)

# 4. speaker similarity — ECAPA-TDNN cosine
enc = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb",
                                     savedir="/content/ecapa")
def embed(p):
    w, sr = torchaudio.load(str(p))
    if sr != 16000: w = torchaudio.functional.resample(w, sr, 16000)
    return torch.nn.functional.normalize(enc.encode_batch(w).squeeze(), dim=-1)

sims = [float(embed(OUT / n) @ embed(REF_DIR / n)) for n, _ in rows]
# control: how similar are two of YOUR OWN real recordings? this is the ceiling.
ctrl = [float(embed(REF_DIR / rows[i][0]) @ embed(REF_DIR / rows[i+1][0]))
        for i in range(0, len(rows) - 1, 2)]

# 5. naturalness — UTMOS MOS predictor
mos_model = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True)
def mos(p):
    w, sr = torchaudio.load(str(p))
    return float(mos_model(w, sr))
mos_syn, mos_real = [mos(OUT / n) for n, _ in rows], [mos(REF_DIR / n) for n, _ in rows]

report = {
    "checkpoint": CKPT.name,
    "wer_synth": round(wer_syn, 4),   "wer_real": round(wer_real, 4),
    "cer_synth": round(cer_syn, 4),   "cer_real": round(cer_real, 4),
    "spk_sim":   round(st.mean(sims), 4),
    "spk_sim_p10": round(float(np.percentile(sims, 10)), 4),
    "spk_sim_ceiling": round(st.mean(ctrl), 4),
    "utmos_synth": round(st.mean(mos_syn), 3),
    "utmos_real":  round(st.mean(mos_real), 3),
}
print(json.dumps(report, indent=2))
with open("/content/drive/MyDrive/piper/eval_log.jsonl", "a") as f:
    f.write(json.dumps(report) + "\n")
```

> `pip install openai-whisper jiwer speechbrain torchaudio numpy`

Everything is scored **relative to your own real recordings**, not against
absolute constants. Your real speech defines the ceiling — if your recordings
score UTMOS 3.9, a synthetic voice at 3.9 is a perfect result and chasing 4.5 is
chasing an artifact of the metric.

### 9.3 Target numbers

| Metric | Bad | Usable | Good | Ceiling |
|---|---|---|---|---|
| **WER** (synth) | > 15% | 8–15% | **< 5%**, and within 2 pp of `wer_real` | `wer_real` |
| **CER** (synth) | > 8% | 4–8% | **< 2.5%** | `cer_real` |
| **Speaker sim** (mean cosine) | < 0.55 | 0.55–0.70 | **> 0.75**, and within 0.10 of `spk_sim_ceiling` | `spk_sim_ceiling` (typically 0.80–0.92) |
| **Speaker sim** (10th pct) | < 0.45 | 0.45–0.62 | **> 0.68** | — | 
| **UTMOS** | < 3.0 | 3.0–3.6 | **> 3.7**, or within 0.3 of `utmos_real` | `utmos_real` |

Reference points for calibration: an ECAPA cosine between **different** speakers
is typically 0.05–0.35, so 0.75 is a strong same-speaker score. Real human speech
usually lands at UTMOS 3.8–4.3.

The **10th percentile** speaker similarity matters as much as the mean. A model
that nails 90% of sentences and produces something uncanny on the other 10% has a
fine mean and is unusable in practice.

### 9.4 Listening tests — still the ground truth

Every metric above is a proxy. Run a structured listening test at each milestone;
5 minutes, and it catches things no metric does.

**Fixed probe set** — the same 10 sentences every time, so you're comparing like
with like:

1. A short declarative. *"The meeting starts at nine."*
2. A long, multi-clause sentence — prosody stress test.
3. A question with rising intonation.
4. Dense numbers. *"Call 555 0198 before March 3rd, 2027."*
5. An acronym plus a proper noun. *"The NASA team met Dr. Raghavan in Bengaluru."*
6. Rare/technical vocabulary from your domain.
7. A sentence with a parenthetical aside.
8. Something with emphasis. *"I never said she took the money."*
9. A very short fragment. *"Yes."* — short inputs break weak models.
10. A tongue twister. *"She sees cheese; the sixth sick sheikh's sixth sheep."*

**Blind A/B against the previous milestone.** Randomise which is which, then
judge. Self-assessment of your own voice is biased, so force the blind.

**Score each on three separate 1–5 scales** — mixing them hides regressions:

| | 1 | 3 | 5 |
|---|---|---|---|
| Similarity | Not me | Related voice | Indistinguishable |
| Naturalness | Robotic/buzzy | Clearly TTS but pleasant | Could be a recording |
| Correctness | Words wrong/garbled | Minor mispronunciations | Every word right |

Log every milestone into a table. The point is the *trend*, not any single score.

---

## 10. When to stop

### 10.1 The evaluation schedule

Fine-tuning epochs are counted **on top of** the base checkpoint's epoch, so
"epoch 100" below means `BASE_EPOCH + 100` on the checkpoint filename.

| Fine-tune epoch | What to do | What to expect |
|---|---|---|
| 10 | Listen once | Still mostly the base voice; confirms the pipeline works |
| 50 | Listen | Your timbre is emerging; rough, artifacty |
| 100 | **Full eval harness** | Clearly you. Establishes your baseline numbers. |
| 200, 300, 400… | **Full eval harness every 100** | Steady gains through ~300–500 |
| 300–800 | Most runs converge somewhere in here | Gains become hard to hear |
| 1,000 | Budget exhausted — stop and pick the best | |
| 1,500+ | Only if metrics are *still* climbing | Overfitting risk rises |

### 10.2 The stopping rule

**Stop when all four hold across three consecutive 100-epoch evals:**

1. **Speaker similarity** improved by **< 0.01** total
2. **WER** improved by **< 0.5 percentage points** total
3. **UTMOS** improved by **< 0.05** total
4. **Blind A/B** shows no consistent preference for the newer checkpoint

Three consecutive evals matters — VITS quality is genuinely non-monotonic, and a
single flat interval is noise, not convergence.

**Stop early, regardless of the above, if:**

- Speaker similarity has reached `spk_sim_ceiling − 0.05`. You've hit the ceiling
  your own data defines; more training cannot help.
- Any metric **degrades** across two consecutive evals → overfitting. Go back to
  the best checkpoint and stop.
- `loss_disc_all` collapses toward 0 → adversarial collapse. Restart from the last
  good checkpoint at a lower learning rate.

### 10.3 Ship the best checkpoint, not the last

This is the payoff for logging every eval to `eval_log.jsonl`. The final
checkpoint is frequently *not* the best one.

```python
# pick_best.py — rank logged evals by a composite score
import json
rows = [json.loads(l) for l in open("/content/drive/MyDrive/piper/eval_log.jsonl")]
for r in rows:
    r["score"] = (r["spk_sim"] / r["spk_sim_ceiling"]
                  + (1 - min(r["wer_synth"], 0.5) / 0.5)
                  + r["utmos_synth"] / r["utmos_real"]) / 3
for r in sorted(rows, key=lambda r: -r["score"])[:5]:
    print(f'{r["score"]:.4f}  sim={r["spk_sim"]:.3f}  wer={r["wer_synth"]:.3f}  '
          f'mos={r["utmos_synth"]:.2f}  {r["checkpoint"]}')
```

Take the top 2–3, listen to them blind, ship the winner.

### 10.4 Signs more training won't help

If you've plateaued below target, more epochs are not the answer. Diagnose
instead:

| Symptom | Real cause | Fix |
|---|---|---|
| Similarity plateaus at 0.6–0.7 | Not enough data, or inconsistent data | Record more; re-check inter-session consistency |
| Good on short text, bad on long | Long clips missing from training | Add 8–14 s utterances |
| Numbers/acronyms always wrong | Not covered in the script | Record Blocks D and E (recording script) |
| Persistent background artifact | Baked-in room noise or denoiser artifacts | Re-record; fix the room |
| Prosody flat and lifeless | Monotone reading during recording | Re-record with more natural expression |

---

## 11. Exporting and using the voice

### 11.1 Export to ONNX

```bash
cd /content/piper1-gpl
python3 -m piper.train.export_onnx \
  --checkpoint /content/drive/MyDrive/piper/runs/myvoice/checkpoints/epoch=2600-step=XXXXXX.ckpt \
  --output-file /content/drive/MyDrive/piper/voices/en_US-myvoice-medium.onnx
```

### 11.2 Pair it with the config — don't skip this

A Piper voice is **two files** that must sit side by side with matching names:

```
en_US-myvoice-medium.onnx        # from export_onnx
en_US-myvoice-medium.onnx.json   # the config.json written DURING TRAINING
```

```bash
cp /content/drive/MyDrive/piper/runs/myvoice/config.json \
   /content/drive/MyDrive/piper/voices/en_US-myvoice-medium.onnx.json
```

The naming convention is `<language>-<name>-<quality>.onnx`. The `.json` is the
same name with `.json` appended — note it's `.onnx.json`, not `.json`.

> The config is **not** regenerated by the export step. If you lose the
> `config.json` from training, the `.onnx` is a paperweight — the phoneme→ID map
> and audio settings live in the JSON. Back it up.

### 11.3 Use it

```bash
pip install piper-tts

echo "Hello. This is my own voice, running locally." \
  | piper -m en_US-myvoice-medium.onnx -f out.wav
```

```python
from piper import PiperVoice
import wave

voice = PiperVoice.load("en_US-myvoice-medium.onnx")
with wave.open("out.wav", "wb") as f:
    voice.synthesize_wav("Hello from Python.", f)
```

Useful runtime knobs (no retraining needed):

| Flag | Effect |
|---|---|
| `--length-scale 1.15` | Slower speech (`< 1.0` = faster) |
| `--noise-scale 0.5` | Lower = more stable/monotone, higher = more varied |
| `--noise-w-scale 0.7` | Phoneme duration variability |
| `--sentence-silence 0.3` | Pause length between sentences |

If the voice sounds slightly rushed or slightly unstable, try these **before**
retraining. `--length-scale` in particular fixes a lot of perceived-quality
complaints for free.

It runs comfortably on CPU, including a Raspberry Pi 4 — that's Piper's whole
point.

---

## 12. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Training exits immediately, "success", no progress | `max_epochs` ≤ the base checkpoint's epoch | Set `max_epochs = BASE_EPOCH + N` (§7) |
| `CUDA out of memory` | Batch too large, or a few very long clips | Drop clips > 12 s first; then lower `--data.batch_size` |
| `RuntimeError: size mismatch` on load | `high`/`low` checkpoint with default config | Use a **`medium`** checkpoint |
| Output is metallic/buzzy | Sample-rate mismatch, or too few epochs | Verify all WAVs are 22,050 Hz; train longer |
| Loss becomes `NaN` | fp16 instability, or corrupt/silent WAVs | `--trainer.precision 32`; run `preflight.py` |
| `loss_disc_all` → 0, audio degrades | Adversarial collapse | Restart from last good checkpoint, lower LR |
| Voice sounds like the base, not you | Too few epochs, or too little data | More epochs; verify data actually loaded |
| Specific words mispronounced | espeak-ng grapheme→phoneme | Spell it phonetically in your inference text; check with `espeak-ng --ipa=3 -q` |
| Very slow on Colab | Dataset or cache on the Drive mount | Move both to `/content` (§5.3) |
| Long sentences break down | No long clips in training | Add 8–14 s utterances and retrain |
| `espeak-ng not found` | Missing system package | `apt-get install espeak-ng` |
| `build_monotonic_align.sh` fails | Missing build tools | `apt-get install build-essential cmake ninja-build` |
| Changed the CSV, nothing changed | Stale preprocessing cache | `rm -rf /content/cache` |
| Exported `.onnx` won't load | Missing/mismatched `.onnx.json` | Copy the training `config.json` (§11.2) |
| Drive full mid-run | Checkpoints accumulating | Run `prune.py` (§8.1) |

---

## 13. Consent and responsible use

Cloning your own voice is entirely your call. A few things worth being
deliberate about:

- **Only train on voices you have the right to use.** Your own — fine. Anyone
  else's needs their explicit, informed consent, and in many jurisdictions that's
  a legal requirement, not a courtesy.
- **Voice is increasingly used as an authentication factor.** Banks and helpdesks
  use voiceprints. A good clone of your voice is a credential; treat the `.onnx`
  like a private key.
- **Agree a verbal safe-word with family.** Voice-clone scams targeting relatives
  are common and effective. A shared phrase that a clone wouldn't know is a cheap
  and genuinely effective defence.
- **Disclose synthetic speech** in anything published.
- **Keep the model local.** Piper runs offline, which is a real privacy advantage
  over hosted voice-cloning services — don't give that up by uploading the model
  somewhere.

---

## 14. Sources

- [Piper training documentation (`OHF-Voice/piper1-gpl`)](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/TRAINING.md) — the authoritative reference for the current CLI
- [`OHF-Voice/piper1-gpl`](https://github.com/OHF-Voice/piper1-gpl) — the Piper engine and training code
- [`rhasspy/piper-checkpoints`](https://huggingface.co/datasets/rhasspy/piper-checkpoints) — pre-trained checkpoints (86.8 GB total; download only the voice you need)
- [`rhasspy/piper-recording-studio`](https://github.com/rhasspy/piper-recording-studio) — prompt-by-prompt recording tool
- [espeak-ng language documentation](https://github.com/espeak-ng/espeak-ng/blob/master/docs/languages.md) — available voices; confirms there is no `en-IN`
- [espeak-ng English variants](https://github.com/espeak-ng/espeak-ng/blob/master/docs/languages/gmw/en.md)
- [VITS paper (Kim et al., 2021)](https://arxiv.org/abs/2106.06103) — the architecture Piper uses
- [SpeechBrain ECAPA-TDNN speaker verification](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb) — speaker-similarity scoring
- [UTMOS / SpeechMOS](https://github.com/tarepan/SpeechMOS) — MOS prediction
- [Training a custom Piper TTS voice — CodingKiwi](https://blog.coding.kiwi/training-a-custom-piper-tts-voice/) — community walkthrough
- [PyTorch Lightning Trainer reference](https://lightning.ai/docs/pytorch/stable/common/trainer.html) — every `--trainer.*` flag
