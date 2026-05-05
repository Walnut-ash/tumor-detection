# -*- coding: utf-8 -*-
# Author: Hongyu Lin
# School: Shantou University
# Department: College of Mathematics and Computer Science

import warnings

warnings.filterwarnings('ignore')  # 忽略所有警告信息
warnings.simplefilter('ignore')

import torch, yaml, cv2, os, shutil, sys  # 导入必要的库
import numpy as np

np.random.seed(0)  # 设置随机种子以确保结果可重复
import matplotlib.pyplot as plt
from tqdm import trange  # 进度条库
from PIL import Image  # 图像处理库
from ultralytics.nn.tasks import attempt_load_weights  # 加载模型权重
from ultralytics.utils.torch_utils import intersect_dicts
from ultralytics.utils.ops import xywh2xyxy, non_max_suppression  # 坐标转换和非极大值抑制
from pytorch_grad_cam import GradCAMPlusPlus, GradCAM, XGradCAM, EigenCAM, HiResCAM, LayerCAM, RandomCAM, EigenGradCAM  # 导入Grad-CAM方法
from pytorch_grad_cam.utils.image import show_cam_on_image, scale_cam_image  # 热力图显示工具
from pytorch_grad_cam.activations_and_gradients import ActivationsAndGradients  # 激活和梯度提取类

def letterbox(im, new_shape=(640, 640), color=(114, 114, 114), auto=True, scaleFill=False, scaleup=True, stride=32):
    # 调整图像大小并填充，以满足模型输入要求
    shape = im.shape[:2]  # 获取当前图像的形状 [height, width]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)

    # 计算缩放比例 (new / old)
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    if not scaleup:  # 只缩小，不放大 (用于更好的验证mAP)
        r = min(r, 1.0)

    # 计算填充
    ratio = r, r  # 宽度和高度的比例
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]  # 宽度和高度的填充
    if auto:  # 最小矩形
        dw, dh = np.mod(dw, stride), np.mod(dh, stride)  # 宽度和高度的填充
    elif scaleFill:  # 拉伸
        dw, dh = 0.0, 0.0
        new_unpad = (new_shape[1], new_shape[0])
        ratio = new_shape[1] / shape[1], new_shape[0] / shape[0]  # 宽度和高度的比例

    dw /= 2  # 将填充分成两边
    dh /= 2

    if shape[::-1] != new_unpad:  # 调整大小
        im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    im = cv2.copyMakeBorder(im, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)  # 添加边框
    return im, ratio, (dw, dh)

class ActivationsAndGradients:
    """ 用于提取激活和注册梯度的类 """

    def __init__(self, model, target_layers, reshape_transform):
        self.model = model
        self.gradients = []
        self.activations = []
        self.reshape_transform = reshape_transform
        self.handles = []
        for target_layer in target_layers:
            self.handles.append(
                target_layer.register_forward_hook(self.save_activation))  # 注册前向钩子以保存激活
            # 因为https://github.com/pytorch/pytorch/issues/61519，我们不使用反向钩子来记录梯度
            self.handles.append(
                target_layer.register_forward_hook(self.save_gradient))  # 注册前向钩子以保存梯度

    def save_activation(self, module, input, output):
        activation = output

        if self.reshape_transform is not None:
            activation = self.reshape_transform(activation)
        self.activations.append(activation.cpu().detach())  # 保存激活

    def save_gradient(self, module, input, output):
        if not hasattr(output, "requires_grad") or not output.requires_grad:
            # 只能在需要梯度的张量上注册钩子
            return

        # 梯度是反向计算的
        def _store_grad(grad):
            if self.reshape_transform is not None:
                grad = self.reshape_transform(grad)
            self.gradients = [grad.cpu().detach()] + self.gradients  # 保存梯度

        output.register_hook(_store_grad)  # 注册反向钩子

    def post_process(self, result):
        logits_ = result[:, 4:]  # 获取置信度
        boxes_ = result[:, :4]  # 获取边界框
        sorted, indices = torch.sort(logits_.max(1)[0], descending=True)  # 按置信度排序
        return torch.transpose(logits_[0], dim0=0, dim1=1)[indices[0]], torch.transpose(boxes_[0], dim0=0, dim1=1)[
            indices[0]], xywh2xyxy(torch.transpose(boxes_[0], dim0=0, dim1=1)[indices[0]]).cpu().detach().numpy()  # 转换坐标格式

    def __call__(self, x):
        self.gradients = []
        self.activations = []
        model_output = self.model(x)  # 模型前向传播
        post_result, pre_post_boxes, post_boxes = self.post_process(model_output[0])  # 后处理
        return [[post_result, pre_post_boxes]]

    def release(self):
        for handle in self.handles:
            handle.remove()  # 移除所有钩子

