"""
Evaluate one parametric point (`tct eval-point`, the core of the tct-kit server).

A point is: a study, one of its SettingTemplates, parameter values, the job kinds to run
(trig / timing / offline), the sample set (tune / holdout) and optionally a subset of the
background groups. Config = study.baseline + the rendered Setting. The jobs go through the normal
runner (jobs.run), so caching by job key applies and the baseline jobs are shared by all points.
The metrics are flat floats, paired against the baseline on the same events:

  eff_or, eff_or_rel_err, eff_or_baseline, eff_or_err
      efficiency of the OR of all objective paths of the MC-triggerable events, mean over the
      signal samples; error = paired sigma sqrt(gain + loss) / N (combined over samples) vs the
      baseline (at least one event, so a point identical to the baseline has a non-zero error)
  rate_or_hz, rate_or_rel_err, rate_or_baseline_hz, rate_or_err_hz
      total background rate of the OR of the rate paths (NoPrimary microbunches), paired error
  utility, utility_rel_err, utility_err, rate_cost_hz
      utility = eff_or - rate_or_hz / rate_cost_hz  (study.explore.rate_cost_hz);
      the efficiency and rate errors come from different samples, so they add in quadrature
  cpu_mean_ms, cpu_ratio, cpu_mean_ms_baseline   (kinds with timing)
      mean CPU per event of the studied paths' modules; ratio to the baseline. The baseline is
      re-timed with every point, side by side (job dirs <config>.t<handle>), so the two timings
      always come from the same node load; a cached baseline timing is never reused.
  offline_quality_eff, offline_quality_eff_rel_err, offline_reco_eff, sigma68, tail_frac,
  sigma68_baseline   (kinds with offline)

Relative errors are paired sigma / |value| (not a paired difference, whose relative error blows up
near zero): they are what Mu2eBO's noise_rel_from wants and keep the common-random-number noise
reduction.

State of a point (handle = hash of study, config, kinds, sample set and bkg_groups) lives in
<workdir>/evalpoints/<handle>/: request.json, state.json (state working | completed | failed |
cancelled, pid, progress, message), eval.log, results.json. submit() starts a detached process
(own session) running the same evaluation, so it survives the caller.
"""
from __future__ import annotations

import dataclasses
import datetime
import fcntl
import hashlib
import json
import math
import os
import re
import signal
import threading
import subprocess
import sys
import time
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import explore
from .study import REPO, Config, Setting, Study

POINT_KINDS = ("trig", "timing", "offline")
SAMPLE_SETS = ("tune", "holdout")
STATES = ("working", "completed", "failed", "cancelled")
EVAL_DIR = "evalpoints"


class EvalError(RuntimeError):
    """A refused or failed point evaluation (message is for the user)."""


# --------------------------------------------------------------------------- request
def parse_kinds(kinds) -> Tuple[str, ...]:
    """'trig,timing' or ['trig', 'timing'] -> a tuple in canonical order; ValueError if unknown/empty."""
    if isinstance(kinds, str):
        kinds = [k for k in re.split(r"[,\s]+", kinds) if k]
    kinds = [str(k).strip() for k in kinds]
    bad = [k for k in kinds if k not in POINT_KINDS]
    if bad or not kinds:
        raise ValueError(f"kinds must be a non-empty subset of {POINT_KINDS}, got {kinds}")
    return tuple(k for k in POINT_KINDS if k in kinds)


def study_for_set(study: Study, sample_set: str) -> Study:
    """The study to evaluate on: itself (tune) or with the holdout samples (holdout)."""
    if sample_set == "tune":
        return study
    if sample_set != "holdout":
        raise ValueError(f"sample_set must be one of {SAMPLE_SETS}, got {sample_set!r}")
    if not study.holdout_samples:
        raise EvalError(f"study {study.name} defines no holdout samples (Study.holdout_samples is empty): "
                        "add disjoint holdout sample lists to the study file before using sample_set=holdout")
    return dataclasses.replace(study, samples=list(study.holdout_samples))


def point_config(study: Study, template: str, values: Dict[str, float]) -> Tuple[Setting, Config]:
    """(rendered setting, study.baseline + the setting). ValueError for invalid values."""
    t = study.template(template)
    s = t.render(values)
    return s, study.baseline.with_settings(s, name=f"{study.baseline.name}+{s.name}")


