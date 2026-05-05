import gc
import os
import platform
import shutil
from pathlib import Path

os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")

if os.name == "nt":
    platform.machine = lambda: "AMD64"
    platform.system = lambda: "Windows"

import psutil

from ultralytics import YOLO
from ultralytics.utils import USER_CONFIG_DIR


ROOT = Path(__file__).resolve().parent
DATA_CFG = ROOT / "datasets" / "BrainTumor" / "BrainTumorYolov8" / "data_local.yaml"


def _env_flag(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    return int(value) if value is not None else default


def _print_memory_status(tag: str):
    vm = psutil.virtual_memory()
    sm = psutil.swap_memory()
    print(
        f"[{tag}] RAM available={vm.available / 1024 ** 3:.2f}GB / total={vm.total / 1024 ** 3:.2f}GB, "
        f"swap used={sm.used / 1024 ** 3:.2f}GB / total={sm.total / 1024 ** 3:.2f}GB",
        flush=True,
    )


def prepare_font():
    target = USER_CONFIG_DIR / "Arial.ttf"
    if target.exists():
        return
    for candidate in (Path(r"C:\Windows\Fonts\arial.ttf"), Path(r"C:\Windows\Fonts\Arial.ttf")):
        if candidate.exists():
            USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy(candidate, target)
            return


def run_experiment(model_cfg: Path, name: str):
    prepare_font()
    gc.collect()
    _print_memory_status("before_train")
    save_dir = ROOT / "runs" / "ablation" / name
    resume_ckpt = save_dir / "weights" / "last.pt"
    resume = str(resume_ckpt) if _env_flag("ABLATION_RESUME", True) and resume_ckpt.exists() else False
    model_source = model_cfg
    train_batch = _env_int("ABLATION_BATCH", 16)
    train_imgsz = _env_int("ABLATION_IMGSZ", 640)
    train_workers = _env_int("ABLATION_WORKERS", 0)
    print(f"model={model_cfg}", flush=True)
    print(f"model_source={model_source}", flush=True)
    print(f"resume_ckpt_exists={resume_ckpt.exists()}", flush=True)
    print(f"data={DATA_CFG}", flush=True)
    print(f"data_exists={DATA_CFG.exists()}", flush=True)
    print(
        f"train_args=batch={train_batch}, imgsz={train_imgsz}, workers={train_workers}, resume={resume}",
        flush=True,
    )
    model = YOLO(str(model_source))
    model.train(
        data=str(DATA_CFG),
        epochs=100,
        imgsz=train_imgsz,
        batch=train_batch,
        optimizer="SGD",
        lr0=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        seed=0,
        pretrained=False,
        device=0,
        workers=train_workers,
        cos_lr=True,
        plots=False,
        project=str(ROOT / "runs" / "ablation"),
        name=name,
        exist_ok=True,
        resume=resume,
    )
