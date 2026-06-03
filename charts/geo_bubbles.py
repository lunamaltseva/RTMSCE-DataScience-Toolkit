# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
GEO BUBBLE MAP

Plots a circle at each (latitude, longitude). The circle's size is the
value, and the color can be a category. This needs no GIS libraries -- just
matplotlib -- so it works anywhere.

  For a true country/region choropleth you'd need geopandas + a shapefile.
  For most real-world questions ("where are our customers / incidents /
  outlets concentrated?") this simpler map is what you actually want.

USAGE:
    python charts/geo_bubbles.py data.xlsx --lat Latitude --lon Longitude \\
        --value Revenue --color Region
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_MULTI, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_geo_bubbles(file, lat, lon, value=None, color=None, sheet=None,
                     title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, lat, lon)
    if value:
        require_columns(df, value)
    if color:
        require_columns(df, color)
    df = df[[lat, lon] + ([value] if value else []) + ([color] if color else [])].dropna()

    if value:
        sizes = df[value].astype(float)
        sizes = 30 + 400 * (sizes - sizes.min()) / max(1e-9, sizes.max() - sizes.min())
    else:
        sizes = np.full(len(df), 50.0)

    banner(f"Geo bubble map  ({len(df)} points)")
    print(f"Latitude range:  {df[lat].min():.4f}  to  {df[lat].max():.4f}")
    print(f"Longitude range: {df[lon].min():.4f}  to  {df[lon].max():.4f}")
    if value:
        print(f"{value}: min={df[value].min():.2f}  max={df[value].max():.2f}  "
              f"mean={df[value].mean():.2f}")
    if color:
        print(f"\nCounts by {color}:")
        print(df[color].value_counts().to_string())

    fig, ax = plt.subplots(figsize=(10, 7))
    if color:
        cats = df[color].unique()
        colors = (SWD_MULTI * 3)[:len(cats)]
        for cat, c in zip(cats, colors):
            mask = df[color].values == cat
            ax.scatter(df[lon].values[mask], df[lat].values[mask],
                       s=sizes.values[mask], color=c, alpha=0.6,
                       edgecolor="white", linewidth=0.6, label=str(cat))
        ax.legend(title=color, loc="best", frameon=False)
    else:
        ax.scatter(df[lon].values, df[lat].values, s=sizes,
                   color=SWD_ACCENT, alpha=0.6,
                   edgecolor="white", linewidth=0.6)

    ax.set_xlabel("longitude")
    ax.set_ylabel("latitude")
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_title(title or f"Geographic distribution"
                          + (f" of {value}" if value else ""), loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_geo")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Bubble map from lat/lon data.")
    p.add_argument("file")
    p.add_argument("--lat", required=True, help="Latitude column")
    p.add_argument("--lon", required=True, help="Longitude column")
    p.add_argument("--value", default=None, help="Numeric column for bubble size")
    p.add_argument("--color", default=None, help="Categorical column for bubble color")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_geo_bubbles(args.file, args.lat, args.lon, args.value, args.color,
                     args.sheet, args.title, args.save_to)
