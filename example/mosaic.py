import os
import random
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# 文件夹路径和图像文件名
image_folder = './'
image_files = ['img1.png', 'img2.png', 'img3.png', 'img4.jpg']


def load_image(path):
    img = Image.open(path).convert("RGB")
    img = img.resize((640, 640))
    img = np.array(img) / 255.0
    return img


# 加载图像
images = [load_image(os.path.join(image_folder, img)) for img in image_files]

"""对图像进行随机变换"""


def random_transform(image):
    img = Image.fromarray((image * 255).astype(np.uint8))
    # 随机水平翻转
    if random.random() > 0.5:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)

    # 随机垂直翻转
    if random.random() > 0.5:
        img = img.transpose(Image.FLIP_TOP_BOTTOM)

    # 随机旋转
    angle = random.choice([0, 90, 180, 270])
    img = img.rotate(angle)

    img = img.resize((640, 640))
    return np.array(img) / 255.0


def random_crop(image, crop_size):
    """从图像中随机裁剪一个区域"""
    h, w, _ = image.shape
    top = np.random.randint(0, h - crop_size)
    left = np.random.randint(0, w - crop_size)
    cropped_image = image[top:top + crop_size, left:left + crop_size]
    return cropped_image


def mosaic(images, output_size=(640, 640)):
    assert len(images) == 4

    # 定义输出图像尺寸
    output_image = np.zeros((output_size[0], output_size[1], 3))

    # 随机生成切割点
    cut_x = random.randint(int(output_size[0] * 0.3), int(output_size[0] * 0.7))
    cut_y = random.randint(int(output_size[1] * 0.3), int(output_size[1] * 0.7))

    # 变换四张图像
    transformed_images = [random_transform(img) for img in images]

    # 将四个变换后的图像分别放置在新图像的四个象限
    output_image[:cut_y, :cut_x] = transformed_images[0][:cut_y, :cut_x]
    output_image[:cut_y, cut_x:] = transformed_images[1][:cut_y, cut_x:]
    output_image[cut_y:, :cut_x] = transformed_images[2][cut_y:, :cut_x]
    output_image[cut_y:, cut_x:] = transformed_images[3][cut_y:, cut_x:]

    return output_image


# 进行 Mosaic 增强
augmented_image = mosaic(images)

# 显示增强后的图像
plt.imshow(augmented_image)
plt.axis('off')
plt.show()

