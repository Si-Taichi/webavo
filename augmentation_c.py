import os
from PIL import Image
import torchvision.transforms as T
import torchvision.transforms.functional as TF
import torch
import re

class ImageTransform:
    def __init__(self, size=(224, 224)):
        self.size = size

    def get_crop_ratio(self, vis_path):
        # If vis_path is NOT a string (PIL.Image), skip filename-based logic
        if not isinstance(vis_path, str):
            return 0.5   # default crop ratio

        match = re.search(r'_rot(\d+)', vis_path)
        if match:
            angle = int(match.group(1))
            if angle in [45, 135, 225, 315]:
                return 0.4
        return 0.5


    def center_crop_ratio(self, img: Image.Image, ratio: float) -> Image.Image:
        w, h = img.size
        crop_w, crop_h = int(w * ratio), int(h * ratio)
        return TF.center_crop(img, (crop_h, crop_w))

    def __call__(self, vis_path: str):
        if isinstance(vis_path, Image.Image):
            vis = vis_path.convert('RGB')
        else:
            vis = Image.open(vis_path).convert('RGB')

        crop_ratio = self.get_crop_ratio(vis_path)
        vis = self.center_crop_ratio(vis, crop_ratio)

        resize = T.Resize(self.size)
        vis_t = T.ToTensor()(resize(vis))
        
        return vis_t