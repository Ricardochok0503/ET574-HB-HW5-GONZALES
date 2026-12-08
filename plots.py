"""
plots.py
Matplotlib visualizations for the Phishing Websites dataset.

The WXAgg backend is used so every graph opens in its own pop-up
window (with the Matplotlib toolbar) inside the wxPython application.
"""

import matplotlib

matplotlib.use("WXAgg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

PHISHING_COLOR = "#d62728"
LEGIT_COLOR = "#2ca02c"
VALUE_NAMES = {-1: "-1 (suspicious)", 0: "0 (neutral)", 1: "1 (legitimate)"}


def pretty(name):
    """'having_IP_Address' -> 'Having IP Address'."""
    words = name.split("_")
    # Keep words that already have capitals inside (URL, SSLfinal, popUpWidnow)
    return " ".join(w if any(c.isupper() for c in w[1:]) else w.capitalize() for w in words)


def plot_class_distribution(dataset):
    counts = dataset.class_counts()
    total = counts.sum()

    fig, ax = plt.subplots(figsize=(7, 5))
    fig.canvas.manager.set_window_title("Class Distribution")
    bars = ax.bar(counts.index, counts.values, color=[PHISHING_COLOR, LEGIT_COLOR],
                  width=0.55, alpha=0.85)
    for bar, value in zip(bars, counts.values):
        ax.annotate(f"{value:,}\n({100 * value / total:.1f}%)",
                    (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    ha="center", va="bottom", fontsize=10)
    ax.set_title("Phishing Websites: Class Distribution")
    ax.set_ylabel("Number of websites")
    ax.set_ylim(0, counts.max() * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    fig.tight_layout()
    return fig


def plot_top_correlations(dataset, top_n=10):
    corr = dataset.feature_correlations().head(top_n)[::-1]  # strongest on top
    colors = [LEGIT_COLOR if c > 0 else PHISHING_COLOR for c in corr.values]

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    fig.canvas.manager.set_window_title("Top Correlated Features")
    ax.barh([pretty(n) for n in corr.index], corr.values, color=colors, alpha=0.85)
    for i, value in enumerate(corr.values):
        ax.text(value + (0.01 if value >= 0 else -0.01), i, f"{value:.2f}",
                va="center", ha="left" if value >= 0 else "right", fontsize=9)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_title(f"Top {top_n} Features Correlated with Website Result")
    ax.set_xlabel("Pearson correlation with Result (+ legitimate / - phishing)")
    lim = max(0.1, float(np.abs(corr.values).max()) * 1.2)
    ax.set_xlim(-lim, lim)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    fig.tight_layout()
    return fig


def plot_feature_breakdown(dataset, feature):
    table = dataset.phishing_rate_by_value(feature)
    labels = [VALUE_NAMES.get(v, str(v)) for v in table.index]
    phishing = table["phishing_pct"].to_numpy()
    legit = 100.0 - phishing

    fig, ax = plt.subplots(figsize=(7.5, 5))
    fig.canvas.manager.set_window_title(f"Feature Breakdown - {feature}")
    x = np.arange(len(labels))
    width = 0.38
    ax.bar(x - width / 2, phishing, width, label="Phishing", color=PHISHING_COLOR, alpha=0.85)
    ax.bar(x + width / 2, legit, width, label="Legitimate", color=LEGIT_COLOR, alpha=0.85)
    for i, n in enumerate(table["count"]):
        ax.text(x[i], 102, f"n = {n:,}", ha="center", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 125)
    ax.set_ylabel("Percentage of websites (%)")
    ax.set_xlabel("Feature value")
    ax.set_title(f"Phishing vs Legitimate by '{pretty(feature)}'")
    ax.legend(loc="upper center", ncol=2, frameon=False)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    fig.tight_layout()
    return fig


def plot_correlation_heatmap(dataset, top_n=10):
    features = dataset.top_features(top_n)
    matrix = dataset.correlation_matrix(features)
    names = [pretty(f) for f in features]

    fig, ax = plt.subplots(figsize=(9, 7.5))
    fig.canvas.manager.set_window_title("Correlation Heatmap")
    image = ax.imshow(matrix, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(names)))
    ax.set_yticks(range(len(names)))
    ax.set_xticklabels(names, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(names, fontsize=9)
    for i in range(len(names)):
        for j in range(len(names)):
            ax.text(j, i, f"{matrix[i, j]:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(matrix[i, j]) > 0.6 else "black")
    fig.colorbar(image, ax=ax, label="Pearson correlation")
    ax.set_title(f"Correlation Between the Top {top_n} Features")
    fig.tight_layout()
    return fig


# Chart name shown in the GUI -> (function, needs a feature?)
CHARTS = {
    "Class distribution (bar)": (plot_class_distribution, False),
    "Top correlated features (bar)": (plot_top_correlations, False),
    "Feature breakdown (grouped bar)": (plot_feature_breakdown, True),
    "Correlation heatmap": (plot_correlation_heatmap, False),
}
