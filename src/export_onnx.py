# export to onnx
import sys
from pathlib import Path
import subprocess
import shutil
from datetime import datetime

USER_NAME = "rupak"

ROOT = Path("/content/piper1-gpl")
DRIVE = Path("/content/drive/MyDrive/piper")
current_date = datetime.now().strftime('%Y-%m-%d')
RUN_NAME = f'{USER_NAME}_{current_date}'
RUN = DRIVE / "runs" / RUN_NAME

# Your current dry run
VOICES = DRIVE / "voices" / RUN_NAME
VOICES.mkdir(parents=True, exist_ok=True)

CKPT = RUN / "checkpoints/last.ckpt"
MODEL = VOICES / f"{RUN.name}.onnx"

print(f"Checkpoint: {CKPT} exists={CKPT.is_file()}")
print(f"Exporting to: {MODEL}")

assert CKPT.is_file(), f"Missing checkpoint: {CKPT}"

bootstrap = """
import torch
import runpy

original_export = torch.onnx.export

def legacy_export(*args, **kwargs):
    kwargs["dynamo"] = False
    return original_export(*args, **kwargs)

torch.onnx.export = legacy_export
runpy.run_module("piper.train.export_onnx", run_name="__main__")
"""

result = subprocess.run(
    [
        sys.executable, "-c", bootstrap,
        "--checkpoint", str(CKPT),
        "--output-file", str(MODEL),
    ],
    cwd=str(ROOT),
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
)

print(result.stdout[-10000:])
if result.returncode!= 0:
    print("❌ Export failed")
    print(result.stdout)
else:
    print("✅ Export command returned 0")

    # Copy config.json -> onnx.json
    shutil.copy2(RUN / "config.json", str(MODEL) + ".json")

    print(f"\n✅ Export complete: {MODEL}")
    print(f"Model size: {MODEL.stat().st_size / 1_000_000:.1f} MB")
    print(f"JSON: {str(MODEL)+'.json'} exists={Path(str(MODEL)+'.json').exists()}")

    # Test it
    from IPython.display import Audio, display
    test_text = "Hi There I am Avanta PMO Agent, how can i help you today, you can ask me about the avanta projects and i am more than happy to help you with that?"
    test_wav = "/content/test_dry.wav"
    script = """
import sys, wave, numpy as np
from piper import PiperVoice
np.random.seed(42)
voice = PiperVoice.load(sys.argv[1])
with wave.open(sys.argv[2], "wb") as wav:
    voice.synthesize_wav(sys.argv[3], wav)
"""
    subprocess.run([sys.executable, "-c", script, str(MODEL), test_wav, test_text], cwd=str(ROOT))
    display(Audio(filename=test_wav))