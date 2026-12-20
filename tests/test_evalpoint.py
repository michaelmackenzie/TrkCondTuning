"""`tct eval-point` (trkcondtuning.evalpoint) with faked jobs and metrics (no mu2e): metric
formulas, paired errors, state files, caching, bkg-group subsets, holdout refusal, detached
submit / status / cancel. Run: python3 tests/test_evalpoint.py"""
import json
import math
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from trkcondtuning import cli, evalpoint as ep, explore
from trkcondtuning.runner import Job, Runner
from trkcondtuning.study import (Condition, Config, ExploreSettings, Param, Sample, Setting, SettingTemplate, Study)

TMP = tempfile.mkdtemp(prefix="tct_test_")
TEMPLATE = SettingTemplate("tt", text="physics.producers.M.a : {a}\nphysics.producers.M.b : {b}\n",
                           params=(Param("a", "int", 1, 20, nominal=5), Param("b", "real", 0., 1., nominal=0.5)))
cond = Condition("c", "Sim_best", "v2_0", redigitize=False)
nom = Config("nominal", cond)
base = nom.with_settings(Setting("base", text="x : 1\n"), name="base")
SAMPLES = [Sample("sigA", "a.txt", "signal"), Sample("sigB", "b.txt", "signal", pdg=-11),
           Sample("bkg", "c.txt", "background", ngroups=4), Sample("cos", "d.txt", "cosmic")]
PATHS = ["apr_X", "cpr_X"]


def make_study(**kw):
    return Study("tp_test", nom, base, SAMPLES, PATHS, ["apr_X|cpr_X"], templates=[TEMPLATE],
                 explore=ExploreSettings(rate_cost_hz=2000.), **kw)


# fake world: event i of a sample passes for config c when i < N_PASS[sample][is_point]
NS, NB = 1000, 20000
PASS = {"sigA": (800, 850), "sigB": (700, 690), "bkg": (40, 52)}   # (baseline, point)
OFFL = {"sigA": (600, 630), "sigB": (500, 500)}
calls = []


def is_point(cfg):
    return any(s.name.startswith("tt-") for s in cfg.settings)


seen_jobs = []


def fake_trigger_bits(wd, cfg, sample, paths, jobs=None):
    if sample.role == "background":
        seen_jobs.append((is_point(cfg), jobs))
    n = NB if sample.role == "background" else NS
    k = PASS[sample.name][is_point(cfg)]
    return {(1, 0, i): {p: (i < k if p == "apr_X" else False) for p in ["apr_X", "cpr_X"]} for i in range(n)}


def fake_offline(wd, cfg, sample, sel):
    k = OFFL[sample.name][is_point(cfg)]
    return {(1, 0, i): {"quality": i < k, "reco": i < k + 50} for i in range(NS)}


def fake_resolution(wd, cfg, sample, sel):
    return {"quality": {"sigma68": 0.3 if is_point(cfg) else 0.31, "tail": 0.02}}


def fake_timing(wd, cfg, sample, study):
    return {"mean_ms": 110. if is_point(cfg) else 100., "events": 16000}


def fake_run_jobs(study, configs, kinds, wd, runner, samples, job_filter=None):
    calls.append(([c.name for c in configs], list(kinds), samples, job_filter))


explore.trigger_bits, explore.offline_per_event = fake_trigger_bits, fake_offline
explore.resolution_summary, explore.timing_summary = fake_resolution, fake_timing
ep.run_jobs = fake_run_jobs


def runner(**kw):
    return Runner(max_cores=2, env=dict(os.environ), progress=lambda s: None, **kw)


