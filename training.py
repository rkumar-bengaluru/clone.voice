from google.colab import drive
drive.mount('/content/drive')

from datetime import datetime
from pathlib import Path
import subprocess
import sys
import torch

# ==============================================================================
# ⚙ 1. CONFIGURATION SETTINGS
# ==============================================================================
FORCE_FRESH = True
# Paths inside the Google Colab environment
REPO = Path("/content/piper1-gpl")

USER_NAME = "nitesh"

# DRY RUN TUNING - CHANGE AFTER DRY RUN
EPOCHS = 5 # <-- CHANGE AFTER DRY RUN: set to 15 for 400 samples
DATASET = Path(f"/content/drive/MyDrive/piper/datasets/{USER_NAME}/small30/dataset")  
BATCH_SIZE = 2 # <-- CHANGE AFTER DRY RUN: set to 4 for 400 samples
NUM_TEST = 2 # <-- CHANGE AFTER DRY RUN: set to 10 for 400 samples

CACHE = Path("/content/cache")

# Persistent paths on your Google Drive
DRIVE = Path("/content/drive/MyDrive/piper")

# Dynamic naming setup based on current date
current_date = datetime.now().strftime('%Y-%m-%d')
RUN_NAME = f'{USER_NAME}_{current_date}' # <-- CHANGE AFTER DRY RUN: remove _DRYRUN -> f'myvoice_{current_date}'

RUN = DRIVE / "runs" / RUN_NAME
CHECKPOINTS = RUN / "checkpoints"
CONFIG = Path("/content") / f"{RUN_NAME}.yaml"
LAST = CHECKPOINTS / "last.ckpt"

# YOUR exact requested structure
BASE_CHECKPOINT_DIR = DRIVE / "base"
BASE_CHECKPOINT_FILE = BASE_CHECKPOINT_DIR / "en" / "en_US" / "ryan" / "medium" / "epoch=4641-step=3104302.ckpt"

# ==============================================================================
# 🔍 2. PRE-FLIGHT VALIDATION FUNCTION
# ==============================================================================
def validate_prerequisites():
    print("====== 🛑 STEP 1: RUNNING PRE-FLIGHT VALIDATION ======")
    validation_passed = True

    if not DRIVE.is_dir():
        print("❌ Error: Google Drive is not mounted or the '/piper' folder is missing.")
        print(" -> Run this in a cell above: from google.colab import drive; drive.mount('/content/drive')")
        validation_passed = False
    else:
        print("✅ Google Drive mount and '/piper' folder detected.")

    if not (DATASET / "metadata.csv").is_file():
        print(f"❌ Error: Dataset missing! Could not find 'metadata.csv' at: {DATASET / 'metadata.csv'}")
        validation_passed = False
    else:
        print("✅ Local dataset 'metadata.csv' verified.")

    if not (DATASET / "wav").is_dir():
        print(f"❌ Error: Audio folder missing! Could not find 'wav' directory at: {DATASET / 'wav'}")
        validation_passed = False
    else:
        wav_count = len(list((DATASET / "wav").glob("*.wav")))
        print(f"✅ Local audio 'wav' directory verified ({wav_count} files).")
        if wav_count < 10:
            print("⚠️ Tiny dataset detected - using dry-run settings")

    if not torch.cuda.is_available():
        print("❌ Error: GPU Not Enabled!")
        print(" -> Go to: Runtime > Change runtime type > Select 'T4 GPU'")
        validation_passed = False
    else:
        print(f"✅ GPU Acceleration active: {torch.cuda.get_device_name(0)}")

    if not validation_passed:
        print("\n🚨 CRITICAL ERROR: Structural checks failed.")
        sys.exit("Execution halted: Prerequisites validation failed.")

    print("✅ Structural validation checks passed!")

    for folder in (RUN, CHECKPOINTS, CACHE / RUN_NAME, BASE_CHECKPOINT_FILE.parent):
        folder.mkdir(parents=True, exist_ok=True)

    print(f" Target Run Folder: {RUN}\n")

validate_prerequisites()

# ==============================================================================
# 📦 3. HUGGING FACE BASE DOWNLOAD & DEPENDENCIES SETUP
# ==============================================================================
print("====== 🛠 STEP 2: RUNNING ENVIRONMENT SETUP ======")

if not BASE_CHECKPOINT_FILE.is_file():
    print(f"Base checkpoint missing at {BASE_CHECKPOINT_FILE}. Downloading...")
    try:
        from huggingface_hub import hf_hub_download
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "huggingface_hub"])
        from huggingface_hub import hf_hub_download

    print("Downloading official base English model...")
    try:
        downloaded_path = hf_hub_download(
            repo_id="rhasspy/piper-checkpoints",
            repo_type="dataset",
            filename="en/en_US/ryan/medium/epoch=4641-step=3104302.ckpt",
            local_dir=str(BASE_CHECKPOINT_DIR),
        )
        print(f"✅ Base checkpoint downloaded to: {downloaded_path}")
    except Exception as e:
        print(f"❌ Error downloading base checkpoint: {e}")
        sys.exit("Execution halted: Unable to download base checkpoint.")
else:
    print(f"✅ Base checkpoint already present at: {BASE_CHECKPOINT_FILE}")

def run_logged(args, cwd=None, log_path=None):
    log_path = Path(log_path or RUN / 'setup.log')
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open('a', encoding='utf-8') as log:
        process = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in process.stdout:
            print(line, end='', flush=True)
            log.write(line)
            log.flush()
        status = process.wait()
    if status:
        raise RuntimeError(f'Setup command failed with exit code {status}. Check log: {log_path}')

print("Installing system dependencies...")
run_logged(['apt-get', 'update', '-y'])
run_logged(['apt-get', 'install', '-y', 'build-essential', 'cmake', 'ninja-build', 'espeak-ng', 'ffmpeg'])

