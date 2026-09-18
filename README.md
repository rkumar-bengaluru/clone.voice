# Docs

Custom-training [Piper TTS](https://github.com/OHF-Voice/piper1-gpl) on your own
voice, start to finish, on a zero-cost GPU.

| Document | What's in it |
|---|---|
| **[piper-voice-cloning-guide.md](./piper-voice-cloning-guide.md)** | The main guide: how much audio to record, recording protocol, dataset prep, hardware & cost, training command, checkpointing on free Colab, measuring quality, when to stop, export. |
| **[recording-script.md](./recording-script.md)** | The sentences to read — 373 hand-authored training prompts + a 60-sentence held-out test set + a script to top up to ~1,300 from a public-domain corpus, plus a phonetic-coverage checker. |

## The short version

1. **Record ~2 hours** (~1,300 utterances) of clean, consistent speech — same
   mic, same room, same gain, every session. Hold out 60 sentences for testing.
2. **Fine-tune** `en_US-lessac-medium` rather than training from scratch. Roughly
   10–16 GPU-hours on a free Colab T4, or ~$2 on a rented RTX 3090.
3. **Measure** three separate things: intelligibility (ASR word error rate),
   speaker similarity (ECAPA cosine vs. your real held-out recordings), and
   naturalness (UTMOS). Do not stop on training loss — it's a GAN, and the loss
   curve won't tell you.
4. **Stop** when all three plateau across three consecutive evaluations, then
   ship the best-scoring checkpoint, not the last one.

## Three things that trip people up

- **Most Piper tutorials online are out of date.** They document the deprecated
  `python3 -m piper_train` CLI. The current toolchain is
  `python3 -m piper.train fit`, with entirely different flags.
- **`--ckpt_path` restores the epoch counter.** Loading a checkpoint named
  `epoch=2164-...` starts your run at epoch 2164, so `--trainer.max_epochs 1000`
  makes training exit immediately while looking like a success. Set
  `max_epochs = base_epoch + extra`.
- **Only `medium` (22.05 kHz) checkpoints work** without editing the audio
  config. A `high` checkpoint will crash or produce metallic output.
