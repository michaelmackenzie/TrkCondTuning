"""Efficiency plots of the binned trigger metrics (Sample.bins, Sample.bins2d).

  efficiency(study, metrics, names, nominal, outdir) -> {sample: [(caption, file name), ...]}

Drawn from the evaluated metrics only (no tree reading), so they can be remade from results/metrics.
1D: efficiency vs each bin variable, one line per configuration, with a lower panel of the difference
to the nominal configuration. 2D: efficiency map per configuration, the difference maps to nominal and
the events per bin; plus efficiency vs x for y >= each of up to 4 interior y edges (cumulative in y).
Uncertainties are binomial per configuration; differences use them in quadrature (the paired events
are correlated, so the difference errors are conservative).
"""
from __future__ import annotations

import math
import os
import re
from typing import Dict, List, Sequence, Tuple

import numpy as np

LABELS = {"p": "true p at tracker entrance [MeV/c]", "nsh": "true straw hits"}


def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _safe(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s).strip("_")


def _lab(expr: str) -> str:
    return " OR ".join(p.strip() for p in expr.split("|"))


def _uniform(edges: Sequence[float]) -> bool:
    w = np.diff(edges)
    return bool(np.allclose(w, w[0], rtol=1e-6))


def _ticklabels(edges: Sequence[float]) -> List[str]:
    """'lo-hi' per bin; the last bin as 'lo+' when it is much wider than the others (overflow-like)."""
    w = np.diff(edges)
    out = [f"{a:g}-{b:g}" for a, b in zip(edges[:-1], edges[1:])]
    if len(w) > 2 and w[-1] > 3 * np.median(w[:-1]):
        out[-1] = f"{edges[-2]:g}+"
    return out


def _xaxis(ax, edges):
    """x positions of the bin centres: true values for uniform bins, else bin indices with labels."""
    if _uniform(edges):
        x = 0.5 * (np.asarray(edges[:-1]) + np.asarray(edges[1:]))
        xerr = 0.5 * np.diff(edges)
        ax.set_xlim(edges[0], edges[-1])
        return x, xerr
    n = len(edges) - 1
    ax.set_xticks(range(n))
    ax.set_xticklabels(_ticklabels(edges), rotation=45 if n > 6 else 0, fontsize=8)
    ax.set_xlim(-0.5, n - 0.5)
    return np.arange(n, dtype=float), np.full(n, 0.5)


