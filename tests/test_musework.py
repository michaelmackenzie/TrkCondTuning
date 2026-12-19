"""Per-configuration muse work area (Config.musework), per-work-area provenance, per-job
environments, Sample.bins and --no-node-aware (no mu2e environment needed).
Run: python3 tests/test_musework.py   (needs uproot for the binned-efficiency test)"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from trkcondtuning import cli, env, jobs, report, runner
from trkcondtuning.study import Condition, Config, Sample, Setting, Study

TMP = tempfile.mkdtemp(prefix="tct_test_")
f0 = os.path.join(TMP, "f0.art")
open(f0, "w").write("x")
lst = os.path.join(TMP, "list.txt")
open(lst, "w").write(f0 + "\n")
PATHS = ["cpr_TrkDe_75m70p", "apr_TrkDe_75m70p_D0200"]
sig = Sample("cem", lst, "signal", nevents=10)
bkg = Sample("np", lst, "background")


def make_study(pr_area="$TCT_TEST_AREA/pr"):
    os.environ["TCT_TEST_AREA"] = os.path.join(TMP, "areas")
    nom = Config("nominal", Condition("nominal", "Sim_best", "v1_3"))
    pr = Config("pr", Condition("nominal", "Sim_best", "v1_3"), musework=pr_area)
    return Study("t", nom, pr, [sig, bkg], PATHS, [PATHS[0]]), nom, pr


def test_config_musework():
    study, nom, pr = make_study()
    assert nom.musework is None and pr.musework_path() == os.path.join(TMP, "areas", "pr")   # $VAR expanded at use
    s = Setting("a", text="x : 1")
    assert pr.with_settings(s).musework == pr.musework and nom.with_settings(s).musework is None
    assert pr.with_settings(s, musework="/other").musework == "/other"
    assert pr.with_settings(name="z").musework == pr.musework
    hash(pr)
    assert study.museworks() == [None, os.path.join(TMP, "areas", "pr")]
    sj = study.to_json()
    assert "musework" not in sj["configs"][0] and sj["configs"][1]["musework"] == pr.musework_path()
    assert nom.key("trigger") == Config("x", nom.condition).key("trigger")      # unchanged without musework
    assert pr.key("trigger") != nom.key("trigger")
    assert Config("pr", pr.condition, musework="/a").key("reco") != Config("pr", pr.condition, musework="/b").key("reco")


def test_fcls_and_job_keys():
    study, nom, pr = make_study()
    same = Config("pr", nom.condition)                 # same name, default work area
    a = jobs.trig_jobs(study, same, sig, TMP)[0]
    b = jobs.trig_jobs(study, pr, sig, TMP)[0]
    assert a.musework is None and b.musework == pr.musework_path()
    assert a.files == b.files and a.cmd == b.cmd and a.dir == b.dir      # fcls / job dirs do not change
    assert a.key != b.key
    # the same fcl + cmd but another work area: another key (cached status is invalidated)
    c = jobs.trig_jobs(study, Config("pr", nom.condition, musework="/elsewhere"), sig, TMP)[0]
    assert b.key != c.key
    for j in (jobs.offline_jobs(study, pr, sig, TMP) + jobs.stage_jobs(study, pr, sig, TMP) + jobs.timing_jobs(study, pr, bkg, TMP)):
        assert j.musework == pr.musework_path(), j.label


class _Capture(runner.Runner):
    def submit(self, jobs_):
        self.seen = jobs_
        return [runner.JobResult(True, j.dir, False, j) for j in jobs_]


def _fake_env(musework=None, workdir=None):
    w = env.find_musework.__globals__["os"].path.realpath(musework or os.path.join(TMP, "areas", "default"))
    return {"MUSE_WORK_DIR": w, "MUSE_BUILD_BASE": w + "/build/x"}


def test_per_job_env_and_provenance_areas():
    study, nom, pr = make_study()
    wd = tempfile.mkdtemp(prefix="tct_wd_")
    os.makedirs(os.path.join(TMP, "areas", "default"), exist_ok=True)
    os.makedirs(os.path.join(TMP, "areas", "pr"), exist_ok=True)
    state = {}   # work area -> hash of its Offline

    def fake_prov(e):
        w = e["MUSE_WORK_DIR"]
        return {"host": "h", "user": "u", "time_utc": "2026-12-17T00:00:00Z", "musework": w, "build": "b",
                "repos": {"Offline": {"hash": state.get(w, "aaa"), "branch": "x", "dirty": False}},
                "backing": [], "tct": {"hash": "", "branch": "", "dirty": False}}
    o_prov, o_env = env.provenance, jobs.mu2e_env
    env.provenance, jobs.mu2e_env = fake_prov, _fake_env
    try:
        default_env = _fake_env()
        r = _Capture(max_cores=1, env=default_env)       # the single-env path: the runner's env is the default
        jobs.run(study, [nom, pr], ["trig"], wd, r, samples=["np"])
        by = {j.config: j for j in r.seen}
        assert by["nominal"].env is None or by["nominal"].env is default_env      # runner env applies
        assert by["pr"].env["MUSE_WORK_DIR"] == os.path.realpath(pr.musework_path())
        # runner without env: default area resolved per job
        r2 = _Capture(max_cores=1)
        jobs.run(study, [nom, pr], ["trig"], wd, r2, samples=["np"])
        assert {j.config: j.env["MUSE_WORK_DIR"] for j in r2.seen} == {
            "nominal": os.path.realpath(os.path.join(TMP, "areas", "default")),
            "pr": os.path.realpath(pr.musework_path())}
        # the runner uses the job's env
        j = runner.Job("trig", "c", "s", "e", os.path.join(wd, "envjob"), "#!/bin/bash\necho $TCT_FOO > foo.txt\n",
                       env=dict(os.environ, TCT_FOO="job-env"))
        runner.Runner(max_cores=1, env=dict(os.environ, TCT_FOO="runner-env"), node_aware=False,
                      progress=lambda s: None).submit([j])
        assert open(os.path.join(j.dir, "foo.txt")).read().strip() == "job-env"

        # provenance: one record per work area; mixing two areas is normal
        envs = [_fake_env(), _fake_env(pr.musework_path())]
        res = env.check_provenances(wd, envs, command="c1")
        assert len(res) == 2 and len(os.listdir(os.path.join(wd, "provenance"))) == 2
        wa, wb = envs[0]["MUSE_WORK_DIR"], envs[1]["MUSE_WORK_DIR"]
        assert env.last_record(wd, wb)["musework"] == wb and env.last_record(wd, wa)["musework"] == wa
        res = env.check_provenances(wd, envs, command="c2")                      # unchanged: fine
        assert all(not d for _, d in res)
        state[wb] = "bbb"                                                        # the PR area changes
        try:
            env.check_provenances(wd, envs, command="c3")
        except env.ProvenanceError as e:
            assert wb in str(e) and "Offline HEAD" in str(e)
        else:
            raise AssertionError("a changed work area must be refused")
        assert len(os.listdir(os.path.join(wd, "provenance"))) == 4              # nothing recorded
        env.check_provenances(wd, envs, allow_mixed=True, command="c4")
        env.check_provenances(wd, envs, command="c5")                            # now same as last record
        state[wa] = "ccc"
        try:
            env.check_provenances(wd, envs[:1], command="c6")                    # the default area alone
        except env.ProvenanceError:
            pass
        else:
            raise AssertionError("a changed default area must be refused")
        # the single-area wrapper still works
        _, d = env.check_provenance(wd, envs[1], command="c7")
        assert d == []

        # the report lists each work area
        study.nominal.musework  # (default area: no musework)
        md = report._sec_provenance(study, wd, ["nominal", "pr"])
        assert "2 work areas" in md and f"Work area `{wa}`" in md and f"Work area `{wb}`" in md, md
        assert "(configurations: pr)" in md and "work area |" in md
    finally:
        env.provenance, jobs.mu2e_env = o_prov, o_env


def test_cli_no_node_aware():
    seen = {}
    orig = cli.Runner

    def spy(*a, **k):
        seen.update(k)
        raise ValueError("stop")
    cli.Runner = spy
    o_prep, o_load = cli._prepare, cli.load_study
    try:
        study, nom, pr = make_study()
        cli.load_study = lambda p: study
        cli._prepare = lambda args, st, record=True: (TMP, {})
        for argv, flag in ((["run", "x"], False), (["run", "x", "--no-node-aware"], True)):
            seen.clear()
            try:
                cli.main(argv)
            except SystemExit:
                pass
            assert seen["node_aware"] is (not flag), argv
        seen.clear()
        try:
            cli.main(["explore", "x", "--no-node-aware"])
        except ValueError:
            pass
        assert seen["node_aware"] is False
    finally:
        cli.Runner, cli._prepare, cli.load_study = orig, o_prep, o_load


def test_sample_bins():
    s = Sample("b", "x", bins=[["p", [70, 80, 90]], ("nsh", (0, 10, 100))])
    assert s.bins == (("p", (70., 80., 90.)), ("nsh", (0., 10., 100.))) and hash(s)
    assert Sample("c", "x").bins is None
    for bad in (dict(bins=(("p", (1.,)),)), dict(bins=(("p", (2., 1.)),)), dict(role="background", bins=(("p", (1., 2.)),))):
        try:
            Sample("bad", "x", **bad)
        except ValueError:
            continue
        raise AssertionError(bad)
    st = Study("t", Config("n", Condition("n", "S", "v")), Config("b", Condition("n", "S", "v")), [s],
               PATHS, [PATHS[0]])
    json.dumps(st.to_json())
    assert "bins" not in Study.to_json(make_study()[0])["samples"][0]


def _synthetic_wd(cfgs):
    import numpy as np
    import uproot
    wd = tempfile.mkdtemp(prefix="tct_wd_")
    rng = np.random.default_rng(1)
    n = 400
    p = np.concatenate([rng.uniform(70, 120, n - 6), [50., 130., 120., np.nan, 70., 119.99]])
    nsh = rng.integers(0, 70, n).astype(float)
    for cname, eff in cfgs.items():
        d = os.path.join(wd, "jobs", "trig", cname, "cem", "f000")
        os.makedirs(d)
        json.dump({"ok": True}, open(os.path.join(d, "status.json"), "w"))
        hi = (np.arange(n) % 10) < eff
        with uproot.recreate(os.path.join(d, "ana.root")) as f:
            f["aprAna/helices"] = {"run": np.ones(n, np.int32), "subrun": np.zeros(n, np.int32),
                                   "event": np.arange(n, dtype=np.int32), "p": p, "nsh": nsh,
                                   "trig_cpr_TrkDe_75m70p": hi & (p > 90) | (p > 100),
                                   "trig_apr_TrkDe_75m70p_D0200": hi | (p > 75)}
    return wd, p, nsh


def test_binned_signal_and_report():
    from trkcondtuning.metrics import trigger
    s = Sample("cem", lst, "signal", bins=(("p", (70., 80., 90., 100., 110., 120.)), ("nsh", (0, 20, 40, 1000)),
                                          ("nope", (0., 1.))))
    wd, p, nsh = _synthetic_wd({"nominal": 8, "pr": 5})
    obj = PATHS[0] + "|" + PATHS[1]
    r = trigger.signal(wd, "nominal", s, PATHS + [obj])
    json.dumps(r)
    assert r["events"] == 400
    pb = r["bins"]["p"][obj]
    assert [b[:2] for b in pb] == [[70., 80.], [80., 90.], [90., 100.], [100., 110.], [110., 120.]]
    # events outside [70, 120]: 50, 130, nan; 120.0 is in the last bin (upper edge included)
    assert r["bins_outside"]["p"] == 3 and sum(b[2] for b in pb) == 400 - 3
    assert r["bins_outside"]["nsh"] == 0 and sum(b[2] for b in r["bins"]["nsh"][obj]) == 400
    m = trigger.eval_expr(read(wd, s, obj), obj)
    for b in pb:
        sel = (p >= b[0]) & ((p < b[1]) | ((b[1] == 120.) & (p <= 120.)))
        assert b[2] == int(sel.sum()) and b[3] == int((m & sel).sum()), b
        assert abs(b[4] - b[3] / b[2]) < 1e-12 and b[5] > 0 or b[3] in (0, b[2])
    assert any("nope" in w for w in r["warnings"]) and "nope" not in r["bins"]
    # sample without bins: unchanged result keys
    r0 = trigger.signal(wd, "nominal", Sample("cem", lst, "signal"), PATHS)
    assert "bins" not in r0 and "bins_outside" not in r0

    # report tables: one per variable and objective expression, rows = bins, columns = configurations
    nom = Config("nominal", Condition("nominal", "Sim_best", "v1_3"))
    pr = Config("pr", Condition("nominal", "Sim_best", "v1_3"))
    study = Study("t", nom, pr, [s], PATHS, [obj], report_paths=[obj])
    metrics = {c: {"signal": {"cem": trigger.signal(wd, c, s, [obj])}} for c in ("nominal", "pr")}
    md = report._binned_tables(study, s, metrics, ["nominal", "pr"], "nominal")
    assert md.count("| p | n | nominal | pr |") == 1 and "| nsh | n | nominal | pr |" in md and "70-80 |" in md
    assert "Events outside all `p` bins: nominal 3, pr 3." in md
    assert report._binned_tables(study, Sample("x", lst, "signal"), metrics, ["nominal", "pr"], "nominal") == ""
    json.dumps(report._clean(metrics))


def read(wd, s, expr):
    from trkcondtuning.metrics import trigger
    return trigger.read_tree(wd, "trig", "nominal", s, [expr] if "|" not in expr else trigger.split_expr(expr), ["p"])[0]


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
