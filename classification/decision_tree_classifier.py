# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
DECISION TREE CLASSIFIER  (with a tree diagram)

Predicts a category by asking yes/no questions about the inputs. Best feature
of decision trees: you can read the rules straight off the picture.

USAGE:
    python classification/decision_tree_classifier.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth \\
        --target Species --max-depth 3
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, load_table, require_columns, show_or_save,
    add_common_args, apply_common_args,
)
from classification._shared import (  # noqa: E402
    report_classifier, plot_confusion_and_importance,
)
import seaborn as sns  # noqa: E402


def run_tree_classifier(file, features, target, max_depth=3, sheet=None,
                       title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].astype(str).values   # tree label rendering prefers strings

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42,
                                          stratify=y)
    model = DecisionTreeClassifier(max_depth=max_depth, random_state=42).fit(Xtr, ytr)
    classes = list(model.classes_)
    acc_te, cm = report_classifier(
        f"Decision Tree (depth {max_depth})", target, classes,
        ytr, model.predict(Xtr), yte, model.predict(Xte),
    )
    print("\nFeature importance:")
    for f, imp in sorted(zip(features, model.feature_importances_),
                         key=lambda t: t[1], reverse=True):
        print(f"  {f:<25}  {imp:.3f}")

    fig, axes = plt.subplots(1, 2, figsize=(16, 6),
                             gridspec_kw={"width_ratios": [1.6, 1]})
    plot_tree(model, feature_names=features, class_names=classes,
              filled=True, rounded=True, ax=axes[0], fontsize=9,
              impurity=False, precision=2)
    axes[0].set_title(title or f"Decision tree (depth {max_depth})", loc="left")

    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=axes[1],
                xticklabels=classes, yticklabels=classes,
                cbar=False, linewidths=0.5, linecolor="white")
    axes[1].set_xlabel("predicted")
    axes[1].set_ylabel("actual")
    axes[1].set_title(f"Confusion matrix  (accuracy = {acc_te:.0%})", loc="left")

    fig.suptitle(f"Decision tree classifier: {target}",
                 x=0.04, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix=f"_tree{max_depth}_cls")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Decision tree classifier with diagram.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--max-depth", type=int, default=3)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_tree_classifier(args.file, args.features, args.target, args.max_depth,
                        args.sheet, args.title, args.save_to)
