from pathlib import Path

from ablation_common import ROOT, run_experiment


EXPERIMENTS = [
    ("Exp1_Lightweight_Backbone", ROOT / "ultralytics" / "cfg" / "models" / "NeuroLite-YOLO" / "yolov8n_DIRB.yaml"),
    ("Exp2_SCSA", ROOT / "ultralytics" / "cfg" / "models" / "NeuroLite-YOLO" / "yolov8n_DIRB_SCSA.yaml"),
    ("Exp3_DySample", ROOT / "ultralytics" / "cfg" / "models" / "NeuroLite-YOLO" / "yolov8n_DIRB_SCSA_DySample.yaml"),
]


def main():
    for name, model_cfg in EXPERIMENTS:
        run_experiment(Path(model_cfg), name)


if __name__ == "__main__":
    main()
