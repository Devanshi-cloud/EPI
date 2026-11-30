"""Generate reproducible LaTeX/PGFPlots figures from the project data.

Run from the repository root with: python paper/generate_figures.py
Uses only Python's standard library and data/merged_data.csv.
"""

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = Path(__file__).resolve().parent / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)


def load_country_data():
    rows = []
    with (ROOT / "data" / "merged_data.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            try:
                gdp = float(row["GDP"])
                epi = float(row["EPI.new"])
                if gdp > 0 and math.isfinite(gdp) and math.isfinite(epi):
                    rows.append((math.log10(gdp), epi))
            except (KeyError, ValueError):
                continue
    if not rows:
        raise ValueError("No valid GDP/EPI records were found in data/merged_data.csv")
    return rows


def save_latex_plots():
    rows = load_country_data()
    xs, ys = zip(*rows)
    mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in rows) / sum((x - mean_x) ** 2 for x in xs)
    intercept = mean_y - slope * mean_x
    coordinates = "\n".join(f"({x:.6f},{y:.3f})" for x, y in rows)
    scatter_tex = r"""\begin{tikzpicture}
\begin{axis}[
  width=0.88\linewidth, height=7cm,
  xlabel={GDP per capita (US dollars, log scale)}, ylabel={EPI score},
  xmin=0, xmax=6, ymin=0, ymax=100,
  grid=major, grid style={draw=gray!18},
  tick label style={font=\small}, label style={font=\small},
  title={Country-level EPI and GDP per capita}
]
\addplot[only marks, mark=*, mark size=1.5pt, color=epiTeal, opacity=0.55] coordinates {
COORDINATES
};
\addplot[draw=red!75!black, thick, domain=MINX:MAXX] {INTERCEPT + SLOPE*x};
\end{axis}
\end{tikzpicture}
""".replace("COORDINATES", coordinates).replace("MINX", f"{min(xs):.6f}").replace("MAXX", f"{max(xs):.6f}").replace("INTERCEPT", f"{intercept:.6f}").replace("SLOPE", f"{slope:.6f}")
    (FIGURES / "epi_gdp_scatter.tex").write_text(scatter_tex, encoding="utf-8")

    model_tex = r"""\begin{tikzpicture}
\begin{axis}[
  ybar, bar width=24pt, width=0.86\linewidth, height=7cm,
  ylabel={Test-set R²}, xlabel={Regression model},
  ymin=0, ymax=0.8, symbolic x coords={Linear,Forest,Boosting},
  xtick=data, xticklabels={Linear Regression,Random Forest,Gradient Boosting},
  xticklabel style={font=\small, rotate=15, anchor=east},
  nodes near coords, nodes near coords style={font=\small},
  grid=major, grid style={draw=gray!18},
  title={Reported predictive model comparison}
]
\addplot[fill=epiTeal, draw=epiTeal] coordinates {(Linear,0.666) (Forest,0.695) (Boosting,0.673)};
\end{axis}
\end{tikzpicture}
"""
    (FIGURES / "model_comparison.tex").write_text(model_tex, encoding="utf-8")


if __name__ == "__main__":
    save_latex_plots()
    print(f"Wrote LaTeX figures to {FIGURES}")