def handle_of(study: Study, config: Config, kinds: Sequence[str], sample_set: str,
              bkg_groups: Optional[int]) -> str:
    """12 hex digits: the config's job keys plus what the evaluation covers (not cores)."""
    d = {"study": study.name, "trigger": config.key("trigger"), "reco": config.key("reco"),
         "kinds": list(kinds), "sample_set": sample_set, "bkg_groups": bkg_groups,
         "rate_cost_hz": study.explore.rate_cost_hz}
    return hashlib.sha1(json.dumps(d, sort_keys=True).encode()).hexdigest()[:12]


def request_dict(study: Study, template: str, values: Dict[str, float], kinds, sample_set: str,
                 bkg_groups: Optional[int]) -> Dict:
    kinds = parse_kinds(kinds)
    if bkg_groups is not None and (not isinstance(bkg_groups, int) or bkg_groups < 1):
        raise ValueError(f"bkg_groups must be a positive integer, got {bkg_groups!r}")
    st = study_for_set(study, sample_set)
    setting, config = point_config(st, template, values)
    t = st.template(template)
    return {"study": study.name, "template": template, "values": t.canonical(values),
            "kinds": list(kinds), "sample_set": sample_set, "bkg_groups": bkg_groups,
            "config": config.name, "setting": setting.name, "handle": handle_of(st, config, kinds, sample_set, bkg_groups)}


# --------------------------------------------------------------------------- state files
def point_dir(wd: str, handle: str) -> str:
    return os.path.join(wd, EVAL_DIR, handle)


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


_WRITE_LOCK = threading.Lock()


def _write_json(path: str, obj) -> None:
    # Runner callbacks write state.json from worker threads: serialize, and keep the
    # temp name unique per thread so two jobs finishing together cannot collide.
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with _WRITE_LOCK:
        with open(tmp, "w") as f:
            json.dump(obj, f, indent=1, sort_keys=True)
        os.replace(tmp, path)


def _read_json(path: str) -> Optional[Dict]:
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def pid_alive(pid: Optional[int]) -> bool:
    if not pid:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:   # a zombie (finished, not yet reaped by its parent) is not alive
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return True


def read_state(wd: str, handle: str) -> Dict:
    """state.json of a point; a 'working' point whose process is gone is reported as failed.
    ValueError for an unknown handle."""
    d = point_dir(wd, handle)
    st = _read_json(os.path.join(d, "state.json"))
    if st is None:
        raise ValueError(f"no evaluation point {handle!r} in {wd}")
    if st["state"] == "working" and not pid_alive(st.get("pid")):
        st = dict(st, state="failed", message="the evaluation process died; see eval.log / launch.log in " + d)
    return st


def _set_state(d: str, **kw) -> Dict:
    p = os.path.join(d, "state.json")
    st = _read_json(p) or {}
    st.update(kw)
    st["updated"] = _now()
    _write_json(p, st)
    return st


def read_results(wd: str, handle: str) -> Dict:
    """results.json of a completed point ({metrics, files, metadata}); ValueError otherwise."""
    st = read_state(wd, handle)
    if st["state"] != "completed":
        raise ValueError(f"point {handle} is {st['state']}, not completed" + (f": {st['message']}" if st.get("message") else ""))
    res = _read_json(os.path.join(point_dir(wd, handle), "results.json"))
    if res is None:
        raise ValueError(f"point {handle}: results.json is missing")
    return res


# --------------------------------------------------------------------------- metrics
def _finite(x) -> bool:
    return isinstance(x, (int, float)) and math.isfinite(x)


def _paired(a: Dict, b: Dict) -> Tuple[List, int, int]:
    """(common event ids, gain = b only, loss = a only) of two {event: bool} dicts."""
    common = [k for k in a if k in b]
    gain = sum(1 for k in common if b[k] and not a[k])
    loss = sum(1 for k in common if a[k] and not b[k])
    return common, gain, loss


