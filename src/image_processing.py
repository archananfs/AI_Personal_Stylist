"""Image preprocessing for clothing detection pipeline."""
import io
from pathlib import Path
from typing import Tuple, Optional

import numpy as np
from PIL import Image
import torch
from torchvision import transforms

# Standard preprocessing for ImageNet-style models (ResNet, EfficientNet)
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
DEFAULT_SIZE = (224, 224)


def get_transform(
    size: Tuple[int, int] = DEFAULT_SIZE,
    is_training: bool = False
) -> transforms.Compose:
    """Get torchvision transform for clothing images."""
    if is_training:
        return transforms.Compose([
            transforms.Resize((256, 256)),
            transforms.RandomCrop(size),
            transforms.RandomHorizontalFlip(),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ])
    return transforms.Compose([
        transforms.Resize(size),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
    ])


def load_image_from_bytes(image_bytes: bytes) -> Image.Image:
    """Load PIL Image from bytes."""
    return Image.open(io.BytesIO(image_bytes)).convert("RGB")


def load_image_from_path(path: str) -> Image.Image:
    """Load PIL Image from file path."""
    return Image.open(path).convert("RGB")


def preprocess_for_model(
    image: Image.Image,
    size: Tuple[int, int] = DEFAULT_SIZE,
    device: Optional[torch.device] = None
) -> torch.Tensor:
    """
    Preprocess PIL image to tensor for model inference.
    Returns tensor of shape (1, 3, H, W).
    """
    transform = get_transform(size=size, is_training=False)
    tensor = transform(image).unsqueeze(0)
    if device is not None:
        tensor = tensor.to(device)
    return tensor


def preprocess_from_bytes(
    image_bytes: bytes,
    size: Tuple[int, int] = DEFAULT_SIZE,
    device: Optional[torch.device] = None
) -> torch.Tensor:
    """Load from bytes and preprocess. Returns (1, 3, H, W) tensor."""
    image = load_image_from_bytes(image_bytes)
    return preprocess_for_model(image, size=size, device=device)


def tensor_to_numpy(tensor: torch.Tensor) -> np.ndarray:
    """Convert normalized tensor back to numpy uint8 image (for visualization)."""
    if tensor.dim() == 4:
        tensor = tensor.squeeze(0)
    mean = torch.tensor(IMAGENET_MEAN).view(3, 1, 1)
    std = torch.tensor(IMAGENET_STD).view(3, 1, 1)
    out = tensor.cpu() * std + mean
    out = out.clamp(0, 1).permute(1, 2, 0).numpy()
    return (out * 255).astype(np.uint8)
