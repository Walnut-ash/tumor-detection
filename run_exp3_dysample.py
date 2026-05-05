from pathlib import Path

from ablation_common import ROOT, run_experiment


MODEL_CFG = ROOT / "ultralytics" / "cfg" / "models" / "NeuroLite-YOLO" / "yolov8n_DIRB_SCSA_DySample.yaml"


if __name__ == "__main__":
    run_experiment(Path(MODEL_CFG), "Exp3_DySample")
