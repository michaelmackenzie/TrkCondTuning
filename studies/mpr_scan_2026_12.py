"""
MPR path (mpr_TrkDe_80m70p_D0200) configuration scan on the RobustMultiHelixFinder rewrite
(Mu2e/Offline#2242 + Mu2e/mu2e-trig-config#213), to map its efficiency / background rate / CPU space and
compare it with apr_TrkDe_80m70p_D0200 on equal terms. Follows studies/mpr_rmhf_2026_12.py (same PR build,
same signal samples); notes: main/trigger/mpr_rmhf.

Why: in the PR configuration the mpr path is not tuned like apr for Run 1A.
  - hit minima: mpr TC / helix (HS) / KalSeed (KS) filters hard-code minNStrawHits 15; apr uses
    TrigTrkConfig.Apr.*MinNStrawHits = 10 (core/conditions/run1a.fcl). mpr loses mostly at nsh < 25.
  - helix selection: mpr HS is looser than apr (e- side minMomentum 70 vs 80, e+ side 60 vs 70,
    |lambda| 100-330 vs 140-300 on the negative-helicity side); KS cuts are the same apart from
    hits and maxMomentum (500 vs 2000).
  - the TC gate (TrigTimeClusterFinder + TC filter) is no longer used by RMHF: pr_notc removes it.

Configurations (all on the PR work area):
  pr                     PR as is (nominal of this study)
  pr_notc                no TC gate (baseline: the recommended form of the path)
  pr_h10                 TC/HS/KS minNStrawHits 15 -> 10 (Run 1A apr value), TC gate kept
  pr_notc_h10            no TC gate + HS/KS 10 hits
  pr_notc_h12            no TC gate + HS/KS 12 hits
  pr_notc_h10_aprhs      + helix (HS) momentum / lambda cuts and KS maxMomentum as in apr
  pr_notc_h10_tight      + tighter quality: HS maxChi2XY / maxChi2PhiZ 8 -> 5, KS maxChi2DOF 20 -> 10
  pr_notc_h10_fast       + RMHF CPU knobs down: WindowStride 10 -> 20 ns, SeedBudget 250 -> 100
  pr_notc_h10_thorough   + RMHF CPU knobs up: NMaxTrkIter 3 -> 5, SeedBudget 250 -> 500
Round 2 (added after round 1, same samples):
  pr_notc_fast               no TC gate + fast RMHF knobs (15 hits)
  pr_notc_h{10,12,13,14}_fast_aprhs   no TC gate + hit minimum n + fast + apr helix cuts
  pr_notc_apr_h{12,15}       apr filters' minNStrawHits 10 -> 12 / 15 (mpr as pr_notc): apr's own curve
Round 3 (after round 2; matched rate with apr ~33 Hz): pr_notc_h12_fast, pr_notc_h11_fast_aprhs,
  pr_notc_h12_aprhs, pr_notc_h10_faster_aprhs (SeedBudget 50), pr_notc_apr_h11
apr / cpr are untouched (identical bits) except in the pr_notc_apr_h* configurations.

Samples: CeM, CeP, flat e-/e+ (same as mpr_rmhf_2026_12) and two independent NoPrimary samples:
files 0-99 (NoPrimary, as before) and files 100-399 (NoPrimaryB), 800k microbunches together, since
the PR mpr rate rested on 14 events. Rates of the two samples are combined by hand from summary.json.
Condition: Run 1A defaults (Sim_best v2_0), retrigger mode. Trigger + timing jobs only.
"""
from __future__ import annotations

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Sample,
                                 Setting, Study)

AREA = "/scratch/mu2e/users/$USER/mpr_rmhf"
PR_AREA = AREA + "/pr_area"

# ----------------------------------------------------------------- paths
MPR, APR, CPR = "mpr_TrkDe_80m70p_D0200", "apr_TrkDe_80m70p_D0200", "cpr_TrkDe_80m70p_D0200"
PATHS = [MPR, APR, CPR]
TRIGGER_PATHS = list(PATHS)
OBJECTIVE = [MPR, f"{CPR}|{MPR}"]
REPORT = PATHS + [f"{CPR}|{MPR}", f"{CPR}|{APR}", f"{APR}|{MPR}"]
RATE = list(REPORT)

F = "physics.filters"
P = "physics.producers"