def test_metrics():
    study = make_study()
    wd = os.path.join(TMP, "wd1")
    res = ep.run_point(study, wd, "tt", {"a": 7, "b": 0.25}, "trig,timing,offline", "tune", None, runner())
    m = res["metrics"]
    assert all(isinstance(v, float) and math.isfinite(v) for v in m.values()), m
    assert math.isclose(m["eff_or_baseline"], (0.8 + 0.7) / 2) and math.isclose(m["eff_or"], (0.85 + 0.69) / 2)
    # paired: sigA gain 50 loss 0 -> 50 / 1000^2; sigB gain 0 loss 10 -> 10 / 1000^2; mean over 2 samples
    sg = math.sqrt(60 / 1e6) / 2
    assert math.isclose(m["eff_or_err"], sg) and math.isclose(m["eff_or_rel_err"], sg / m["eff_or"])
    h = 1e9 / 1695. * 0.323 / NB
    assert math.isclose(m["rate_or_hz"], 52 * h) and math.isclose(m["rate_or_baseline_hz"], 40 * h)
    assert math.isclose(m["rate_or_err_hz"], math.sqrt(12) * h) and math.isclose(m["rate_or_rel_err"], math.sqrt(12) / 52)
    u = m["eff_or"] - m["rate_or_hz"] / 2000.
    assert math.isclose(m["utility"], u)
    assert math.isclose(m["utility_err"], math.hypot(sg, m["rate_or_err_hz"] / 2000.))
    assert math.isclose(m["utility_rel_err"], m["utility_err"] / abs(u))
    assert math.isclose(m["cpu_ratio"], 1.1) and m["cpu_mean_ms"] == 110.
    assert math.isclose(m["offline_quality_eff"], (0.63 + 0.5) / 2) and math.isclose(m["offline_reco_eff"], (0.68 + 0.55) / 2)
    assert math.isclose(m["sigma68"], 0.3) and math.isclose(m["sigma68_baseline"], 0.31) and math.isclose(m["tail_frac"], 0.02)
    assert m["offline_quality_eff_rel_err"] > 0
    assert [f["name"] for f in res["files"]] == ["results.json", "eval.log"] and res["metadata"]["template"] == "tt"
    # jobs: trig+offline together (baseline first), timing after, all through jobs.run
    assert calls[-2][:2] == (["base", res["metadata"]["config"]], ["trig", "offline"]) and calls[-1][1] == ["timing"]
    assert calls[-1][2] == ["bkg"]
    # timing: the baseline is re-timed with every point, under per-point job-dir names
    h = res["metadata"]["handle"]
    assert calls[-1][0] == [f"base.t{h}", f"{res['metadata']['config']}.t{h}"]


def test_cache_state_and_handle():
    study = make_study()
    wd = os.path.join(TMP, "wd2")
    n0 = len(calls)
    r1 = ep.run_point(study, wd, "tt", {"a": 3, "b": 0.5}, "trig", "tune", None, runner())
    h = r1["metadata"]["handle"]
    st = ep.read_state(wd, h)
    assert st["state"] == "completed" and st["handle"] == h and ep.read_results(wd, h)["metrics"] == r1["metrics"]
    r2 = ep.run_point(study, wd, "tt", {"b": 0.5, "a": 3.0}, ["trig"], "tune", None, runner())   # same point: stored
    assert r2 == r1 and len(calls) == n0 + 1
    assert "cpu_ratio" not in r1["metrics"] and "offline_quality_eff" not in r1["metrics"]
    other = [ep.request_dict(study, "tt", {"a": 3, "b": 0.5}, k, s, g)["handle"]
             for k, s, g in (("trig", "tune", None), ("trig,timing", "tune", None), ("trig", "tune", 2))]
    assert len(set(other)) == 3 and other[0] == h
    assert ep.request_dict(study, "tt", {"a": 4, "b": 0.5}, "trig", "tune", None)["handle"] != h
    try:
        ep.read_state(wd, "0" * 12)
        raise AssertionError
    except ValueError:
        pass


def test_bkg_group_filter():
    study = make_study()
    wd = os.path.join(TMP, "wd3")
    ep.run_point(study, wd, "tt", {"a": 3, "b": 0.5}, "trig", "tune", 2, runner())
    filt = calls[-1][3]
    mk = lambda kind, sample, name: Job(kind, "c", sample, name, "/x", "")
    assert filt(mk("trig", "bkg", "g00")) and filt(mk("trig", "bkg", "g01")) and not filt(mk("trig", "bkg", "g02"))
    assert filt(mk("trig", "sigA", "f007")) and filt(mk("timing", "bkg", "t00"))
    assert not filt(mk("trig", "cos", "f000"))   # cosmic samples are not used by any point metric


