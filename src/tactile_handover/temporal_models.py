from __future__ import annotations

from typing import Dict

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def _sequence_metrics(model, X_train, X_test, y_train, y_test) -> dict:
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]
    return {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(precision_score(y_test, predictions, zero_division=0)),
        "recall": float(recall_score(y_test, predictions, zero_division=0)),
        "f1": float(f1_score(y_test, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
    }


def compare_temporal_models(
    sequences: np.ndarray,
    labels: np.ndarray,
    test_size: float = 0.2,
    seed: int = 42,
) -> Dict[str, dict]:
    """Compare sequence-level linear and nonlinear CPU baselines."""
    arr = np.asarray(sequences, dtype=float)
    y = np.asarray(labels, dtype=int)
    if arr.ndim < 2:
        raise ValueError("sequences must have shape (N, T) or (N, T, F)")
    if arr.shape[0] != y.shape[0]:
        raise ValueError("sequence and label counts do not match")
    if np.unique(y).size < 2:
        raise ValueError("temporal evaluation requires both label classes")

    X = arr.reshape(arr.shape[0], -1)
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=seed,
        stratify=y,
    )
    models = {
        "sequence_logistic": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=500, random_state=seed),
        ),
        "sequence_mlp": make_pipeline(
            StandardScaler(),
            MLPClassifier(
                hidden_layer_sizes=(32,),
                max_iter=500,
                early_stopping=True,
                random_state=seed,
            ),
        ),
    }
    return {
        name: _sequence_metrics(model, X_train, X_test, y_train, y_test)
        for name, model in models.items()
    }