def _eff(k, n):
    k, n = np.asarray(k, float), np.asarray(n, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        e = np.where(n > 0, k / n, np.nan)
        err = np.where(n > 0, np.sqrt(np.maximum(e * (1 - e), 1. / np.maximum(n, 1)) / np.maximum(n, 1)), np.nan)
    return 100 * e, 100 * err


def _offsets(m: int, width: float) -> np.ndarray:
    """Small horizontal offsets so the markers of m configurations don't overlap."""
    return (np.arange(m) - (m - 1) / 2) * width / max(m, 1) * 0.5


def _curves(plt, title, xlabel, edges, series: Dict[str, Tuple[np.ndarray, np.ndarray]], nominal, fname, outdir):
    """series: {config: (k, n)} per bin. Top: efficiency; bottom: difference to nominal."""
    fig, (ax, ad) = plt.subplots(2, 1, figsize=(7, 6), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
    x, xerr = _xaxis(ad, edges)
    names = list(series)
    off = _offsets(len(names), 2 * float(np.min(xerr)))
    e0 = _eff(*series[nominal]) if nominal in series else None
    for j, c in enumerate(names):
        e, err = _eff(*series[c])
        h = ax.errorbar(x + off[j], e, yerr=err, xerr=xerr if len(names) == 1 else None,
                        marker="o", ms=4, lw=1, capsize=2, label=c)
        if e0 is not None and c != nominal:
            ad.errorbar(x + off[j], e - e0[0], yerr=np.hypot(err, e0[1]), marker="o", ms=4, lw=1, capsize=2,
                        color=h[0].get_color(), label=c)
    ax.set_ylabel("trigger efficiency [%]")
    ax.set_ylim(0, 105)
    ax.grid(alpha=.3)
    ax.legend(fontsize=8)
    ax.set_title(title, fontsize=10)
    ad.axhline(0, color="k", lw=.8)
    ad.set_ylabel(f"- {nominal} [pt]", fontsize=9)
    ad.grid(alpha=.3)
    ad.set_xlabel(xlabel)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(outdir, f"{fname}.{ext}"), dpi=120)
    plt.close(fig)
    return f"{fname}.png"


def _maps(plt, title, ent, expr, names, nominal, fname, outdir):
    """Top row: efficiency map per configuration; bottom row: events per bin, then difference maps."""
    xe, ye = ent["xedges"], ent["yedges"]
    n = np.asarray(ent["n"], float)
    nx, ny = n.shape
    cfgs = [c for c in names if expr in ent["per"].get(c, {})]
    others = [c for c in cfgs if c != nominal]
    ncol = max(len(cfgs), 1 + len(others))
    fig, axes = plt.subplots(2, ncol, figsize=(3.6 * ncol + 1, 7.4), squeeze=False)
    k0 = np.asarray(ent["per"][nominal][expr], float) if nominal in cfgs else None

    def frame(ax, z, cmap, vmin, vmax, fmt, sub):
        im = ax.imshow(z.T, origin="lower", aspect="auto", cmap=cmap, vmin=vmin, vmax=vmax)
        for i in range(nx):
            for j in range(ny):
                if not math.isnan(z[i, j]):
                    r, g, b, _ = im.cmap(im.norm(z[i, j]))
                    dark = 0.299 * r + 0.587 * g + 0.114 * b < 0.5
                    ax.text(i, j, fmt(z[i, j]), ha="center", va="center", fontsize=6,
                            color="white" if dark else "black")
        ax.set_xticks(range(nx))
        ax.set_xticklabels(_ticklabels(xe), rotation=90, fontsize=6)
        ax.set_yticks(range(ny))
        ax.set_yticklabels(_ticklabels(ye), fontsize=6)
        ax.set_xlabel(LABELS.get(ent["xvar"], ent["xvar"]), fontsize=8)
        ax.set_ylabel(LABELS.get(ent["yvar"], ent["yvar"]), fontsize=8)
        ax.set_title(sub, fontsize=9)
        return im

    with np.errstate(invalid="ignore", divide="ignore"):
        for j, c in enumerate(cfgs):
            k = np.asarray(ent["per"][c][expr], float)
            e = np.where(n > 0, 100 * k / n, np.nan)
            im = frame(axes[0][j], e, "viridis", 0, 100, lambda v: f"{v:.0f}", f"{c}: efficiency [%]")
        fig.colorbar(im, ax=axes[0][len(cfgs) - 1])
        imn = frame(axes[1][0], np.where(n > 0, n, np.nan), "Greys", 0, None, lambda v: f"{v:.0f}", "events per bin")
        if others and k0 is not None:
            d = {c: np.where(n > 0, 100 * (np.asarray(ent["per"][c][expr], float) - k0) / n, np.nan) for c in others}
            lim = max(5.0, float(np.nanmax([np.nanmax(np.abs(v)) for v in d.values()] + [0])))
            for j, c in enumerate(others):
                imd = frame(axes[1][1 + j], d[c], "RdBu", -lim, lim, lambda v: f"{v:+.0f}", f"{c} - {nominal} [pt]")
            fig.colorbar(imd, ax=axes[1][len(others)])
    for row, used in ((0, len(cfgs)), (1, 1 + len(others))):
        for j in range(used, ncol):
            axes[row][j].axis("off")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(outdir, f"{fname}.{ext}"), dpi=120)
    plt.close(fig)
    return f"{fname}.png"


def _thresholds(ye: Sequence[float], nmax: int = 4) -> List[int]:
    """Indices j of up to nmax interior y edges (y >= ye[j]), spread evenly."""
    inner = list(range(1, len(ye) - 1))
    if len(inner) <= nmax:
        return inner
    return sorted({inner[round(i * (len(inner) - 1) / (nmax - 1))] for i in range(nmax)})


