# -*- coding: utf-8 -*-
# Author: Hongyu Lin
# School: Shantou University
# Department: College of Mathematics and Computer Science

import warnings
from ultralytics import YOLO

warnings.filterwarnings('ignore')


if __name__ == '__main__':
    # 初始化模型
    model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\Architectures\yolov8n_LeYOLO(S)-SCSA-DySample.yaml')  # 加载模型结构配置文件

    # 完整训练配置
    model.train(
        # === 核心训练参数 ===
        data=r'E:\Desktop\UpSample\ultralytics-main\datasets\data.yaml',  # 数据集配置文件路径
        epochs=50,        # 总训练轮次（常规目标检测任务建议100-300轮）
        batch=16,          # 批量大小（根据GPU显存调整，常见16/32/64）
        imgsz=640,         # 输入图像尺寸（建议保持默认640，小目标可尝试增大）
        close_mosaic=10,   # 最后10个epoch关闭mosaic增强（提升训练稳定性）

        # === 设备与并行 ===
        device='0',        # 使用GPU设备索引号（单卡'0'，多卡'0,1'，CPU用'cpu'）
        workers=8,         # 数据加载线程数（建议设置为CPU核心数的2倍）

        # === 优化器与学习率 ===
        optimizer='AdamW',   # 优化器选择（SGD/Adam/AdamW等，SGD更适合检测任务）
        lr0=0.01,          # 初始学习率设置（优化器推荐值：SGD=0.01 | Adam/AdamW=0.001 | Sophia=2e-4 | Lion = 0.001）
        lrf=0.01,          # 最终学习率（lr0 * lrf，余弦退火时设置较小值）
        momentum=0.937,    # 动量参数（帮助加速收敛，SGD建议0.9-0.95）
        weight_decay=0.0005,  # 权重衰减系数（正则化项，防止过拟合）
        cos_lr=True,      # 是否启用余弦学习率调度（通常配合Adam优化器使用）

        # === 数据增强 ===
        hsv_h=0.0,        # HSV色调增强幅度（范围0-0.5，光照变化场景可增大，default = 0.015）
        hsv_s=0.0,          # HSV饱和度增强（范围0-1，增强颜色多样性，default = 0.7）
        hsv_v=0.0,          # HSV明度增强（范围0-1，模拟光照强度变化，default = 0.4）
        degrees=0.0,        # 随机旋转角度（单位：度，0表示禁用，default = 0.0）
        translate=0.0,      # 随机平移比例（范围0-1，增强位置鲁棒性，default = 0.1）
        scale=0.0,          # 随机缩放比例（范围0-1，0.5即50%-150%缩放，default =0.5 ）
        shear=0.0,          # 剪切变换强度（单位：度，文本/票据检测建议0.5-1.0，default = 0）
        perspective=0.0,    # 透视变换强度（范围0-0.001，模拟3D视角变化，default = 0）
        flipud=0.1,         # 上下翻转概率（航拍/医学影像场景建议启用0.1-0.3，default = 0）
        fliplr=0.5,         # 左右翻转概率（通用场景建议0.5保持对称性，default = 0.5）
        mosaic=1.0,         # Mosaic增强概率（小目标检测建议保持1.0，default = 1）
        mixup=0.2,          # MixUp增强概率（小样本/分类任务建议0.1-0.3，default = 0）

        # === 正则化与早停 ===
        label_smoothing=0.0,  # 标签平滑系数（范围0-0.1，缓解类别不平衡）
        patience=False,        # 早停机制等待轮次（连续n轮指标无改进则终止）

        # === 模型配置 ===
        pretrained=False,   # 禁用自动加载预训练（已通过model.load显式加载）
        freeze=None,        # 冻结层索引（例如10冻结前10层，用于迁移学习）

        # === 训练控制 ===
        resume=False,       # 是否从上次检查点恢复训练
        amp=True,           # 启用自动混合精度训练（节省显存，加速训练）
        fraction=1.0,       # 数据集使用比例（调试时可设为0.1快速验证）
        deterministic=True, # 确定性模式（保证可复现性，会轻微影响性能）
        seed=0,             # 随机种子（确保实验可复现）

        # === 验证设置 ===
        val=True,           # 训练中执行验证（每epoch结束后自动验证）
        split='val',        # 验证集划分方式（val/test/train）
        save_json=False,    # 是否保存JSON格式的评估结果
        iou=0.7,            # 验证时NMS的IoU阈值（常规0.5，严格检测可0.7）
        conf=0.001,         # 验证时检测置信度阈值（过滤低置信度预测）
        max_det=300,        # 每张图像最大检测数（根据实际需求调整）

        # === 输出与日志 ===
        project='runs/train',  # 实验结果保存根目录
        name='exp',         # 实验名称（自动生成带时间戳的子目录）
        exist_ok=False,     # 禁止覆盖同名实验目录
        verbose=True,       # 打印详细训练日志
        save=True,          # 保存训练检查点和最终模型
        save_period=-1,     # 检查点保存间隔（-1表示仅保存最终模型）
        plots=True,         # 生成训练指标可视化图表

        # === 高级配置 ===
        cache=False,        # 数据缓存策略（内存充足时建议True加速加载）
        single_cls=False,   # 强制单类别训练（多类别数据集不要启用）
        rect=False,         # 矩形验证/训练（加速推理，减少填充）
        profile=False,      # 性能分析模式（开发调试用，会降低速度）

        # === 分割任务参数 ===
        overlap_mask=True,  # 分割掩码允许重叠（实例分割任务专用）
        mask_ratio=4,       # 掩码下采样比例（分割任务建议保持4）

        # === 分类任务参数 ===
        dropout=0.0,        # 分类器丢弃率（防止过拟合，0.2-0.5常见）

        # === 超参数 ===
        warmup_epochs=3.0,  # 学习率热身轮次（避免初始震荡）
        warmup_momentum=0.8,  # 热身阶段初始动量
        warmup_bias_lr=0.1,  # 热身阶段偏置项学习率
        box=7.5,            # 边界框损失权重（检测任务关键参数）
        cls=0.5,            # 分类损失权重（类别不平衡时需调整）
        dfl=1.5,            # 分布焦点损失权重（提升小目标检测）
        nbs=64,              # 标称批量大小（用于损失归一化）
    )

