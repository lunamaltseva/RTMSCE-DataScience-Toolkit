# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
Shared utilities for every script in this project.

Most users never need to read this file — but if you're curious:

  * load_table(path)       reads .xlsx or .csv into a pandas DataFrame
  * require_columns(df, *) gives a friendly error if a named column is missing
  * apply_swd_style()      sets the global matplotlib look (Storytelling-with-Data)
  * show_or_save(fig, ...) saves a PNG next to the data file AND opens a window
  * banner(text)           prints a nicely separated heading
  * SWD_GRAY / SWD_ACCENT  the two main colors used across charts
  * gray_with_one_highlight(values, highlight_index) gives you a palette where
    every bar is gray except the one you want to draw attention to.

Design rules baked in here, following Cole Nussbaumer Knaflic:
  * Most ink is gray; one accent color carries the message.
  * No top/right spines, no vertical gridlines, no chart borders, no 3D.
  * Titles are left-aligned and meant to state a takeaway, not just a label.
  * Direct labels at the end of lines beat legends.
  * Bars are sorted by value unless order is meaningful (time, ranking).
  * All text is horizontal -- the only exception is the y-axis label.
  * Ticks are on by default but every chart accepts --no-ticks.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Color palette (color-blind safe; one accent, the rest grays)
# ---------------------------------------------------------------------------
SWD_ACCENT     = "#1F77B4"   # the "look here" blue
SWD_ACCENT_ALT = "#D1495B"   # only for the rare 2-series case where contrast is needed
SWD_GRAY_DARK  = "#3F3F3F"
SWD_GRAY       = "#7F7F7F"
SWD_GRAY_LIGHT = "#BFBFBF"
SWD_GRAY_PALE  = "#E5E5E5"

# Multi-series palette: distinct hues but muted; works for color-blind users.
SWD_MULTI = [
    "#1F77B4",  # blue
    "#FF7F0E",  # orange
    "#2CA02C",  # green
    "#7F7F7F",  # gray
    "#9467BD",  # purple
    "#8C564B",  # brown
    "#E377C2",  # pink
    "#17BECF",  # teal
]


# ---------------------------------------------------------------------------
# Global chart style
# ---------------------------------------------------------------------------
def apply_swd_style():
    """Set matplotlib rcParams to the decluttered, SWD-style defaults."""
    plt.rcParams.update({
        "figure.figsize":      (9, 5.5),
        "figure.dpi":          110,
        "savefig.dpi":         150,
        "savefig.bbox":        "tight",

        "font.family":         "DejaVu Sans",
        "font.size":           11,
        "axes.titlesize":      14,
        "axes.titleweight":    "bold",
        "axes.titlelocation":  "left",
        "axes.titlepad":       14,
        "axes.labelsize":      11,
        "axes.labelcolor":     SWD_GRAY_DARK,
        "axes.edgecolor":      SWD_GRAY_LIGHT,
        "axes.linewidth":      0.8,

        # Remove top and right spines globally
        "axes.spines.top":     False,
        "axes.spines.right":   False,
        "axes.spines.left":    True,
        "axes.spines.bottom":  True,

        "xtick.color":         SWD_GRAY,
        "ytick.color":         SWD_GRAY,
        "xtick.labelsize":     10,
        "ytick.labelsize":     10,
        "xtick.major.size":    3,
        "ytick.major.size":    3,
        "xtick.major.width":   0.6,
        "ytick.major.width":   0.6,

        # Very light horizontal gridlines only; no vertical gridlines
        "axes.grid":           True,
        "axes.grid.axis":      "y",
        "grid.color":          SWD_GRAY_PALE,
        "grid.linewidth":      0.6,
        "axes.axisbelow":      True,

        "legend.frameon":      False,
        "legend.fontsize":     10,
        "legend.title_fontsize": 10,
    })


_SHOW_TICKS_DEFAULT = True


def set_default_show_ticks(show: bool):
    """Set the project-wide default for tick visibility.  Charts read this in
    strip_chart_junk unless they pass `show_ticks=` explicitly."""
    global _SHOW_TICKS_DEFAULT
    _SHOW_TICKS_DEFAULT = bool(show)


