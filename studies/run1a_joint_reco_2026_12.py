"""
Run 1A joint helix seeding, drift-ambiguity retry and Offline track selection (O. Beesley,
2026-12-01), compared with the Run 1A defaults. Notes: main/trigger/reco_updates_omar.

Code (one muse work area for every configuration, so all comparisons are paired on the same
events and the same build): Omar's forks, branch run1a-joint-reco, each one commit on Mu2e main
  Offline          9da135fa7  JointHelixFinder, MergeTimeClusterHits, StrawHelixFilter,
                              SelectTriggerHelices, DriftAmbiguityLoopHelixFit, SelectTrackRepresentatives
  mu2e-trig-config 6d18d35c9  core/conversionPaths.fcl, conversionHitMinimum.fcl, conversionDriftRetry.fcl
  Production       d87850509  JobConfig/recoMC/OnSpillJointDe.fcl, OnSpillJointMergedDe.fcl
  EventNtuple      03111a635  fcl/from_mcs-joint-de.fcl, from_mcs-merged-de.fcl
The changes only add modules and fcl files, so the nominal configuration is Mu2e main.

Condition: the Run 1A defaults (Sim_best v2_0; Offline gas gain 5.53e4 / noise 3.5 mV and the
matching straw response; mu2e-trig-config core/conditions/run1a.fcl through the Production digitize
prolog), which are the conditions the MDC2025be_best_v2_0 inputs were digitized with. Nothing about
the detector changes, so the jobs run in retrigger mode (redigitize=False): the input digis are
used as they are, avoiding the re-digitization hit loss.

Trigger: Omar's fragments replace the two apr_TrkDe_80m70p(_D0200) paths (joint seeds from the
merged tracker + calo time clusters, StrawHelixFilter on D0200, KalSeed fit of the seed that fired).
The three files are building blocks: conversionPaths.fcl (joint seeds), conversionDriftRetry.fcl
(includes conversionPaths.fcl, then replaces the APR KalSeed fits by DriftAmbiguityLoopHelixFit) and
conversionHitMinimum.fcl (only KalSeed minNStrawHits 12 on all four 80m70p cpr/apr paths, "common
terminal hit requirement for the four-path comparison"; Run 1A default 10), which is evaluated on
the nominal trigger too (ks12). Offline: OnSpillJointDe.fcl adds per-finder
fits before the helix merger (FitUnmerged) and fits of joint seeds (FitJoint); OnSpillJointMergedDe.fcl
selects one representative per overlap group and charge (MergedDeMinus / MergedDePlus: >= 12 active
hits and the TrkQual-input box cuts), written by from_mcs-merged-de.fcl to the ntuple branches
minus / plus.

Configurations
  nominal          Run 1A defaults (Mu2e main)
  omar_full        (baseline column) joint seeds + ks12 + drift retry in the trigger; merged Offline
  Every configuration with Omar's trigger paths also gets std_path_ends (harness: standard path head
  and TriggerInfoMerger tail, see below; filter decisions unchanged, CPU comparable).
  references, one step at a time:
    ks12             conversionHitMinimum.fcl (nominal paths, KalSeed >= 12 straw hits)
    joint            conversionPaths.fcl
    joint_ks12       conversionPaths.fcl + conversionHitMinimum.fcl
    joint_retry      conversionDriftRetry.fcl
    joint_ks12_retry conversionDriftRetry.fcl + conversionHitMinimum.fcl
    reco_joint       Offline OnSpillJointDe (trk branch: best MC-matched fit over KKDe and the new
                     fits, i.e. what the extra fits can recover; not a selection)
    reco_merged      Offline OnSpillJointMergedDe, metrics on the minus / plus branches (the proposed
                     Offline selection)
    v02_prop         the proposal of the reduced_tracker_2026_v02 study (its explore.json, 9 settings,
                     taken from that study file) applied unchanged. Six of them are now Mu2e-main
                     defaults (nsh10_cpr/apr, cpr_finder_minhits7, apr_finder_minima = run1a.fcl,
                     offline_helix_loose = run1a_epilog.fcl, calib_v02 = the Offline default straw
                     response: fhicl-dump identical), so it differs from nominal by the APR helix
                     finder options apr_phiz2, apr_cand3a20, apr_tgtrep100 (TrigAprHelixFinder, used
                     by the standard APR paths, not by Omar's joint-seed paths).
No exploration: the study measures the proposal (trigger_candidates / reco_candidates empty).
"""
from __future__ import annotations

import importlib.util
import os

from trkcondtuning.study import (Condition, Config, ExploreSettings, OfflineSelection, Sample,
                                 Setting, Study)

# ----------------------------------------------------------------- paths
PATHS = ["cpr_TrkDe_80m70p", "cpr_TrkDe_80m70p_D0200", "apr_TrkDe_80m70p", "apr_TrkDe_80m70p_D0200"]
TRIGGER_PATHS = list(PATHS)   # only the paths under study (timing too)
OBJECTIVE = ["cpr_TrkDe_80m70p|apr_TrkDe_80m70p_D0200"]
REPORT = PATHS + ["cpr_TrkDe_80m70p|apr_TrkDe_80m70p", "cpr_TrkDe_80m70p|apr_TrkDe_80m70p_D0200",
                  "cpr_TrkDe_80m70p_D0200|apr_TrkDe_80m70p_D0200"]
