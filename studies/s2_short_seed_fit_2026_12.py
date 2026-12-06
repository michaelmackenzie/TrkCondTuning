"""
Step 2 of the HelixML improvement plan (short-seed helix determination), 2026-12: target-refit variants of the ML
finder on the 75m70p APR paths (same samples, condition and paths as helixml_75m70p_2026_12, whose results are used
as references: nominal, ml_L2K (targetRefitChi2 3), ml_L2K_refit10, joint_hf).
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/s2_build (backed by omar_ml_build), HelixML branch s2-short-seed-fit.
  ml_L2K_refit10   (baseline) the ML chain of HelixML/fcl/trigMLPaths.fcl (refit chi2 10 is now the default in helixml_dp6sw_mix.fcl)
  s2_loss          + targetRefitMaxLoss 100 (accept the target refit even if it drops hits)
  s2_loss_c30      + refit chi2 acceptance 30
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


ml_r10_s = include("ml_L2K_refit10", "HelixML/fcl/trigMLPaths.fcl", group="apr_paths",
                   description="ML L2K, targetRefitChi2 10 (current default)")
s2_loss_s = include("s2_loss", "HelixML/fcl/trigMLPaths_s2loss.fcl", group="apr_paths",
                    description="ML L2K + refit accepted when it drops hits (targetRefitMaxLoss 100)")
s2_loss30_s = include("s2_loss_c30", "HelixML/fcl/trigMLPaths_s2loss30.fcl", group="apr_paths",
                      description="s2_loss + refit chi2 acceptance 30")

ml_L2K = nominal.with_settings(ml_r10_s, name="ml_L2K_refit10")
REFERENCES = [
    nominal.with_settings(s2_loss_s, name="s2_loss"),
    nominal.with_settings(s2_loss30_s, name="s2_loss_c30"),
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
    name="s2_short_seed_fit_2026_12",
    description="Run 1A: short-seed target-refit variants of the ML helix finder on the 75m70p trigger paths",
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
