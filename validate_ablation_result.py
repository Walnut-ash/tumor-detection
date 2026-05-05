import os
import platform
import sys
from pathlib import Path

if os.name == "nt":
    platform.machine = lambda: "AMD64"
    platform.system = lambda: "Windows"

from ultralytics import YOLO

from ablation_common import DATA_CFG, ROOT, prepare_font


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python validate_ablation_result.py <weights.pt>")

    weights = Path(sys.argv[1]).resolve()
    prepare_font()
    print(f"weights={weights}", flush=True)
    print(f"data={DATA_CFG}", flush=True)
    model = YOLO(str(weights))
    model.val(
        data=str(DATA_CFG),
        split="test",
        imgsz=640,
        batch=16,
        conf=0.25,
        iou=0.45,
        device=0,
        project=str(ROOT / "runs" / "ablation_val"),
        name=weights.parent.parent.name,
        exist_ok=True,
    )


if __name__ == "__main__":
    main()
