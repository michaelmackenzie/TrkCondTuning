"""fcl generation tests (no mu2e environment needed). Run: python3 tests/test_fclgen.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from trkcondtuning import fclgen
from trkcondtuning.study import Condition, Config, Sample, Setting, Study

TMP = tempfile.mkdtemp(prefix="tct_test_")
table = os.path.join(TMP, "tab.txt")
open(table, "w").write("TABLE TrkStrawStatusLong\n0_0_6, Absent\n")
cfrag = os.path.join(TMP, "cond.fcl")
open(cfrag, "w").write("services.ProditionsService.strawPhysics.gasGain : 5.53e4\n")

nom = Config("nominal", Condition("nominal", "Sim_best", "v1_3"))
red_cond = Condition("red", "Sim_best", "v1_5", text_tables=(table,), fcl=cfrag)
s_late = Setting("late", text="physics.producers.TrigAprHelixFinder.maxSeedLineGap : 600", order=5)
s_early = Setting("early", text="physics.producers.TrigAprHelixFinder.maxSeedLineGap : 300", order=1)
s_reco = Setting("recoonly", text="physics.producers.DeltaFinder.foo : 1", scope="reco")
red = Config("red+late+early", red_cond, (s_late, s_early, s_reco))
paths = ["cpr_TrkDe_75m70p", "apr_TrkDe_75m70p_D0200"]
sig = Sample("cem", "x.txt", "signal", nevents=10)
bkg = Sample("np", "y.txt", "background")
study = Study("t", nom, red, [sig, bkg], paths, ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p_D0200"])


def test_label():
    assert fclgen.filter_label("cpr_TrkDe_75m70p_D0200") == "CprTrkDe75m70pD0200"
    assert fclgen.filter_label("apr_TrkDe_75m70p") == "AprTrkDe75m70p"


def test_self_contained_and_order():
    t = fclgen.trig_fcl(study, red, sig, TMP)
    assert fclgen.check_self_contained(t) == [], fclgen.check_self_contained(t)
    # core -> condition -> settings (order) -> overrides
    i_core = t.index("template redigi_core.fcl")
    i_cond = t.index("condition red")
    i_early = t.index("maxSeedLineGap : 300")
    i_late = t.index("maxSeedLineGap : 600")
    i_over = t.index("job overrides")
    assert i_core < i_cond < i_early < i_late < i_over
    assert "DeltaFinder.foo" not in t          # reco-scope setting not in a trigger job
    assert 'services.DbService.textFile : [ "conditions/red/tab.txt" ]' in t
    assert os.path.exists(os.path.join(TMP, "conditions", "red", "tab.txt"))
    assert "physics.trigger_paths : [ TriggerablePath, cpr_TrkDe_75m70p, apr_TrkDe_75m70p_D0200 ]" in t
    assert "physics.producers.makeSD.UseStatus : true" in t
    assert 'helixSeedTag   : "TrigAprHelixMerger"' in t and 'comboHitTag    : "TrigFlagPH"' in t
    assert "outputs : {}" in t and "AprHelixTruthAna" in t
    assert "DigitizePath" not in t


def test_background_and_modes():
    t = fclgen.trig_fcl(study, nom, bkg, TMP)
    assert 'TriggerNames : [ "DigitizePath" ]' in t
    assert "textFile" not in t
    s = fclgen.trig_fcl(study, nom, sig, TMP, "stage")
    assert "AprHelixTruthAna" not in s
    assert "physics.filters.CprTrkDe75m70pTCFilter.debugLevel : 2" in s
    assert "physics.filters.AprTrkDe75m70pD0200HSFilter.debugLevel : 3" in s
    assert "ArtReport.reportEvery : 1" in s
    m = fclgen.trig_fcl(study, nom, bkg, TMP, "timing")
    assert "timing.db" in m and "TimeTracker" in m


def test_offline_steps():
    r = fclgen.reco_fcl(study, red, TMP)
    assert "DeltaFinder.foo : 1" in r and "maxSeedLineGap" not in r
    assert fclgen.check_self_contained(r) == []
    assert "UseStatus" not in r
    n = fclgen.ntuple_fcl(study, red, TMP)
    assert 'TriggerProcessName : "Redigitize"' in n
    d = fclgen.redigi_fcl(study, red, sig, TMP)
    assert 'outputs.Output.fileName : "dig.art"' in d


def test_condition_textfile_rejected():
    bad = os.path.join(TMP, "bad.fcl")
    open(bad, "w").write('services.DbService.textFile : ["/abs/x.txt"]\n')
    try:
        fclgen.condition_fcl(Condition("b", "Sim_best", "v1", fcl=bad), TMP, True)
    except ValueError:
        return
    raise AssertionError("textFile in a condition fcl must be rejected")


def test_retrigger_mode():
    from trkcondtuning import jobs
    rt = Config("rt", Condition("rt", "Sim_best", "v2_0", redigitize=False, redigi_ok=False))
    st = Study("t2", rt, rt.with_settings(name="rt2"), [sig, bkg], paths, ["cpr_TrkDe_75m70p"])
    t = fclgen.trig_fcl(st, rt, sig, TMP, "trig")
    assert "template retrigger_core.fcl" in t and "process_name: Retrigger" in t
    assert "makeSD.UseStatus" not in t and "makeSD : @local" not in t
    assert 'strawDigiMCTag : "compressDigiMCs"' in t
    assert "TrigRecoSequences.cfoDataGen : [ TriggerableTrigger, Prefetch ]" in t
    r = fclgen.reco_fcl(st, rt, TMP)
    assert '"makeSD"' not in r and '#include "Production/JobConfig/recoMC/OnSpill.fcl"' in r
    n = fclgen.ntuple_fcl(st, rt, TMP)
    assert 'TriggerProcessName : "Retrigger"' in n
    jobs._check_redigi(rt)   # redigi_ok=False must not block retrigger jobs



def test_truth_match():
    import dataclasses
    t = fclgen.trig_fcl(study, nom, sig, TMP)
    assert "TriggerMCMatch" not in t and "physics.AnaPath : [ aprAna ]" in t
    st = dataclasses.replace(study, truth_match=True)
    t = fclgen.trig_fcl(st, nom, sig, TMP)
    assert "physics.AnaPath : [ aprAna, trigMCMatch ]" in t
    assert "module_type        : TriggerMCMatch" in t and 'primaryParticleTag : "compressDigiMCs"' in t
    assert 'strawDigiMCTag     : "makeSD"' in t       # redigitized condition: this job's StrawDigiMCs
    for mode in ("stage", "timing"):
        assert "TriggerMCMatch" not in fclgen.trig_fcl(st, nom, sig if mode == "stage" else bkg, TMP, mode)


def test_reco_base_and_branches():
    base = Setting("jointreco", text="physics.producers.X.y : 1", scope="reco",
                   reco_base="Production/JobConfig/recoMC/OnSpillJointMergedDe.fcl",
                   ntuple_base="EventNtuple/fcl/from_mcs-merged-de.fcl",
                   offline_branches=((11, "minus"), (-11, "plus")))
    c = nom.with_settings(base, name="nomjoint")
    st = Study("t3", nom, c, [sig, bkg], paths, ["cpr_TrkDe_75m70p"])
    r = fclgen.reco_fcl(st, c, TMP)
    assert '#include "Production/JobConfig/recoMC/OnSpillJointMergedDe.fcl"' in r
    assert "recoMC/OnSpill.fcl" not in r and '"makeSD"' in r   # redigi mode keeps the relabelling
    assert not fclgen.check_self_contained(r)
    n = fclgen.ntuple_fcl(st, c, TMP)
    assert '#include "EventNtuple/fcl/from_mcs-merged-de.fcl"' in n and "from_mcs-mixed" not in n
    assert c.offline_branch(11) == "minus" and c.offline_branch(-11) == "plus" and nom.offline_branch(11) == "trk"
    try:
        Setting("b", text="", scope="trigger", reco_base="x.fcl")
    except ValueError:
        pass
    else:
        raise AssertionError("trigger-scope reco_base must be rejected")
    try:
        nom.with_settings(base, Setting("other", text="", scope="reco", reco_base="y.fcl"), name="x")
    except ValueError:
        pass
    else:
        raise AssertionError("two reco_base settings must be rejected")


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