def strip_chart_junk(ax, keep_y_ticks=True, keep_x_ticks=True, show_ticks=None):
    """
    Extra decluttering applied after creating a chart.

    `show_ticks=False` hides the tick marks AND tick labels on both axes.
    `show_ticks=None` (default) honors the project-wide default, which
    `add_common_args` sets based on the user's `--no-ticks` flag.
    Tick labels are forced horizontal per the project's "all text horizontal
    except y-axis label" rule.
    """
    if show_ticks is None:
        show_ticks = _SHOW_TICKS_DEFAULT

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(SWD_GRAY_LIGHT)
    ax.spines["bottom"].set_color(SWD_GRAY_LIGHT)
    if not show_ticks:
        ax.tick_params(axis="both", which="both",
                       left=False, bottom=False,
                       labelleft=False, labelbottom=False)
    else:
        if not keep_y_ticks:
            ax.tick_params(axis="y", which="both", left=False)
        if not keep_x_ticks:
            ax.tick_params(axis="x", which="both", bottom=False)
    plt.setp(ax.get_xticklabels(), rotation=0, ha="center")
    plt.setp(ax.get_yticklabels(), rotation=0)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------------------
# CLI conveniences
# ---------------------------------------------------------------------------
def add_common_args(parser: argparse.ArgumentParser):
    """
    Attach the arguments every script accepts:  --sheet, --title, --save,
    and --no-ticks (with --ticks to force-on).  Call apply_common_args(args)
    right after parse_args() so --no-ticks takes effect project-wide.
    """
    parser.add_argument("--sheet", default=None,
                        help="Excel sheet name (default: first sheet)")
    parser.add_argument("--title", default=None,
                        help="Override the chart title")
    parser.add_argument("--save", dest="save_to", default=None,
                        help="Save the chart to this PNG path instead of next to the data")
    parser.add_argument("--no-ticks", "--noticks", dest="show_ticks",
                        action="store_false",
                        help="Hide tick marks and tick labels")
    parser.add_argument("--ticks", dest="show_ticks", action="store_true",
                        help="Force tick marks on (the default)")
    parser.set_defaults(show_ticks=True)
    return parser


def apply_common_args(args):
    """Apply CLI flags from add_common_args that affect project-wide state."""
    set_default_show_ticks(getattr(args, "show_ticks", True))


def long_labels(labels, threshold=10):
    """True if any label is long enough that a horizontal bar layout is kinder."""
    return any(len(str(L)) > threshold for L in labels)


def gray_with_one_highlight(n, highlight_index, accent=SWD_ACCENT, base=SWD_GRAY_LIGHT):
    """Return a list of n colors: every one is gray except `highlight_index`."""
    colors = [base] * n
    if 0 <= highlight_index < n:
        colors[highlight_index] = accent
    return colors


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
def load_table(path, sheet=None) -> pd.DataFrame:
    """Read .xlsx (or .xls) or .csv into a DataFrame, picked by file extension."""
    p = Path(path)
    if not p.exists():
        sys.exit(f"ERROR: file not found: {path}")
    suffix = p.suffix.lower()
    try:
        if suffix in (".xlsx", ".xls", ".xlsm"):
            return pd.read_excel(p, sheet_name=sheet if sheet is not None else 0)
        if suffix in (".csv", ".txt"):
            return pd.read_csv(p)
    except ImportError as e:
        if "openpyxl" in str(e):
            sys.exit("ERROR: missing 'openpyxl'.  Run:  pip install openpyxl")
        raise
    sys.exit(f"ERROR: unsupported file type '{suffix}'. Use .xlsx or .csv.")


def require_columns(df: pd.DataFrame, *cols):
    """Friendly error if any named column is missing from the DataFrame."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        have = ", ".join(df.columns)
        sys.exit(
            "ERROR: the file does not contain column(s): "
            + ", ".join(missing)
            + f"\n       Columns it does have: {have}"
        )


def numeric_columns(df: pd.DataFrame):
    """Return a list of column names whose dtype is numeric."""
    return df.select_dtypes(include=[np.number]).columns.tolist()


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
def show_or_save(fig, data_path, save_to=None, suffix="_chart"):
    """
    Always saves a PNG (next to the data file by default), and also opens a
    matplotlib window if the environment supports it.
    """
    p = Path(data_path)
    out = Path(save_to) if save_to else p.with_name(p.stem + suffix + ".png")
    fig.savefig(out)
    print(f"saved chart to: {out}")
    try:
        plt.show()
    except Exception:
        pass


def banner(text):
    line = "-" * max(40, len(text) + 2)
    print(f"\n{line}\n {text}\n{line}")
