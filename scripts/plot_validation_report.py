from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot the software validation report")
    parser.add_argument("--report", default="results/software_validation.json")
    parser.add_argument("--output-dir", default="results/validation_plots")
    args = parser.parse_args()

    report = json.loads(Path(args.report).read_text(encoding="utf-8"))
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ablation = report["ablation"]
    names = list(ablation)
    scores = [ablation[name]["f1"] for name in names]
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(names, scores, color=["#1f77b4", "#2ca02c", "#ff7f0e"])
    axis.set_ylim(0.0, 1.05)
    axis.set_ylabel("F1 score")
    axis.set_title("Tactile feature ablation")
    axis.tick_params(axis="x", rotation=20)
    figure.tight_layout()
    figure.savefig(output_dir / "ablation_f1.png", dpi=160)
    plt.close(figure)

    confusion = report["learned_baseline"]["confusion"]
    matrix = np.array([
        [confusion["tn"], confusion["fp"]],
        [confusion["fn"], confusion["tp"]],
    ])
    figure, axis = plt.subplots(figsize=(5, 4))
    image = axis.imshow(matrix, cmap="Blues", vmin=0)
    axis.set_xticks([0, 1], labels=["Predicted 0", "Predicted 1"])
    axis.set_yticks([0, 1], labels=["Actual 0", "Actual 1"])
    axis.set_title("Learned baseline confusion matrix")
    for row in range(2):
        for column in range(2):
            axis.text(column, row, str(matrix[row, column]), ha="center", va="center")
    figure.colorbar(image, ax=axis)
    figure.tight_layout()
    figure.savefig(output_dir / "confusion_matrix.png", dpi=160)
    plt.close(figure)

    print(f"Saved validation plots to {output_dir}")


if __name__ == "__main__":
    main()