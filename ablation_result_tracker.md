# Ablation Result Tracker

## 1. Experiment Progress

| ID | Experiment | Model Config | Train Script | Status | Train Epochs | Best Weight | Val Result | Test Result | Notes |
|---|---|---|---|---|---:|---|---|---|---|
| Exp0 | YOLOv8n Baseline | `ultralytics/cfg/models/v8/yolov8.yaml` | `run_exp0_baseline.py` | In progress | 6 / 50 | `runs/ablation/Exp0_YOLOv8n_baseline/weights/best.pt` | Partial | Pending | Interrupted once by host memory pressure |
| Exp1 | Lightweight Backbone | `ultralytics/cfg/models/NeuroLite-YOLO/yolov8n_DIRB.yaml` | `run_exp1_lightweight_backbone.py` | Not completed | 0 / 50 | Pending | Pending | Pending | Existing run directory looks like an older incomplete attempt |
| Exp2 | + SCSA | `ultralytics/cfg/models/NeuroLite-YOLO/yolov8n_DIRB_SCSA.yaml` | `run_exp2_scsa.py` | Not started | 0 / 50 | Pending | Pending | Pending |  |
| Exp3 | + DySample | `ultralytics/cfg/models/NeuroLite-YOLO/yolov8n_DIRB_SCSA_DySample.yaml` | `run_exp3_dysample.py` | Not started | 0 / 50 | Pending | Pending | Pending |  |

## 2. Validation / Test Log

Fill this section after each run finishes training and after each `validate_ablation_result.py` execution.

| Experiment | Split | Precision | Recall | mAP50 | mAP50-95 | Best Epoch | Weights Path | Result Dir | Notes |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| Exp0_YOLOv8n_baseline | val | 0.31761 | 0.53803 | 0.33987 | 0.18799 | 6 | `runs/ablation/Exp0_YOLOv8n_baseline/weights/best.pt` | `runs/ablation/Exp0_YOLOv8n_baseline` | Current partial result from interrupted training |
| Exp0_YOLOv8n_baseline | test |  |  |  |  |  | `runs/ablation/Exp0_YOLOv8n_baseline/weights/best.pt` | `runs/ablation_val/Exp0_YOLOv8n_baseline` | Pending |
| Exp1_Lightweight_Backbone | val |  |  |  |  |  | `runs/ablation/Exp1_Lightweight_Backbone/weights/best.pt` | `runs/ablation/Exp1_Lightweight_Backbone` | Pending |
| Exp1_Lightweight_Backbone | test |  |  |  |  |  | `runs/ablation/Exp1_Lightweight_Backbone/weights/best.pt` | `runs/ablation_val/Exp1_Lightweight_Backbone` | Pending |
| Exp2_SCSA | val |  |  |  |  |  | `runs/ablation/Exp2_SCSA/weights/best.pt` | `runs/ablation/Exp2_SCSA` | Pending |
| Exp2_SCSA | test |  |  |  |  |  | `runs/ablation/Exp2_SCSA/weights/best.pt` | `runs/ablation_val/Exp2_SCSA` | Pending |
| Exp3_DySample | val |  |  |  |  |  | `runs/ablation/Exp3_DySample/weights/best.pt` | `runs/ablation/Exp3_DySample` | Pending |
| Exp3_DySample | test |  |  |  |  |  | `runs/ablation/Exp3_DySample/weights/best.pt` | `runs/ablation_val/Exp3_DySample` | Pending |

## 3. Paper Table Draft

Use this table for the final paper ablation section.

| Method | Lightweight Backbone | SCSA | DySample | Precision | Recall | mAP50 | mAP50-95 | Params / FLOPs | Remarks |
|---|---|---|---|---:|---:|---:|---:|---|---|
| YOLOv8n Baseline | No | No | No |  |  |  |  |  |  |
| Exp1 | Yes | No | No |  |  |  |  |  |  |
| Exp2 | Yes | Yes | No |  |  |  |  |  |  |
| Exp3 | Yes | Yes | Yes |  |  |  |  |  |  |

## 4. Recommended Run Order

```powershell
$env:ABLATION_BATCH="1"
$env:ABLATION_IMGSZ="416"
$env:ABLATION_WORKERS="0"

python run_exp0_baseline.py
python run_exp1_lightweight_backbone.py
python run_exp2_scsa.py
python run_exp3_dysample.py
```

## 5. Recommended Validation Commands

```powershell
python validate_ablation_result.py runs\ablation\Exp0_YOLOv8n_baseline\weights\best.pt
python validate_ablation_result.py runs\ablation\Exp1_Lightweight_Backbone\weights\best.pt
python validate_ablation_result.py runs\ablation\Exp2_SCSA\weights\best.pt
python validate_ablation_result.py runs\ablation\Exp3_DySample\weights\best.pt
```
