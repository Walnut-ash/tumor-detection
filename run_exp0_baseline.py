import os
import platform
import shutil
from pathlib import Path

os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")

if os.name == "nt":
    platform.machine = lambda: "AMD64"
    platform.system = lambda: "Windows"

from ultralytics import YOLO
from ultralytics.utils import USER_CONFIG_DIR


ROOT = Path(__file__).resolve().parent
MODEL_CFG = ROOT / "ultralytics" / "cfg" / "models" / "v8" / "yolov8.yaml"
DATA_CFG = ROOT / "datasets" / "BrainTumor" / "BrainTumorYolov8" / "data_local.yaml"


def prepare_font():
    target = USER_CONFIG_DIR / "Arial.ttf"
    if target.exists():
        return
    candidates = [
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\Arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy(candidate, target)
            break


def main():
    prepare_font()
    save_dir = ROOT / "runs" / "ablation" / "Exp0_YOLOv8n_baseline"
    resume_ckpt = save_dir / "weights" / "last.pt"
    resume = str(resume_ckpt) if resume_ckpt.exists() else False
    print(f"model={MODEL_CFG}", flush=True)
    print(f"model_source={resume_ckpt if resume else MODEL_CFG}", flush=True)
    print(f"data={DATA_CFG}", flush=True)
    print(f"data_exists={DATA_CFG.exists()}", flush=True)
    print(f"resume={resume}", flush=True)
    train_args = dict(
        data=str(DATA_CFG),
        epochs=100,
        imgsz=640,
        batch=16,
        optimizer="SGD",
        lr0=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        seed=0,
        pretrained=False,
        device=0,
        workers=0,
        cos_lr=True,
        plots=False,
        project=str(ROOT / "runs" / "ablation"),
        name="Exp0_YOLOv8n_baseline",
        exist_ok=True,
    )
    if resume:
        model = YOLO(str(resume_ckpt))
        model.train(**train_args)
        return
    model = YOLO(str(MODEL_CFG))
    model.train(**train_args)


if __name__ == "__main__":
    main()
