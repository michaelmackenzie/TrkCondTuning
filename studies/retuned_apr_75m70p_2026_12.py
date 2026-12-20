"""
Re-tuned (reduced-tracker v02) stock APR on the 75m70p trigger paths, Run 1A inputs, 2026-12.
Baseline for the HelixML comparison (stock AgnosticHelixFinder, NOT the ML finder).

Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/omar_ml_build (same build as helixml_75m70p_2026_12;
the Offline there has the AgnosticHelixFinder options of the re-tuning).
  nominal       stock Run 1A trigger (as helixml_75m70p_2026_12 nominal)
  retuned_apr   the APR part of the reduced_tracker_2026_v02 proposal: nsh10_apr, apr_phiz2,
                apr_finder_minima, apr_cand3a20, apr_tgtrep100 (CPR unchanged)
  retuned_all   the full trigger part of that proposal (adds nsh10_cpr, cpr_finder_minhits7)
Trigger only (the reco settings calib_v02 / offline_helix_loose of the proposal are not used).
"""
from __future__ import annotations

import importlib.util
import os

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Sample, Study)

_here = os.path.dirname(os.path.abspath(__file__))


def _load(fn, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, fn))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_h = _load("helixml_75m70p_2026_12.py", "tct_helixml_75m70p")
_v02 = _load("reduced_tracker_2026_v02.py", "tct_v02")

nominal = _h.nominal
APR_SET = ["nsh10_apr", "apr_phiz2", "apr_finder_minima", "apr_cand3a20", "apr_tgtrep100"]
ALL_SET = ["nsh10_cpr", "cpr_finder_minhits7"] + APR_SET
retuned_apr = nominal.with_settings(*[_v02.STUDY.candidate(n) for n in APR_SET], name="retuned_apr")
retuned_all = nominal.with_settings(*[_v02.STUDY.candidate(n) for n in ALL_SET], name="retuned_all")

STUDY = Study(
    name="retuned_apr_75m70p_2026_12",
    description="Run 1A: re-tuned stock APR (v02 proposal) on the 75m70p trigger paths",
    nominal=nominal,
    baseline=retuned_apr,
    references=[retuned_all],
    samples=_h.SAMPLES,
    trigger_paths=_h.TRIGGER_PATHS,
    objective_paths=_h.OBJECTIVE,
    rate_paths=_h.RATE,
    report_paths=_h.REPORT,
    cosmic_paths=_h.COSMIC,
    trigger_candidates=[],
    reco_candidates=[],
    offline=OfflineSelection(),
    explore=ExploreSettings(rate_mode="tradeoff", rate_cost_hz=2000.),
    timing_events=16000,
)