if not REPO.exists():
    print("Cloning Piper Repository...")
    run_logged(['git', 'clone', 'https://github.com/OHF-Voice/piper1-gpl.git', str(REPO)])
else:
    print("✅ Piper repo already cloned, pulling latest...")
    run_logged(['git', 'pull'], cwd=REPO)

print("Installing Python core libraries...")
run_logged([sys.executable, '-m', 'pip', 'install', 'scikit-build', 'onnx', 'onnxscript', 'soundfile', 'numpy'])

print("Compiling Piper dependencies...")
run_logged([sys.executable, '-m', 'pip', 'install', '-e', '.[train]'], cwd=REPO)
run_logged(['bash', 'build_monotonic_align.sh'], cwd=REPO)
run_logged([sys.executable, 'setup.py', 'build_ext', '--inplace'], cwd=REPO)

commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip()
(RUN / 'source_commit.txt').write_text(commit + '\n')
print("✅ Environment setup completed successfully.\n")

# ==============================================================================
# 🏋 4. PIPER TRAINING LOOP RUNNER
# ==============================================================================
print("====== 🚀 STEP 3: INITIALIZING TRAINING LOOP ======")

if FORCE_FRESH and LAST.is_file():
    print(f"🗑️ FORCE_FRESH=True -> Deleting old checkpoint: {LAST}")
    LAST.unlink()
    for old_ckpt in CHECKPOINTS.glob("epoch=*.ckpt"):
        old_ckpt.unlink()

CONFIG.write_text(
    f"""trainer:
  default_root_dir: "{RUN}"
  max_epochs: {EPOCHS}
  precision: 32
  accelerator: gpu
  devices: 1
  log_every_n_steps: 10
  enable_progress_bar: false
  callbacks:
    - class_path: lightning.pytorch.callbacks.ModelCheckpoint
      init_args:
        dirpath: "{CHECKPOINTS}"
        filename: "epoch={{epoch}}-step={{step}}"
        auto_insert_metric_name: false
        monitor: null
        save_top_k: 1
        save_last: true
        every_n_epochs: 1
        save_on_train_epoch_end: true
""",
    encoding="utf-8",
)

bootstrap = """
import piper.train.__main__ as training
training._DEFAULT_CALLBACKS = [c for c in training._DEFAULT_CALLBACKS if 'ModelCheckpoint' not in str(c)]
training.main()
"""

command = [
    sys.executable, "-u", "-c", bootstrap, "fit",
    "--config", str(CONFIG),
    "--seed_everything", "42",
    "--data.voice_name", RUN_NAME,
    "--data.csv_path", str(DATASET / "metadata.csv"),
    "--data.audio_dir", str(DATASET / "wav"),
    "--data.cache_dir", str(CACHE / RUN_NAME),
    "--data.config_path", str(RUN / "config.json"),
    "--data.espeak_voice", "en-us",
    "--data.batch_size", str(BATCH_SIZE),
    "--data.num_test_examples", str(NUM_TEST),
    "--data.validation_split", "0.0", # <-- CHANGE AFTER DRY RUN: delete this line OR set to 0.05 for 400 samples
    "--model.sample_rate", "22050",
    "--model.mos_metric", "none",
    "--model.lr_final_ratio", "1.0",
    "--trainer.default_root_dir", str(RUN),
    "--trainer.max_epochs", str(EPOCHS),
    "--trainer.precision", "32",
    "--trainer.accelerator", "gpu",
    "--trainer.devices", "1",
    "--trainer.log_every_n_steps", "10",
    "--trainer.enable_progress_bar", "false",
]

if LAST.is_file() and not FORCE_FRESH:
    command += ["--ckpt_path", str(LAST)]
    print(f"🔄 Resuming YOUR voice training from: {LAST}")
else:
    if not BASE_CHECKPOINT_FILE.is_file():
        print(f"❌ Base checkpoint missing at: {BASE_CHECKPOINT_FILE}")
        sys.exit("Base checkpoint not found")
    command += ["--model.warmstart_ckpt", str(BASE_CHECKPOINT_FILE)]
    print(f"🌱 Fresh start warmstarted FROM base: {BASE_CHECKPOINT_FILE}")
    print(f" Your new voice will be saved TO: {LAST}")

LOG = RUN / "training.log"
print(f"Streaming logs to -> {LOG}\n")

with LOG.open("a", encoding="utf-8") as log:
    process = subprocess.Popen(
        command,
        cwd=str(REPO),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    try:
        for line in process.stdout:
            print(line, end="", flush=True)
            log.write(line)
            log.flush()
        exit_code = process.wait()
    except KeyboardInterrupt:
        print("\n⚠ Training paused by user. Saving state...")
        process.terminate()
        process.wait()
        raise

if exit_code!= 0:
    raise RuntimeError(f"Training failed with exit code {exit_code}. See log: {LOG}")

assert LAST.is_file(), f"Training finished but missing: {LAST}"
assert (RUN / "config.json").is_file(), "config.json missing."

print("\n🎉 DRY RUN SUCCESSFUL" if "DRYRUN" in RUN_NAME else "\n🎉 TRAINING SUCCESSFUL")
print(f"🏆 Checkpoint: {LAST}")
print(f"📄 Config: {RUN / 'config.json'}")
for path in sorted(CHECKPOINTS.glob("*.ckpt")):
    print(" ", path.name)

print("\n---- NEXT STEPS AFTER DRY RUN ----")
print("1. Change DATASET to your 400 folder")
print("2. EPOCHS = 15, BATCH_SIZE = 4, NUM_TEST = 10")
print("3. Remove RUN_NAME _DRYRUN and delete validation_split line")
print("4. Keep FORCE_FRESH = True for first real run")