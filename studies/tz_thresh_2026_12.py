"""
TZ cluster threshold at trigger level (2026-12), on top of the HelixML baseline s2_loss (ML L2K + targetRefitChi2 10 +
targetRefitMaxLoss 100), 75m70p paths, same samples/condition as s2_short_seed_fit_2026_12.
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/tz_thresh_build (backed by omar_ml_build), HelixML branch tz-thresh-trigger.
  s2_loss      (baseline) trigMLPaths_s2loss.fcl
  tz_ml10      s2_loss, ML finder on its own TrigTZClusterFinderML instance clusterThresh 10 (TC filter keeps the shared TZ, 15)
  tz12         s2_loss, shared TrigTZClusterFinder clusterThresh 12
  tz10         s2_loss, shared TrigTZClusterFinder clusterThresh 10
  nom_tz10     nominal APR (no ML), shared clusterThresh 10
  tz_c1        s2_loss, shared TZ clusterThresh 15, recoverWindow 50, chunkFitThresh 6 (C1 of tz_param_scan)
  nom_c1       nominal APR (no ML), shared TZ C1
  tz_ml10_c1   config tz_ml10 + recoverWindow 50, chunkFitThresh 6 on the ML-only instance
References from earlier runs (nominal, ml_L2K_refit10, joint_hf; s2_loss in s2_short_seed_fit_2026_12) are read by the
analysis script, see HelixML/studies/tz_thresh_trigger/paired_tz.py.
"""
from __future__ import annotations

import os
import sys

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Param, Sample, Setting,
                                 SettingTemplate, Study)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2_short_seed_fit_2026_12 import SAMPLES as _S  # noqa: E402  (same samples)

PATHS = ["cpr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200", "apr_TrkDe_75m70p", "apr_TrkDe_75m70p_D0200"]
OBJECTIVE = ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200|apr_TrkDe_75m70p_D0200"]
REPORT = PATHS + OBJECTIVE + ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p_D0200"]
COSMIC = list(PATHS) + OBJECTIVE

run1a = Condition("run1a", "Sim_best", "v2_0", redigitize=False,
                  description="Run 1A defaults (Sim_best v2_0) = conditions of the MDC2025be_best_v2_0 inputs; retrigger mode")
nominal = Config("nominal", run1a)


def include(name, path, **kw):
    return Setting(name, text=f'#include "{path}"\n', scope="trigger", group="apr_paths", **kw)


def cfg(name, fcl, desc):
    return nominal.with_settings(include(name, f"HelixML/fcl/{fcl}", description=desc), name=name)


baseline = cfg("s2_loss", "trigMLPaths_s2loss.fcl", "ML L2K, refit chi2 10, targetRefitMaxLoss 100")
REFERENCES = [
    cfg("tz_ml10", "trigMLPaths_tzml10.fcl", "s2_loss, ML-only TZ instance clusterThresh 10"),
    cfg("tz12", "trigMLPaths_tz12.fcl", "s2_loss, shared TZ clusterThresh 12"),
    cfg("tz10", "trigMLPaths_tz10.fcl", "s2_loss, shared TZ clusterThresh 10"),
    cfg("nom_tz10", "trigAprTZ10.fcl", "nominal APR, shared TZ clusterThresh 10"),
    cfg("tz_c1", "trigMLPaths_tzC1.fcl", "s2_loss, shared TZ C1 (recoverWindow 50, chunkFitThresh 6)"),
    cfg("tz_ml10_c1", "trigMLPaths_tzml10C1.fcl", "s2_loss, ML-only TZ instance clusterThresh 10 + recoverWindow 50, chunkFitThresh 6"),
    cfg("nom_c1", "trigAprTZC1.fcl", "nominal APR, shared TZ C1"),
]

# Parametric setting for `tct eval-point` / the tct-kit (Mu2eBO) server: the three TrigTZClusterFinder parameters of
# the shared instance, applied after the baseline's s2_loss include (so it needs no group). Nominal = the defaults.
# The bounds are placeholders for a search box, not validated limits.
TZ_THRESH = SettingTemplate(
    "tz_thresh",
    text=("physics.producers.TrigTZClusterFinder.clusterThresh : {cluster_thresh}\n"
          "physics.producers.TrigTZClusterFinder.recoverWindow : {recover_window}\n"
          "physics.producers.TrigTZClusterFinder.chunkFitThresh : {chunk_fit_thresh}\n"),
    params=(Param("cluster_thresh", "int", 5, 30, nominal=15), Param("recover_window", "real", 10., 100., nominal=30.),
            Param("chunk_fit_thresh", "int", 2, 16, nominal=8)),
    scope="trigger", description="shared TrigTZClusterFinder clusterThresh / recoverWindow / chunkFitThresh")

# Holdout samples (sample_set "holdout" of `tct eval-point` / the tct-kit): files disjoint from the tune samples,
# to re-check a configuration chosen on the tune samples. Signal: files 6-12 of the same lists; background: names
# 101-200 of the NoPrimary dataset (the tune samples use 1-100).
HOLDOUT = [
    Sample("CeM_ho", "samples/CeM_MDC2025be_v2_0_1BB_holdout.txt", role="signal", nfiles=7, nevents=2000,
           pdg=11, pmin=75., description="CeMLeadingLogMix1BB MDC2025be_best_v2_0, holdout files 6-12"),
    Sample("CeP_ho", "samples/CeP_MDC2025be_v2_0_1BB_holdout.txt", role="signal", nfiles=7, nevents=2000,
           pdg=-11, pmin=70., description="CePLeadingLogMix1BB MDC2025be_best_v2_0, holdout files 6-12"),
    Sample("NoPrimary_ho", "samples/NoPrimary_MDC2025be_v2_0_1BB_holdout.txt", role="background", nfiles=100,
           ngroups=10, duty_factor=0.323, description="NoPrimaryMix1BB MDC2025be_best_v2_0, holdout names 101-200"),
]

STUDY = Study(
    name="tz_thresh_2026_12",
    description="Run 1A: TrigTZClusterFinder clusterThresh at trigger level on top of s2_loss, 75m70p paths",
    nominal=nominal, baseline=baseline, references=REFERENCES, samples=_S,
    trigger_paths=list(PATHS), objective_paths=OBJECTIVE, rate_paths=list(PATHS), report_paths=REPORT, cosmic_paths=COSMIC,
    trigger_candidates=[], reco_candidates=[], offline=OfflineSelection(),
    explore=ExploreSettings(rate_mode="tradeoff", rate_cost_hz=2000.), timing_events=16000,
    templates=[TZ_THRESH], holdout_samples=HOLDOUT,
)
