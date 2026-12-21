# TrkCondTuning: design and status

Generalizes the reduced-tracker study of 2026-10 (main/trigger/reduced_tracker, notes.org there)
so that the re-tuning of the Offline reconstruction and the trigger can be repeated for any new
detector condition (e.g. an official realistic-conditions setup) with repeatable results.

## Status (last update 2026-12-19)
- 2026-12-19 (later): plan items T4-T6 done on `bo-kit`: parametric Settings (`SettingTemplate`, template
  `tz_thresh` in studies/tz_thresh_2026_12.py), `tct eval-point` (paired metrics JSON, `--submit/--status/--results`),
  `tct-kit` Mu2eBO native-kit server (`trkcondtuning/kit_server.py`, docs/tct_kit.md). Open: holdout sample lists
  (T7), timing comparability, kit q>1 core check, no real-job run yet (tests use faked jobs).
- 2026-12-19: branch `bo-kit` = helixml-75m70p + pr-builds; plan for moving metrics into analysis-mcp and a
  Mu2eBO native contract kit (`tct-kit`) in `docs/plans/2026-12-19-mu2ebo-analysis-mcp-integration.md`.
- 2026-12-17: `Config.musework` (one study, two software builds on the same input events), per-work-area
  provenance, `Sample.bins` (binned signal efficiency) and `tct run/explore --no-node-aware`; see the
  work log. Without these set, fcls / job dirs / keys / provenance / report are unchanged
  (`tests/test_backcompat.py`).