def _signal_eff(study: Study, wd: str, base: Config, point: Config, samples, expr: str, level=None):
    """(eff_point, eff_base, sigma, per-sample list) mean over samples; sigma = paired."""
    effs_p, effs_b, var, per = [], [], 0.0, []
    for s in samples:
        bp = explore.trigger_bits(wd, point, s, [expr])
        bb = explore.trigger_bits(wd, base, s, [expr])
        a = {k: explore.eval_expr(v, expr) for k, v in bb.items()}
        b = {k: explore.eval_expr(v, expr) for k, v in bp.items()}
        common, g, l = _paired(a, b)
        n = len(common)
        if n == 0:
            raise EvalError(f"no common events of {point.name} and {base.name} in sample {s.name} (trig jobs missing?)")
        ep, eb = sum(1 for k in common if b[k]) / n, sum(1 for k in common if a[k]) / n
        effs_p.append(ep)
        effs_b.append(eb)
        var += max(g + l, 1) / (n * n)
        per.append({"sample": s.name, "events": n, "eff": ep, "eff_baseline": eb, "gain": g, "loss": l})
    k = len(samples)
    return sum(effs_p) / k, sum(effs_b) / k, math.sqrt(var) / k, per


def _rate(study: Study, wd: str, base: Config, point: Config, samples, bkg_groups: Optional[int] = None):
    """(rate_point, rate_base, paired error, per-sample) [Hz], rate of the OR of the rate paths."""
    plist = Study.all_paths(study.get_rate_paths())
    rp = rb = var = 0.0
    per = []
    for s in samples:
        # exactly the first bkg_groups groups for both configs (even if more are cached); all groups otherwise
        jobs = [f"g{i:02d}" for i in range(min(bkg_groups, s.ngroups))] if bkg_groups else None
        bp = explore.trigger_bits(wd, point, s, plist, jobs)
        bb = explore.trigger_bits(wd, base, s, plist, jobs)
        if set(bp) != set(bb):
            raise EvalError(f"point and baseline background events differ in sample {s.name} "
                            f"({len(bp)} vs {len(bb)}): incomplete jobs?")
        a = {k: any(v[p] for p in plist) for k, v in bb.items()}
        b = {k: any(v[p] for p in plist) for k, v in bp.items()}
        common, g, l = _paired(a, b)
        n = len(common)
        if n == 0:
            raise EvalError(f"no common background events of {point.name} and {base.name} in sample {s.name}")
        h = (1e9 / s.microbunch_ns) * s.duty_factor / n
        kp, kb = sum(1 for k in common if b[k]), sum(1 for k in common if a[k])
        rp += kp * h
        rb += kb * h
        var += max(g + l, 1) * h * h
        per.append({"sample": s.name, "events": n, "rate_hz": kp * h, "rate_baseline_hz": kb * h, "gain": g, "loss": l,
                    "hz_per_event": h})
    return rp, rb, math.sqrt(var), per


def _offline(study: Study, wd: str, base: Config, point: Config, samples) -> Dict[str, float]:
    sel = study.offline
    qp, qb, rp, var, sig, sigb, tail = [], [], [], 0.0, [], [], []
    for s in samples:
        ep = explore.offline_per_event(wd, point, s, sel)
        eb = explore.offline_per_event(wd, base, s, sel)
        common = [k for k in ep if k in eb]
        n = len(common)
        if n == 0:
            raise EvalError(f"no common offline events of {point.name} and {base.name} in sample {s.name}")
        a = {k: eb[k]["quality"] for k in common}
        b = {k: ep[k]["quality"] for k in common}
        _, g, l = _paired(a, b)
        qp.append(sum(b.values()) / n)
        qb.append(sum(a.values()) / n)
        rp.append(sum(1 for k in common if ep[k]["reco"]) / n)
        var += max(g + l, 1) / (n * n)
        res = explore.resolution_summary(wd, point, s, sel)
        resb = explore.resolution_summary(wd, base, s, sel)
        for out, r, key in ((sig, res, "sigma68"), (sigb, resb, "sigma68"), (tail, res, "tail")):
            v = (r.get("quality") or {}).get(key)
            if v is not None and _finite(v):
                out.append(float(v))
    k = len(samples)
    q = sum(qp) / k
    out = {"offline_quality_eff": q, "offline_quality_eff_rel_err": math.sqrt(var) / k / max(q, 1e-12),
           "offline_reco_eff": sum(rp) / k}
    if sig:
        out["sigma68"] = sum(sig) / len(sig)
    if sigb:
        out["sigma68_baseline"] = sum(sigb) / len(sigb)
    if tail:
        out["tail_frac"] = sum(tail) / len(tail)
    return out