class yolov8_target(torch.nn.Module):
    def __init__(self, ouput_type, conf, ratio) -> None:
        super().__init__()
        self.ouput_type = ouput_type
        self.conf = conf
        self.ratio = ratio

    def forward(self, data):
        post_result, pre_post_boxes = data
        result = []
        for i in trange(int(post_result.size(0) * self.ratio)):  # 遍历置信度排序后的目标
            if float(post_result[i].max()) < self.conf:
                break
            if self.ouput_type == 'class' or self.ouput_type == 'all':
                result.append(post_result[i].max())  # 添加置信度
            elif self.ouput_type == 'box' or self.ouput_type == 'all':
                for j in range(4):
                    result.append(pre_post_boxes[i, j])  # 添加边界框坐标
        return sum(result)  # 返回总和作为目标

class yolov8_heatmap:
    def __init__(self, weight, device, method, layer, backward_type, conf_threshold, ratio, show_box, renormalize):
        device = torch.device(device)  # 设置设备
        ckpt = torch.load(weight)  # 加载权重
        model_names = ckpt['model'].names  # 获取模型类别名称
        model = attempt_load_weights(weight, device)  # 加载模型
        model.info()
        for p in model.parameters():
            p.requires_grad_(True)  # 设置需要计算梯度
        model.eval()  # 设置为评估模式

        target = yolov8_target(backward_type, conf_threshold, ratio)  # 定义目标
        target_layers = [model.model[l] for l in layer]  # 获取目标层
        method_class = eval(method)  # 获取Grad-CAM方法类
        method = method_class(model=model, target_layers=target_layers)  # 初始化Grad-CAM方法
        method.activations_and_grads = ActivationsAndGradients(model, target_layers, None)  # 初始化激活和梯度提取类

        colors = np.random.uniform(0, 255, size=(len(model_names), 3)).astype(np.uint8)  # 生成随机颜色
        self.__dict__.update(locals())  # 更新属性


    def post_process(self, result):
        result = non_max_suppression(result, conf_thres=self.conf_threshold, iou_thres=0.65)[0]  # 非极大值抑制
        return result

    def draw_detections(self, box, color, name, img):
        xmin, ymin, xmax, ymax = list(map(int, list(box)))  # 获取边界框坐标
        cv2.rectangle(img, (xmin, ymin), (xmax, ymax), tuple(int(x) for x in color), 2)  # 绘制边界框
        cv2.putText(img, str(name), (xmin, ymin - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.8, tuple(int(x) for x in color), 2,
                    lineType=cv2.LINE_AA)  # 绘制类别名称
        return img

    def renormalize_cam_in_bounding_boxes(self, boxes, image_float_np, grayscale_cam):
        """ 在每个边界框内归一化CAM到[0, 1]范围，边界框外为零 """
        renormalized_cam = np.zeros(grayscale_cam.shape, dtype=np.float32)
        for x1, y1, x2, y2 in boxes:
            x1, y1 = max(x1, 0), max(y1, 0)
            x2, y2 = min(grayscale_cam.shape[1] - 1, x2), min(grayscale_cam.shape[0] - 1, y2)
            renormalized_cam[y1:y2, x1:x2] = scale_cam_image(grayscale_cam[y1:y2, x1:x2].copy())  # 归一化
        renormalized_cam = scale_cam_image(renormalized_cam)  # 归一化
        eigencam_image_renormalized = show_cam_on_image(image_float_np, renormalized_cam, use_rgb=True)  # 显示热力图
        return eigencam_image_renormalized

    def process(self, img_path, save_path):
        # 图像处理
        img = cv2.imread(img_path)  # 读取图像
        img = letterbox(img)[0]  # 调整图像大小
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # 转换颜色空间
        img = np.float32(img) / 255.0  # 归一化
        tensor = torch.from_numpy(np.transpose(img, axes=[2, 0, 1])).unsqueeze(0).to(self.device)  # 转换为张量

        try:
            grayscale_cam = self.method(tensor, [self.target])  # 生成热力图
        except AttributeError as e:
            return

        grayscale_cam = grayscale_cam[0, :]
        cam_image = show_cam_on_image(img, grayscale_cam, use_rgb=True)  # 显示热力图

        pred = self.model(tensor)[0]  # 模型预测
        pred = self.post_process(pred)  # 后处理
        if self.renormalize:
            cam_image = self.renormalize_cam_in_bounding_boxes(pred[:, :4].cpu().detach().numpy().astype(np.int32), img,
                                                               grayscale_cam)  # 归一化热力图
        if self.show_box:
            for data in pred:
                data = data.cpu().detach().numpy()
                cam_image = self.draw_detections(data[:4], self.colors[int(data[4:].argmax())],
                                                 f'{self.model_names[int(data[4:].argmax())]} {float(data[4:].max()):.2f}',
                                                 cam_image)  # 绘制边界框

        cam_image = Image.fromarray(cam_image)  # 转换为图像
        cam_image.save(save_path)  # 保存图像

    def __call__(self, img_path, save_path, grad_name):
        # 如果保存路径不存在，则创建
        if not os.path.exists(save_path):
            os.makedirs(save_path, exist_ok=True)

        if os.path.isdir(img_path):
            for img_path_ in os.listdir(img_path):
                name = img_path_.rsplit('.')[0]
                end_name = img_path_.rsplit('.')[-1]
                self.process(f'{img_path}/{img_path_}', f'{save_path}/{name}_{grad_name}.{end_name}')  # 处理每张图像
        else:
            self.process(img_path, f'{save_path}/result_{grad_name}.png')  # 处理单张图像

def get_params():
    # 绘制热力图方法列表
    grad_list = [
        'GradCAM',
        'GradCAMPlusPlus',
        'XGradCAM',
        'EigenCAM',
        'HiResCAM',
        'LayerCAM',
        'RandomCAM',
        'EigenGradCAM'
    ]
    # 自定义需要绘制热力图的层索引，可以用列表绘制不同层的热力图,如[10, 12, 14, 16, 18]，将多层的话会将结果进行汇总到一张图上
    layers = [10, 12, 14, 16, 18]
    for grad_name in grad_list:
        params = {
            'weight': r'E:\Desktop\yolov8\ultralytics-main\ultralytics\runs\train\exp\weights\best.pt',  # 训练好的权重路径
            'device': 'cpu',  # cpu或者cuda:0
            'method': grad_name,
            # GradCAMPlusPlus, GradCAM, XGradCAM, EigenCAM, HiResCAM, LayerCAM, RandomCAM, EigenGradCAM
            'layer': layers,  # 计算梯度的层, 指定层的索引
            'backward_type': 'class',  # class, box, all
            'conf_threshold': 0.5,  # 置信度阈值默认0.2, 根据情况调节
            'ratio': 0.02,  # 建议0.02-0.1，取前多少数据，默认是0.02，只取置信度排序后的前百分之2的目标进行计算热力图。
            'show_box': False,  # 是否显示检测框
            'renormalize': True  # 是否优化热力图显示结果
        }
        yield params

if __name__ == '__main__':
    for each in get_params():
        model = yolov8_heatmap(**each)  # 初始化热力图模型
        # model第一个参数：单张图片路径或者图片文件夹路径; 第二个参数：保存路径; 第三个参数：绘制热力图方法
        # model(r'images/00052.jpg', 'result', each['method'])
        model(r'E:\Desktop\yolov8\ultralytics-main\datasets\test\images\10_jpg.rf.fb0186d5e7cc97bccfdc3276118c4588.jpg', 'result', each['method'])  # 处理图像并保存热力图
