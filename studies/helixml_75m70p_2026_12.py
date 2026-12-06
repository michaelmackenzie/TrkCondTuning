"""
ML helix finder (HelixML) and Omar Beesley's joint helix seeding in the 75m70p APR trigger paths,
compared with standard APR (Run 1A), 2026-12. Notes: trigger_ml/HelixML PLAN.md; joint seeding
study: studies/run1a_joint_reco_2026_12.py.

Code: one muse work area, TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/omar_ml_build
  Offline / mu2e-trig-config / Production / EventNtuple / ArtAnalysis  as in the joint-reco study
  (Omar's forks, branch run1a-joint-reco, additive changes on Mu2e main of 2026-12-01)
  HelixML  (branch trig-75m70p; fcl/trigMLPaths*.fcl, fcl/trigJoint*.fcl are the fragments below)
Condition: Run 1A defaults (Sim_best v2_0), retrigger mode (inputs MDC2025be_best_v2_0).

Paths: cpr_TrkDe_75m70p[_D0200], apr_TrkDe_75m70p[_D0200]; only the APR ones change.
  nominal      standard APR
  ml_L2K       (baseline column) HelixML finder (mix model, target refit 150) + loosened helix / track
               filters (HS nstraw>=8, hitRatio>=0.2, chi2<=16, |lambda|>=30; KalSeed nstraw>=8)
  ml_run1a     ML finder with the unchanged 75m70p filters
  joint        Omar's joint helix seeds (as conversionPaths.fcl, applied to the 75m70p paths)
  joint_retry  joint seeds + drift-ambiguity retry fit (as conversionDriftRetry.fcl)
All configurations keep the standard path head / TriggerInfoMerger tail. No exploration.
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


ml_L2K_s = include("ml_L2K", "HelixML/fcl/trigMLPaths.fcl", group="apr_paths",
                   description="ML finder + L2K filter cuts on apr_TrkDe_75m70p[_D0200]")
ml_run1a_s = include("ml_run1a", "HelixML/fcl/trigMLPaths_run1aCuts.fcl", group="apr_paths",
                     description="ML finder, unchanged 75m70p filter cuts")
joint_s = include("joint", "HelixML/fcl/trigJointPaths.fcl", group="apr_paths",
                  description="Omar's joint helix seeds on apr_TrkDe_75m70p[_D0200]")
retry_s = include("joint_retry", "HelixML/fcl/trigJointRetryPaths.fcl", group="apr_paths",
                  description="joint seeds + drift-ambiguity retry fit")

# follow-up (2026-12-05): separate the seeds from the calo-matched StrawHelixFilter, and an equal-rate ML point
ml_nohr_s = include("ml_L2K_nohr", "HelixML/fcl/trigMLPaths_D0200noHR.fcl", group="apr_paths",
                    description="ML L2K, D0200 helix filter without the hit-ratio cut")
joint_plain_s = include("joint_plain", "HelixML/fcl/trigJointPlainPaths.fcl", group="apr_paths",
                        description="joint seeds with the plain HelixFilter")
ml_L5K_s = include("ml_L5K_d0200", "HelixML/fcl/trigMLPaths_D0200L5K.fcl", group="apr_paths",
                   description="ML, no-d0 path L2K, D0200 path loosened to L5K")
ml_L5Knohr_s = include("ml_L5K_d0200_nohr", "HelixML/fcl/trigMLPaths_D0200L5Knohr.fcl", group="apr_paths",
                       description="ML, D0200 path L5K without the hit-ratio cut")
ml_e35_s = include("ml_L2K_edge35", "HelixML/fcl/trigMLPaths_edge35.fcl", group="apr_paths",
                   description="ML L2K with finder edge threshold 0.35, minHits 5")
ml_r10_s = include("ml_L2K_refit10", "HelixML/fcl/trigMLPaths_refit10.fcl", group="apr_paths",
                   description="ML L2K with targetRefitChi2 10 (default 3)")

ml_L2K = nominal.with_settings(ml_L2K_s, name="ml_L2K")
REFERENCES = [
    nominal.with_settings(ml_run1a_s, name="ml_run1a"),
    nominal.with_settings(joint_s, name="joint"),
    nominal.with_settings(retry_s, name="joint_retry"),
    # seeds x filter (StrawHelixFilter on ML / APR seeds rejects every seed: it needs single-straw seed hits)
    nominal.with_settings(ml_nohr_s, name="ml_L2K_nohr"),
    nominal.with_settings(joint_plain_s, name="joint_hf"),
    # equal-rate
    nominal.with_settings(ml_L5K_s, name="ml_L5K_d0200"),
    nominal.with_settings(ml_L5Knohr_s, name="ml_L5K_d0200_nohr"),
    nominal.with_settings(ml_e35_s, name="ml_L2K_edge35"),
    nominal.with_settings(ml_r10_s, name="ml_L2K_refit10"),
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
    name="helixml_75m70p_2026_12",
    description="Run 1A: ML helix finder vs standard APR vs joint helix seeding on the 75m70p trigger paths",
    nominal=nominal,
    baseline=ml_L2K,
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
