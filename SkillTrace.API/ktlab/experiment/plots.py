from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
from sklearn.metrics import roc_curve

MODELS = ["skill_rate", "bkt", "irt", "irt_item"]
LABEL = {"skill_rate": "Частота за навичкою", "bkt": "BKT", "irt": "IRT (тема)",
         "irt_item": "IRT (завдання)"}
COLOR = {"bkt": "#2a78d6", "irt": "#eb6834", "irt_item": "#1baf7a", "skill_rate": "#8a8a85"}
BLUE, ORANGE, GREEN, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#777"
DPI = 200
BKT_MAP_PARAMS = (0.10, 0.19, 0.31)

STYLE = {"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
         "axes.spines.right": False, "axes.edgecolor": "#888", "axes.grid": True,
         "grid.color": "#e1e0d9", "grid.linewidth": 0.6}


def _decimal_comma(digits: int | None = None) -> FuncFormatter:
    if digits is None:
        return FuncFormatter(lambda v, _: f"{v:.3f}".rstrip("0").rstrip(".").replace(".", ","))
    return FuncFormatter(lambda v, _: f"{v:.{digits}f}".replace(".", ","))


def _save(fig, path: Path) -> Path:
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path

def bkt_update(p, correct: bool, T: float, S: float, G: float):
    pc = p * (1 - S) + (1 - p) * G
    post = p * (1 - S) / pc if correct else p * S / (1 - pc)
    return post + (1 - post) * T


def plot_bkt_map(path: Path, T: float, S: float, G: float) -> Path:
    with plt.rc_context({**STYLE, "font.size": 10.5}):
        p = np.linspace(0, 1, 401)
        fig, ax = plt.subplots(figsize=(5.8, 4.3))
        ax.plot(p, bkt_update(p, True, T, S, G), color=BLUE, lw=2.2,
                label="після правильної відповіді")
        ax.plot(p, bkt_update(p, False, T, S, G), color=ORANGE, lw=2.2,
                label="після хибної відповіді")
        ax.plot([0, 1], [0, 1], color=GRAY, lw=1.2, ls="--", label="без зміни оцінки")
        fixed = 0.62
        for _ in range(300):
            fixed = bkt_update(fixed, False, T, S, G)
        ax.plot([fixed], [fixed], "o", color=ORANGE, ms=7)
        ax.annotate(f"нерухома точка {fixed:.3f}".replace(".", ","), (fixed, fixed),
                    xytext=(0.22, 0.04), arrowprops=dict(arrowstyle="->", color=GRAY))
        ax.set_xlabel("Оцінка засвоєння до відповіді P(Lₜ)")
        ax.set_ylabel("Оцінка засвоєння після відповіді P(Lₜ₊₁)")
        ax.xaxis.set_major_formatter(_decimal_comma(1))
        ax.yaxis.set_major_formatter(_decimal_comma(1))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.02)
        ax.legend(frameon=False, loc="upper left")
        fig.tight_layout()
        return _save(fig, path)


def plot_irt_curves(path: Path) -> Path:
    curves = [(1.0, 0.0, BLUE, "a = 1, b = 0"), (2.0, 0.0, ORANGE, "a = 2, b = 0"),
              (1.0, 1.5, GREEN, "a = 1, b = 1,5"), (0.5, -1.0, "#8a8a85", "a = 0,5, b = −1")]
    minus = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10}):
        th = np.linspace(-4, 4, 400)
        fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.2))
        for a, b, c, lab in curves:
            p = 1 / (1 + np.exp(-a * (th - b)))
            axs[0].plot(th, p, color=c, lw=2, label=lab)
            axs[1].plot(th, a * a * p * (1 - p), color=c, lw=2, label=lab)
        axs[0].set_ylabel("P(y = 1 | θ)")
        axs[1].set_ylabel("I(θ)")
        for ax, t in zip(axs, ["а", "б"]):
            ax.set_xlabel("Здібність θ")
            ax.grid(color="#e1e0d9", lw=0.6)
            ax.spines[["top", "right"]].set_visible(False)
            ax.xaxis.set_major_formatter(minus)
            ax.yaxis.set_major_formatter(minus)
            ax.text(0.5, -0.36, f"{t})", transform=ax.transAxes, ha="center", fontsize=10.5)
        axs[0].legend(frameon=False, loc="upper left", fontsize=9)
        fig.tight_layout()
        return _save(fig, path)