# ----------------------------------------------------------------- settings
no_tc = Setting("mpr_no_tc", scope="trigger", text=f"""\
physics.{MPR} : [ @sequence::TrigRecoSequences.cfoDataGen,
    MprTrkDe80m70pD0200PS, @sequence::TrigRecoSequences.calReco,
    @sequence::TrigRecoSequences.trkPrepareHits,
    TrigRobustMultiHelixFinder,
    TrigMprHelixMergerDe, MprTrkDe80m70pD0200HSFilter, @sequence::TrigRecoSequences.mprKSFDeSequence,
    MprTrkDe80m70pD0200KSFilter, MprTrkDe80m70pD0200TriggerInfoMerger ]
""", description="mpr path without TrigTimeClusterFinder / TC filter (RMHF time windows only)")


def hits(n: int) -> Setting:
    return Setting(f"mpr_h{n}", scope="trigger", text=f"""\
{F}.MprTrkDe80m70pD0200TCFilter.minNStrawHits : {n}
{F}.MprTrkDe80m70pD0200HSFilter.posHelicitySelection.minNStrawHits : {n}
{F}.MprTrkDe80m70pD0200HSFilter.negHelicitySelection.minNStrawHits : {n}
{F}.MprTrkDe80m70pD0200KSFilter.KalSeedCuts[0].minNStrawHits : {n}
{F}.MprTrkDe80m70pD0200KSFilter.KalSeedCuts[1].minNStrawHits : {n}
""", description=f"mpr TC / HS / KS filters minNStrawHits 15 -> {n}")


apr_hs = Setting("mpr_apr_hs", scope="trigger", text=f"""\
{F}.MprTrkDe80m70pD0200HSFilter.posHelicitySelection.minMomentum : 80
{F}.MprTrkDe80m70pD0200HSFilter.posHelicitySelection.maxMomentum : 2000
{F}.MprTrkDe80m70pD0200HSFilter.negHelicitySelection.minMomentum : 70
{F}.MprTrkDe80m70pD0200HSFilter.negHelicitySelection.maxMomentum : 2000
{F}.MprTrkDe80m70pD0200HSFilter.negHelicitySelection.minAbsLambda : 140
{F}.MprTrkDe80m70pD0200HSFilter.negHelicitySelection.maxAbsLambda : 300
{F}.MprTrkDe80m70pD0200KSFilter.KalSeedCuts[0].maxMomentum : 2000
{F}.MprTrkDe80m70pD0200KSFilter.KalSeedCuts[1].maxMomentum : 2000
""", description="mpr helix-filter momentum / lambda cuts and KS maxMomentum as in apr_TrkDe_80m70p_D0200")

tight = Setting("mpr_tight", scope="trigger", text=f"""\
{F}.MprTrkDe80m70pD0200HSFilter.posHelicitySelection.maxChi2XY : 5
{F}.MprTrkDe80m70pD0200HSFilter.posHelicitySelection.maxChi2PhiZ : 5
{F}.MprTrkDe80m70pD0200HSFilter.negHelicitySelection.maxChi2XY : 5
{F}.MprTrkDe80m70pD0200HSFilter.negHelicitySelection.maxChi2PhiZ : 5
{F}.MprTrkDe80m70pD0200KSFilter.KalSeedCuts[0].maxChi2DOF : 10
{F}.MprTrkDe80m70pD0200KSFilter.KalSeedCuts[1].maxChi2DOF : 10
""", description="tighter mpr quality cuts: HS maxChi2XY / maxChi2PhiZ 8 -> 5, KS maxChi2DOF 20 -> 10")

fast = Setting("rmhf_fast", scope="trigger", text=f"""\
{P}.TrigRobustMultiHelixFinder.WindowStride : 20
{P}.TrigRobustMultiHelixFinder.SeedBudget : 100
""", description="RMHF WindowStride 10 -> 20 ns, SeedBudget 250 -> 100 (less CPU)")

faster = Setting("rmhf_faster", scope="trigger", text=f"""\
{P}.TrigRobustMultiHelixFinder.WindowStride : 20
{P}.TrigRobustMultiHelixFinder.SeedBudget : 50
""", description="RMHF WindowStride 10 -> 20 ns, SeedBudget 250 -> 50")

thorough = Setting("rmhf_thorough", scope="trigger", text=f"""\
{P}.TrigRobustMultiHelixFinder.NMaxTrkIter : 5
{P}.TrigRobustMultiHelixFinder.SeedBudget : 500
""", description="RMHF NMaxTrkIter 3 -> 5, SeedBudget 250 -> 500 (more CPU)")



def apr_hits(n: int) -> Setting:
    return Setting(f"apr_h{n}", scope="trigger", text=f"""\
{F}.AprTrkDe80m70pD0200TCFilter.minNStrawHits : {n}
{F}.AprTrkDe80m70pD0200HSFilter.posHelicitySelection.minNStrawHits : {n}
{F}.AprTrkDe80m70pD0200HSFilter.negHelicitySelection.minNStrawHits : {n}
{F}.AprTrkDe80m70pD0200KSFilter.KalSeedCuts[0].minNStrawHits : {n}
{F}.AprTrkDe80m70pD0200KSFilter.KalSeedCuts[1].minNStrawHits : {n}
""", description=f"apr_TrkDe_80m70p_D0200 TC / HS / KS filters minNStrawHits 10 -> {n} (apr curve)")


