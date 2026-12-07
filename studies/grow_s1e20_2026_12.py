"""
HelixML NEXT STEPS (2026-12-07): growPass (far-fragment second pass) combined with the s1 merged clusters (edge 0.20, minHits 5) on
the baseline s2_loss + clusterThresh 10 + mergeMinUsedFrac 0.7. ML-wired apr_* paths alone are the figure of merit (ML replaces APR).
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/combo_build, HelixML branch step1-combo (main incl. step2-far + s1 + s3).
  base, s1e20, grow, grow_s1e20, grow_fin_s1e20
"""
from __future__ import annotations

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Sample,
                                 Setting, Study)

PATHS = ["cpr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200", "apr_TrkDe_75m70p", "apr_TrkDe_75m70p_D0200"]
TRIGGER_PATHS = list(PATHS)
OBJECTIVE = ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200|apr_TrkDe_75m70p_D0200"]
REPORT = PATHS + OBJECTIVE + ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p_D0200"]
COSMIC = list(PATHS) + OBJECTIVE
RATE = list(PATHS)

run1a = Condition(
    "run1a", "Sim_best", "v2_0", redigitize=False,
    description="Run 1A defaults (Sim_best v2_0, Offline default gain/noise/response, run1a trigger tuning) "
                "= the conditions of the MDC2025be_best_v2_0 inputs; retrigger mode")
nominal = Config("nominal", run1a)


def include(name, path, **kw):
    return Setting(name, text=f'#include "{path}"\n', scope="trigger", **kw)



def _inc(tag, f, desc):
    return nominal.with_settings(include(tag, f"HelixML/fcl/{f}", group="apr_paths", description=desc), name=tag)


baseline = _inc("base", "trigMLPaths_s2loss.fcl", "baseline: s2_loss + clusterThresh 10 + mergeMinUsedFrac 0.7")
REFERENCES = [
    _inc("s1e20", "cmb_s1e20.fcl", "baseline + merged clusters, edge 0.20, minHits 5"),
    _inc("grow", "trigMLPaths_s2loss_grow.fcl", "baseline + growPass"),
    _inc("grow_s1e20", "cmb_grow_s1e20.fcl", "baseline + merged clusters e20 + growPass"),
    _inc("grow_fin_s1e20", "cmb_grow_fin_s1e20.fcl", "baseline + merged clusters e20 + growPass on baseline candidates only"),
]

SAMPLES = [
    Sample("CeM", "samples/CeM_MDC2025be_v2_0_1BB.txt", role="signal", nfiles=5, nevents=2000,
           pdg=11, pmin=75., description="CeMLeadingLogMix1BB MDC2025be_best_v2_0"),
    Sample("CeP", "samples/CeP_MDC2025be_v2_0_1BB.txt", role="signal", nfiles=5, nevents=2000,
           pdg=-11, pmin=70., description="CePLeadingLogMix1BB MDC2025be_best_v2_0"),
    Sample("NoPrimary", "samples/NoPrimary_MDC2025be_v2_0_1BB.txt", role="background", nfiles=100,
           ngroups=10, duty_factor=0.323, description="NoPrimaryMix1BB MDC2025be_best_v2_0; the first 100 files"),
    Sample("Cosmic", "samples/Cosmic_MDC2025be_v2_0_1BB.txt", role="cosmic", nfiles=4, pmin=75.,
           description="CosmicSignalMix1BB MDC2025be_best_v2_0; the first 4 files"),
]

STUDY = Study(
    name="grow_s1e20_2026_12",
    description="Run 1A: combined add-ons on the baseline ML chain, 75m70p trigger paths",
    nominal=nominal,
    baseline=baseline,
    references=REFERENCES,
    samples=SAMPLES,
    trigger_paths=TRIGGER_PATHS,
    objective_paths=OBJECTIVE,
    rate_paths=RATE,
    report_paths=REPORT,
    cosmic_paths=COSMIC,
    trigger_candidates=[],
    reco_candidates=[],
    offline=OfflineSelection(),
    explore=ExploreSettings(rate_mode="tradeoff", rate_cost_hz=2000.),
    timing_events=16000,
)
