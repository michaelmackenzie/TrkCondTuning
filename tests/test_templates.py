"""Parametric settings (SettingTemplate): rendering, canonical values, hash stability, carried
Setting fields, Study registry and unchanged study.json without templates (no mu2e needed).
Run: python3 tests/test_templates.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from trkcondtuning.study import Condition, Config, Param, Sample, Setting, SettingTemplate, Study, load_study

T = SettingTemplate(
    "tz", text="physics.producers.M.a : {a}\nphysics.producers.M.b : {b}\nphysics.producers.M.t : { @table::X c : {a} }\n",
    params=(Param("a", "int", 1, 20, nominal=5), Param("b", "real", 0., 1., nominal=0.5)),
    scope="both", requires=("base",), group="g", order=3, description="tz test",
    reco_base="Production/JobConfig/recoMC/OnSpill.fcl")


def test_render_and_canonical():
    s = T.render({"a": 7, "b": 0.25})
    assert isinstance(s, Setting) and s.scope == "both" and s.requires == ("base",) and s.group == "g" and s.order == 3
    assert s.reco_base and s.name.startswith("tz-") and len(s.name) == len("tz-") + 8
    assert "M.a : 7\n" in s.text and "M.b : 0.25\n" in s.text
    assert "{ @table::X c : 7 }" in s.text   # other braces untouched, placeholder substituted everywhere
    # same values in another spelling: same name and text
    s2 = T.render({"b": 0.25000000000000001, "a": 7.0})
    assert (s2.name, s2.text) == (s.name, s.text)
    assert T.render({"a": 7, "b": 0.26}).name != s.name
    assert T.param("b").format(1) == "1.0" and T.param("b").format(1e-12) == "1e-12" and T.param("b").format(0.1 + 0.2) == "0.3"
    assert "7" in s.render() and "template tz:" in s.render()


def test_validation():
    for bad in ({"a": 7}, {"a": 7, "b": 0.5, "c": 1}, {"a": 7.5, "b": 0.5}, {"a": 0, "b": 0.5}, {"a": 7, "b": 2.0},
                {"a": 7, "b": float("nan")}, {"a": "7", "b": 0.5}, {"a": True, "b": 0.5}):
        try:
            T.render(bad)
        except ValueError:
            continue
        raise AssertionError(f"must fail: {bad}")
    for kw in (dict(params=(Param("a"), Param("a")), text="{a}"), dict(params=(Param("a"),), text="no placeholder"),
               dict(params=(Param("a"),), text="{a}", scope="nope"), dict(params=(Param("a"),), text="{a}", fcl="x.fcl"),
               dict(params=(), text="x")):
        try:
            SettingTemplate("bad", **kw)
        except ValueError:
            continue
        raise AssertionError(f"must fail: {kw}")


def test_config_and_study():
    cond = Condition("c", "Sim_best", "v2_0", redigitize=False)
    nom = Config("nominal", cond)
    base = nom.with_settings(Setting("base", text="x : 1\n"), name="base")
    study = Study("t", nom, base, [Sample("s", "samples/none.txt")], ["apr_X"], ["apr_X"], templates=[T])
    assert study.template("tz") is T
    cfg = study.baseline.with_settings(T.render({"a": 3, "b": 0.5}))
    k1 = cfg.key("trigger")
    assert k1 == study.baseline.with_settings(T.render({"a": 3.0, "b": 0.5})).key("trigger")
    assert k1 != study.baseline.with_settings(T.render({"a": 4, "b": 0.5})).key("trigger")
    assert [s.name for s in cfg.ordered("trigger")][0] == "base" and cfg.ordered("reco")
    try:
        study.template("nope")
        raise AssertionError
    except KeyError:
        pass
    try:   # `requires` is enforced like for hand-written settings
        nom.with_settings(T.render({"a": 3, "b": 0.5}))
        raise AssertionError
    except ValueError:
        pass
    assert "templates" in study.to_json()
    plain = Study("t", nom, base, [Sample("s", "samples/none.txt")], ["apr_X"], ["apr_X"])
    assert "templates" not in plain.to_json() and "holdout_samples" not in plain.to_json()


def test_tz_thresh_study():
    s = load_study("tz_thresh_2026_12")
    t = s.template("tz_thresh")
    nominal = t.render(t.nominal_values())
    for line in ("clusterThresh : 15", "recoverWindow : 30.0", "chunkFitThresh : 8"):
        assert line in nominal.text
    cfg = s.baseline.with_settings(nominal)   # no group clash with the baseline's s2_loss include
    assert cfg.name.startswith("run1a+s2_loss+tz_thresh-")


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