COSMIC = list(PATHS)
RATE = list(PATHS)

# ----------------------------------------------------------------- condition
run1a = Condition(
    "run1a", "Sim_best", "v2_0", redigitize=False,
    description="Run 1A defaults (Sim_best v2_0, Offline default gain/noise/response, run1a trigger tuning) "
                "= the conditions of the MDC2025be_best_v2_0 inputs; retrigger mode")
nominal = Config("nominal", run1a)

# ----------------------------------------------------------------- settings (Omar's files, by include)
def include(name, path, scope="trigger", **kw):
    return Setting(name, text=f'#include "{path}"\n', scope=scope, **kw)


# joint and retry both define the two APR paths (retry includes conversionPaths.fcl): exclusive
joint = include("joint", "mu2e-trig-config/core/conversionPaths.fcl", group="omar_paths",
                description="joint helix seeds on apr_TrkDe_80m70p(_D0200)")
retry = include("retry", "mu2e-trig-config/core/conversionDriftRetry.fcl", group="omar_paths",
                description="joint seeds + DriftAmbiguityLoopHelixFit for the APR KalSeed fits")
ks12 = include("ks12", "mu2e-trig-config/core/conversionHitMinimum.fcl", order=5,
               description="KalSeed minNStrawHits 10 -> 12 on the four 80m70p cpr/apr paths")
# Harness addition (not part of Omar's files): his two path definitions are explicit module lists
# without the standard head (TrigRecoSequences.cfoDataGen: here TriggerableTrigger + Prefetch, in data
# the CFO decoding) and tail (the path's TriggerInfoMerger). Without Prefetch the data read is charged
# to TrigMakeSH / CaloHitMakerFast whenever an APR path runs first, biasing the CPU comparison. This
# restores both, so every path has the standard structure; the filter decisions are unchanged.
std_path_ends = Setting("std_path_ends", order=10, scope="trigger", text="""\
physics.apr_TrkDe_80m70p : [ @sequence::TrigRecoSequences.cfoDataGen, @sequence::physics.apr_TrkDe_80m70p,
                             AprTrkDe80m70pTriggerInfoMerger ]
physics.apr_TrkDe_80m70p_D0200 : [ @sequence::TrigRecoSequences.cfoDataGen, @sequence::physics.apr_TrkDe_80m70p_D0200,
                                   AprTrkDe80m70pD0200TriggerInfoMerger ]
""", description="standard path head (cfoDataGen) and TriggerInfoMerger tail on Omar's two APR paths")
reco_joint = Setting("reco_joint", text="# Offline: Production/JobConfig/recoMC/OnSpillJointDe.fcl\n", scope="reco",
                     reco_base="Production/JobConfig/recoMC/OnSpillJointDe.fcl",
                     ntuple_base="EventNtuple/fcl/from_mcs-joint-de.fcl", group="omar_reco",
                     description="pre-merger and joint-seed KinKal fits (trk branch: all fits)")
reco_merged = Setting("reco_merged", text="# Offline: Production/JobConfig/recoMC/OnSpillJointMergedDe.fcl\n",
                      scope="reco", group="omar_reco",
                      reco_base="Production/JobConfig/recoMC/OnSpillJointMergedDe.fcl",
                      ntuple_base="EventNtuple/fcl/from_mcs-merged-de.fcl",
                      offline_branches=((11, "minus"), (-11, "plus")),
                      description="selected representative tracks per charge (minus / plus branches)")

# the reduced_tracker_2026_v02 proposal (results explore.json of that study, 2026-11-06)
V02_PROPOSAL = ["calib_v02", "offline_helix_loose", "nsh10_cpr", "cpr_finder_minhits7", "apr_phiz2",
                "nsh10_apr", "apr_finder_minima", "apr_cand3a20", "apr_tgtrep100"]
_spec = importlib.util.spec_from_file_location(
    "tct_study_reduced_tracker_2026_v02", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                       "reduced_tracker_2026_v02.py"))
_v02 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v02)
v02_settings = [_v02.STUDY.candidate(n) for n in V02_PROPOSAL]

# ----------------------------------------------------------------- configurations
omar_full = nominal.with_settings(retry, ks12, std_path_ends, reco_merged, name="omar_full")
REFERENCES = [
    nominal.with_settings(ks12, name="ks12"),
    nominal.with_settings(joint, std_path_ends, name="joint"),
    nominal.with_settings(joint, ks12, std_path_ends, name="joint_ks12"),
    nominal.with_settings(retry, std_path_ends, name="joint_retry"),
    nominal.with_settings(retry, ks12, std_path_ends, name="joint_ks12_retry"),
    nominal.with_settings(reco_joint, name="reco_joint"),
    nominal.with_settings(reco_merged, name="reco_merged"),
    nominal.with_settings(*v02_settings, name="v02_prop"),
]

# ----------------------------------------------------------------- samples (Run 1A, MDC2025be_best_v2_0)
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
    name="run1a_joint_reco_2026_12",
    description="Run 1A: joint helix seeding / drift retry trigger and merged Offline selection (O. Beesley) vs defaults",
    nominal=nominal,
    baseline=omar_full,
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
