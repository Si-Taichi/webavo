import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import argparse
import os
from augmentation_c import ImageTransform

class SEBlock(nn.Module):
    def __init__(self, channels, reduction=16):
        super().__init__()
        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Sequential(
            nn.Linear(channels, channels // reduction),
            nn.ReLU(),
            nn.Linear(channels // reduction, channels),
            nn.Sigmoid()
        )

    def forward(self, x):
        b, c, _, _ = x.size()
        w = self.avg_pool(x).view(b, c)
        w = self.fc(w).view(b, c, 1, 1)
        return x * w

class CNN3Channel(nn.Module):
    def __init__(self, num_classes=7):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 16, 3, 1)
        self.conv2 = nn.Conv2d(16, 32, 3, 1)
        self.dropout = nn.Dropout(0.3)

        dummy = torch.zeros(1, 3, 224, 224)
        with torch.no_grad():
            x = F.relu(self.conv1(dummy))
            x = F.max_pool2d(x, 2, 2)
            x = F.relu(self.conv2(x))
            x = F.max_pool2d(x, 2, 2)
            flat_dim = x.view(1, -1).size(1)

        self.fc1 = nn.Linear(flat_dim, 64)
        self.fc2 = nn.Linear(64, num_classes)
        self.se = SEBlock(32)


    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.max_pool2d(x, 2, 2)
        x = F.relu(self.conv2(x))
        x = F.max_pool2d(x, 2, 2)
        x = self.se(x)
        x = torch.flatten(x, 1)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)
        return F.log_softmax(x, dim=1)

def predict(vis_path, model_path, class_names):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = CNN3Channel(num_classes=len(class_names)).to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()

    transform = ImageTransform(size=(224,224))
    image = transform(vis_path).unsqueeze(0).to(device)
    with torch.no_grad():
        output = model(image)   
        _, pred = torch.max(output.data, 1)
        predicted_label = class_names[pred.item()]

    return predicted_label

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Predict avocado day using 3-channel image")
    parser.add_argument("--model", type=str, required=True, help="Path to .pth file")
    parser.add_argument("--visible", type=str, required=True, help="Path to visible image")
    parser.add_argument("--classes", type=str, nargs='+', default=[str(i) for i in range(1,8)],
                        help="List of class names (e.g. days 1-9)")
    args = parser.parse_args()

    predict(args.visible, args.model, args.classes)
