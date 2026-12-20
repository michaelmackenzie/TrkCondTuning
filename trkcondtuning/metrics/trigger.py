"""
Trigger metrics from the per-event bits of the trigger jobs (AprHelixTruthAna tree
aprAna/helices in ana.root: one entry per processed event, branches run/subrun/event and
trig_<path>). A path expression 'a|b' is the OR of the paths a and b.

Truth matching (Study.truth_match): the jobs also write the TriggerMCMatch tree trigMCMatch/events.
Signal efficiencies (signal, signal_bits) then use the matched bit of each path: the path fired and
the object that fired it is the primary's. Same rule and defaults as analysis-mcp
trigger_efficiency (signal_fired): a track (KalSeed / HelixSeed / CosmicTrackSeed) with at least
MATCH_MIN_HIT_FRACTION of its straw hits from the primary or its descendants, or a calo cluster with
at least MATCH_MIN_CALO_FRACTION of its energy from them. Background rates use the raw bits.
"""
from __future__ import annotations

import math
import os
from typing import Dict, List, Sequence, Tuple

import numpy as np

from . import artlog

TREE = "aprAna/helices"
MATCH_TREE = "trigMCMatch/events"
MATCH_MIN_HIT_FRACTION = 0.5
MATCH_MIN_CALO_FRACTION = 0.5
TRACK_TYPES = (1, 2, 3)   # TriggerMCMatch obj_<path>: KalSeed, HelixSeed, CosmicTrackSeed
CALO_TYPE = 4             # CaloCluster
UL_EVENTS = 3.0  # 95% CL upper limit on the number of events when none pass


def split_expr(expr: str) -> List[str]:
    return [p.strip() for p in expr.split("|")]


def all_paths(exprs: Sequence[str]) -> List[str]:
    out: List[str] = []
    for e in exprs:
        for p in split_expr(e):
            if p not in out:
                out.append(p)
    return out


def _matched_bits(f, plist: Sequence[str]) -> Dict[Tuple[int, int, int], Dict[str, bool]]:
    """{(run, subrun, event): {path: fired on the primary}} from one file's TriggerMCMatch tree."""
    t = f[MATCH_TREE]
    keys = set(t.keys())
    want = ["run", "subrun", "event"]
    for p in plist:
        want += [f"{b}_{p}" for b in ("trig", "obj", "nhit", "nfam", "ecl", "efam") if f"{b}_{p}" in keys]
    a = t.arrays(want, library="np")
    if not isinstance(a, dict):
        a = {k: a[k] for k in a.dtype.names}
    out_cols = {}
    for p in plist:
        if f"obj_{p}" not in a:
            continue
        nhit, ecl = a[f"nhit_{p}"].astype(float), a[f"ecl_{p}"].astype(float)
        track = (np.isin(a[f"obj_{p}"], TRACK_TYPES) & (nhit > 0)
                 & (a[f"nfam_{p}"] / np.where(nhit > 0, nhit, 1.0) >= MATCH_MIN_HIT_FRACTION))
        calo = ((a[f"obj_{p}"] == CALO_TYPE) & (ecl > 0)
                & (a[f"efam_{p}"] / np.where(ecl > 0, ecl, 1.0) >= MATCH_MIN_CALO_FRACTION))
        out_cols[p] = (a[f"trig_{p}"].astype(bool) & (track | calo)).tolist()
    keys3 = zip(*(a[k].astype(np.int64).tolist() for k in ("run", "subrun", "event")))
    return {k: {p: c[i] for p, c in out_cols.items()} for i, k in enumerate(keys3)}


