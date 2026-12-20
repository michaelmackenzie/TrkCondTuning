"""
No-d0 path (apr_TrkDe_75m70p, |d0| < 600) rate study on the accepted baseline (HelixML/fcl/trigMLPaths_baseline.fcl): the path adds only
~0.5/0.8 pt (CeM/CeP) over cpr_D0200 OR apr_D0200 for +106 Hz. Variants change the no-d0 path only (D0200 path unchanged):
  nd_strict       stock pre-L2K cuts (HS nStraw 10, hitRatio 0.4, chi2 8, lambda 50; KS nStraw 10)
  nd_d300/nd_d400 d0 window +-300 / +-400 mm
  nd_strict_d400  both
Objective adds the 3-way OR cpr_D0200 | apr_D0200 | apr_noD0. TCT_MUSEWORK = combo_build (HelixML step1-combo).
"""
from __future__ import annotations

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Sample,
                                 Setting, Study)

PATHS = ["cpr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200", "apr_TrkDe_75m70p", "apr_TrkDe_75m70p_D0200"]
TRIGGER_PATHS = list(PATHS)
OBJECTIVE = ["cpr_TrkDe_75m70p|apr_TrkDe_75m70p", "cpr_TrkDe_75m70p_D0200|apr_TrkDe_75m70p_D0200", "cpr_TrkDe_75m70p_D0200|apr_TrkDe_75m70p_D0200|apr_TrkDe_75m70p"]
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


baseline = _inc("base", "trigMLPaths_baseline.fcl", "accepted baseline: s2_loss + ct10 + mf70 + s1 merged clusters e20 + growPass")
REFERENCES = [
    _inc("nd_strict", "nod0_strict.fcl", "no-d0 path with the stock (pre-L2K) cuts"),
    _inc("nd_d300", "nod0_d300.fcl", "no-d0 path d0 window +-300"),
    _inc("nd_d400", "nod0_d400.fcl", "no-d0 path d0 window +-400"),
    _inc("nd_strict_d400", "nod0_strict_d400.fcl", "no-d0 path stock cuts + d0 window +-400"),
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
    name="nod0_rate_2026_12",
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
