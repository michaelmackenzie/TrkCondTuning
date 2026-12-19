"""
Multi-helix finder (MPR path) update, 2026-12: B. Echenard's RobustMultiHelixFinder rewrite
(Mu2e/Offline#2242: multiple helices in sliding time windows, TimeAndPhiClusterFinder retired) and the
matching trigger producer configuration (Mu2e/mu2e-trig-config#213), compared with Mu2e main.

Code: two muse work areas (Config.musework), same input events, so all comparisons are paired.
  main_area  backing -> museCIBuild/main/565b1f37_a92235be_09f14b58 (Offline 565b1f37c, Production
             a92235be, mu2e-trig-config 09f14b584: the merge base of both PRs), nothing local
  pr_area    same backing + local Offline @ PR 2242 head (3190b29db, 3 commits on 565b1f37c) and
             mu2e-trig-config @ PR 213 head (3303a8a, 1 commit on 09f14b584), built locally
  Both under /scratch/mu2e/users/$USER/mpr_rmhf.

Besides the RMHF module, PR 2242 changes the shared TrkPatRec.TimeClusterFinder defaults
(CaloClusterMinE 50 -> 10, Tmax 1e5 -> 2000 ns). TrigTimeClusterFinder inherits them, and the mpr path
still runs TrigTimeClusterFinder + MprTrkDe80m70pD0200TCFilter (minNStrawHits 15) in front of RMHF,
which no longer reads time clusters: the TC is only a gate. Two PR-build variants separate the effects:
  pr_oldtc  TrigTimeClusterFinder with the old defaults (CaloClusterMinE 50, Tmax 1e5): RMHF change alone
  pr_notc   mpr path without TrigTimeClusterFinder / TC filter (RMHF time windows only)
apr / cpr paths are not touched by either PR: their bits must be identical between nominal and pr
(a check of the pairing).

Condition: Run 1A defaults (Sim_best v2_0), retrigger mode (inputs MDC2025be_best_v2_0).
Trigger + timing jobs (2026-12-17); Offline reco + stage jobs for nominal and pr on the signal samples added
2026-12-19 (EventNtuple d429508 + ArtAnalysis 5523b7b cloned and built in both work areas). No exploration.
Configuration scan of the mpr path: studies/mpr_scan_2026_12.py.
"""
from __future__ import annotations

import os

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Sample,
                                 Setting, Study)

AREA = "/scratch/mu2e/users/$USER/mpr_rmhf"
MAIN_AREA = AREA + "/main_area"
PR_AREA = AREA + "/pr_area"

# ----------------------------------------------------------------- paths
MPR, APR, CPR = "mpr_TrkDe_80m70p_D0200", "apr_TrkDe_80m70p_D0200", "cpr_TrkDe_80m70p_D0200"
PATHS = [MPR, APR, CPR]
TRIGGER_PATHS = list(PATHS)          # timing too: per-module CPU separates the MPR modules
OBJECTIVE = [MPR, f"{CPR}|{MPR}"]
REPORT = PATHS + [f"{CPR}|{MPR}", f"{CPR}|{APR}", f"{APR}|{MPR}"]
COSMIC = list(REPORT)
RATE = list(REPORT)

# ----------------------------------------------------------------- condition / configurations
run1a = Condition(
    "run1a", "Sim_best", "v2_0", redigitize=False,
    description="Run 1A defaults (Sim_best v2_0, Offline default gain/noise/response, run1a trigger tuning) "
                "= the conditions of the MDC2025be_best_v2_0 inputs; retrigger mode")
nominal = Config("nominal", run1a, musework=MAIN_AREA)

old_tc = Setting("old_tc_defaults", scope="trigger", text="""\
physics.producers.TrigTimeClusterFinder.CaloClusterMinE : 50.0
physics.producers.TrigTimeClusterFinder.Tmax : 100000.0
""", description="TrigTimeClusterFinder with the pre-PR TimeClusterFinder defaults (CaloClusterMinE 50, Tmax 1e5)")

