import os
import sys
import time
from pathlib import Path

print("Starting app.py...", flush=True)

try:
    import cv2
    print(f"OpenCV version: {cv2.__version__}", flush=True)
except ImportError as e:
    print(f"Failed to import cv2: {e}", flush=True)
    cv2 = None

try:
    import torch
    print(f"Torch version: {torch.__version__}", flush=True)
except ImportError as e:
    print(f"Failed to import torch: {e}", flush=True)
    torch = None

try:
    import gradio as gr
    print(f"Gradio version: {gr.__version__}", flush=True)
except ImportError as e:
    print(f"Failed to import gradio: {e}", flush=True)
    gr = None

sys.path.append(os.getcwd())

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
WEIGHTS_CANDIDATES = [
    ROOT / "runs" / "ablation" / "Exp1_Lightweight_Backbone" / "weights" / "best.pt",
    ROOT / "runs" / "ablation" / "Exp0_YOLOv8n_baseline" / "weights" / "best.pt",
    ROOT / "ultralytics" / "runs" / "train" / "DyUpSample-AdamW" / "weights" / "best.pt",
]
WEIGHTS_PATH = next((str(path) for path in WEIGHTS_CANDIDATES if path.exists()), str(WEIGHTS_CANDIDATES[0]))
DATASET_ROOT = ROOT / "datasets" / "BrainTumor" / "BrainTumorYolov8"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


def collect_dataset_images_by_split():
    images = {}
    for split in ("train", "valid", "test"):
        split_dir = DATASET_ROOT / split / "images"
        if not split_dir.exists():
            images[split] = []
            continue
        split_paths = [p for p in split_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS]
        split_paths.sort()
        images[split] = [(str(p.relative_to(DATASET_ROOT)).replace("\\", "/"), str(p)) for p in split_paths]
    return images


def load_dataset_image(image_path):
    if not image_path or cv2 is None:
        return None
    image = cv2.imread(image_path)
    if image is None:
        return None
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


DATASET_IMAGES = collect_dataset_images_by_split()
DATASET_COUNTS = {k: len(v) for k, v in DATASET_IMAGES.items()}
DEFAULT_SPLIT = "test" if DATASET_COUNTS.get("test", 0) else "valid" if DATASET_COUNTS.get("valid", 0) else "train"


def first_image_path(split):
    choices = DATASET_IMAGES.get(split, [])
    return choices[0][1] if choices else None


print(f"Loading model from {WEIGHTS_PATH}...", flush=True)
try:
    model = YOLO(WEIGHTS_PATH)
    print("Model loaded successfully!", flush=True)
except Exception as e:
    print(f"Error loading model: {e}", flush=True)
    model = None


def detect_tumor(image, conf_threshold, iou_threshold):
    if model is None:
        return image, "模型加载失败，无法执行检测。"
    if image is None:
        return None, "请先从数据集中选择图像，或手动上传一张图像。"

    start_time = time.perf_counter()
    results = model(image, conf=conf_threshold, iou=iou_threshold)
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    result = results[0]
    res_plotted = result.plot()

    if cv2 is None:
        return None, "OpenCV 不可用，无法渲染检测结果。"
    res_plotted = cv2.cvtColor(res_plotted, cv2.COLOR_BGR2RGB)

    boxes = result.boxes
    box_count = len(boxes) if boxes is not None else 0
    lines = [
        "检测结果摘要",
        f"- 检出目标数：{box_count}",
        f"- 置信度阈值：{conf_threshold:.2f}",
        f"- IoU 阈值：{iou_threshold:.2f}",
        f"- 单张图像推理耗时：{elapsed_ms:.1f} ms",
    ]

    if boxes is not None and box_count > 0:
        lines.append("")
        lines.append("目标明细")
        for index, box in enumerate(boxes, start=1):
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            xyxy = box.xyxy[0].tolist()
            cls_name = model.names[cls_id] if hasattr(model, "names") else str(cls_id)
            lines.append(
                f"{index}. 类别={cls_name}，置信度={conf:.2f}，"
                f"位置=[{xyxy[0]:.0f}, {xyxy[1]:.0f}, {xyxy[2]:.0f}, {xyxy[3]:.0f}]"
            )
    else:
        lines.append("")
        lines.append("未检测到目标。")

    return res_plotted, "\n".join(lines)


def update_dataset_choices(split):
    choices = DATASET_IMAGES.get(split, [])
    value = first_image_path(split)
    image = load_dataset_image(value)
    return (
        gr.update(choices=choices, value=value),
        image,
        image,
        None,
        "",
    )


