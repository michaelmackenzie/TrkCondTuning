"""tct-kit server (trkcondtuning.kit_server): the KitStore tool functions with faked jobs (no mu2e,
no mcp needed), then, if `mcp` is importable, a stdio round trip with the MCP client.
Run: python3 tests/test_kit_server.py     (stdio part: pyenv ana 2.8.0, which has mcp 2)"""
import asyncio
import json
import math
import os
import sys
import tempfile
import textwrap
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import test_evalpoint as tev   # fake world (patches explore / evalpoint wrappers)
from trkcondtuning import evalpoint as ep, kit_server as ks

TMP = tempfile.mkdtemp(prefix="tct_test_")
WD = os.path.join(TMP, "wd")
STUDY_FILE = os.path.join(TMP, "kit_study.py")
open(STUDY_FILE, "w").write(textwrap.dedent('''
    from trkcondtuning.study import *
    TEMPLATE = SettingTemplate("tt", text="physics.producers.M.a : {a}\\nphysics.producers.M.b : {b}\\n",
                               params=(Param("a", "int", 1, 20, nominal=5), Param("b", "real", 0., 1., nominal=0.5)))
    cond = Condition("c", "Sim_best", "v2_0", redigitize=False)
    nom = Config("nominal", cond)
    base = nom.with_settings(Setting("base", text="x : 1\\n"), name="base")
    lst = %r
    STUDY = Study("kit_test", nom, base,
                  [Sample("sigA", lst, "signal"), Sample("sigB", lst, "signal", pdg=-11), Sample("bkg", lst, "background", ngroups=4)],
                  ["apr_X", "cpr_X"], ["apr_X|cpr_X"], templates=[TEMPLATE])
''') % os.path.join(TMP, "list.txt"))
open(os.path.join(TMP, "list.txt"), "w").write("/nonexistent/a.art\n")

P = {"tct_study": STUDY_FILE, "tct_workdir": WD, "template": "tt", "kinds": "trig,timing", "sample_set": "tune",
     "bkg_groups": 2, "cores": 2, "a": 7, "b": 0.25}
SLEEP = [sys.executable, "-c", "import time; time.sleep(60)"]
_submit = ep.submit
ep.submit = lambda *a, **k: _submit(*a, **dict(k, cmd=SLEEP))   # no real tct child in the tests


def store():
    return ks.KitStore(os.path.join(TMP, "state"))


def check_reply(kind, r):
    """The shape rules of Mu2eBO core/contract.py parse_*."""
    if kind == "status":
        assert r["state"] in ("working", "completed", "failed", "cancelled") and isinstance(r["message"], str)
        assert isinstance(r["poll_ms"], int) and r["poll_ms"] >= 0
        assert r["progress"] is None or all(isinstance(r["progress"][k], int) for k in ("done", "total", "ok"))
    elif kind == "results":
        assert all(isinstance(k, str) and isinstance(v, float) and math.isfinite(v) for k, v in r["metrics"].items())
        assert isinstance(r["metadata"], dict)
        for f in r["files"]:
            assert f["name"] and f["kind"] and f["uri"].startswith(("file://", "root://"))
    elif kind == "describe":
        assert isinstance(r["accepts_lists"], bool) and all(isinstance(x, str) for x in r["params"] + r["metrics"])


def test_submit_status_results_cancel():
    s = store()
    r = s.submit("c1.tct", P, [], [])
    assert r == {"handle": "c1.tct"}
    st = s.status("c1.tct")
    check_reply("status", st)
    assert st["state"] == "working"
    # idempotent: same name + same params -> same handle, still one point
    assert s.submit("c1.tct", P, [], []) == r
    names = os.listdir(os.path.join(s.root, "names"))
    assert names == ["c1.tct.json"], names
    # different params under an existing name are refused
    try:
        s.submit("c1.tct", dict(P, a=8), [], [])
        raise AssertionError
    except ValueError as e:
        assert "different params" in str(e)
    try:
        s.submit("c9.tct", P, [], [{"name": "x", "uri": "file:///x", "kind": "t"}])
        raise AssertionError
    except ValueError:
        pass
    rec = s._load("c1.tct")
    # the detached process finishes: simulate it by evaluating the same point in process (fake jobs)
    pid = ep.read_state(WD, rec["point"])["pid"]
    ep.cancel(WD, rec["point"])
    assert s.status("c1.tct")["state"] == "cancelled" and s.cancel("c1.tct") == {"state": "cancelled"}
    study = ks.load_quiet(STUDY_FILE)
    res = ep.run_point(study, WD, "tt", {"a": 7, "b": 0.25}, "trig,timing", "tune", 2, tev.runner())
    st = s.status("c1.tct")
    check_reply("status", st)
    assert st["state"] == "completed", st
    out = s.results("c1.tct")
    check_reply("results", out)
    assert out["metrics"] == res["metrics"] and {"eff_or", "eff_or_rel_err", "utility", "utility_rel_err", "rate_or_hz",
                                                  "rate_or_rel_err", "cpu_ratio"} <= set(out["metrics"])
    assert set(out["metrics"]) <= set(ks.METRICS)
    assert out["metadata"]["name"] == "c1.tct" and out["metadata"]["values"] == {"a": "7", "b": "0.25"}
    try:
        s.status("nope")
        raise AssertionError
    except ValueError:
        pass


def test_check_and_describe():
    s = store()
    ok = s.check("n", P, [], [])
    assert ok["ok"] and "fcls render" in ok["message"], ok
    for bad, text in ((dict(P, a=99), "outside"), (dict(P, template="zz"), "unknown template"), (dict(P, sample_set="holdout"), "holdout"),
                      ({k: v for k, v in P.items() if k != "b"}, "missing parameters"), (dict(P, z=1), "unknown parameters"),
                      (dict(P, kinds="foo"), "kinds"), ({k: v for k, v in P.items() if k != "tct_study"}, "tct_study")):
        r = s.check("n", bad, [], [])
        assert not r["ok"] and text in r["message"], (bad, r)
    d = ks.KitStore.describe()
    check_reply("describe", d)
    assert d["accepts_lists"] is False and {"tct_study", "template", "cluster_thresh", "recover_window", "chunk_fit_thresh"} <= set(d["params"])
    assert "utility" in d["metrics"]


def test_stdio_round_trip():
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        import mcp.server.mcpserver  # noqa: F401  (mcp 2)
    except ImportError:
        print("skip test_stdio_round_trip (mcp 2 not importable; use pyenv ana 2.8.0)")
        return
    root = os.path.join(TMP, "state")   # holds the completed point of the first test
    env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "/"), "TCT_KIT_STATE_DIR": root,
           "USER": os.environ.get("USER", "u")}

    async def go():
        params = StdioServerParameters(command=sys.executable, args=[ks.__file__], env=env)
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as sess:
                await sess.initialize()
                tools = {t.name for t in (await sess.list_tools()).tools}
                assert {"submit", "status", "results", "check", "describe", "cancel"} <= tools
                call = lambda n, a: sess.call_tool(n, a)
                d = (await call("describe", {})).structured_content
                check_reply("describe", d)
                st = (await call("status", {"handle": "c1.tct"})).structured_content
                check_reply("status", st)
                assert st["state"] == "completed"
                res = (await call("results", {"handle": "c1.tct"})).structured_content
                check_reply("results", res)
                assert "utility" in res["metrics"]
                ck = (await call("check", {"name": "n", "params": P, "files": [], "inputs": []})).structured_content
                assert ck["ok"], ck
                bad = await call("status", {"handle": "unknown"})
                assert bad.is_error
    asyncio.run(go())


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