no_tc = Setting("mpr_no_tc", scope="trigger", text=f"""\
physics.{MPR} : [ @sequence::TrigRecoSequences.cfoDataGen,
    MprTrkDe80m70pD0200PS, @sequence::TrigRecoSequences.calReco,
    @sequence::TrigRecoSequences.trkPrepareHits,
    TrigRobustMultiHelixFinder,
    TrigMprHelixMergerDe, MprTrkDe80m70pD0200HSFilter, @sequence::TrigRecoSequences.mprKSFDeSequence,
    MprTrkDe80m70pD0200KSFilter, MprTrkDe80m70pD0200TriggerInfoMerger ]
""", description="mpr path without TrigTimeClusterFinder / TC filter (RMHF time windows only)")

old_tc_reco = Setting("old_tc_defaults_reco", scope="reco", text="".join(f"""\
physics.producers.TimeClusterFinder{x}.CaloClusterMinE : 50.0
physics.producers.TimeClusterFinder{x}.Tmax : 100000.0
""" for x in ("De", "Ue", "Dmu", "Umu")), description="Offline reco TimeClusterFinder{De,Ue,Dmu,Umu} with the pre-PR "
    "TimeClusterFinder defaults (CaloClusterMinE 50, Tmax 1e5): is the PR's Offline efficiency loss from them?")

pr = Config("pr", run1a, musework=PR_AREA)
REFERENCES = [
    pr.with_settings(old_tc, name="pr_oldtc"),
    pr.with_settings(no_tc, name="pr_notc"),
    pr.with_settings(old_tc_reco, name="pr_oldtc_reco"),   # 2026-12-19: Offline only (trig = pr)
]

# ----------------------------------------------------------------- samples (Run 1A, MDC2025be_best_v2_0)
P_BINS = tuple(float(x) for x in range(70, 125, 5))
NSH_BINS = (0, 10, 13, 16, 20, 25, 30, 40, 60, 1000)
FLAT_BINS = (("p", P_BINS), ("nsh", NSH_BINS))
FLAT_BINS2D = (("p", P_BINS, "nsh", NSH_BINS),)
SAMPLES = [
    Sample("CeM", "samples/CeM_MDC2025be_v2_0_1BB.txt", role="signal", nfiles=5, nevents=2000,
           pdg=11, pmin=75., description="CeMLeadingLogMix1BB MDC2025be_best_v2_0"),
    Sample("CeP", "samples/CeP_MDC2025be_v2_0_1BB.txt", role="signal", nfiles=5, nevents=2000,
           pdg=-11, pmin=70., description="CePLeadingLogMix1BB MDC2025be_best_v2_0"),
    # files 35-39 of the HelixML v2_0 lists (held out of the HelixML training, so ML comparisons stay clean)
    Sample("FlatEm", "samples/FlateMinus_MDC2025be_v2_0_1BB_test.txt", role="signal", nfiles=5, nevents=2000,
           pdg=11, pmin=70., bins=FLAT_BINS, bins2d=FLAT_BINS2D, description="FlateMinusMix1BB MDC2025be_best_v2_0, files 35-39"),
    Sample("FlatEp", "samples/FlatePlus_MDC2025be_v2_0_1BB_test.txt", role="signal", nfiles=5, nevents=2000,
           pdg=-11, pmin=70., bins=FLAT_BINS, bins2d=FLAT_BINS2D, description="FlatePlusMix1BB MDC2025be_best_v2_0, files 35-39"),
    Sample("NoPrimary", "samples/NoPrimary_MDC2025be_v2_0_1BB.txt", role="background", nfiles=100,
           ngroups=10, duty_factor=0.323, description="NoPrimaryMix1BB MDC2025be_best_v2_0; the first 100 files"),
    Sample("Cosmic", "samples/Cosmic_MDC2025be_v2_0_1BB.txt", role="cosmic", nfiles=4, pmin=75.,
           description="CosmicSignalMix1BB MDC2025be_best_v2_0; the first 4 files"),
]

STUDY = Study(
    name="mpr_rmhf_2026_12",
    description="Run 1A: RobustMultiHelixFinder rewrite (Offline#2242 + trig-config#213) on mpr_TrkDe_80m70p_D0200 vs main",
    nominal=nominal,
    baseline=pr,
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
