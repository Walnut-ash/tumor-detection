# -*- coding: utf-8 -*-
# Author: Hongyu Lin
# School: Shantou University
# Department: College of Mathematics and Computer Science

from ultralytics import YOLO
import matplotlib

matplotlib.use("TkAgg")


def calculate_fps(preprocess_time, inference_time, postprocess_time):
    """计算FPS并返回详细信息"""
    total_time = preprocess_time + inference_time + postprocess_time
    fps = 1000 / total_time if total_time > 0 else 0
    return {
        "preprocess_ms": preprocess_time,
        "inference_ms": inference_time,
        "postprocess_ms": postprocess_time,
        "total_ms": total_time,
        "fps": fps
    }


if __name__ == '__main__':
    # 加载训练好的模型

    #model = YOLO(r"E:\Desktop\yolov8\ultralytics-main\ultralytics\runs\train\exp\weights\best.pt")
    #model = YOLO(r"E:\Desktop\Augment\ultralytics-main\ultralytics\runs\train\exp\weights\best.pt")
    #model = YOLO(r'E:\Desktop\LeYOLO-IB1\ultralytics-main\ultralytics\runs\train\exp\weights\best.pt')
    #model = YOLO(r'E:\Desktop\LeYOLO-IB2\ultralytics-main\ultralytics\runs\train\exp\weights\best.pt')
    #model = YOLO(r'E:\Desktop\SCSA\ultralytics-main\ultralytics\runs\train\ATFL\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\Wise-Iou\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\Shape-IoU\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\MP-DIoU\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\EIoU\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\Inner-CIoU\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\DyUpSample\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\Carafe\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\Carafe-AdamW\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\Carafe-AdamW1\weights\best.pt')
    #model = YOLO(r'E:\Desktop\UpSample\ultralytics-main\ultralytics\runs\train\exp12\weights\best.pt')

    # 对验证集进行评估
    metrics = model.val(
        data=r'E:\Desktop\yolov8\ultralytics-main\datasets\data.yaml',
        device='0',
        batch=1,
        workers=8,
        imgsz=640
    )

    # 从metrics中提取时间信息
    speed_metrics = metrics.speed  # 获取速度指标

    # 计算FPS
    fps_info = calculate_fps(
        speed_metrics['preprocess'],
        speed_metrics['inference'],
        speed_metrics['postprocess']
    )

    # 打印详细性能报告
    print("\n=== 性能评估报告 ===")
    print(f"预处理时间: {fps_info['preprocess_ms']:.1f}ms")
    print(f"推理时间: {fps_info['inference_ms']:.1f}ms")
    print(f"后处理时间: {fps_info['postprocess_ms']:.1f}ms")
    print(f"总处理时间: {fps_info['total_ms']:.1f}ms")
    print(f"FPS: {fps_info['fps']:.2f} (帧/秒)")

    # 打印mAP等指标
    print("\n=== 精度指标 ===")
    print(f"mAP50: {metrics.box.map50:.4f}")
    print(f"mAP50-95: {metrics.box.map:.4f}")