def read_tree(wd: str, kind: str, config, sample, paths: Sequence[str], extra: Sequence[str] = (), jobs=None,
              match: bool = False):
    """Concatenated arrays of the ok jobs' ana.root: dict with run, subrun, event, the extra
    branches (zeros where a job lacks one; listed in info["missing_branches"]) and trig_<p> (bool
    arrays) for each available path; plus info {n_jobs, n_failed, missing_paths, missing_branches,
    dirs, warnings}.
    match: replace trig_<p> by the truth-matched bit (TriggerMCMatch tree; every job must have it)
    and keep the raw bit as raw_<p>; "auto": do so if the first job has the tree (then all must).
    info["matched"] says whether this was done."""
    import uproot
    dirs, nfail = artlog.ok_jobs(wd, kind, config, sample, need="ana.root")
    if jobs is not None:   # only these job names (e.g. the first N background groups)
        dirs = [d for d in dirs if os.path.basename(d) in set(jobs)]
    info = {"n_jobs": len(dirs), "n_failed": nfail, "missing_paths": [], "dirs": dirs, "warnings": [],
            "missing_branches": []}
    names = ["run", "subrun", "event"] + list(extra)
    cols: Dict[str, list] = {}
    plist = all_paths(paths)
    avail = set(plist)
    use = None if match == "auto" else bool(match)
    for d in dirs:
        with uproot.open(os.path.join(d, "ana.root")) as f:
            if TREE not in f:
                info["warnings"].append(f"{d}: no tree {TREE}")
                continue
            t = f[TREE]
            keys = set(t.keys())
            for n_ in extra:
                if n_ not in keys and n_ not in info["missing_branches"]:
                    info["missing_branches"].append(n_)
            have = [p for p in plist if f"trig_{p}" in keys]
            avail &= set(have)
            for p in plist:
                if p not in have and p not in info["missing_paths"]:
                    info["missing_paths"].append(p)
            want = [n for n in names if n in keys] + [f"trig_{p}" for p in have]
            a = t.arrays(want, library="np")
            if not isinstance(a, dict):   # uproot returns a structured array for simple flat trees
                a = {k: a[k] for k in a.dtype.names}
            n = len(a["run"])
            if use is None:
                use = MATCH_TREE in f
            if use:
                if MATCH_TREE not in f:
                    raise ValueError(f"{d}: no tree {MATCH_TREE} (truth_match needs TriggerMCMatch in the build "
                                     "and in the job fcl; rerun the trigger jobs)")
                mb = _matched_bits(f, plist)
                ev = list(zip(*(a[k].astype(np.int64).tolist() for k in ("run", "subrun", "event"))))
                missing = sum(1 for e in ev if e not in mb)
                if missing:
                    raise ValueError(f"{d}: {missing} of {n} events not in {MATCH_TREE}")
                for p in plist:   # zeros for a path this job lacks, so the columns stay aligned
                    cols.setdefault(f"raw_{p}", []).append(a[f"trig_{p}"].astype(bool) if p in have
                                                           else np.zeros(n, bool))
                    if p in have:
                        a[f"trig_{p}"] = np.array([mb[e].get(p, False) for e in ev], bool)
            for k in names + [f"trig_{p}" for p in plist]:
                cols.setdefault(k, []).append(a[k] if k in a else np.zeros(n, dtype=float) if k in names else np.zeros(n, bool))
    out = {k: (np.concatenate(v) if v else np.zeros(0)) for k, v in cols.items()}
    for k in names:
        out.setdefault(k, np.zeros(0))
    for p in plist:
        out[f"trig_{p}"] = out.get(f"trig_{p}", np.zeros(len(out["run"]), bool)).astype(bool)
    info["available"] = [p for p in plist if p in avail and p not in info["missing_paths"]]
    info["matched"] = bool(use)
    return out, info


def eval_expr(arrays: Dict[str, np.ndarray], expr: str) -> np.ndarray:
    m = None
    for p in split_expr(expr):
        b = arrays[f"trig_{p}"]
        m = b if m is None else (m | b)
    return m


def _crosscheck(wd, config, sample, dirs, arrays, paths, n_events, warns, role):
    """Compare tree entries / pass counts with the TrigReport of the same jobs."""
    rep = artlog.sum_path_counts(dirs)
    out = {}
    if not rep:
        warns.append("no TrigReport found in job logs; cross-check skipped")
        return out
    if role != "background" and "TriggerablePath" in rep:
        rn = rep["TriggerablePath"][1]
        out["triggerable_report"] = rn
        if rn != n_events:
            warns.append(f"TriggerablePath count in TrigReport ({rn}) != ana.root entries ({n_events})")
    for p in all_paths(paths):
        if p in rep and f"trig_{p}" in arrays:
            ntree = int(arrays[f"trig_{p}"].sum())
            out.setdefault("path_counts", {})[p] = {"run": rep[p][0], "passed": rep[p][1], "tree": ntree}
            if ntree != rep[p][1]:
                warns.append(f"path {p}: ana.root passes {ntree} != TrigReport {rep[p][1]}")
    return out


def _binom(k: int, n: int) -> float:
    if n <= 0:
        return float("nan")
    e = k / n
    return math.sqrt(max(e * (1 - e), 1. / n) / n)