# ----------------------------------------------------------------- configurations
run1a = Condition(
    "run1a", "Sim_best", "v2_0", redigitize=False,
    description="Run 1A defaults (Sim_best v2_0, Offline default gain/noise/response, run1a trigger tuning) "
                "= the conditions of the MDC2025be_best_v2_0 inputs; retrigger mode")
pr = Config("pr", run1a, musework=PR_AREA)
pr_notc = pr.with_settings(no_tc, name="pr_notc")
h10 = hits(10)
pr_notc_h10 = pr_notc.with_settings(h10, name="pr_notc_h10")
REFERENCES = [
    pr.with_settings(h10, name="pr_h10"),
    pr_notc_h10,
    pr_notc.with_settings(hits(12), name="pr_notc_h12"),
    pr_notc_h10.with_settings(apr_hs, name="pr_notc_h10_aprhs"),
    pr_notc_h10.with_settings(tight, name="pr_notc_h10_tight"),
    pr_notc_h10.with_settings(fast, name="pr_notc_h10_fast"),
    pr_notc_h10.with_settings(thorough, name="pr_notc_h10_thorough"),
    # round 2 (2026-12-19, after round 1): fast + apr helix cuts cut the rate at little efficiency cost;
    # combine them at several hit minima, and give apr its own hit-minimum curve (mpr = pr_notc there)
    pr_notc.with_settings(fast, name="pr_notc_fast"),
] + [pr_notc.with_settings(hits(n), fast, apr_hs, name=f"pr_notc_h{n}_fast_aprhs") for n in (10, 12, 13, 14)] + [
    pr_notc.with_settings(apr_hits(n), name=f"pr_notc_apr_h{n}") for n in (12, 15)
] + [
    # round 3 (2026-12-19, after round 2): bracket apr's rate (~33 Hz) for a matched-rate comparison
    pr_notc.with_settings(hits(12), fast, name="pr_notc_h12_fast"),
    pr_notc.with_settings(hits(11), fast, apr_hs, name="pr_notc_h11_fast_aprhs"),
    pr_notc.with_settings(hits(12), apr_hs, name="pr_notc_h12_aprhs"),
    pr_notc.with_settings(hits(10), faster, apr_hs, name="pr_notc_h10_faster_aprhs"),
    pr_notc.with_settings(apr_hits(11), name="pr_notc_apr_h11"),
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
    Sample("FlatEm", "samples/FlateMinus_MDC2025be_v2_0_1BB_test.txt", role="signal", nfiles=5, nevents=2000,
           pdg=11, pmin=70., bins=FLAT_BINS, bins2d=FLAT_BINS2D, description="FlateMinusMix1BB MDC2025be_best_v2_0, files 35-39"),
    Sample("FlatEp", "samples/FlatePlus_MDC2025be_v2_0_1BB_test.txt", role="signal", nfiles=5, nevents=2000,
           pdg=-11, pmin=70., bins=FLAT_BINS, bins2d=FLAT_BINS2D, description="FlatePlusMix1BB MDC2025be_best_v2_0, files 35-39"),
    Sample("NoPrimary", "samples/NoPrimary_MDC2025be_v2_0_1BB.txt", role="background", nfiles=100,
           ngroups=10, duty_factor=0.323, description="NoPrimaryMix1BB MDC2025be_best_v2_0; files 0-99"),
    Sample("NoPrimaryB", "samples/NoPrimary_MDC2025be_v2_0_1BB_files100-399.txt", role="background", nfiles=300,
           ngroups=30, duty_factor=0.323, description="NoPrimaryMix1BB MDC2025be_best_v2_0; files 100-399"),
]

STUDY = Study(
    name="mpr_scan_2026_12",
    description="Run 1A: mpr_TrkDe_80m70p_D0200 configuration scan on the RMHF rewrite (Offline#2242 + trig-config#213)",
    nominal=pr,
    baseline=pr_notc,
    references=REFERENCES,
    samples=SAMPLES,
    trigger_paths=TRIGGER_PATHS,
    objective_paths=OBJECTIVE,
    rate_paths=RATE,
    report_paths=REPORT,
    cosmic_paths=[],
    trigger_candidates=[],
    reco_candidates=[],
    offline=OfflineSelection(),
    explore=ExploreSettings(rate_mode="tradeoff", rate_cost_hz=2000.),
    timing_events=16000,
)
