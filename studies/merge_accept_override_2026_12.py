"""
Step 1 of the HelixML NEXT STEPS (2026-12-06): relaxed ML merge acceptance. HelixMLFinder.mergeMinUsedFrac (new optional fcl
override, weights-file value 0.85) and mergeChi2 on the baseline chain (HelixML/fcl/trigMLPaths_s2loss.fcl = s2_loss + shared
clusterThresh 10), same samples/condition/paths as s2_short_seed_fit_2026_12.
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/merge_build (backed by omar_ml_build), HelixML branch merge-accept-override.
  s2_base      (baseline) trigMLPaths_s2loss.fcl
  mf70         + mergeMinUsedFrac 0.7
  mf50         + mergeMinUsedFrac 0.5
  mf50c50      + mergeMinUsedFrac 0.5, mergeChi2 50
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



def _inc(tag, desc):
    f = "trigMLPaths_s2loss.fcl" if tag == "s2_base" else f"trigMLPaths_s2loss_{tag}.fcl"
    return nominal.with_settings(include(tag, f"HelixML/fcl/{f}", group="apr_paths", description=desc), name=tag)


baseline = _inc("s2_base", "baseline: s2_loss + clusterThresh 10")
REFERENCES = [_inc("mf70", "mergeMinUsedFrac 0.7"), _inc("mf50", "mergeMinUsedFrac 0.5"),
              _inc("mf50c50", "mergeMinUsedFrac 0.5 + mergeChi2 50")]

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
    name="merge_accept_override_2026_12",
    description="Run 1A: relaxed ML merge acceptance on the 75m70p trigger paths",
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