def binned(arrays: Dict[str, np.ndarray], paths: Sequence[str], bins, skip: Sequence[str] = (),
           missing: Sequence[str] = ()) -> Tuple[dict, dict]:
    """Efficiency per bin of truth variables. bins = ((variable, edges), ...); bin = lo <= x < hi
    (the last bin includes its upper edge). -> ({variable: {expr: [[lo, hi, n, k, eff, err], ...]}},
    {variable: number of events outside all bins (incl. NaN)}); expressions with a path in skip and
    variables in missing are left out."""
    out, outside = {}, {}
    for var, edges in bins:
        if var in missing:
            continue
        x = np.asarray(arrays[var], dtype=float)
        idx = np.digitize(x, edges[:-1]) - 1          # bin i: edges[i] <= x < edges[i+1]; x >= edges[-2] -> last bin
        idx[~(x >= edges[0]) | ~(x <= edges[-1])] = -1  # outside (NaN too)
        outside[var] = int((idx < 0).sum())
        per = {}
        for e in paths:
            if any(p in skip for p in split_expr(e)):
                continue
            m = eval_expr(arrays, e)
            rows = []
            for i in range(len(edges) - 1):
                sel = idx == i
                n, k = int(sel.sum()), int((m & sel).sum())
                rows.append([edges[i], edges[i + 1], n, k, k / n if n else float("nan"), _binom(k, n)])
            per[e] = rows
        out[var] = per
    return out, outside


def _bin_index(x: np.ndarray, edges) -> np.ndarray:
    idx = np.digitize(x, edges[:-1]) - 1
    idx[~(x >= edges[0]) | ~(x <= edges[-1])] = -1
    return idx


def binned2d(arrays: Dict[str, np.ndarray], paths: Sequence[str], bins2d, skip: Sequence[str] = (),
             missing: Sequence[str] = ()) -> dict:
    """2D efficiency maps. bins2d = ((xvar, xedges, yvar, yedges), ...); same bin convention as
    binned. -> {"xvar:yvar": {"xvar", "yvar", "xedges", "yedges", "n": [[n per (x, y) bin]] (x major),
    "outside": events outside the map, "k": {expr: [[passing events]]}}}."""
    out = {}
    for xv, xe, yv, ye in bins2d:
        if xv in missing or yv in missing:
            continue
        ix = _bin_index(np.asarray(arrays[xv], dtype=float), xe)
        iy = _bin_index(np.asarray(arrays[yv], dtype=float), ye)
        ok = (ix >= 0) & (iy >= 0)
        shape = (len(xe) - 1, len(ye) - 1)

        def h(sel):
            m = np.zeros(shape, dtype=np.int64)
            np.add.at(m, (ix[sel], iy[sel]), 1)
            return m.tolist()
        ent = {"xvar": xv, "yvar": yv, "xedges": list(xe), "yedges": list(ye), "n": h(ok),
               "outside": int((~ok).sum()), "k": {}}
        for e in paths:
            if any(p in skip for p in split_expr(e)):
                continue
            ent["k"][e] = h(ok & eval_expr(arrays, e))
        out[f"{xv}:{yv}"] = ent
    return out


def signal(wd: str, config, sample, paths: Sequence[str]) -> dict:
    """Trigger efficiency of MC-triggerable events (all entries of the ana.root trees).
    -> {"events", "pass": {expr: n}, "eff": {expr: [e, err]}, "path_counts", "n_jobs", "n_failed",
        "missing_paths", "warnings"}; for a sample with bins also "bins": {variable: {expr:
        [[lo, hi, n, k, eff, err], ...]}} and "bins_outside": {variable: events outside all bins}."""
    bins = getattr(sample, "bins", None) or ()
    bins2d = getattr(sample, "bins2d", None) or ()
    extra = [v for v, _ in bins] + [v for xv, _, yv, _ in bins2d for v in (xv, yv)]
    arrays, info = read_tree(wd, "trig", config, sample, paths, extra=list(dict.fromkeys(extra)),
                             match=_auto_match(sample))
    n = len(arrays["run"])
    res = {"events": n, "n_jobs": info["n_jobs"], "n_failed": info["n_failed"],
           "missing_paths": [p for p in info["missing_paths"]], "pass": {}, "eff": {}}
    warns = list(info["warnings"])
    for e in paths:
        if any(p in info["missing_paths"] for p in split_expr(e)):
            continue
        k = int(eval_expr(arrays, e).sum())
        res["pass"][e] = k
        res["eff"][e] = [k / n if n else float("nan"), _binom(k, n)]
    raw = arrays
    if info["matched"]:   # the matched efficiency above; the raw one alongside; TrigReport check on raw bits
        raw = dict(arrays, **{f"trig_{p}": arrays[f"raw_{p}"] for p in all_paths(paths) if f"raw_{p}" in arrays})
        res["matched"] = True
        res["eff_unmatched"] = {}
        for e in res["eff"]:
            k = int(eval_expr(raw, e).sum())
            res["eff_unmatched"][e] = [k / n if n else float("nan"), _binom(k, n)]
    res.update(_crosscheck(wd, config, sample, info["dirs"], raw, paths, n, warns, "signal"))
    if bins:
        for v in info["missing_branches"]:
            warns.append(f"bin variable {v}: no such branch in {TREE} of (some) jobs; binned efficiency skipped")
        res["bins"], res["bins_outside"] = binned(arrays, paths, bins, info["missing_paths"],
                                                  info["missing_branches"])
    if bins2d:
        if not bins:
            for v in info["missing_branches"]:
                warns.append(f"bin variable {v}: no such branch in {TREE} of (some) jobs; 2D efficiency skipped")
        res["bins2d"] = binned2d(arrays, paths, bins2d, info["missing_paths"], info["missing_branches"])
    res["warnings"] = warns
    return res


