"""
Step 2-far of the HelixML NEXT STEPS (2026-12-07): far-fragment recovery of the ML-only no-seed tracks (HelixML studies/farfrag/NOTES.md).
HelixMLFinder.growPass: after the fragment merge every candidate and every fragment of >= 3 hits is fitted, consistent hits are attached.
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/far_build (backed by omar_ml_build), HelixML branch step2-far.
  base       (baseline) trigMLPaths_s2loss.fcl (s2_loss, clusterThresh 10, mergeMinUsedFrac 0.7)
  grow       + growPass (helixml_grow.fcl): grow all candidates and leftover fragments (new candidates >= 8 hits, chi2 <= 3)
  grow_fin   + growPass on the baseline candidates only (no new candidates; NoPrimary candidate count unchanged)
Judge by the apr_* (ML-wired) paths alone; the OR with cpr_* is the usual objective, ML-only seed efficiency is in studies/farfrag.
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
    f = "trigMLPaths_s2loss.fcl" if tag == "base" else f"trigMLPaths_s2loss_{tag}.fcl"
    return nominal.with_settings(include(tag, f"HelixML/fcl/{f}", group="apr_paths", description=desc), name=tag)


baseline = _inc("base", "baseline: s2_loss + clusterThresh 10 + mergeMinUsedFrac 0.7")
REFERENCES = [_inc("grow", "growPass: grow candidates + leftover fragments"), _inc("grow_fin", "growPass on the baseline candidates only")]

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
    name="far_grow_2026_12",
    description="Run 1A: far-fragment second pass (growPass) on the 75m70p trigger paths",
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
