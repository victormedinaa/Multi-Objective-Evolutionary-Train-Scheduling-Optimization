"""Figures: Marey (time-distance) diagrams and convergence curves.

Colours are the first categorical slots of a palette checked for colour-vision deficiency;
every series also has its own marker, and the numbers behind each figure are in CSV files.
"""

from collections.abc import Sequence
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
from numpy.typing import NDArray

from rail_resched.problem.instance import Instance
from rail_resched.problem.simulator import simulate

SERIES_COLORS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17")
SERIES_MARKERS = ("o", "s", "^", "D", "v", "P")
PLANNED_COLOR = "#9c9c9c"
TEXT_COLOR = "#333333"
BLOCKAGE_COLOR = "#ec4647"
MINUTES_PER_HOUR = 60
DPI = 150


def _clock(minutes: float, _: object = None) -> str:
    return f"{int(minutes) // MINUTES_PER_HOUR:02d}:{int(minutes) % MINUTES_PER_HOUR:02d}"


def _style(ax: Axes) -> None:
    ax.grid(color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=TEXT_COLOR, labelsize=8)


def marey(
    instance: Instance,
    order: NDArray[np.int64],
    cancelled: NDArray[np.bool_],
    title: str,
    out: Path,
) -> Path:
    """Draw one rescheduled timetable (solid) over the planned one (dashed).

    Trains with a primary delay are drawn in the second series colour; cancelled trains keep
    only their planned line.

    Parameters
    ----------
    order, cancelled
        One decision, shapes ``(n,)``.
    """
    km = np.repeat(np.array([station.km for station in instance.stations]), 2)
    timetable = simulate(instance, order[None], cancelled[None])
    delayed = {delay.train for delay in instance.delays}
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for train in np.flatnonzero(~cancelled).tolist():
        color = SERIES_COLORS[1] if train in delayed else SERIES_COLORS[0]
        path = _path(timetable.arrival[0, train], timetable.departure[0, train])
        ax.plot(path, km, color=color, linewidth=2)
    for train in range(instance.n_trains):
        planned = _path(
            instance.scheduled_arrival[train].astype(np.float64),
            instance.scheduled_departure[train].astype(np.float64),
        )
        ax.plot(planned, km, color=PLANNED_COLOR, linestyle="--", linewidth=1)
    _draw_blockages(ax, instance)
    ax.set_yticks(km[::2], [station.name for station in instance.stations])
    ax.xaxis.set_major_formatter(FuncFormatter(_clock))
    ax.set_xlabel("Time", color=TEXT_COLOR)
    ax.set_ylabel("Distance from Aranjuez (km, straight line)", color=TEXT_COLOR, fontsize=8)
    ax.set_title(title, color=TEXT_COLOR, fontsize=10, loc="left")
    _marey_legend(ax, instance)
    _style(ax)
    fig.tight_layout()
    return _save(fig, out)


def _draw_blockages(ax: Axes, instance: Instance) -> None:
    stations = [station.km for station in instance.stations]
    for blockage in instance.blockages:
        ax.fill_between(
            [blockage.start_min, blockage.end_min],
            stations[blockage.section - 1],
            stations[blockage.section],
            color=BLOCKAGE_COLOR,
            alpha=0.25,
            linewidth=0,
        )


def _marey_legend(ax: Axes, instance: Instance) -> None:
    ax.plot([], [], color=PLANNED_COLOR, linestyle="--", label="planned")
    ax.plot([], [], color=SERIES_COLORS[0], linewidth=2, label="rescheduled")
    if instance.delays:
        ax.plot([], [], color=SERIES_COLORS[1], linewidth=2, label="rescheduled, delayed train")
    if instance.blockages:
        ax.fill_between([], [], color=BLOCKAGE_COLOR, alpha=0.25, label="blocked section")
    ax.legend(loc="upper left", fontsize=8, frameon=False)


def _path(arrival: NDArray[np.float64], departure: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.column_stack([arrival, departure]).ravel()


def convergence(
    rows: Sequence[dict[str, float | str]], algorithms: Sequence[str], title: str, out: Path
) -> Path:
    """Small multiples of median normalised IGD+ against evaluations, one panel per instance."""
    instances = list(dict.fromkeys(str(row["instance"]) for row in rows))
    columns = min(3, len(instances))
    lines = -(-len(instances) // columns)
    fig, axes = plt.subplots(
        lines, columns, figsize=(3.2 * columns, 2.6 * lines), squeeze=False, sharex=True
    )
    budget = max(float(row["evaluations"]) for row in rows)
    for ax, name in zip(axes.ravel(), instances, strict=False):
        for k, algorithm in enumerate(algorithms):
            points = [
                (float(r["evaluations"]), float(r["igd_plus_median"]))
                for r in rows
                if r["instance"] == name and r["algorithm"] == algorithm
            ]
            if points:
                _series(ax, points, k, algorithm, budget)
        ax.set_xscale("log")
        ax.set_title(name, fontsize=9, color=TEXT_COLOR, loc="left")
        _style(ax)
    for ax in axes.ravel()[len(instances) :]:
        ax.set_visible(False)
    fig.supxlabel("Evaluations (log scale)", fontsize=9, color=TEXT_COLOR)
    fig.supylabel("Median IGD+ (normalised)", fontsize=9, color=TEXT_COLOR)
    fig.suptitle(title, fontsize=10, color=TEXT_COLOR, x=0.01, ha="left")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", ncol=len(algorithms), fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    return _save(fig, out)


def _series(
    ax: Axes, points: list[tuple[float, float]], slot: int, label: str, budget: float
) -> None:
    """One convergence curve; a single-evaluation rule is drawn as a dotted level line."""
    x, y = (list(values) for values in zip(*points, strict=True))
    color, marker = SERIES_COLORS[slot], SERIES_MARKERS[slot]
    if len(points) == 1:
        ax.plot(
            [x[0], budget],
            [y[0], y[0]],
            color=color,
            marker=marker,
            markersize=4,
            linestyle=":",
            markevery=[0],
            label=label,
        )
        return
    ax.plot(
        x,
        y,
        color=color,
        marker=marker,
        markersize=4,
        markevery=max(1, len(x) // 6),
        linewidth=1.5,
        label=label,
    )


def _save(fig: Figure, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=DPI, metadata={"Software": None})
    plt.close(fig)
    return out
