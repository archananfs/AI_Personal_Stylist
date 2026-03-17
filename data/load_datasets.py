# Data loading and preprocessing for DeepFashion / Polyvore / custom CSV.
# Place datasets in data/ and adjust paths below.

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_fashion_mnist_metadata(data_dir: Path = None) -> pd.DataFrame:
    """Load Fashion-MNIST train labels as DataFrame."""
    from torchvision.datasets import FashionMNIST
    data_dir = data_dir or DATA_DIR
    train = FashionMNIST(root=str(data_dir), train=True, download=True)
    class_names = ["T-shirt", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag", "Boot"]
    labels = [train[i][1] for i in range(len(train))]
    return pd.DataFrame({"label": labels, "class": [class_names[i] for i in labels]})


def load_deepfashion_csv(csv_path: Path) -> pd.DataFrame:
    """Load DeepFashion attribute CSV if present. Columns may vary."""
    if not csv_path.exists():
        return pd.DataFrame()
    return pd.read_csv(csv_path)


def load_polyvore_outfits(json_path: Path) -> list:
    """Load Polyvore outfit JSON if present."""
    import json
    if not json_path.exists():
        return []
    with open(json_path) as f:
        return json.load(f)