def plot_dataset(path: Path, per_student: np.ndarray, per_skill: np.ndarray) -> Path:
    with plt.rc_context(STYLE):
        fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.3))
        for ax, values, nbins, xl, yl in [
                (axs[0], per_student, 30, "Кількість відповідей студента", "Кількість студентів"),
                (axs[1], per_skill, 25, "Кількість відповідей з навички", "Кількість навичок")]:
            ax.hist(values, bins=np.logspace(0, np.log10(values.max()), nbins),
                    color=BLUE, edgecolor="white")
            ax.set_xscale("log")
            ax.set_xlabel(xl)
            ax.set_ylabel(yl)
            med = np.median(values)
            ax.axvline(med, color=ORANGE, lw=2, ls="--", label=f"медіана = {int(med)}")
            ax.legend(frameon=False)
        for ax, t in zip(axs, "аб"):
            ax.text(0.5, -0.25, f"{t})", transform=ax.transAxes, ha="center")
        fig.tight_layout()
        return _save(fig, path)


def plot_roc(path: Path, folds: list, summary: dict) -> Path:
    y = np.concatenate([F["y"] for F in folds])
    comma = _decimal_comma()
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(5.6, 4.9))
        for m in MODELS:
            p = np.concatenate([F[m] for F in folds])
            fpr, tpr, _ = roc_curve(y, p)
            k = np.linspace(0, len(fpr) - 1, 2000).astype(int)
            auc = f"{summary['pooled'][m]['auc']:.3f}".replace(".", ",")
            ax.plot(fpr[k], tpr[k], color=COLOR[m], lw=2,
                    ls="--" if m == "skill_rate" else "-", label=f"{LABEL[m]} (AUC = {auc})")
        ax.plot([0, 1], [0, 1], color="#bbb", lw=1)
        ax.set_xlabel("Частка хибних спрацювань (FPR)")
        ax.set_ylabel("Частка правильних спрацювань (TPR)")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.xaxis.set_major_formatter(comma)
        ax.yaxis.set_major_formatter(comma)
        ax.legend(frameon=False, loc="lower right")
        fig.tight_layout()
        return _save(fig, path)


def plot_bkt_params(path: Path, params: list[dict]) -> Path:
    names = [("p_init", "L₀ (початкове засвоєння)"), ("p_transit", "T (навчання)"),
             ("p_slip", "S (помилка)"), ("p_guess", "G (вгадування)")]
    with plt.rc_context(STYLE):
        fig, axs = plt.subplots(2, 2, figsize=(6.5, 5.4), sharey=True)
        axs = axs.ravel()
        for ax, (key, name), t in zip(axs, names, "абвг"):
            v = np.array([x[key] for x in params])
            ax.hist(v, bins=np.linspace(0, 1, 21), color=BLUE, edgecolor="white")
            ax.set_xlabel(name)
            ax.xaxis.set_major_formatter(_decimal_comma(1))
            ax.axvline(np.median(v), color=ORANGE, lw=2, ls="--")
            ax.text(0.5, -0.36, f"{t})", transform=ax.transAxes, ha="center")
        axs[0].set_ylabel("Кількість навичок")
        axs[2].set_ylabel("Кількість навичок")
        fig.tight_layout()
        return _save(fig, path)


def plot_irt_params(path: Path, topic_params: list[dict], item_params: list[dict]) -> Path:
    with plt.rc_context(STYLE):
        fig, axs = plt.subplots(1, 3, figsize=(6.5, 3.1))
        axs[0].hist([x["discrimination"] for x in topic_params], bins=np.linspace(0.2, 3, 22),
                    color=BLUE, edgecolor="white")
        axs[0].set_xlabel("a (розрізнювальна\nздатність теми)")
        axs[0].set_ylabel("Кількість тем")
        axs[1].hist([x["difficulty"] for x in topic_params], bins=np.linspace(-3, 3, 25),
                    color=BLUE, edgecolor="white")
        axs[1].set_xlabel("b (складність\nтеми)")
        axs[1].set_ylabel("Кількість тем")
        axs[2].hist([x["difficulty"] for x in item_params], bins=np.linspace(-3, 3, 31),
                    color=GREEN, edgecolor="white")
        axs[2].set_xlabel("b (складність\nзавдань)")
        axs[2].set_ylabel("Кількість завдань")
        for ax, t in zip(axs, "абв"):
            ax.xaxis.set_major_formatter(_decimal_comma(1))
            ax.text(0.5, -0.66, f"{t})", transform=ax.transAxes, ha="center")
        fig.tight_layout(w_pad=0.8)
        return _save(fig, path)


