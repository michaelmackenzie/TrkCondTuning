"""
Step 1 of the HelixML study: seed existence for short signal tracks. ML finder run on merged tracker (TZ) + calorimeter
time-peak clusters (MergeTCForML, HelixML branch s1-seed-existence), compared with ml_L2K_refit10 (baseline). Same samples
and conditions as helixml_75m70p_2026_12 (whose nominal / ml_L2K / joint_hf results are compared per event).
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/s1_build (backed by omar_ml_build).
  s1_mtc      refit10 L2K chain on merged clusters (also the time-cluster filter sees them)
  s1_mtc_e35  + finder edgeThreshold 0.35, minHits 5
  s1_mtc_e20  + finder edgeThreshold 0.20, minHits 5
"""
from __future__ import annotations

import os
import sys

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Setting, Study)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helixml_75m70p_2026_12 import SAMPLES as _S  # noqa: E402  (same samples)

PATHS = ["cpr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200", "apr_TrkDe_75m70p", "apr_TrkDe_75m70p_D0200"]
OBJECTIVE = ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200|apr_TrkDe_75m70p_D0200"]
REPORT = PATHS + OBJECTIVE + ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p_D0200"]
COSMIC = list(PATHS) + OBJECTIVE

run1a = Condition("run1a", "Sim_best", "v2_0", redigitize=False,
                  description="Run 1A defaults (Sim_best v2_0) = conditions of the MDC2025be_best_v2_0 inputs; retrigger mode")
nominal = Config("nominal", run1a)


def include(name, path, **kw):
    return Setting(name, text=f'#include "{path}"\n', scope="trigger", **kw)


baseline = nominal.with_settings(include("ml_L2K_refit10", "HelixML/fcl/trigMLPaths_refit10.fcl", group="apr_paths",
                                         description="ML L2K, targetRefitChi2 10"), name="ml_L2K_refit10")
REFERENCES = [
    nominal.with_settings(include("s1_mtc", "HelixML/fcl/trigMLPaths_s1.fcl", group="apr_paths",
                                  description="ML refit10 on merged TZ + calo-peak clusters"), name="s1_mtc"),
    nominal.with_settings(include("s1_mtc_e35", "HelixML/fcl/trigMLPaths_s1_e35.fcl", group="apr_paths",
                                  description="s1_mtc + edge 0.35, minHits 5"), name="s1_mtc_e35"),
    nominal.with_settings(include("s1_mtc_e20", "HelixML/fcl/trigMLPaths_s1_e20.fcl", group="apr_paths",
                                  description="s1_mtc + edge 0.20, minHits 5"), name="s1_mtc_e20"),
]

STUDY = Study(
    name="s1_seed_existence",
    description="Run 1A: ML helix finder on merged tracker + calo time clusters, 75m70p APR paths",
    nominal=nominal, baseline=baseline, references=REFERENCES, samples=_S,
    trigger_paths=list(PATHS), objective_paths=OBJECTIVE, rate_paths=list(PATHS), report_paths=REPORT, cosmic_paths=COSMIC,
    trigger_candidates=[], reco_candidates=[], offline=OfflineSelection(),
    explore=ExploreSettings(rate_mode="tradeoff", rate_cost_hz=2000.), timing_events=16000,
)