def _cumulative(plt, title, ent, expr, names, nominal, fname, outdir):
    """Efficiency vs x for y >= threshold, one panel per threshold, configurations overlaid."""
    xe, ye = ent["xedges"], ent["yedges"]
    n = np.asarray(ent["n"], float)
    cfgs = [c for c in names if expr in ent["per"].get(c, {})]
    th = _thresholds(ye)
    if not th:
        return None
    fig, axes = plt.subplots(1, len(th), figsize=(4.2 * len(th), 4), squeeze=False, sharey=True)
    for a, j in zip(axes[0], th):
        x, xerr = _xaxis(a, xe)
        off = _offsets(len(cfgs), 2 * float(np.min(xerr)))
        nn = n[:, j:].sum(axis=1)
        for i, c in enumerate(cfgs):
            k = np.asarray(ent["per"][c][expr], float)[:, j:].sum(axis=1)
            e, err = _eff(k, nn)
            a.errorbar(x + off[i], e, yerr=err, marker="o", ms=3, lw=1, capsize=2, label=c)
        a.set_title(f"{ent['yvar']} >= {ye[j]:g}  ({int(nn.sum())} events)", fontsize=9)
        a.set_xlabel(LABELS.get(ent["xvar"], ent["xvar"]), fontsize=8)
        a.set_ylim(0, 105)
        a.grid(alpha=.3)
    axes[0][0].set_ylabel("trigger efficiency [%]")
    axes[0][0].legend(fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(outdir, f"{fname}.{ext}"), dpi=120)
    plt.close(fig)
    return f"{fname}.png"


def _get(d, *keys):
    for k in keys:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def efficiency(study, metrics: Dict[str, dict], names: Sequence[str], nominal: str, exprs: Sequence[str],
               outdir: str) -> Dict[str, List[Tuple[str, str]]]:
    """Draw the 1D and 2D efficiency plots of every signal sample with bins / bins2d for the
    expressions exprs. -> {sample: [(caption, png file name relative to outdir), ...]}."""
    samples = [s for s in study.samples_by_role("signal") if getattr(s, "bins", None) or getattr(s, "bins2d", None)]
    if not samples:
        return {}
    plt = _mpl()
    os.makedirs(outdir, exist_ok=True)
    out: Dict[str, List[Tuple[str, str]]] = {}
    for s in samples:
        files = out.setdefault(s.name, [])
        for var, _ in (s.bins or ()):
            per = {c: _get(metrics[c], "signal", s.name, "bins", var) or {} for c in names}
            for e in exprs:
                rows = {c: per[c][e] for c in names if per[c].get(e)}
                if not rows:
                    continue
                ref = rows.get(nominal) or next(iter(rows.values()))
                edges = [r[0] for r in ref] + [ref[-1][1]]
                series = {c: ([r[3] for r in rr], [r[2] for r in rr]) for c, rr in rows.items()}
                nom = nominal if nominal in series else next(iter(series))
                f = _curves(plt, f"{s.name}: {_lab(e)}", LABELS.get(var, var), edges, series, nom,
                            _safe(f"eff_{s.name}_{var}_{e}"), outdir)
                files.append((f"{s.name}: {_lab(e)} vs {var}", f))
        for xv, _, yv, _ in (s.bins2d or ()):
            key = f"{xv}:{yv}"
            ents = {c: _get(metrics[c], "signal", s.name, "bins2d", key) for c in names}
            ents = {c: v for c, v in ents.items() if v}
            if not ents:
                continue
            base = ents.get(nominal) or next(iter(ents.values()))
            ent = {k: base[k] for k in ("xvar", "yvar", "xedges", "yedges", "n")}
            ent["per"] = {c: v["k"] for c, v in ents.items() if v["n"] == base["n"]}   # same events only
            nom = nominal if nominal in ent["per"] else next(iter(ent["per"]))
            for e in exprs:
                if not any(e in v for v in ent["per"].values()):
                    continue
                f = _maps(plt, f"{s.name}: {_lab(e)}", ent, e, list(ent["per"]), nom,
                          _safe(f"eff2d_{s.name}_{xv}_{yv}_{e}"), outdir)
                files.append((f"{s.name}: {_lab(e)} in ({xv}, {yv})", f))
                f = _cumulative(plt, f"{s.name}: {_lab(e)} vs {xv}, cumulative in {yv}", ent, e, list(ent["per"]),
                                nom, _safe(f"effcum_{s.name}_{xv}_{yv}_{e}"), outdir)
                if f:
                    files.append((f"{s.name}: {_lab(e)} vs {xv} for {yv} above thresholds", f))
    return out
