import os
import random
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# 文件夹路径和图像文件名
image_folder = './'
image_files = ['img1.png', 'img2.png', 'img3.png', 'img4.jpg']


# 加载图片
def load_image(path):
    img = Image.open(path).convert("RGB")
    img = img.resize((640, 640))
    img = np.array(img) / 255.0
    return img


images = [load_image(os.path.join(image_folder, img)) for img in image_files]


# 随机生成0~1的lam，再融合
def mixup_data(images, alpha=1.0):
    # Beta 分布通常用于生成介于 0 和 1 之间的随机数。
    lam = np.random.beta(alpha, alpha)
    idx = random.sample(range(len(images)), 2)
    image1, image2 = images[idx[0]], images[idx[1]]
    mixed = lam * image1 + (1 - lam) * image2
    return mixed, lam


mixed_images, lam = mixup_data(images)


def show_images(image):
    plt.imshow(image)
    plt.axis('off')
    plt.show()


show_images(mixed_images)

