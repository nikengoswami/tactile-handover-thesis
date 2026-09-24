from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def evaluate_model(name: str, model, X_train, X_test, y_train, y_test) -> dict:
    model.fit(X_train, y_train)
    predicted = model.predict(X_test)
    return {
        "model": name,
        "accuracy": float(accuracy_score(y_test, predicted)),
        "precision": float(precision_score(y_test, predicted, zero_division=0)),
        "recall": float(recall_score(y_test, predicted, zero_division=0)),
        "f1": float(f1_score(y_test, predicted, zero_division=0)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare release-readiness baseline models")
    parser.add_argument("--features", default="data/real_processed/features.npy")
    parser.add_argument("--labels", default="data/real_processed/labels.npy")
    parser.add_argument("--test-size", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    features = np.load(args.features)
    labels = np.load(args.labels).astype(int)
    if features.shape[0] != labels.shape[0]:
        raise ValueError("Feature and label counts do not match")
    if np.unique(labels).size < 2:
        raise ValueError("Model comparison requires both classes")

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=args.test_size,
        random_state=args.seed,
        stratify=labels,
    )
    models = [
        (
            "logistic_regression",
            make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, random_state=args.seed)),
        ),
        (
            "random_forest",
            RandomForestClassifier(n_estimators=200, random_state=args.seed, class_weight="balanced"),
        ),
    ]

    print("Model comparison:")
    for name, model in models:
        metrics = evaluate_model(name, model, X_train, X_test, y_train, y_test)
        print(
            f"{metrics['model']}: accuracy={metrics['accuracy']:.4f} "
            f"precision={metrics['precision']:.4f} recall={metrics['recall']:.4f} "
            f"f1={metrics['f1']:.4f}"
        )


if __name__ == "__main__":
    main()