def timing_pair(base: Config, point: Config, handle: str) -> Tuple[Config, Config]:
    """The (baseline, point) configs of a point's timing jobs: the same configs under the names
    <name>.t<handle>, so each point gets its own baseline timing, run side by side with the point's
    (CPU times taken at different node loads are not comparable)."""
    return (dataclasses.replace(base, name=f"{base.name}.t{handle}"),
            dataclasses.replace(point, name=f"{point.name}.t{handle}"))


def compute_metrics(study: Study, wd: str, base: Config, point: Config, kinds: Sequence[str],
                    bkg_groups: Optional[int] = None, handle: Optional[str] = None):
    """-> (metrics {name: float}, details dict) from the (cached) job outputs of base and point."""
    sig = study.samples_by_role("signal")
    bkg = study.samples_by_role("background")
    m: Dict[str, float] = {}
    details: Dict = {}
    if "trig" in kinds:
        if not sig or not bkg:
            raise EvalError("the study needs signal and background samples for the trig metrics")
        expr = "|".join(Study.all_paths(study.objective_paths))
        eff, eff_b, sg_eff, per_s = _signal_eff(study, wd, base, point, sig, expr)
        rate, rate_b, sg_rate, per_b = _rate(study, wd, base, point, bkg, bkg_groups)
        cost = study.explore.rate_cost_hz
        h_tot = sum(p["hz_per_event"] for p in per_b)
        util = eff - rate / cost
        sg_util = math.sqrt(sg_eff ** 2 + (sg_rate / cost) ** 2)
        m.update({"eff_or": eff, "eff_or_rel_err": sg_eff / max(eff, 1e-12), "eff_or_baseline": eff_b, "eff_or_err": sg_eff,
                  "rate_or_hz": rate, "rate_or_rel_err": sg_rate / max(rate, h_tot, 1e-12), "rate_or_baseline_hz": rate_b,
                  "rate_or_err_hz": sg_rate, "rate_cost_hz": float(cost),
                  "utility": util, "utility_rel_err": sg_util / max(abs(util), 1e-6), "utility_err": sg_util})
        details["signal"], details["background"] = per_s, per_b
    if "timing" in kinds:
        if not bkg:
            raise EvalError("the study needs a background sample for timing")
        if handle is None:
            raise EvalError("timing metrics need the point's handle (its own baseline timing)")
        tbase, tpoint = timing_pair(base, point, handle)
        tp = explore.timing_summary(wd, tpoint, bkg[0], study)
        tb = explore.timing_summary(wd, tbase, bkg[0], study)
        if not tp.get("mean_ms") or not tb.get("mean_ms"):
            raise EvalError(f"no timing result for {point.name} / {base.name} ({tp.get('note') or tb.get('note')})")
        m.update({"cpu_mean_ms": float(tp["mean_ms"]), "cpu_mean_ms_baseline": float(tb["mean_ms"]),
                  "cpu_ratio": float(tp["mean_ms"] / tb["mean_ms"])})
        details["timing"] = {"sample": bkg[0].name, "events": tp.get("events"), "events_baseline": tb.get("events")}
    if "offline" in kinds:
        if not sig:
            raise EvalError("the study needs signal samples for the offline metrics")
        m.update(_offline(study, wd, base, point, sig))
    bad = [k for k, v in m.items() if not _finite(v)]
    if bad:
        raise EvalError(f"non-finite metrics {bad}")
    return {k: float(v) for k, v in m.items()}, details


# --------------------------------------------------------------------------- jobs
def run_jobs(study, configs, kinds, wd, runner, samples, job_filter=None):
    """jobs.run (the point tests replace this wrapper)."""
    from . import jobs
    return jobs.run(study, configs, kinds, wd, runner, samples=samples, job_filter=job_filter)


