from __future__ import annotations

from typing import Dict

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def evaluate_feature_set(
    features: np.ndarray,
    labels: np.ndarray,
    test_size: float = 0.2,
    seed: int = 42,
) -> dict:
    """Evaluate a feature matrix with a reproducible stratified holdout."""
    X = np.asarray(features, dtype=float)
    y = np.asarray(labels, dtype=int)
    if X.ndim != 2 or X.shape[0] != y.shape[0]:
        raise ValueError("features must be 2D and match the number of labels")
    if np.unique(y).size < 2:
        raise ValueError("evaluation requires both label classes")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=seed,
        stratify=y,
    )
    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=500, random_state=seed),
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]
    matrix = confusion_matrix(y_test, predictions, labels=[0, 1])

    return {
        "n_samples": int(X.shape[0]),
        "n_features": int(X.shape[1]),
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(precision_score(y_test, predictions, zero_division=0)),
        "recall": float(recall_score(y_test, predictions, zero_division=0)),
        "f1": float(f1_score(y_test, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
        "confusion": {
            "tn": int(matrix[0, 0]),
            "fp": int(matrix[0, 1]),
            "fn": int(matrix[1, 0]),
            "tp": int(matrix[1, 1]),
        },
    }


def run_ablation(features: np.ndarray, labels: np.ndarray, seed: int = 42) -> Dict[str, dict]:
    """Compare all features with contact-only and temporal-only subsets."""
    X = np.asarray(features, dtype=float)
    if X.shape[1] < 12:
        raise ValueError("the standard tactile feature vector requires 12 columns")
    feature_sets = {
        "all_features": X,
        "contact_means": X[:, :6],
        "temporal_variability": X[:, 6:12],
    }
    return {
        name: evaluate_feature_set(values, labels, seed=seed)
        for name, values in feature_sets.items()
    }