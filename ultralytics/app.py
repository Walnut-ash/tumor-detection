# 导入 streamlit 库，并简写为 st，用于创建 Web 应用界面
import streamlit as st
# 导入 cv2 库 (OpenCV)，用于图像处理
import cv2
# 导入 numpy 库，并简写为 np，用于数值计算和数组操作
import numpy as np
# 从 PIL (Pillow) 库导入 Image 模块，用于图像文件操作
from PIL import Image
# 从 ultralytics 库导入 YOLO 类，用于执行对象检测
from ultralytics import YOLO
# 导入 tempfile 模块，用于创建临时文件
import tempfile
# 导入 time 模块，用于计时
import time

# --- 页面基础配置 ---
st.set_page_config(
    page_title="XMedical - 智能影像分析",  # 浏览器选项卡标题
    page_icon="🔬",                     # 浏览器选项卡图标 (显微镜或听诊器 🩺 可能更合适)
    layout="wide"                      # 页面布局为宽屏
)

# --- 应用主标题和描述 ---
st.title("XMedical - 轻量级医学影像智能分析系统")
st.markdown("###### 利用先进 AI 技术，辅助分析医学影像（如脑部 MRI、胸部 CT、细胞图像等），快速识别潜在病灶或特定细胞。") # 更具体的描述

# --- 模型加载 ---
# 初始化会话状态以存储模型，避免每次交互都重新加载
if 'model' not in st.session_state:
    with st.spinner("⏳ 正在加载 X-Medical 深度学习模型，请稍候..."): # 更形象的加载提示
        # 加载你的定制化 X-Medical 模型
        # 请确保这个模型是针对你提到的医学影像任务训练的
        st.session_state.model = YOLO(r"E:\Desktop\yoloapp-main\ultralytics\Pt Source\X-Medical.pt")

# --- 创建选项卡 ---
tab1, tab2 = st.tabs(["🔬 影像检测分析", "ℹ️ 关于系统"]) # 使用图标和更清晰的中文名

# --- 选项卡1: 影像检测分析 ---
with tab1:
    st.subheader("实时影像分析") # 子标题
    # 相机输入组件，提示更贴近医学场景
    img_file_buffer = st.camera_input(
        "请点击下方“拍照”按钮，拍摄需要分析的医学影像区域（例如显示器上的CT/MRI图像、显微镜视野等）"
        )

    # 置信度滑块，标签更明确
    confidence = st.slider(
        "🔬 病灶/目标识别置信度阈值", # 更具体的标签
        min_value=0.0,
        max_value=1.0,
        value=0.25, # 默认值可以根据模型效果调整
        step=0.05
    )

    # 处理拍摄的图像
    if img_file_buffer is not None:
        bytes_data = img_file_buffer.getvalue()

        # 使用临时文件处理图像
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
            tmp_file.write(bytes_data)
            tmp_file_path = tmp_file.name

        # 执行 YOLO 预测
        start_time = time.time()
        # 使用会话状态中的模型进行预测
        results = st.session_state.model.predict(tmp_file_path, conf=confidence)
        end_time = time.time()

        # 处理和显示结果
        result = results[0]
        image = Image.open(tmp_file_path)
        image_np = np.array(image) # PIL RGB -> NumPy RGB

        # 在图像上绘制边界框和标签
        boxes = result.boxes
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0]) # 坐标转整数
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            # 确保 result.names 包含你模型训练的中文类别名，如 "脑肿瘤", "肺部结节" 等
            label = f"{result.names[cls]}: {conf:.2f}" # 类别名: 置信度

            # 使用 OpenCV 绘制 (颜色 BGR)
            # 可以为不同类别定义不同颜色
            color = (0, 255, 0) # 绿色 BGR
            cv2.rectangle(image_np, (x1, y1), (x2, y2), color, 2)
            cv2.putText(image_np, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2) # 字体调大一点

        # 显示带标注的结果图像
        st.image(image_np, caption="模型分析结果预览", use_column_width=True) # 图像标题

        # 显示检测信息
        st.subheader("📊 分析报告") # 结果区子标题
        inference_time = end_time - start_time
        st.write(f"⏱️ 模型分析耗时: {inference_time:.4f} 秒") # 耗时说明

        # 显示识别到的类别信息
        if len(boxes) > 0:
            detected_objects = {}
            for box in boxes:
                cls = int(box.cls[0])
                class_name = result.names[cls] # 获取中文类别名
                conf = float(box.conf[0])
                # 存储每个类别的最高置信度
                detected_objects[class_name] = max(conf, detected_objects.get(class_name, 0.0))

            st.write("🔍 **识别到的目标类别及最高置信度:**") # 列表标题
            for obj, conf in detected_objects.items():
                st.write(f" - {obj} (置信度: {conf:.2f})") # 列表项
        else:
            st.info("ℹ️ 在当前置信度阈值下，未识别到明确的目标。请尝试调整阈值或拍摄更清晰的图像。") # 未检测到目标的提示

# --- 选项卡2: 关于系统 ---
with tab2:
    st.subheader("ℹ️ 关于 XMedical 系统")
    st.markdown("""
    **XMedical** 是一个基于先进的 **YOLOv8** 深度学习框架构建的轻量级医学影像智能分析系统。
    它经过专门训练，旨在辅助医生或研究人员快速识别医学影像中的特定目标，例如：

    *   **脑部影像**: 可能的肿瘤区域。
    *   **胸部影像**: 可疑的结节或病变。
    *   **细胞学图像**: 特定类型的细胞计数或状态分析。

    ---
    ### 💡 如何使用:
    1.  在 **“影像检测分析”** 选项卡中，点击 **“拍照”** 按钮。
    2.  **允许浏览器访问您的摄像头**（如果弹出请求）。
    3.  将摄像头**对准需要分析的医学影像**（可以是屏幕上的图像、打印的胶片或显微镜视野）。
    4.  **确保光线充足、图像清晰**，然后点击拍照图标完成拍摄。
    5.  系统将自动处理图像，并在下方显示带有**标注框和类别标签**的识别结果。
    6.  您可以通过拖动 **“病灶/目标识别置信度阈值”** 滑块来调整灵敏度，过滤掉低置信度的识别结果。

    ---
    ### ⚙️ 技术细节:
    *   **核心模型**: X-Medical (基于 YOLOv8 优化训练)。
    *   **识别能力**: 针对特定的医学影像数据集进行训练，能够识别如脑肿瘤、胸部病变、特定细胞等预设类别 (*请根据您模型的实际训练数据在此处进行更详细的说明*)。
    *   **处理方式**: 图像数据的分析和计算在**服务器端**完成，保障了处理速度和效果，同时不占用本地设备过多资源。

    ---
    **免责声明:** 本系统仅为辅助分析工具，分析结果**不能替代**专业的医疗诊断。所有医疗决策请务必咨询执业医师。
    """) # 加入了更详细的说明和免责声明