def run_point_jobs(study: Study, base: Config, point: Config, kinds: Sequence[str], wd: str, runner,
                   bkg_groups: Optional[int], handle: Optional[str] = None) -> None:
    """The jobs of the point and the baseline: trig + offline in one submission (each cached by key),
    then the timing jobs of both together (the CPU comparison runs side by side, after the others)."""
    bkg_names = {s.name for s in study.samples_by_role("background")}
    cosmic_names = {s.name for s in study.samples_by_role("cosmic")}

    def keep(j) -> bool:   # no cosmic samples (no metric uses them); first bkg_groups background groups only
        if j.sample in cosmic_names:
            return False
        if bkg_groups is None or j.kind != "trig" or j.sample not in bkg_names:
            return True
        return int(j.name[1:]) < bkg_groups

    first = [k for k in ("trig", "offline") if k in kinds]
    if first:
        run_jobs(study, [base, point], first, wd, runner, None, keep)
    if "timing" in kinds:
        bk = study.samples_by_role("background")
        if not bk:
            raise EvalError("the study has no background sample for timing")
        if handle is None:
            raise EvalError("timing jobs need the point's handle (its own baseline timing)")
        run_jobs(study, list(timing_pair(base, point, handle)), ["timing"], wd, runner, [bk[0].name], None)


# --------------------------------------------------------------------------- evaluation
def evaluate(study: Study, wd: str, template: str, values: Dict[str, float], kinds, sample_set: str,
             bkg_groups: Optional[int], runner, log: Callable[[str], None] = print) -> Dict:
    """Run the jobs and compute the metrics of a point (foreground; no state files). Returns
    {"metrics", "metadata", "details"}. EvalError for a refused or failed evaluation."""
    kinds = parse_kinds(kinds)
    req = request_dict(study, template, values, kinds, sample_set, bkg_groups)
    st = study_for_set(study, sample_set)
    setting, point = point_config(st, template, values)
    base = st.baseline
    log(f"point {req['handle']}: {point.name}  kinds {','.join(kinds)}  sample_set {sample_set}  bkg_groups {bkg_groups}")
    try:
        run_point_jobs(st, base, point, kinds, wd, runner, bkg_groups, req["handle"])
    except RuntimeError as e:
        raise EvalError(f"jobs failed: {e}")
    if runner.dry_run:
        return {"metrics": {}, "metadata": req, "details": {"dry_run": True}}
    metrics, details = compute_metrics(st, wd, base, point, kinds, bkg_groups, req["handle"])
    meta = dict(req, baseline=base.name, rate_paths=st.get_rate_paths(), objective_paths=st.objective_paths)
    return {"metrics": metrics, "metadata": meta, "details": details}


def run_point(study: Study, wd: str, template: str, values: Dict[str, float], kinds, sample_set: str,
              bkg_groups: Optional[int], runner, force: bool = False) -> Dict:
    """evaluate() with state files (<wd>/evalpoints/<handle>/): returns the results dict
    {metrics, files, metadata} (a completed point is returned as stored unless force)."""
    req = request_dict(study, template, values, kinds, sample_set, bkg_groups)
    handle = req["handle"]
    d = point_dir(wd, handle)
    os.makedirs(d, exist_ok=True)
    st = _read_json(os.path.join(d, "state.json"))
    if st and st["state"] == "completed" and not force and os.path.exists(os.path.join(d, "results.json")):
        return read_results(wd, handle)
    if st and st["state"] == "working" and st.get("pid") not in (None, os.getpid()) and pid_alive(st.get("pid")):
        raise EvalError(f"point {handle} is already being evaluated by process {st['pid']}")
    _write_json(os.path.join(d, "request.json"), req)
    logf = open(os.path.join(d, "eval.log"), "a")
    ncount = {"done": 0, "ok": 0, "total": None}

    def log(line: str) -> None:
        logf.write(f"{_now()} {line}\n")
        logf.flush()
        m = re.match(r"\[(\d+)/(\d+)\] (ok|FAILED)", line)
        if m:
            ncount["done"], ncount["total"] = int(m.group(1)), int(m.group(2))
            ncount["ok"] += m.group(3) == "ok"
            _set_state(d, progress={"done": ncount["done"], "total": ncount["total"], "ok": ncount["ok"]})

    runner._print = log
    _set_state(d, state="working", pid=os.getpid(), pgid=os.getpgid(0), start=_now(), message="", progress=None,
               handle=handle)
    def on_term(*_):
        raise KeyboardInterrupt()

    old = signal.signal(signal.SIGTERM, on_term)
    try:
        res = evaluate(study, wd, template, values, kinds, sample_set, bkg_groups, runner, log)
        if runner.dry_run:
            _set_state(d, state="failed", message="dry run: nothing evaluated")
            return res
        out = {"metrics": res["metrics"], "metadata": res["metadata"], "details": res["details"]}
        rp = os.path.join(d, "results.json")
        out["files"] = [{"name": "results.json", "uri": "file://" + os.path.abspath(rp), "kind": "json"},
                        {"name": "eval.log", "uri": "file://" + os.path.abspath(os.path.join(d, "eval.log")), "kind": "text"}]
        _write_json(rp, out)
        _set_state(d, state="completed", end=_now(), message="")
        return out
    except KeyboardInterrupt:
        runner._kill_all()
        _set_state(d, state="cancelled", end=_now(), message="cancelled")
        raise EvalError("cancelled")
    except BaseException as e:
        _set_state(d, state="failed", end=_now(), message=str(e)[:2000])
        raise
    finally:
        signal.signal(signal.SIGTERM, old)
        logf.close()


