"""
tz_thresh_2026_12 with truth-matched trigger efficiencies (Study.truth_match): the trigger jobs also run
TriggerMCMatch (ArtAnalysis TriggerDiag, branch trigger-mc-match, Mu2e/ArtAnalysis#18), and a signal event
counts for a path only when the object that fired it came from the primary. Background rates are unchanged.
Code: TCT_MUSEWORK = /exp/mu2e/data/users/$USER/trigger_ml/tz_thresh_build, which has the ArtAnalysis
worktree (491fb22 + TriggerDiag) since 2026-12-20.
"""
import dataclasses

from trkcondtuning.study import load_study

_BASE = load_study("tz_thresh_2026_12")
STUDY = dataclasses.replace(
    _BASE, name="tz_thresh_2026_12_mc", truth_match=True,
    description=_BASE.description + "; truth-matched signal efficiencies (TriggerMCMatch)")
