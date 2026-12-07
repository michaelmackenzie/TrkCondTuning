"""
Step 2 of the HelixML NEXT STEPS (2026-12-07): combined trigger-level point on the baseline (s2_loss + clusterThresh 10 +
mergeMinUsedFrac 0.7 = HelixML/fcl/trigMLPaths_s2loss.fcl). Same samples/condition/paths as merge_accept_override_2026_12.
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/combo_build (backed by omar_ml_build), HelixML branch step1-combo
(main + s1-seed-existence + s3-calo-helix-filter, for MergeTCForML and CaloHelixFilter).
  base       baseline
  calo       + CaloHelixFilter (s3 level c, d 10000 mm, dt 15 ns)
  c1         + TZ C1 (recoverWindow 50, chunkFitThresh 6)
  s1e20      + merged TZ/calo-peak clusters, edge 0.20, minHits 5, with MaxLoss 100
  joint_hf   Omar joint seeding, plain HelixFilter (reference)
  joint_shf  joint seeding + StrawHelixFilter on D0200 (reference)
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
    _inc("calo", "cmb_calo.fcl", "baseline + CaloHelixFilter (level c, 10000 mm, 15 ns)"),
    _inc("c1", "cmb_c1.fcl", "baseline + TZ C1 (recoverWindow 50, chunkFitThresh 6)"),
    _inc("s1e20", "cmb_s1e20.fcl", "baseline + merged clusters, edge 0.20, minHits 5"),
    _inc("joint_hf", "trigJointPlainPaths.fcl", "joint seeds, plain HelixFilter"),
    _inc("joint_shf", "trigJointPaths.fcl", "joint seeds + StrawHelixFilter on D0200"),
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
    name="step1_combined_2026_12",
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