# --------------------------------------------------------------------------- detached run
def submit(study: Study, study_ref: str, wd: str, template: str, values: Dict[str, float], kinds, sample_set: str,
           bkg_groups: Optional[int], cores: int, extra_args: Sequence[str] = (),
           cmd: Optional[List[str]] = None) -> Dict:
    """Start the evaluation as a detached process (own session, log in the point directory) and
    return {"handle", "state", "dir"}. Idempotent: a working or completed point of the same handle
    is returned without a new process; a failed / cancelled one is restarted (finished jobs are cached).
    study_ref: the study file or name the child loads (load_study).
    extra_args: more `tct eval-point` options for the child (--workdir, --no-node-aware, ...).
    cmd: the child command (default: this python running trkcondtuning.cli eval-point; tests replace it)."""
    req = request_dict(study, template, values, kinds, sample_set, bkg_groups)
    handle = req["handle"]
    d = point_dir(wd, handle)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, ".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        st = _read_json(os.path.join(d, "state.json"))
        if st and st["state"] == "completed":
            return {"handle": handle, "state": "completed", "dir": d, "started": False}
        if st and st["state"] == "working" and pid_alive(st.get("pid")):
            return {"handle": handle, "state": "working", "dir": d, "started": False}
        _write_json(os.path.join(d, "request.json"), req)
        if cmd is None:
            params = [x for k, v in req["values"].items() for x in ("--param", f"{k}={v}")]
            cmd = [sys.executable, "-m", "trkcondtuning.cli", "eval-point", study_ref,
                   "--template", template, *params, "--kinds", ",".join(req["kinds"]), "--sample-set", sample_set,
                   "--cores", str(cores), "--workdir", wd, *(["--bkg-groups", str(bkg_groups)] if bkg_groups else []),
                   *extra_args]
        env = dict(os.environ)
        env["PYTHONPATH"] = REPO + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        with open(os.path.join(d, "launch.log"), "a") as lf:
            p = subprocess.Popen(cmd, cwd=REPO, env=env, stdin=subprocess.DEVNULL, stdout=lf, stderr=subprocess.STDOUT,
                                 start_new_session=True)
        _set_state(d, state="working", pid=p.pid, pgid=p.pid, start=_now(), message="starting", progress=None,
                   handle=handle)
    return {"handle": handle, "state": "working", "dir": d, "started": True, "pid": p.pid}


def cancel(wd: str, handle: str) -> str:
    """Stop a working point (SIGTERM to its process group: the runner kills its jobs); returns the state."""
    d = point_dir(wd, handle)
    st = read_state(wd, handle)
    if st["state"] != "working":
        return st["state"]
    pid = st.get("pid")
    if pid_alive(pid):
        try:
            os.killpg(st.get("pgid") or pid, signal.SIGTERM)
        except OSError:
            pass
        for _ in range(100):   # the child writes 'cancelled' itself
            time.sleep(0.1)
            if not pid_alive(pid):
                break
    now = _read_json(os.path.join(d, "state.json")) or {}
    if now.get("state") == "working":
        _set_state(d, state="cancelled", end=_now(), message="cancelled")
    return read_state(wd, handle)["state"]
