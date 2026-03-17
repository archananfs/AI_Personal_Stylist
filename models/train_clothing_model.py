"""
Train clothing attribute model (ResNet18 backbone + multi-head).
Uses Fashion-MNIST or a custom dataset with (image, type, color, pattern, season, style).
"""
import argparse
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from torchvision.datasets import FashionMNIST
from PIL import Image
import numpy as np

from src.feature_extraction import (
    ClothingAttributeModel,
    CLOTHING_TYPES,
    COLORS,
    PATTERNS,
    SEASONS,
    STYLES,
)
from src.image_processing import get_transform, IMAGENET_MEAN, IMAGENET_STD

# Map Fashion-MNIST labels to our clothing types
FASHION_MNIST_TO_TYPE = {
    0: "t-shirt",
    1: "trouser",  # map to trousers
    2: "sweater",
    3: "dress",
    4: "coat",
    5: "sandal",  # shoes
    6: "shirt",
    7: "sneakers",
    8: "bag",     # accessory
    9: "boots",
}


class FashionMNISTWrapper(Dataset):
    """Wrap Fashion-MNIST for RGB and multi-attribute (we only have type from labels)."""
    def __init__(self, root: str, train: bool = True, size: int = 224):
        self.fmnist = FashionMNIST(root=root, train=train, download=True)
        self.size = size
        self.transform = transforms.Compose([
            transforms.Resize((size, size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ])

    def __len__(self):
        return len(self.fmnist)

    def __getitem__(self, idx):
        img, label = self.fmnist[idx]
        if hasattr(img, "convert"):
            img = img.convert("RGB")
        else:
            img = Image.fromarray(np.array(img)).convert("RGB")
        x = self.transform(img)
        type_idx_cls = min(label, len(CLOTHING_TYPES) - 1)
        return {
            "image": x,
            "type_idx": type_idx_cls,
            "color_idx": 0,
            "pattern_idx": 0,
            "season_idx": 0,
            "style_idx": 0,
        }


def train_epoch(model, loader, optimizer, device, criterion_dict):
    model.train()
    total_loss = 0.0
    for batch in loader:
        x = batch["image"].to(device)
        optimizer.zero_grad()
        out = model(x)
        loss = criterion_dict["type"](out["type_logits"], batch["type_idx"].to(device))
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
    return total_loss / len(loader)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=str, default="./data")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--save", type=str, default="./models/checkpoints/clothing_model.pt")
    args = parser.parse_args()

    Path(args.save).parent.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    train_ds = FashionMNISTWrapper(args.data_dir, train=True)
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, num_workers=0)

    model = ClothingAttributeModel(
        num_types=len(CLOTHING_TYPES),
        num_colors=len(COLORS),
        num_patterns=len(PATTERNS),
        num_seasons=len(SEASONS),
        num_styles=len(STYLES),
    ).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    criterion_dict = {
        "type": nn.CrossEntropyLoss(),
    }

    for epoch in range(args.epochs):
        loss = train_epoch(model, train_loader, optimizer, device, criterion_dict)
        print(f"Epoch {epoch+1}/{args.epochs} loss={loss:.4f}")

    torch.save(model.state_dict(), args.save)
    print(f"Saved to {args.save}")


if __name__ == "__main__":
    main()