def signal_bits(wd: str, config, sample, paths: Sequence[str], jobs=None) -> Dict[Tuple[int, int, int], Dict[str, bool]]:
    """{(run, subrun, event): {path: bool}} of the individual paths of the expressions
    (jobs: only the job directories of these names)."""
    arrays, info = read_tree(wd, "trig", config, sample, paths, jobs=jobs, match=_auto_match(sample))
    plist = [p for p in all_paths(paths) if p not in info["missing_paths"]]
    return _bits(arrays, plist)


def _auto_match(sample) -> object:
    """Signal samples use the truth-matched bits when their jobs wrote the TriggerMCMatch tree."""
    return "auto" if getattr(sample, "role", None) == "signal" else False


def _bits(arrays, plist):
    run, sub, evt = (arrays[k].astype(np.int64).tolist() for k in ("run", "subrun", "event"))
    cols = {p: arrays[f"trig_{p}"].tolist() for p in plist}
    return {(r, s, e): {p: cols[p][i] for p in plist} for i, (r, s, e) in enumerate(zip(run, sub, evt))}


def rate_hz(n_pass: int, n_events: int, sample) -> float:
    """pass / events x (1e9 / microbunch_ns) x duty_factor [Hz]; 0 passes -> UL_EVENTS events."""
    if n_events <= 0:
        return float("nan")
    return (n_pass if n_pass else UL_EVENTS) / n_events * (1e9 / sample.microbunch_ns) * sample.duty_factor


def background(wd: str, config, sample, paths: Sequence[str]) -> dict:
    """NoPrimary background: -> {"events", "pass": {expr: n}, "rate_hz": {expr: Hz} (passes > 0),
    "rate_err_hz", "rate_ul": {expr: Hz upper limit at 95% CL (3 events)} (no passes),
    "path_counts", "n_jobs", "n_failed", "missing_paths", "warnings"}"""
    arrays, info = read_tree(wd, "trig", config, sample, paths)
    n = len(arrays["run"])
    res = {"events": n, "n_jobs": info["n_jobs"], "n_failed": info["n_failed"],
           "missing_paths": list(info["missing_paths"]), "pass": {}, "rate_hz": {}, "rate_err_hz": {},
           "rate_ul": {}, "duty_factor": sample.duty_factor, "microbunch_ns": sample.microbunch_ns}
    warns = list(info["warnings"])
    for e in paths:
        if any(p in info["missing_paths"] for p in split_expr(e)):
            continue
        k = int(eval_expr(arrays, e).sum())
        res["pass"][e] = k
        if k:
            res["rate_hz"][e] = rate_hz(k, n, sample)
            res["rate_err_hz"][e] = rate_hz(k, n, sample) / math.sqrt(k)
        else:
            res["rate_ul"][e] = rate_hz(0, n, sample)
    res.update(_crosscheck(wd, config, sample, info["dirs"], arrays, paths, n, warns, "background"))
    res["warnings"] = warns
    return res


def background_bits(wd: str, config, sample, paths: Sequence[str]):
    """Per-event bits of the background sample (same as signal_bits)."""
    return signal_bits(wd, config, sample, paths)


def eval_bits(bits: Dict, expr: str) -> Dict:
    """{event id: bool} of a path expression over a bits dict."""
    ps = split_expr(expr)
    return {k: any(v[p] for p in ps) for k, v in bits.items()}


def paired(bits_a: Dict, bits_b: Dict, expr: str) -> dict:
    """McNemar comparison of two configurations on the common events:
    gain = pass in b only, loss = pass in a only; z = (gain - loss) / sqrt(gain + loss)."""
    ps = split_expr(expr)
    common = [k for k in bits_a if k in bits_b]
    gain = loss = pa = pb = 0
    for k in common:
        a = any(bits_a[k][p] for p in ps)
        b = any(bits_b[k][p] for p in ps)
        pa += a
        pb += b
        gain += (b and not a)
        loss += (a and not b)
    z = (gain - loss) / math.sqrt(gain + loss) if gain + loss else 0.0
    return {"n": len(common), "gain": int(gain), "loss": int(loss), "z": z, "pass_a": int(pa), "pass_b": int(pb)}