def load_dataset_to_input(split, image_path):
    del split
    image = load_dataset_image(image_path)
    return image, image


def set_current_from_upload(image):
    return image


def clear_all():
    default_path = first_image_path(DEFAULT_SPLIT)
    default_image = load_dataset_image(default_path)
    return (
        gr.update(value=DEFAULT_SPLIT),
        gr.update(choices=DATASET_IMAGES.get(DEFAULT_SPLIT, []), value=default_path),
        default_image,
        None,
        None,
        "",
    )


print("Creating Gradio interface...", flush=True)
CSS = """
.gradio-container {background: linear-gradient(135deg, #f4f8fb 0%, #eef6f2 100%);}
.app-header {padding: 18px 20px; border: 1px solid rgba(28,72,98,.10); border-radius: 16px; background: rgba(255,255,255,.88); box-shadow: 0 10px 30px rgba(42,79,107,.08);}
.app-title {font-size: 28px; font-weight: 800; margin: 0; color: #17364d;}
.app-subtitle {margin: 8px 0 0 0; color: #34566f; line-height: 1.6;}
.app-meta {margin: 10px 0 0 0; font-size: 13px; color: #56758a; line-height: 1.6;}
"""

with gr.Blocks(title="NeuroLite-YOLO Brain Tumor Detection") as demo:
    gr.HTML(
        f"""
        <div class="app-header">
          <div class="app-title">NeuroLite-YOLO 脑肿瘤检测可视化系统</div>
          <div class="app-subtitle">面向脑肿瘤目标检测任务的交互式演示平台，支持数据集样本浏览、图像上传、阈值调节与结果可视化分析。</div>
          <div class="app-meta">模型权重：{Path(WEIGHTS_PATH).name} | 数据集划分统计：train {DATASET_COUNTS.get("train", 0)} 张，valid {DATASET_COUNTS.get("valid", 0)} 张，test {DATASET_COUNTS.get("test", 0)} 张</div>
        </div>
        """
    )

    current_image = gr.State(load_dataset_image(first_image_path(DEFAULT_SPLIT)))

    with gr.Row():
        with gr.Column(scale=5):
            with gr.Tabs():
                with gr.Tab("数据集选图"):
                    split_radio = gr.Radio(
                        choices=["train", "valid", "test"],
                        value=DEFAULT_SPLIT,
                        label="数据划分",
                    )
                    image_selector = gr.Dropdown(
                        choices=DATASET_IMAGES.get(DEFAULT_SPLIT, []),
                        label="选择数据集图像（支持搜索）",
                        value=first_image_path(DEFAULT_SPLIT),
                    )
                    dataset_image = gr.Image(
                        type="numpy",
                        label="当前输入图像预览",
                        value=load_dataset_image(first_image_path(DEFAULT_SPLIT)),
                        height=340,
                    )

                with gr.Tab("手动上传"):
                    upload_image = gr.Image(type="numpy", label="上传待检测图像", height=400)

            with gr.Accordion("检测参数设置", open=True):
                conf_slider = gr.Slider(minimum=0.0, maximum=1.0, value=0.25, step=0.01, label="置信度阈值（conf）")
                iou_slider = gr.Slider(minimum=0.0, maximum=1.0, value=0.45, step=0.01, label="IoU 阈值（iou）")

            with gr.Row():
                detect_btn = gr.Button("开始检测", variant="primary")
                clear_btn = gr.Button("重置界面")

        with gr.Column(scale=5):
            output_image = gr.Image(label="检测结果可视化", height=420)
            output_text = gr.Textbox(label="检测报告", lines=12)

    split_radio.change(
        fn=update_dataset_choices,
        inputs=[split_radio],
        outputs=[image_selector, dataset_image, current_image, output_image, output_text],
    )
    image_selector.change(
        fn=load_dataset_to_input,
        inputs=[split_radio, image_selector],
        outputs=[dataset_image, current_image],
    )
    upload_image.change(fn=set_current_from_upload, inputs=[upload_image], outputs=[current_image])

    detect_btn.click(
        fn=detect_tumor,
        inputs=[current_image, conf_slider, iou_slider],
        outputs=[output_image, output_text],
    )
    clear_btn.click(
        fn=clear_all,
        inputs=[],
        outputs=[split_radio, image_selector, dataset_image, upload_image, output_image, output_text],
    )

if __name__ == "__main__":
    print("Launching Gradio app...", flush=True)
    demo.launch(server_name="127.0.0.1", share=False, prevent_thread_lock=True, theme=gr.themes.Soft(), css=CSS)
    print("Demo launched. Running forever...", flush=True)
    while True:
        time.sleep(1)
