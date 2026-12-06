"""
Step 3 of the HelixML study: a calo-matched helix filter (CaloHelixFilter, HelixML branch s3-calo-helix-filter) on the
ML chain (ML L2K + targetRefitChi2 10) of the 75m70p APR paths, compared with ml_L2K_refit10 (baseline), the joint seeds
with the plain HelixFilter (joint_hf) and with Omar's StrawHelixFilter (joint). Same samples/conditions as
helixml_75m70p_2026_12. Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/s3_build (backed by omar_ml_build).
Scan fragments: HelixML/fcl/s3_*.fcl (scripts/make_s3_fragments.py).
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



import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helixml_75m70p_2026_12 import SAMPLES as _S  # noqa: E402  (same samples)

TAGS = ["a_d200_t8", "b_d200_t8", "c_d200_t8", "b_d100_t8", "b_d300_t8", "b_d200_t15", "c_d300_t15", "c_d150_t5"]
EXTRA_TAGS = ["nocalo_a", "nocalo_b", "nocalo_c", "c_d400_t30", "c_d1e4_t15", "c_d200_t15", "nocalo_c_ks"]

def s3(tag):
    return nominal.with_settings(include(f"s3_{tag}", f"HelixML/fcl/s3_{tag}.fcl", group="apr_paths",
                                         description=f"ML L2K refit10 + CaloHelixFilter {tag}"), name=f"s3_{tag}")

ml_r10_s = include("ml_L2K_refit10", "HelixML/fcl/trigMLPaths_refit10.fcl", group="apr_paths", description="ML L2K, targetRefitChi2 10")
joint_s = include("joint", "HelixML/fcl/trigJointPaths.fcl", group="apr_paths", description="joint seeds + StrawHelixFilter")
joint_plain_s = include("joint_plain", "HelixML/fcl/trigJointPlainPaths.fcl", group="apr_paths", description="joint seeds + plain HelixFilter")
shf_nc_s = include("joint_shf_nocalo", "HelixML/fcl/s3_joint_shf_nocalo.fcl", group="apr_paths", description="joint + StrawHelixFilter without the calo-support test")
baseline = nominal.with_settings(ml_r10_s, name="ml_L2K_refit10")
REFERENCES = [nominal.with_settings(joint_plain_s, name="joint_hf"), nominal.with_settings(joint_s, name="joint"),
              nominal.with_settings(shf_nc_s, name="joint_shf_nocalo")] + [s3(t) for t in TAGS + EXTRA_TAGS]

STUDY = Study(
    name="s3_calo_helix_filter",
    description="Run 1A: calo-matched helix filter for ML seeds on the 75m70p APR paths",
    nominal=nominal, baseline=baseline, references=REFERENCES, samples=_S,
    trigger_paths=TRIGGER_PATHS, objective_paths=OBJECTIVE, rate_paths=RATE, report_paths=REPORT, cosmic_paths=COSMIC,
    trigger_candidates=[], reco_candidates=[], offline=OfflineSelection(),
    explore=ExploreSettings(rate_mode="tradeoff", rate_cost_hz=2000.), timing_events=16000,
)
