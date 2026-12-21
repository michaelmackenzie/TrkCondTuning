"""Grid backend (gridmcp / gridentry / gridrunner) with a fake prodtools client: no grid, no mcp, no mu2e job.
Run: python3 tests/test_grid.py"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from trkcondtuning import gridentry as ge, gridmcp, gridrunner as gr, jobs as jobsmod
from trkcondtuning.runner import DONE_MARKER, Job, is_cached

TMP = tempfile.mkdtemp(prefix="tct_grid_test_")
LOG_OK = f"HOSTNAME: wn042.example\nmodel name\t: Fake CPU 3.0GHz\n{DONE_MARKER}\n"


def make_jobs(wd, sample="bkg", n=4, per=2, kind="trig", fcl="x : 1\n"):
    out = []
    for i in range(n):
        d = os.path.join(wd, "jobs", kind, "cfg", sample, f"g{i:02d}")
        files = [f"/pnfs/x/f{i * per + k}.art" for k in range(per)]
        cmd = '#!/bin/bash\nexport MU2E_SEARCH_PATH="/w"\nmu2e --nthreads 1 -c job.fcl -S inputs.txt\n'
        out.append(Job(kind, "cfg", sample, f"g{i:02d}", d, cmd, {"job.fcl": fcl}, files))
    return out


class FakeClient:
    """submit_once / run_status on a fake outstage; `fail` = {(run index, job index)} fail on that attempt."""

    def __init__(self, root, fail=(), states=("running", "done"), bad_log=()):
        self.root = tempfile.mkdtemp(prefix="outstage_", dir=root)
        self.fail, self.states, self.bad_log = set(fail), list(states), set(bad_log)
        self.calls, self.runs, self.polls = [], {}, {}

    def call(self, server, tool, **a):
        self.calls.append((server, tool, a))
        if tool == "submit_once":
            return self._submit(a)
        if tool == "run_status":
            return self._status(a)
        raise AssertionError(tool)

    def _submit(self, a):
        entry = json.load(open(a["json"]))[0]
        assert entry["desc"] == a["desc"] and entry["dsconf"] == a["dsconf"] and a["run_as"] == "self"
        assert all(v == "outstage" for v in entry["outloc"].values()), "nothing may be declared in SAM"
        n = len(self.runs)
        name = f"cnf.u.{a['desc']}.{a['dsconf']}.0"
        assert name not in self.runs, "a desc+dsconf pair is single-use"
        self.runs[name] = {"entry": entry, "n": n, "cluster": 100 + n}
        return {"name": name, "state": "submitted", "jobid": f"{100 + n}.0@sched", "njobs": entry["njobs"],
                "cluster_id": 100 + n, "outstage": os.path.join(self.root, "outstage")}

    def _status(self, a):
        run = self.runs.get(a["name"])
        if run is None:
            raise gridmcp.GridError("run_status refused: not_found")
        k = self.polls[a["name"]] = self.polls.get(a["name"], 0) + 1
        state = self.states[min(k - 1, len(self.states) - 1)]
        out = {"name": a["name"], "state": state}
        if state not in ("done", "short"):
            return out
        njobs, failed = run["entry"]["njobs"], []
        outs = {}
        for i in range(njobs):
            d = os.path.join(self.root, "outstage", str(run["cluster"]), str(i))
            os.makedirs(d, exist_ok=True)
            seq = f"000{i}"
            log = os.path.join(d, f"log.u.{run['entry']['desc']}.{run['entry']['dsconf']}.{seq}.log")
            root = os.path.join(d, f"nts.u.{run['entry']['desc']}.{run['entry']['dsconf']}.{seq}.root")
            if (run["n"], i) in self.fail:
                failed.append(i)
                continue
            open(log, "w").write("garbage\n" if (run["n"], i) in self.bad_log else LOG_OK)
            open(root, "w").write(f"root of run {run['n']} job {i}")
            outs[str(i)] = [root]   # like prodtools: data files only (the log is not listed), str keys (JSON)
        out.update({"jobs": {"expected": njobs, "ok": njobs - len(failed), "failed": failed, "unknown": [],
                             "exit_codes": {i: 1 for i in failed}},
                    "outputs": outs, "cluster_id": run["cluster"],
                    "outstage": os.path.join(self.root, "outstage")})
        out["state"] = "short" if failed else "done"
        return out


def runner_for(wd, client, **cfg):
    cfg.setdefault("stagger_s", 0)
    c = gr.GridConfig(poll_s=1, **cfg)
    clock = [0.0]

    def sleep(s):
        clock[0] += s
    return gr.GridRunner(wd, client=client, config=c, user="u", progress=lambda s: None, sleep=sleep,
                         clock=lambda: clock[0], dump_fcl=lambda job: "dumped : 1\n",
                         tarball=lambda job: "/data/Code.tar.bz2")


def test_prodtools_root_from_env():
    root = os.path.join(TMP, "pt")
    os.makedirs(os.path.join(root, "mcp", "scripts"))
    open(os.path.join(root, "mcp", "scripts", "start_write_mcp.sh"), "w").write("")
    assert gridmcp.prodtools_root({"MU2EBO_PRODTOOLS": root}) == root
    assert gridmcp.prodtools_root({"TCT_PRODTOOLS": root, "MU2EBO_PRODTOOLS": "/nope"}) == root   # TCT_ first
    for env in ({}, {"TCT_PRODTOOLS": os.path.join(TMP, "none")}):
        try:
            gridmcp.prodtools_root(env)
        except gridmcp.GridError:
            continue
        raise AssertionError("must refuse")


def test_parse_reply():
    class R:
        is_error = False
        structured_content = {"name": "n", "state": "running"}
        content = []
    assert gridmcp.parse_reply(R)["state"] == "running"

    class T:
        text = '{"a": 1}'

    class R2:
        is_error = False
        structured_content = None
        content = [T]
    assert gridmcp.parse_reply(R2) == {"a": 1}

    class E:
        is_error = True
        content = [type("X", (), {"text": "bad json path"})]
    try:
        gridmcp.parse_reply(E, "submit_once")
    except gridmcp.GridError as e:
        assert "bad json path" in str(e)
    else:
        raise AssertionError


def test_error_block_and_auth():
    class T:
        text = json.dumps({"error": {"kind": "not_found", "message": "no run", "remedy": "check"}})

    class R:
        is_error = False
        structured_content = None
        content = [T]
    try:
        gridmcp.parse_reply(R, "run_status")
    except gridmcp.GridError as e:
        assert e.kind == "not_found" and "no run" in str(e)
    else:
        raise AssertionError
    wd = os.path.join(TMP, "w12")
    jobs = make_jobs(wd, n=1)

    class Expired(FakeClient):
        def _status(self, a):
            raise gridmcp.GridError("run_status refused (auth_expired): renew", "auth_expired")
    try:
        runner_for(wd, Expired(TMP)).submit(jobs)
    except gridmcp.GridError as e:
        assert e.kind == "auth_expired"
    else:
        raise AssertionError("an expired token must stop the run, not look like 'unknown'")


def test_batches_entry_and_names():
    wd = os.path.join(TMP, "w1")
    jobs = make_jobs(wd, n=3, per=2) + make_jobs(wd, sample="bkg", n=1, per=2)[:0]
    last = make_jobs(wd, n=4, per=2)[3]
    last.inputs = ["/pnfs/x/only.art"]
    bs = ge.plan_batches(jobs + [last])
    assert [(b.per_job, len(b.jobs)) for b in bs] == [(2, 3), (1, 1)]   # equal-size groups share an entry
    b = bs[0]
    e = ge.make_entry(b, ge.dsconf_of(b.batch_id, 1), "/w/grid.fcl", "/d/Code.tar.bz2", memory="4000MB",
                      disk="10GB", expected_lifetime="6h")
    assert e["njobs"] == 3 and e["input_data"] == {f: 2 for f in b.files} and len(b.files) == 6
    assert e["outloc"] == {"*.root": "outstage"} and e["code"] == "/d/Code.tar.bz2"
    assert e["inloc"] == "dir:/pnfs/" and e["fcl_embed"] is True and e["fcl"] == "/w/grid.fcl"
    local = make_jobs(os.path.join(TMP, "w1b"), n=1, per=1)[0]
    local.inputs = ["/exp/x/a.art"]
    try:
        ge.make_entry(ge.plan_batches([local])[0], "d", "/w/grid.fcl", "/d/C.tar.bz2", memory="1MB",
                      disk="1GB", expected_lifetime="1h")
    except ValueError:
        pass
    else:
        raise AssertionError("non-/pnfs grid inputs must be refused")
    assert ge.dsconf_of(b.batch_id, 1) != ge.dsconf_of(b.batch_id, 2)   # single-use desc+dsconf
    assert ge.run_name("me", "tcttrig", "tctabca1") == "cnf.me.tcttrig.tctabca1.0"
    assert ge.grid_fcl_text("a : 1\n", "tcttrig").endswith('nts.owner.tcttrig.version.sequencer.root"\n')
    for bad in (Job("timing", "c", "s", "t00", "/x", "", {}, ["a"]),):
        try:
            ge.plan_batches([bad])
        except ValueError:
            pass
        else:
            raise AssertionError("timing must not be planned for the grid")
    capped = make_jobs(wd, n=1)[0]
    capped.cmd += "mu2e -c job.fcl -S inputs.txt -n 100\n"
    cb = ge.plan_batches([capped, make_jobs(wd, n=2)[1]])   # a cap splits the batch and is kept
    assert sorted((b.max_events or 0) for b in cb) == [0, 100]
    assert "maxEvents" not in ge.grid_fcl_text("a : 1\n", "tcttrig")   # prodtools would override it
    ents = {b.max_events: ge.make_entry(b, "d", "/w/grid.fcl", "/d/C.tar.bz2", memory="1MB", disk="1GB",
                                        expected_lifetime="1h") for b in cb}
    assert ents[100]["events"] == 100 and "events" not in ents[None]


def test_resources():
    assert ge.request_lifetime(100.0, 2, 4.0, min_s=3600, fallback_s=7200)[0] == 3600   # floor
    assert ge.request_lifetime(3600.0, 2, 4.0, min_s=3600, fallback_s=7200) == (28800.0, True)
    assert ge.request_lifetime(None, 2, 4.0, min_s=3600, fallback_s=7200, scale=1.5) == (10800.0, False)
    assert ge.lifetime_string(28800) == "8h" and ge.lifetime_string(10) == "1h" and ge.lifetime_string(3601) == "2h"
    assert ge.scale_size("4000MB", 1.5) == "6000MB" and ge.scale_size("4GB", 2) == "8GB"
    wd = os.path.join(TMP, "w2")
    for name, sec, backend in (("a", 1000, "local"), ("b", 3000, "local"), ("c", 99999, "grid")):
        d = os.path.join(wd, "jobs", "trig", "cfg", "bkg", name)
        os.makedirs(d)
        open(os.path.join(d, "inputs.txt"), "w").write("f1\nf2\n")
        json.dump({"ok": True, "seconds": sec, "backend": backend}, open(os.path.join(d, "status.json"), "w"))
    assert ge.local_seconds_per_file(wd, "trig", "bkg") == 1000.0   # median of 500, 1500; grid time ignored
    assert ge.local_seconds_per_file(wd, "trig", "other") is None
    n = ge.parse_node(LOG_OK)
    assert n == {"host": "wn042.example", "site": None, "cpu": "Fake CPU 3.0GHz"}


def test_run_success_layout_and_cache():
    wd = os.path.join(TMP, "w3")
    jobs = make_jobs(wd, n=4)
    cl = FakeClient(TMP)
    res = runner_for(wd, cl).submit(jobs)
    assert [r.ok for r in res] == [True] * 4 and not any(r.cached for r in res)
    for i, j in enumerate(jobs):   # the directory looks like a local run
        assert open(os.path.join(j.dir, "ana.root")).read().startswith("root of run 0")
        assert "Art has completed" in open(os.path.join(j.dir, "job.log")).read()
        st = json.load(open(os.path.join(j.dir, "status.json")))
        assert st["ok"] and st["key"] == j.key and st["backend"] == "grid" and st["index"] == i
        assert st["node"]["host"] == "wn042.example" and st["node"]["cpu"] == "Fake CPU 3.0GHz"
        assert is_cached(j)
    subs = [c for c in cl.calls if c[1] == "submit_once"]
    assert len(subs) == 1 and subs[0][0] == "write" and subs[0][2]["run_as"] == "self"
    assert "prodtools_dir" not in subs[0][2]   # default: the CVMFS release runs on the worker
    assert [c[2]["user"] for c in cl.calls if c[1] == "run_status"] == ["u", "u"]   # running, then done
    again = runner_for(wd, FakeClient(TMP)).submit(jobs)
    assert all(r.cached for r in again)   # cached: nothing is submitted
    wd2 = os.path.join(TMP, "wpd")
    cl2 = FakeClient(TMP)
    runner_for(wd2, cl2, prodtools_dir="/p/pt").submit(make_jobs(wd2, n=1))
    assert [c[2].get("prodtools_dir") for c in cl2.calls if c[1] == "submit_once"] == ["/p/pt"]


def test_unknown_is_not_a_failure():
    wd = os.path.join(TMP, "w4")
    jobs = make_jobs(wd, n=2)
    cl = FakeClient(TMP, states=("unknown", "unknown", "running", "done"))
    assert all(r.ok for r in runner_for(wd, cl).submit(jobs))
    assert len([c for c in cl.calls if c[1] == "submit_once"]) == 1


def test_failed_jobs_resubmitted_new_dsconf_bigger_request():
    wd = os.path.join(TMP, "w5")
    jobs = make_jobs(wd, n=4)
    cl = FakeClient(TMP, fail={(0, 1), (0, 3)}, bad_log={(0, 2)}, states=("done",))
    res = runner_for(wd, cl, memory="4000MB").submit(jobs)
    assert all(r.ok for r in res)
    subs = [c[2] for c in cl.calls if c[1] == "submit_once"]
    assert len(subs) == 2 and subs[0]["dsconf"] != subs[1]["dsconf"]
    second = list(cl.runs.values())[1]["entry"]
    first = list(cl.runs.values())[0]["entry"]
    assert second["njobs"] == 3 and first["njobs"] == 4          # only the failed jobs, incl. the bad log
    assert second["memory"] == "6000MB" and first["memory"] == "4000MB"
    assert json.load(open(os.path.join(jobs[1].dir, "status.json")))["tries"] == 2


def test_gives_up_after_max_attempts():
    wd = os.path.join(TMP, "w6")
    jobs = make_jobs(wd, n=2)
    cl = FakeClient(TMP, fail={(r, 0) for r in range(5)}, states=("done",))
    res = runner_for(wd, cl, max_attempts=2).submit(jobs)
    assert [r.ok for r in res] == [False, True]
    st = json.load(open(os.path.join(jobs[0].dir, "status.json")))
    assert not st["ok"] and "gave up after 2 attempts" in st["reason"]
    assert len([c for c in cl.calls if c[1] == "submit_once"]) == 2


def test_restart_adopts_the_run():
    wd = os.path.join(TMP, "w7")
    jobs = make_jobs(wd, n=2)
    cl = FakeClient(TMP, states=("running", "running", "done"))
    r1 = runner_for(wd, cl)
    r1.config.poll_s = 1
    # first process: submits, then is stopped while the run is still going
    polls = [0]
    orig = cl.call

    def stopping(server, tool, **a):
        if tool == "run_status":
            polls[0] += 1
            if polls[0] == 1:
                r1._stop = True
        return orig(server, tool, **a)
    cl.call = stopping
    res = r1.submit(jobs)
    assert not any(r.ok for r in res) and len([c for c in cl.calls if c[1] == "submit_once"]) == 1
    cl.call = orig
    res = runner_for(wd, cl).submit(jobs)   # a new process: adopts, does not submit again
    assert all(r.ok for r in res)
    assert len([c for c in cl.calls if c[1] == "submit_once"]) == 1


def test_stall_is_reported_not_resubmitted():
    wd = os.path.join(TMP, "w8")
    jobs = make_jobs(wd, n=1)
    cl = FakeClient(TMP, states=("running",))
    res = runner_for(wd, cl, stall_s=10.0).submit(jobs)
    assert not res[0].ok and "stalled" in json.load(open(os.path.join(jobs[0].dir, "status.json")))["reason"]
    assert len([c for c in cl.calls if c[1] == "submit_once"]) == 1


def test_submit_error_uses_a_new_dsconf():
    wd = os.path.join(TMP, "w9")
    jobs = make_jobs(wd, n=1)

    class Flaky(FakeClient):
        def _submit(self, a):
            if not hasattr(self, "tried"):
                self.tried = True
                raise gridmcp.GridError("submit_once refused: token")
            return super()._submit(a)
    cl = Flaky(TMP, states=("done",))
    res = runner_for(wd, cl).submit(jobs)
    assert res[0].ok
    subs = [c[2]["dsconf"] for c in cl.calls if c[1] == "submit_once"]
    assert len(subs) == 2 and subs[0] != subs[1]


def test_other_kinds_need_a_local_runner():
    wd = os.path.join(TMP, "w10")
    t = Job("timing", "cfg", "bkg", "t00", os.path.join(wd, "t"), "x", {"job.fcl": "a"}, ["f"])
    try:
        runner_for(wd, FakeClient(TMP)).submit([t])
    except gridmcp.GridError as e:
        assert "timing" in str(e)
    else:
        raise AssertionError

    class Local:
        def submit(self, js):
            return ["local-result" for _ in js]
    g = runner_for(wd, FakeClient(TMP))
    g.local = Local()
    assert g.submit([t]) == ["local-result"]


def test_dry_run_submits_nothing():
    wd = os.path.join(TMP, "w11")
    cl = FakeClient(TMP)
    g = runner_for(wd, cl)
    g.dry_run = True
    res = g.submit(make_jobs(wd, n=2))
    assert not any(r.ok for r in res) and cl.calls == []


def test_files_per_job_splits_background():
    from trkcondtuning import inputs
    from trkcondtuning.study import Sample
    orig = inputs.sample_files
    inputs.sample_files = lambda s, wd=None: [f"/p/f{i}.art" for i in range(10)]
    try:
        s = Sample("bkg", "x.txt", "background", ngroups=2)
        assert [len(g) for _, g, _ in jobsmod._split(s, "/w")] == [5, 5]
        assert [len(g) for _, g, _ in jobsmod._split(s, "/w", 3)] == [3, 3, 3, 1]
        assert len(jobsmod._split(s, "/w", 3)) == 4
    finally:
        inputs.sample_files = orig
    assert gr.GridRunner("/w", config=gr.GridConfig(files_per_job=3), user="u").bkg_files_per_job == 3


def test_no_env_is_a_clear_error():
    # the CLI keeps the muse environment on the runner (job.env None): with neither, a GridError
    j = make_jobs(os.path.join(TMP, "wenv"), n=1)[0]
    j.env = None
    for f in (lambda: gr.fhicl_dump(j, None), lambda: gr.make_tarball(TMP, j, None)):
        try:
            f()
        except gridmcp.GridError:
            continue
        raise AssertionError("expected GridError")


def test_config_from_env():
    c = gr.GridConfig.from_env({"TCT_GRID_SLOW_FACTOR": "6", "TCT_GRID_FILES_PER_JOB": "2", "TCT_GRID_STALL_H": "10"})
    assert c.slow_factor == 6.0 and c.files_per_job == 2 and c.stall_s == 36000.0 and c.max_attempts == 3
    assert c.prodtools_dir is None
    assert gr.GridConfig.from_env({"TCT_GRID_PRODTOOLS_DIR": "/p/pt"}).prodtools_dir == "/p/pt"
    try:
        gr.GridConfig(slow_factor=0.5)
    except ValueError:
        return
    raise AssertionError


def test_kit_backend_param():
    from trkcondtuning import kit_server as ks
    assert ks.backend_of(None) in ks.BACKENDS and ks.backend_of("grid") == "grid"
    try:
        ks.backend_of("cloud")
    except ValueError:
        return
    raise AssertionError


def test_no_personal_paths():
    for f in ("gridmcp.py", "gridentry.py", "gridrunner.py"):
        text = open(os.path.join(os.path.dirname(HERE), "trkcondtuning", f)).read()
        assert "/exp/mu2e/app/users/" not in text, f


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