- 2026-12-17: first use, `studies/mpr_rmhf_2026_12.py` (RobustMultiHelixFinder rewrite, Mu2e/Offline#2242 +
  mu2e-trig-config#213, vs main CI build): 136 trig + 4 timing jobs in 21 min, apr/cpr bits identical event by
  event between the builds (pairing check). Results and notes in the study area
  main/trigger/mpr_rmhf/ (results/, notes.org); study results are not kept in this repo. HelixML-era features still NOT in TCT: truth-matched trigger bits
  (TriggerMCMatch; added 2026-12-20 as Study.truth_match), equal-rate (matched background) comparison; report clutters trig-only studies with
  'no offline jobs' notes and empty Offline rows.
- **2026-12 studies (HelixML trigger work; study files studies/*_2026_12.py on branches; results under /scratch/mu2e/users/$USER/tct/<study>):**
  tz_thresh, merge_accept_override, step1_combined, grow_s1e20, nod0_rate (plus robust, df_flags, run1a_joint_reco). All detached chains of
  2026-12-07 finished rc 0 and were evaluated; headline numbers and open items are in
  /exp/mu2e/app/users/mmackenz/trigger_ml/HelixML/PLAN.md, entry "2026-12-10: status sweep".
- _(superseded by the above for current work; the 2026-11-06 status below describes v1 and the reduced-tracker study and is kept as history)_

## Status (2026-11-06, rate trade-off)
- v1 complete and run end to end on the 2026-10 reduced-tracker condition
  (`studies/reduced_tracker_2026_10.py`): 4 configurations evaluated, exploration, proposal
  evaluated; reference results in `results/reduced_tracker_2026_10/` (report.md, explore.md,
  explore.json, summary.json for `tct check`). Full chain ~4 h on 18 cores of mu2esrv01.
- Closure with the original study (notes.org): CeM nominal found 90.8% (90.5), CPR 72.8% (72.6),
  reduced CPR 37.8% (37.4), recommended OR 71.5% (73.1), CeP recommended OR 50.8% (50.8); the
  re-digitized trigger counts of the nominal CeM jobs are identical to the old redigi log.
- Proposal (greedy; background as a trade-off, rate_cost_hz 2000 Hz per unit efficiency, i.e.
  +100 Hz is worth +5% signal): reco `calib` + `offline_helix_loose`; trigger `nsh10_cpr`,
  `cpr_finder_minhits7`, `nsh10_apr`, `apr_phiz2`, `apr_finder_minima`, `apr_cand3a20`,
  `apr_tgtrep100` = the hand-tuned recommendation without `apr_alias100` and `cprchi2` (each
  < 0.5% gain). CeM objective OR 71.2% (recommended 71.5, reduced 45.8, nominal 85.9), CeP 50.1%
  (50.8); background OR 35.3 Hz (x1.03 of nominal, same as recommended); trigger CPU x1.16 of
  nominal. `apr_cand3a20` gains +1.1% only after `apr_finder_minima` (+0.2% before), so greedy
  reached the prerequisite chain without a hand-made bundle. `apr_ks8` (known bad) is rejected:
  +50 Hz for +0.75%. apr_TrkDe_80m70p_D0200 alone is x4.6 nominal (22 Hz; the open issue of the
  original study), accepted because the total rate is what is constrained.
- First run with the per-path veto (superseded): proposal stopped after `nsh10_apr` at CeM OR 65.6%,
  background x0.28, because apr_TrkDe_80m70p_D0200 (5 nominal events) vetoed the APR settings.

## Known gaps (next steps)
1. **(addressed 2026-11-06: rate_mode "tradeoff", default)** **Rate constraint was per path with few events.** Each rate path must stay below
   max(nominal, current) + 1 sigma; with 0-36 passing events in 200k NoPrimary microbunches a
   path with 5 nominal events vetoes candidates while the total rate is at 28% of nominal. Options:
   a total-rate budget (OR of the rate paths) as the main constraint, per-path checks only as
   warnings, and more NoPrimary statistics (more groups) before trusting rate decisions.
2. **Greedy selection can miss combinations** (here it did not: apr_cand3a20 became worthwhile after
   apr_finder_minima): a setting whose prerequisite gains nothing on its own is never tried (`apr_tgtrep100` needs `apr_cand3a20`, +0.2%). Bundles must be added by hand
   (`knobs.combine`); no pairwise or backward-elimination pass.
3. **Candidates are discrete, hand-written fragments.** `knobs.py` can generate cut variations
   but there is no scan driver over a cut value; the menu of candidates decides what can be found.
4. **No Offline background constraint** in the reco phase (fake tracks / momentum tails on
   background); only signal efficiency and resolution.
5. **Statistics**: 4000 CeM / 4000 CeP triggerable events (±0.8%), min_gain 0.5% is close to the
   error; paired McNemar z protects the gain sign but not the size. 2 cosmic files.
6. **Redigi validity**: only conditions that lower the hit efficiency (Condition.redigi_ok).
7. **Grid backend written, not yet run on the grid** (`--backend grid`, `gridrunner.py`; `docs/tct_kit.md`): it needs
   the prodtools changes P1/P2 and the user-approved smoke test (plan section 7.6-7.9). Default is still the local
   runner (<= 20 cores on the interactive node); no MC-1 backend; `timing` always runs locally.
8. **Timing** is one 16k-event job per configuration on a shared node: noise between runs is
   not measured; treat differences below ~10% as noise.
9. Stage diagnostics cover the objective paths only; calo paths are not in the study.

## What a study does
1. Evaluate every metric for the nominal configuration (conditions the inputs were made
   with), the condition under study with default settings (baseline), and any reference
   configurations.
2. Explore candidate settings: reco phase (Offline), then trigger phase, greedy forward
   selection with paired significance, a signal vs background-rate trade-off and a resolution constraint.
3. Evaluate every metric for the proposed configuration, and write a report
   (nominal / baseline / references / proposed).

Metrics (each per configuration):
- trigger efficiency per path and path OR, of MC-triggerable signal events (CeM, CeP, ...),
  and relative to nominal
- background trigger rate per path (NoPrimary; pass fraction x 1/microbunch x duty factor,
  0 events -> < 3 events at 95% CL)
- Offline: found efficiency (MC-matched CE track), reconstructable (>= nactive_trig active
  hits, p > pmin), quality (TrkQual-input box cuts); trigger efficiency of Offline
  reconstructable events; Offline AND triggered
- where the trigger loses Offline-reconstructable events (stage diagnostics: TC / no helix /
  HS cuts / no fit / KS cuts)
- Offline momentum resolution at TT_Front: sigma68 and tail fraction, all / quality, and by
  N(active) region
- cosmic signal efficiency by e/mu x up/downstream (p > 75 MeV/c)
- trigger CPU time (studied trigger paths only, data read excluded)

## Layout
```
setup.sh                    environment: muse setup of a work area + PYTHONPATH, PATH
bin/tct                     CLI (python3 -m trkcondtuning.cli)
trkcondtuning/
  study.py                  Study / Condition / Setting / SettingTemplate / Config / Sample (the API; written first)
  env.py                    muse environment capture, provenance (git hashes, build)
  inputs.py                 sample file lists -> paths (mdh), fixed grouping
  fclgen.py                 job fcl generation (self-contained: templates + fragments inlined)
  templates/*.fcl           redigi_core, reco_core (+ mctags), ntuple, stage/timing snippets
  runner.py                 local job queue, core cap (<= 20), caching by fcl hash
  jobs.py                   job specs per kind (trig, offline, stage, timing) + run helpers
  metrics/artlog.py         TrigReport parsing, art status
  metrics/trigger.py        signal efficiency (per-event bits from the AprHelixTruthAna tree),
                            background rates
  metrics/offline.py        Offline efficiencies, trigger-given-Offline (EventNtuple via pyevtana)
  metrics/stage.py          stage-of-loss classification
  metrics/resolution.py     momentum resolution
  metrics/cosmic.py         cosmic efficiency by category
  metrics/timing.py         TimeTracker sqlite parsing
  explore.py                greedy reco + trigger exploration -> proposal
  evalpoint.py              `tct eval-point`: one template point vs the baseline -> metrics JSON, detached runs
  kit_server.py             tct-kit: Mu2eBO native contract kit (MCP stdio) on top of evalpoint (docs/tct_kit.md)
  knobs.py                  generated settings (e.g. a filter cut on a list of paths)
  report.py                 report.md + summary.json
  cli.py
conditions/<name>/          condition tables and fcl fragments
fragments/{trigger,reco,response}/*.fcl   reusable settings
studies/<name>.py           study definitions (STUDY = Study(...))
samples/*.txt               input file-name lists (fixed order)
results/<study>/            committed reference results (summary.json, report.md, explore.json)
tests/                      unit tests of parsing / metrics on small fixtures
```

## Work directory (outside the repo; default $TCT_WORKDIR/<study> or
## /exp/mu2e/data/users/$USER/tct/<study>)
```
<wd>/study.json                          resolved study, rewritten on each command
<wd>/provenance/<UTC timestamp>.json     env + git hashes + muse build per command
<wd>/conditions/<condition>/<table>      copies of the text tables (on MU2E_SEARCH_PATH)
<wd>/jobs/<kind>/<config>/<sample>/<job>/
      job.fcl         self-contained (only #includes of Offline/Production/mu2e-trig-config/EventNtuple)
      job.dump.fcl    fhicl-dump of job.fcl
      inputs.txt      input file paths
      cmd.sh          exact command (re-runnable by hand)
      job.log         mu2e stdout+stderr
      status.json     {"exit": int, "ok": bool, "start": ..., "end": ..., "host": ..., "key": <hash>}
      ana.root / nts.root / timing.db / ...   outputs
<wd>/results/                            metric JSONs per config, explore.json, summary.json, report.md
```
`<job>` is `f<NNN>` (one input file; signal / cosmic) or `g<NN>` (background group). A job is
re-used when status.ok and its key (hash of job.fcl + inputs.txt + command) is unchanged.

### Job kinds
- `trig` (signal, background, cosmic): re-digitize the tracker (makeSD from compressDigiMCs
  StrawGasSteps, UseStatus per condition) with the condition, run only the study's trigger
  paths (`physics.trigger_paths : [ TriggerablePath, <trigger_paths> ]`), no art output; an
  end-path `AprHelixTruthAna` (module label `aprAna`, TFileService `ana.root`, tree
  `aprAna/helices`, branches run/subrun/event/pdg/p/pz/nsh/trig_<path>) gives per-event trigger
  bits and truth. Signal / cosmic keep MC-triggerable events
  (TriggerableLHPath/TwoTrackPath/CaloPath of the Digitize process); background keeps all
  (DigitizePath). Trigger-scope settings only.
- `offline` (signal): redigi (trigger-scope settings; writes dig.art, triggerable events) ->
  Offline reco (Production recoMC OnSpill + StrawDigiMC tags -> makeSD, reco-scope settings;
  mcs.art) -> EventNtuple (from_mcs-mixed, TriggerProcessName Redigitize; nts.root). One job
  directory, three steps (cmd.sh runs them in sequence); art files deleted after success
  unless --keep-art.
- `stage` (signal): trigger job with the TC/HS/KS filters of the objective paths in debug mode
  and per-event ArtReport markers; log parsed by metrics/stage.py against the `offline`
  ntuples of the same config.
- `timing` (background, first timing_events events): trigger job with TimeTracker
  (sqlite timing.db) and the PrefetchDAQData module after makeSD.

Every mu2e command: `mu2e --nthreads 1 --nschedules 1`, env OMP/OPENBLAS/MKL_NUM_THREADS=1.

## Key interfaces (other modules rely on these)
```python
# study.py
Config(name, condition, settings=(), musework=None)   # musework: muse work area of this config's jobs ($VARS expanded at use);
                                                      # None = study default ($TCT_MUSEWORK). Config.musework_path() = expanded.
Config.with_settings(*extra, name=None, musework=None) # keeps the parent's musework unless musework= is given
Study.museworks() -> list[str | None]                  # distinct expanded work areas of study.configs() (None = default)
Sample(..., bins=None)    # signal only: (("p", (70., 75., ..., 120.)), ("nsh", (0, 10, ..., 1000))); lists are normalized to
                          # tuples of floats (hashable). Variables = truth branches of aprAna/helices; bin = lo <= x < hi,
                          # last bin includes its upper edge.

# env.py
def mu2e_env(musework: str | None = None, workdir=None) -> dict   # captured env (cached per work area)
def config_env(config, workdir=None) -> dict                      # mu2e_env of Config.musework
def envs_for(configs, workdir=None) -> {realpath(work area): env}
def provenance(env: dict) -> dict                          # git hashes / branches / dirty of musework repos, muse build, host, user, repo hash
def check_provenances(wd, envs, allow_mixed=False, command="", record=True) -> [(prov, diffs)]
    # ONE record per distinct work area; each compared with the last record of the SAME work area
    # (last_record(wd, musework)); raises ProvenanceError if any changed (unless allow_mixed), nothing recorded then.
    # Two work areas in one study are normal. check_provenance(wd, env, ...) = the single-area form.

# runner.py
@dataclass class Job: kind, config, sample, name, dir, cmd: list[str] (or script), inputs, key, musework=None (in key when set), env=None (per-job env; default Runner.env)
class Runner(max_cores=16, env=None, dry_run=False, progress=None, node_aware=True): submit(jobs) -> runs all not-cached jobs, at most max_cores at once; returns list[JobResult(ok, dir, cached)]
# hard cap: max_cores <= 20 (refuse more)

# jobs.py
def trig_jobs(study, config, sample, wd) -> list[Job]
def offline_jobs(study, config, sample, wd, keep_art=False) -> list[Job]
def stage_jobs(study, config, sample, wd) -> list[Job]
def timing_jobs(study, config, sample, wd) -> list[Job]
def run(study, configs, kinds, wd, runner, samples=None) -> None   # builds + runs, raises on failures; each job runs in the env of its config's work area
def job_dirs(wd, kind, config_name, sample_name) -> list[str]       # existing job dirs, sorted

# metrics (all return plain dicts, JSON-serializable; per config)
trigger.signal(wd, config, sample, paths) -> {"events": n, "pass": {expr: n}, "events_ids": ...,
    # if sample.bins: "bins": {var: {expr: [[lo, hi, n, k, eff, err], ...]}}, "bins_outside": {var: events outside all bins}}
trigger.signal_bits(wd, config, sample, paths) -> {(run,subrun,event): {path: bool}}
trigger.background(wd, config, sample, paths) -> {"events": n, "pass": {path: n}, "rate_hz": {...}, "rate_ul": {...}}
trigger.background_bits(...) -> per-event bits (paired comparisons)
offline.efficiency(wd, config, sample, study.offline, paths) -> {"events", "found", "reco", "quality", "trig_all": {expr: n}, "trig_given_reco": {...}, "joint": {...}}
offline.per_event(wd, config, sample, sel) -> {(run,subrun,event): {"found":bool,"reco":bool,"quality":bool,"dp":float|None,"nactive":int}}
stage.losses(wd, config, sample, paths, offline_events) -> {path: {category: n, "details": {...}}}
resolution.summary(wd, config, sample, sel) -> {"all": {"sigma68":..,"tail":..,"n":..}, "quality": {...}, "by_nactive": {...}}
cosmic.efficiency(wd, config, sample, paths, pmin=75) -> {category: {"events": n, "pass": {path: n}}}
timing.summary(wd, config, sample, study) -> {"events": n, "mean_ms":..., "median_ms":..., "p90":..., "p99":..., "modules": {label: ms}}
paired(a_bits, b_bits) -> {"n": n, "gain": g, "loss": l, "z": (g-l)/sqrt(g+l)}   # McNemar

# explore.py
def explore(study, wd, runner, phases=("reco", "trigger")) -> dict   # writes results/explore.json; returns {"proposed": Config-json, "rounds": [...]}
def proposed_config(study, wd) -> Config                              # from results/explore.json

# report.py
def evaluate(study, wd, configs) -> dict   # all metrics for configs -> results/<config>.json
def report(study, wd, configs) -> str      # results/report.md + summary.json
```

## Repeatability
- Inputs: fixed, ordered file-name lists in samples/, fixed events per file and grouping.
- Seeds: SeedService baseSeed from Production (fixed); the same job (same inputs and
  grouping) gives identical results with the same build. Compare configurations only within
  one grouping (paired).
- Provenance: every command records git hashes and dirty state of the musework repos and
  this repo; the report shows them. `tct check` compares a work directory's summary with a
  committed results/<study>/summary.json.
- The shared work area can change mid-run: pin the build (record and verify the Offline hash
  before each stage; refuse to mix results from different builds unless --allow-mixed).

## Limitations carried over
- Re-digitization from the kept StrawGasSteps is only valid when the condition lowers the
  straw hit efficiency (dead channels, lower gain/HV, higher thresholds). A condition that
  raises it needs new digi samples (Condition.redigi_ok = False -> refuse).
- Background is NoPrimary microbunch triggers only (no Offline fake-track rate for the reco
  phase).
- Paired significance for efficiency gains uses per-event bits (McNemar).

## Work log
- 2026-12-17 (later): mpr_rmhf_2026_12 run end to end with two work areas (main_area = backing only to
  museCIBuild/main/565b1f37_a92235be_09f14b58; pr_area = same backing + local Offline/trig-config PRs).
  Gotcha: `tct fcl` prints the tpr_/mpr_ path warning on stdout, i.e. into a redirected fcl (strip it).
- 2026-12-17: code-PR builds. (1) `Config.musework`: jobs of a configuration run in the mu2e env of that work
  area (`Job.musework` / `Job.env`, set by `jobs.run`; `Runner` keeps the single-env path); the work area is
  part of `Job.key`, `Config.key`, study.json (only when set), so changing it invalidates cached status.
  fcls are unchanged (include paths come from the env). `conditions.compare` takes an env or a function
  Config -> env. Provenance is per work area: one record per distinct area per command, compared with the
  last record of the same area; two areas in one study do not raise, a change of either between commands
  does (unless --allow-mixed); report section 7 lists each work area (repos, backing). fhicl-dump of stage
  jobs runs inside cmd.sh (same env); report.py / timing read job.dump.fcl and run no tool. (2) `Sample.bins`
  + `trigger.signal(...)["bins"]`; report: per variable and objective expression a table (rows bins, columns
  configurations; report paths too when <= 3). (3) `--no-node-aware` for run / explore. Tests:
  `tests/test_musework.py`, `tests/test_backcompat.py` (golden sha1 of all fcls + study.json of
  run1a_joint_reco_2026_12, made with the code before this change). Not done: paired per-bin differences.
- 2026-12-01: code / configuration studies: retrigger mode (`Condition.redigitize=False`,
  `templates/retrigger_core.fcl`), `Setting.reco_base` / `ntuple_base` / `offline_branches`; generated
  fcls of the two earlier studies byte-identical; tests extended. First use: `studies/run1a_joint_reco_2026_12.py`
  (O. Beesley's joint helix seeding; notes in main/trigger/reco_updates_omar). Gaps seen there: no
  Offline fake-track metric (gap 4, matters for selections that choose among several fits); timing
  jobs run at different times differ by up to x1.7 under load (gap 8: run all timing jobs of a
  report in one batch, repeated); trigger-only configurations repeat identical Offline reco.
- 2026-11-06 (evening): second study `studies/reduced_tracker_2026_v02.py` (Sim_best v2_0 + gain/noise,
  v02 straw-response calibration `calib_v02`; reference `reduced_v02_prev` = the v01 proposal with
  the v02 calibration). New `tct conditions` (trkcondtuning/conditions.py): tracker DB tables per
  config for the sample run (dbTool, cached by CID), text-table overrides, ProditionsService values
  (fhicl-get), dead straws by TrackerStatus noSignal logic, thresholds, alignment, response, and
  re-digitization checks vs nominal (lower thresholds -> 'needs a closure test'; straws dead in
  nominal are fine since production digitization ignores status). v2_0 thresholds are an
  independent draw with the nominal mean: closure test (main/trigger/reduced_tracker_v02/notes.org)
  gives redigi/direct ~0.955 for v02 and ~0.962 for v01 (same within errors; nominal 0.996).
  Fix: load_study ignored a study name when a directory of that name existed in the cwd.
  Runner is node-aware: a job starts only while the user's other mu2e processes (other sessions)
  + this runner's running jobs < max_cores, re-checked every 30 s (other sessions started 16-job
  batches next to an 18-core run twice). Use --cores 20: job batches are multiples of 10
  (20 / 30 / 40), so 18 cores needed an extra wave for 20- and 40-job batches.
- 2026-11-06 (later): background as a trade-off, not a per-path veto (user: ~100 Hz is acceptable
  for +5% signal): ExploreSettings.rate_mode "tradeoff" with rate_cost_hz = 2000 Hz per unit
  efficiency, paired total-rate change with 1 sigma allowance, optional rate_max_hz; ranking by
  utility gain - dR / rate_cost_hz. Old behaviour as rate_mode "per_path". Exploration re-run (~2.3 h):
  proposal = hand-tuned recommendation minus apr_alias100 / cprchi2, CeM OR 71.2%, rate x1.03.
  Runner note: batches of 20 jobs on 18 cores leave 2 jobs for a second wave (~+12 min per batch).
- 2026-11-06: full chain finished (run -> explore -> run proposed -> report). Report fixes:
  cached metric JSONs were reused although the jobs of a configuration had changed (a partial
  report during the run left the references without Offline/timing results); now re-evaluated
  when the configuration's job-status fingerprint changes. Cosmic e/mu x up/down categories now
  for the objective expression; timing modules from TimeModule.Path when no fhicl-dump exists;
  release backing chain in the provenance section. Reference results committed.
- 2026-11-05 (later): integration. Pinned release work area (AnalysisMDC2025 v02_03_01 ->
  Offline v13_43_00): the shared main area's mu2e-trig-config had uncommitted edits breaking
  redigi. Fixes: muse env captured from a clean environment (the rootana driver env made mu2e
  segfault), aprAna SelectEvents TriggerablePath (cosmic files contain non-triggerable events),
  'proposed' config in the CLI, rate_paths = cpr + apr D0200 paths. First full run died when
  /exp/mu2e/data quota filled (Offline art files): work dir moved to /scratch/mu2e/users/$USER/tct,
  chain started as a systemd user unit.
- 2026-11-05: design; study.py API written. Implementation split: infrastructure (env,
  inputs, fclgen, runner, jobs, cli), metrics + report, exploration + study content.
- 2026-12-19 (bo-kit, T4-T6 of docs/plans/2026-12-19-mu2ebo-analysis-mcp-integration.md): (T4) `study.SettingTemplate`
  + `Param`: fcl fragment with {name} placeholders, real/int params with bounds/nominal, canonical value text
  (ints as is, reals 10 significant digits with a '.'), setting name `<template>-<sha1 of canonical values[:8]>`;
  Study gets `templates=` and `holdout_samples=` (empty by default; study.json unchanged then, test_backcompat ok).
  Template `tz_thresh` (cluster_thresh int 5-30 nom 15, recover_window real 10-100 nom 30, chunk_fit_thresh int 2-16
  nom 8; bounds are placeholders) sets physics.producers.TrigTZClusterFinder.{clusterThresh,recoverWindow,chunkFitThresh}
  after the baseline's s2_loss include (no group). (T5) `tct eval-point` / evalpoint.py: handle = hash of study,
  job keys, kinds, sample set, bkg_groups; trig+offline jobs in one submission (baseline + point, cosmic samples
  skipped, first N bkg groups with --bkg-groups), then timing jobs of both together; metrics paired against the
  baseline on common events (eff_or = OR of all objective paths; error sqrt(max(gain+loss,1))/N, rates likewise,
  utility errors in quadrature). `--submit` = detached process (new session) with state in
  <wd>/evalpoints/<handle>/; Runner: no job starts after _kill_all (cancel), jobs.run(job_filter=).
  Dry run of the tz_thresh point against a scratch workdir: 32 trig + 2 timing jobs (--bkg-groups 2). (T6)
  kit_server.py / bin/tct-kit / docs/tct_kit.md / docs/examples/{tct_kits.toml,tct_tz_thresh_bo.json}: submit/status/
  results/check/describe/cancel; handle = name (contract requirement), registry in $TCT_KIT_STATE_DIR/names.
  Needs an interpreter with `mcp` (pyenv ana 2.8.0); tests/test_kit_server.py drives the store with faked jobs
  and, under ana 2.8.0, an MCP stdio round trip. No real jobs were run. Open: timing is only comparable when
  the baseline timing job runs in the same batch (cached baseline timing is reused), holdout sample lists (T7),
  q>1 concurrency check, cpu_ratio is vs the baseline (the plan text says nominal).