def plot_auc_bins(path: Path, summary: dict) -> Path:
    panels = [("e3_by_history", ["2–5", "6–10", "11–20", "21–50", "51–100", ">100"],
               "Номер відповіді в історії студента", "а"),
              ("e3_by_opportunity", ["1", "2", "3", "4–5", "6–10", ">10"],
               "Номер спроби з навичкою", "б")]
    with plt.rc_context(STYLE):
        fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.7), sharey=True)
        for ax, (key, ticks, xl, t) in zip(axs, panels):
            rows = summary[key]
            x = np.arange(len(rows))
            for m in MODELS:
                ax.plot(x, [r[m] for r in rows], color=COLOR[m], lw=2, marker="o", ms=6,
                        ls="--" if m == "skill_rate" else "-", label=LABEL[m])
            ax.set_xticks(x, ticks, rotation=35, fontsize=9)
            ax.set_xlabel(xl)
            ax.yaxis.set_major_formatter(_decimal_comma())
            ax.text(0.5, -0.47, f"{t})", transform=ax.transAxes, ha="center", fontsize=10)
        axs[0].set_ylabel("ROC-AUC")
        fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", ncol=4,
                   frameon=False, bbox_to_anchor=(0.5, 1.02))
        fig.tight_layout(rect=(0, 0, 1, 0.93))
        return _save(fig, path)


def plot_trajectory(path: Path, trajectory: dict) -> Path:
    rows = trajectory["rows"]
    style = {k: v for k, v in STYLE.items() if k != "axes.edgecolor"}
    with plt.rc_context(style):
        x = np.arange(1, len(rows) + 1)
        fig, ax = plt.subplots(figsize=(6.5, 3.0))
        ax.plot(x, [r["bkt"] for r in rows], "-o", color=BLUE, lw=2, label="BKT")
        ax.plot(x, [r["irt"] for r in rows], "-s", color=ORANGE, lw=2, label="IRT (тема)")
        for xi, r in zip(x, rows):
            ax.scatter(xi, 1.05 if r["y"] else -0.05, marker="o" if r["y"] else "x",
                       color=GREEN if r["y"] else "#c0392b", s=60, zorder=3)
        ax.set_ylim(-0.12, 1.12)
        ax.set_xticks(x)
        ax.set_xlabel("Номер спроби з навичкою")
        ax.set_ylabel("Прогноз правильної відповіді")
        ax.yaxis.set_major_formatter(_decimal_comma(1))
        ax.legend(frameon=False, loc="lower right")
        fig.tight_layout()
        return _save(fig, path)

def make_all(results_dir: str | Path, out_dir: str | Path) -> list[Path]:
    from .analysis import load_folds

    res, out = Path(results_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    load = lambda name: json.loads((res / name).read_text(encoding="utf-8"))
    summary = load("summary.json")
    bkt_params = load("bkt_params_fold0.json")
    T, S, G = BKT_MAP_PARAMS
    stats = np.load(res / "data_stats.npz")
    folds = load_folds(res)
    return [
        plot_bkt_map(out / "bkt_map.png", T, S, G),
        plot_irt_curves(out / "irt_icc.png"),
        plot_dataset(out / "res_data.png", stats["per_student"], stats["per_skill"]),
        plot_roc(out / "res_roc.png", folds, summary),
        plot_bkt_params(out / "res_bkt_params.png", bkt_params),
        plot_irt_params(out / "res_irt_params.png", load("irt_params_fold0.json"),
                        load("irt_item_params_fold0.json")),
        plot_auc_bins(out / "res_bins.png", summary),
        plot_trajectory(out / "res_traj.png", load("trajectory.json")),
    ]
