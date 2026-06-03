# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
Internal helpers for the classification scripts. Non-experts can ignore.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight, banner,
)


def report_classifier(model_name, target, classes, ytr, ytr_pred, yte, yte_pred):
    """Print accuracy, confusion matrix, classification report."""
    acc_tr = accuracy_score(ytr, ytr_pred)
    acc_te = accuracy_score(yte, yte_pred)
    banner(f"{model_name}: predicting {target}")
    print(f"Accuracy:   train = {acc_tr:.1%}    test = {acc_te:.1%}")
    cm = confusion_matrix(yte, yte_pred, labels=classes)
    print("\nConfusion matrix (rows = actual, cols = predicted):")
    print("           " + "  ".join(f"{c!s:>10}" for c in classes))
    for label, row in zip(classes, cm):
        print(f"  {label!s:>8}   " + "  ".join(f"{v:>10}" for v in row))
    print("\nClassification report:")
    print(classification_report(yte, yte_pred, zero_division=0))
    return acc_te, cm


def plot_confusion_and_importance(model_name, target, classes,
                                  cm, acc_te,
                                  importance=None, feature_names=None,
                                  save_path_suggestion=None):
    """Returns (fig, (ax_cm, ax_imp_or_none))."""
    if importance is not None and feature_names is not None:
        fig, axes = plt.subplots(1, 2, figsize=(13, 5))
        ax_cm, ax_imp = axes[0], axes[1]
    else:
        fig, ax_cm = plt.subplots(figsize=(6.5, 5.5))
        ax_imp = None

    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax_cm,
                xticklabels=classes, yticklabels=classes,
                cbar=False, linewidths=0.5, linecolor="white")
    ax_cm.set_xlabel("predicted")
    ax_cm.set_ylabel("actual")
    ax_cm.set_title(f"Confusion matrix  (accuracy = {acc_te:.0%})", loc="left")

    if ax_imp is not None:
        pairs = sorted(zip(feature_names, importance),
                       key=lambda t: abs(t[1]), reverse=True)
        names = [f for f, _ in pairs]
        vals = [v for _, v in pairs]
        colors = gray_with_one_highlight(len(names), 0,
                                         accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
        ax_imp.barh(range(len(names)), vals, color=colors,
                    edgecolor="white", linewidth=0.5)
        ax_imp.set_yticks(range(len(names)))
        ax_imp.set_yticklabels(names)
        ax_imp.invert_yaxis()
        ax_imp.set_xlabel("importance / influence")
        ax_imp.set_title("Which inputs mattered most", loc="left")
        strip_chart_junk(ax_imp)

    fig.suptitle(f"{model_name}: {target}",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    return fig