def test_bkg_groups_exact_set():
    study = make_study()
    for n, want in ((2, ["g00", "g01"]), (None, None)):
        seen_jobs.clear()
        ep.compute_metrics(study, TMP, base, study.baseline.with_settings(TEMPLATE.render({"a": 3, "b": 0.5})), ["trig"], n)
        assert sorted(seen_jobs) == [(False, want), (True, want)], seen_jobs


def test_refusals():
    study = make_study()
    for kw, text in (({"sample_set": "holdout"}, "no holdout samples"), ({"kinds": "foo"}, "kinds"),
                     ({"bkg_groups": 0}, "bkg_groups")):
        args = dict(kinds="trig", sample_set="tune", bkg_groups=None)
        args.update(kw)
        try:
            ep.request_dict(study, "tt", {"a": 3, "b": 0.5}, args["kinds"], args["sample_set"], args["bkg_groups"])
            raise AssertionError(kw)
        except (ValueError, ep.EvalError) as e:
            assert text in str(e), str(e)
    try:
        ep.request_dict(study, "tt", {"a": 3}, "trig", "tune", None)
        raise AssertionError
    except ValueError:
        pass
    hold = make_study(holdout_samples=[Sample("hsigA", "a.txt", "signal"), Sample("hbkg", "c.txt", "background")])
    r = ep.request_dict(hold, "tt", {"a": 3, "b": 0.5}, "trig", "holdout", None)
    assert r["sample_set"] == "holdout" and r["handle"] != ep.request_dict(hold, "tt", {"a": 3, "b": 0.5}, "trig", "tune", None)["handle"]
    assert [s.name for s in ep.study_for_set(hold, "holdout").samples] == ["hsigA", "hbkg"]


def test_failure_state():
    study = make_study()
    wd = os.path.join(TMP, "wd4")

    def boom(*a, **k):
        raise RuntimeError("2 of 9 jobs failed")
    old, ep.run_jobs = ep.run_jobs, boom
    try:
        ep.run_point(study, wd, "tt", {"a": 9, "b": 0.5}, "trig", "tune", None, runner())
        raise AssertionError
    except ep.EvalError as e:
        assert "jobs failed" in str(e)
    finally:
        ep.run_jobs = old
    h = ep.request_dict(study, "tt", {"a": 9, "b": 0.5}, "trig", "tune", None)["handle"]
    st = ep.read_state(wd, h)
    assert st["state"] == "failed" and "2 of 9" in st["message"]
    try:
        ep.read_results(wd, h)
        raise AssertionError
    except ValueError:
        pass


def test_submit_status_cancel():
    study = make_study()
    wd = os.path.join(TMP, "wd5")
    cmd = [sys.executable, "-c", "import time; time.sleep(60)"]
    a = ep.submit(study, "tp_test", wd, "tt", {"a": 3, "b": 0.5}, "trig", "tune", None, 2, cmd=cmd)
    assert a["started"] and a["state"] == "working" and a["handle"]
    b = ep.submit(study, "tp_test", wd, "tt", {"a": 3.0, "b": 0.5}, "trig", "tune", None, 2, cmd=cmd)
    assert not b["started"] and b["handle"] == a["handle"]
    assert ep.read_state(wd, a["handle"])["state"] == "working"
    assert ep.cancel(wd, a["handle"]) == "cancelled"
    assert ep.read_state(wd, a["handle"])["state"] == "cancelled"
    c = ep.submit(study, "tp_test", wd, "tt", {"a": 3, "b": 0.5}, "trig", "tune", None, 2, cmd=[sys.executable, "-c", "pass"])
    assert c["started"]   # a cancelled point restarts
    for _ in range(50):   # a process that exits without finishing: failed
        if ep.read_state(wd, a["handle"])["state"] == "failed":
            break
        time.sleep(0.1)
    st = ep.read_state(wd, a["handle"])
    assert st["state"] == "failed" and "died" in st["message"]


def test_cli_params():
    class A:
        params_json = '{"a": 3}'
        param = ["b=0.25", "a=4"]
    assert cli._point_values(A, None) == {"a": 4, "b": 0.25}


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
