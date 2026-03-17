"""
Model evaluation: accuracy, precision, recall, F1 for clothing attributes;
precision@k, recall@k, MRR for recommendations (optional).
"""
import argparse
import json
from pathlib import Path
from typing import List

import numpy as np
import torch
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from torch.utils.data import DataLoader

from src.feature_extraction import FeatureExtractor
from models.train_clothing_model import FashionMNISTWrapper

# Recommendation metrics
def precision_at_k(relevant: set, retrieved: List[int], k: int) -> float:
    ret = retrieved[:k]
    if not ret:
        return 0.0
    return len(relevant & set(ret)) / len(ret)


def recall_at_k(relevant: set, retrieved: List[int], k: int) -> float:
    if not relevant:
        return 0.0
    ret = retrieved[:k]
    return len(relevant & set(ret)) / len(relevant)


def mean_reciprocal_rank(relevant: set, retrieved: List[int]) -> float:
    for i, id in enumerate(retrieved):
        if id in relevant:
            return 1.0 / (i + 1)
    return 0.0


def evaluate_classification(
    model_path: str,
    data_dir: str = "./data",
    batch_size: int = 64,
    device: str = None,
) -> dict:
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    ds = FashionMNISTWrapper(data_dir, train=False)
    loader = DataLoader(ds, batch_size=batch_size, shuffle=False)
    extractor = FeatureExtractor(model_path=model_path, device=device)
    model = extractor.model
    model.eval()

    all_type_pred = []
    all_type_true = []
    for batch in loader:
        x = batch["image"].to(extractor.device)
        with torch.no_grad():
            out = model(x)
        pred = out["type_logits"].argmax(dim=1).cpu().numpy()
        all_type_pred.extend(pred.tolist())
        all_type_true.extend(batch["type_idx"].cpu().numpy().tolist())

    acc = accuracy_score(all_type_true, all_type_pred)
    p, r, f1, _ = precision_recall_fscore_support(
        all_type_true, all_type_pred, average="weighted", zero_division=0
    )
    return {
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1_score": float(f1),
    }


def evaluate_recommendation(items: list, k: int = 5) -> dict:
    """Placeholder: with real outfit relevance labels you'd compute P@k, R@k, MRR."""
    from src.recommendation_engine import hybrid_recommend
    suggestions = hybrid_recommend(items, top_k=k)
    scores = [s[1] for s in suggestions]
    return {
        "num_suggestions": len(suggestions),
        "avg_score": float(np.mean(scores)) if scores else 0,
        "max_score": float(max(scores)) if scores else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="")
    parser.add_argument("--data-dir", type=str, default="./data")
    parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args()

    if args.model and Path(args.model).exists():
        metrics = evaluate_classification(args.model, args.data_dir, args.batch_size)
        print("Classification metrics:", json.dumps(metrics, indent=2))
    else:
        print("No model path provided; skipping classification eval.")
    print("Recommendation metrics require labeled outfit data; run hybrid_recommend on your wardrobe for score stats.")


if __name__ == "__main__":
    main()
