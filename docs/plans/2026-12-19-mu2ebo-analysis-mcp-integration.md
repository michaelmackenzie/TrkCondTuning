# Plan: TCT metrics in analysis-mcp, and TCT as a Mu2eBO kit

Status (2026-12-20):
- TCT T4-T6, T8 are on `main` (pushed 9a693ad).
- analysis-mcp A1, A3, A4 and A6 are on `tct-metrics` (from v01_08_00, still the tip of origin/main); A2 is
  `trigger-signal-match` c17a0a1 on top of it, blocked on Mu2e/ArtAnalysis#18 (open, no review yet).
- Mu2eBO B1 is on `external-kits-path` 0598da1, rebased onto v00_19_00 (ff2c493) without conflicts.
- B4 done: `docs/examples/tct_tz_thresh_bo.json` passes `mu2ebo check --executor local` (2026-12-20).
- Holdout samples (T7) added to `tz_thresh_2026_12` (2026-12-20); BO pilot running in main/trigger/tz_thresh_bo.
- PRs opened 2026-12-20: Mu2e/Mu2eBO#111 (B1), Mu2e/analysis-mcp#18 (`tct-metrics`), Mu2e/analysis-mcp#19
  (A2, stacked on #18, needs Mu2e/ArtAnalysis#18).

## Summary and takeaways (last update 2026-12-21)

- **Split the work three ways.**
  - analysis-mcp holds the metric definitions.
  - TCT builds and runs the jobs: fixed event samples, condition re-digitization, retrigger mode,
    composing fcl fragments, two-build pairing, local timing, caching, and `tct check`.
  - Mu2eBO searches continuous parameters.
- **Mu2eBO does not need to depend on TCT.** Mu2eBO's *native contract kits* let any MCP server that
  offers `submit` / `status` / `results` act as an evaluation step. It is registered with one
  `kits.toml` entry and needs no Mu2eBO Python. TCT ships its own small server, `tct-kit`, and other
  users can plug in their own workflows the same way.
- **Upstream Mu2eBO needs only generic changes.** The main one is a kit registry that can live
  outside the repo (`kits.toml` is a fixed path today). Optional: a "script kit" for users who don't
  want to write an MCP server, and categorical knobs.
- **Prerequisites before any optimization.** These keep an optimizer from "gaining" efficiency by
  loosening cuts or by firing on pileup in signal events:
  - truth-matched trigger bits;
  - an Offline fake/background-track metric;
  - a held-out sample to re-check the winning configuration.
- **Grid backend (section 7, started 2026-12-21):** TCT's runner sends jobs through the prodtools MCP
  (`submit_once` to outstage, nothing declared in SAM); timing stays local.
- **Pilot:** `tz_thresh` has three continuous parameters (clusterThresh, recoverWindow,
  chunkFitThresh) and a greedy TCT result to compare against.

Versions surveyed:

| Package | Version |
|---|---|
| analysis-mcp | v01_08_00 (e052ccc) |
| Mu2eBO | v00_18_00 (aa94c75) |
| surrokit | v01_03_00 (5ca4ef4) |
| prodtools | v03_07_00 (d85d9b3) |
| TCT | `main`, plus the `pr-builds` branch |

### Pre-PR findings (2026-12-20)

- **Study rules met by the TCT example** (listed in `docs/tct_kit.md`): name = file name; int knobs need
  fmt `{:.0f}` and arrive as floats; a constraint must name an objective (at most one), so `cpu_ratio` became
  a second objective; every `env_passthrough` variable must be set; the kit is local-executor only.
- **Timing noise is small when paired side by side.** 6 repeats of (baseline, tz_c1) timing pairs, launched
  together: point/baseline mean-time ratio 1.029, sd 0.015 (1.4%) per pair; absolute times moved ~15%
  between sessions (0.80 vs 0.93 ms) but the ratio did not. The earlier 5% estimate came from one pair at
  1.089, a ~4 sd outlier, so a single side-by-side pair per point is enough; `cpu_ratio` noise set to 0.02.
  **Superseded (2026-12-20, later):** in the real eval-point flow a point identical to the baseline (zero trigger
  gains/losses) gave `cpu_ratio` 1.072. The 1.4% held for 12 jobs launched together on a busy node; a lone pair on a
  quiet node scatters ~4-7% (CPU boost / placement, untested). `cpu_ratio` noise is now 0.05; finalists need
  repeated timing pairs before a CPU number is quoted.
- **PR split for analysis-mcp:** `tct-metrics` can go now; `trigger-signal-match` waits for ArtAnalysis#18
  and a Musing that contains TriggerMCMatch.

## 1. Current state

### 1.1 What TCT measures, and whether analysis-mcp has it

| TCT metric (module) | analysis-mcp |
|---|---|
| Trigger efficiency per path and per OR, over MC-triggerable events (`metrics/trigger.py:signal`); bits are not truth-matched | Yes: `trigger_efficiency` reruns the trigger, `trigger_efficiency_ntuple` reads it. Truth matching exists only on the uncommitted `trigger-signal-match` branch, and `TriggerMCMatch` is in no Musing. |
| Paired gain/loss between configs, McNemar z (`trigger.py:paired`, `explore.py`) | No |
| Background rate per path and OR: NoPrimary × 1/1695 ns × duty factor, plus the paired rate change (`trigger.py:background`) | Rate yes (`trigger_rate`, `trigger_rate_ntuple`); paired rate change no |
| Trade-off utility, efficiency − ΔR / `rate_cost_hz` (2000 Hz) | No |
| CPU per event over the studied paths' modules: mean, p90, p99 (`metrics/timing.py`) | Yes: `trigger_timing` |
| Offline levels found / reco / loose / quality with truth match; `trig_given_reco`; joint (`metrics/offline.py`) | No. `selection_efficiency_ntuple` is the closest, with no truth match, and nothing reruns reco. |
| Resolution: sigma68, tail fraction (\|dp\| > 1 MeV), bins in N(active) (`metrics/resolution.py`) | Partly: `momentum_resolution_ntuple` has sigma68, with no tail fraction or bins |
| Trigger efficiency vs truth p and nsh, 1D and 2D (`pr-builds`) | No. `trigger_efficiency_ntuple_binned` counts only events with a reco track. |
| Stage-of-loss: the filter where each lost event fails (`metrics/stage.py`) | No |
| Cosmic efficiency by e/μ and up/down (`metrics/cosmic.py`) | No |
| Comparison of detector conditions (`conditions.py`) | No (low priority) |

Missing from both packages:
- the Offline fake/background-track rate;
- calo trigger paths;
- an equal-rate comparison of configs.

Checks to make when porting:
- **Denominator.** TCT counts only MC-triggerable events; analysis-mcp's denominator must match.
- **Duty factor.** TCT uses 0.323 for 1BB, analysis-mcp 0.322.
- **Timing.** TCT counts only the studied paths' modules.

### 1.2 analysis-mcp workflow gaps

- **No thread limits.** `tools/mu2e_job.py` passes neither `--nthreads 1` nor BLAS/OpenMP limits. Mu2eBO's
  `[servers.anakit]` entry sets OPENBLAS/OMP to 1, but direct use of analysis-mcp does not.
- **No reco rerun.** Nothing runs digi → (retrigger) → reco with fcl overrides → EventNtuple. Only
  the trigger can be rerun.
- **One build per server.** The build (work area, Musing or tarball) is fixed when the server starts.
  There is no per-call build and no pairing of two builds.
- **No batch backend.** Each call runs one local job synchronously.

### 1.3 Mu2eBO (v00_18_00) and trigger/reco tuning

| Need | State |
|---|---|
| fcl-parameter knobs | Not available. Knobs reach only geometry lines and prodtools job-size params (`core/adapters/prodtools.py:47`). |
| Inputs from an arbitrary dataset or file list | Partly. Follow-up studies (`files_from: source:<step>`) read only another Mu2eBO point's outputs. |
| Per-point noise | Yes: `noise_rel_from` (#100). Needs a metric that carries the relative error. |
| Paired / common-random-number evaluation | No |
| Trigger rate, timing, Offline efficiency and resolution steps | No |
| Categorical knobs | No (`real` and `int` only) |
| Cheap screen, then full evaluation | By hand only (`mu2ebo fullsim … best:N`) |
| Single-evaluation and nominal runs | Yes: zero-knob studies, and an automatic nominal |
| Plug in an outside workflow | **Yes: native contract kits** (see section 3) |

## 2. What stays in TCT

TCT keeps the parts that build and run jobs. Mu2eBO would not reasonably take these on:

1. **Fixed event samples for every config**, which makes paired, low-noise comparisons possible.
2. **Re-digitization under a detector Condition.** It uses DB tables and UseStatus, refuses with the
   `redigi_ok` guard, and is backed by closure tests. Retrigger mode covers unchanged conditions.
3. **Composing fcl fragments.** A Setting has a scope (trigger / reco / both) and may use
   `requires`, `group`, `reco_base`, `ntuple_base`, `offline_branches` and `std_path_ends`.
4. **Two builds compared on the same events** (`Config.musework`, `pr-builds`).
5. **Comparable CPU timing.** All timing runs as one local batch on one node; grid nodes vary in speed.
6. **Discrete exploration.** Greedy selection with paired significance tests and the rate trade-off.
7. **Regression and provenance:** `tct check`, caching by fcl hash, git hashes plus a dirty flag, and
   a cross-check against TrigReport.

Most TCT studies so far evaluate a single change: conditions in `reduced_tracker` v01 and v02, code
in Omar's joint seeding and RMHF, and discrete HelixML variants. Only scans such as `tz_thresh` are
searches over continuous parameters, and only those need Mu2eBO.

## 3. Design: `tct-kit`, a native Mu2eBO contract kit

### 3.1 The contract

This section is from `core/contract.py`, `tests/toykit.py` and `wiki/drivers/contract-engine.md`.

| Tool | Input | Returns |
|---|---|---|
| `submit` | `name`, `params`, `files`, `inputs` | `{handle}`; the same name with the same arguments must return the same handle (idempotent) |
| `status` | handle | state: `working`, `completed`, `failed` or `cancelled` |
| `results` | handle | `{metrics, files, metadata}`; metrics are flat floats, and a missing or non-finite required metric fails the step |
| `check`, `describe`, `cancel` | — | optional; `describe` returns `{params, metrics, accepts_lists}` |

A kit is declared in `kits.toml` with:
- `command`, `env_passthrough` and `set`;
- `study_keys` and `fixed_keys` (each typed as string / number / positive_int / fraction / flag / path);
- `accepts_lists`, `check`, `executors`, `launch_stagger_s`, `poll_s` and `timeouts`.

Every key is required. The MCP SDK passes only a short list of environment variables to a child
process, so any others the kit needs must be named in `env_passthrough`.

### 3.2 The tct-kit server (in this repo, e.g. `trkcondtuning/kit_server.py`)

- **Study keys:** `tct_study` (the base study name), plus `tct_workdir` if it can't come from the environment.
- **Fixed keys:**
  - `template`: names a *parametric Setting*, an fcl fragment with `{knob}` placeholders kept in the study file;
  - `sample_set`: `tune` or `holdout`;
  - `bkg_groups`: an optional subset of background groups, for a cheap screen;
  - `kinds`: which job kinds to run, e.g. `trig,timing` or `trig,offline`;
  - `cores`.
- **params:** the knob values, filled in from the study's step `params` mapping.
- **`submit`:**
  1. Render the template with the knob values into a Setting, and build `Config = baseline + Setting`.
  2. The handle is the config hash, which keeps `submit` idempotent by construction.
  3. Start a detached `tct run` for that config with `--cores N`. Use `setsid nohup`, so the run
     survives a server restart.
  4. The nominal/baseline jobs are cached and run only once.
- **`status`:** the TCT job status files for that config, mapped to the four contract states.
- **`results`:** metrics computed through analysis-mcp `tools/` (plain Python, no MCP layer) once
  section 4.1 is ported:
  - `eff_or`, `eff_or_rel_err`, using the **paired** σ relative to the baseline;
  - `rate_or_hz`, `rate_or_rel_err`;
  - `utility = eff_or − rate_or_hz / rate_cost_hz`, and `utility_rel_err`;
  - `cpu_mean_ms`, `cpu_ratio` (relative to the nominal);
  - with `offline` in `kinds`: `offline_quality_eff`, `sigma68`, `tail_frac`, and later `fake_rate`.
  - `files` lists `summary.json` and `report.md`.
- **`check`:** a dry run that renders the fcl and runs `tct run --dry-run`.
- **`describe`:** the parameter and metric names.

The errors must be relative, because `noise_rel_from` takes relative errors. **Do not** make a
paired difference (Δeff) the objective, since its relative error blows up near zero. Report the
efficiency or the utility itself, with relative error = paired σ / value. That keeps the
common-random-number noise reduction.

**Cores.** Mu2eBO keeps q points running at once. The TCT runner is node-aware: it counts the user's
other mu2e processes, so concurrent points limit themselves. Check this with q = 2–4 before relying
on it. The 20-core total includes everything.

**Timing comparability.** Points run at different times, so the node load differs. Options:
- (a) rerun nominal timing in the same batch as each point and return `cpu_ratio`; this is
  preferred, and costs one 16k-event timing job per point;
- (b) make CPU a loose constraint only, and re-time the finalists together at the end.

### 3.3 Example study (sketch; check the keys against Mu2eBO `mode_specs/README.md`)

```json
{
  "schema": 2, "name": "tct_tz_thresh_bo",
  "knobs": [
    {"name": "cluster_thresh", "type": "real", "min": 0, "max": 1},
    {"name": "recover_window", "type": "real", "min": 0, "max": 1},
    {"name": "chunk_fit_thresh", "type": "real", "min": 0, "max": 1}
  ],
  "geom": null,
  "kits": {"tct": {"tct_study": "tz_thresh_2026_12"}},
  "evaluate": [
    {"name": "tct", "kit": "tct",
     "fixed": {"template": "tz_thresh", "sample_set": "tune", "kinds": "trig,timing", "cores": 8},
     "params": {"cluster_thresh": "cluster_thresh", "recover_window": "recover_window",
                "chunk_fit_thresh": "chunk_fit_thresh"}}
  ],
  "objectives": [
    {"name": "utility", "metric": "tct.utility", "direction": "max", "transform": "none",
     "noise": 0.002, "noise_rel_from": "tct.utility_rel_err"}
  ],
  "constraints": [{"metric": "tct.cpu_ratio", "max": 1.2}],
  "nominal": "tct_tz_thresh_nominal"
}
```

The knob ranges here are placeholders. A Pareto variant could use `eff_or` (max), `rate_or_hz`
(min, log10) and `cpu_ratio` (min) with the `qnehvi` picker. In both forms the rate is a cost, not a
hard cap.

### 3.4 Validating the winner

Once the campaign ends, rerun the best configuration with `sample_set = holdout` on disjoint file
lists, and report those numbers; the search fitted to the tuning events. The holdout samples need a
second set of TCT sample lists.

## 4. Work items

### 4.1 analysis-mcp (Mu2e/analysis-mcp)

| # | Item | Priority |
|---|---|---|
| A1 | **Done** (`tct-metrics` 99e628c). Thread limits in `mu2e_job.py`: `--nthreads 1 --nschedules 1`, OPENBLAS/OMP/MKL = 1 | P0 |
| A2 | Rebase and commit `trigger-signal-match` (truth-matched `trigger_efficiency`); get `TriggerMCMatch` into a Musing | P0 |
| A3 | **Done** (fb4c69c; closure with TCT `offline.py` on a real CeM EventNtuple of 8212 events: all level, trigger and joint counts identical). `offline_efficiency_ntuple`: TCT's truth-matched levels, `trig_given_reco` and joint; ported from `metrics/offline.py` | P1 |
| A4 | **Done** (7ea1e58, `paired_comparison_ntuple`; utility left to TCT eval-point). Paired comparison against a reference ntuple or trigger bits: gain, loss, z for efficiency; ΔR ± σ for rate; utility | P1 |
| A5 | Reco-rerun analysis: digi → (retrigger) → reco with `fcl_overrides` → EventNtuple | P1 |
| A6 | **Done** (5409eb1; `tail_fraction` and `bins`). Resolution: tail fraction, bins in p and N(active); optional core fit | P2 |
| A7 | Trigger efficiency vs truth over all MC-triggerable events, 1D and 2D | P2 |
| A8 | Stage-of-loss | P2 |
| A9 | Cosmic efficiency by species and direction; Offline fake/background-track rate (new in both packages) | P2–P3 |
| A10 | Per-call build or work area, or a documented two-server pairing recipe | P3 |

### 4.2 TCT (this repo)

| # | Item |
|---|---|
| T1 | Make `metrics/*` call analysis-mcp `tools/` for A3/A4/A6/A7. **Pass criterion:** `tct check` reproduces the committed `reduced_tracker_2026_10` and `run1a_joint_reco_2026_12` references. |
| T2 | Switch the trigger bits to truth-matched ones (after A2); compare against the unmatched ones on one study |
| T3 | Offline fake/background-track metric on NoPrimary and cosmic samples (after or alongside A9) |
| T4 | **Done** (2026-12-19). Parametric Settings: an fcl template plus a parameter dict, giving a Setting and a stable hash (`study.SettingTemplate`; `tz_thresh` template) |
| T5 | **Done** (2026-12-19; faked-job tests and a dry run, no real jobs yet). `tct eval-point`: one config in, a metrics JSON out; the core of the kit |
| T6 | **Done** (2026-12-19; see `docs/tct_kit.md`). `tct-kit` MCP server (section 3.2), copying the structure of Mu2eBO `tests/toykit.py`. The handle is the submitted name (contract); `cpu_ratio` is vs the baseline |
| T7 | Holdout sample lists and `sample_set` support |
| T8 | Merge `pr-builds` (musework, bins, plots) into `main` first, so the kit has two-build pairing |

### 4.3 Mu2eBO (Mu2e/Mu2eBO), generic changes only

| # | Item |
|---|---|
| B1 | **Done** (`external-kits-path` ea524ef, `MU2EBO_KITS_PATH`, absolute file paths; the full suite had 3 failures, none caused by the change: test_activate fails on origin/main too, and the timing and publish tests pass when run alone). **Kit registry outside the repo.** Read more `kits.toml` files from an environment path (e.g. `MU2EBO_KITS_PATH`), with the same validation and refusal of name clashes. Today a kit means editing the repo's `kits.toml`, and one bad entry breaks every command. |
| B2 | *(Optional)* A generic **script kit**: a native kit that runs a user command per point, with params as JSON in and metrics as JSON out, so users can plug in a script instead of an MCP server |
| B3 | *(Optional)* Categorical knobs, if discrete choices should be searched rather than left to TCT's greedy step |
| B4 | **Done** (2026-12-20, the TCT example passes `mu2ebo check`). Check that `geom: null` works for a study whose steps all run on a non-geometry native kit |

Toykit is the only native kit so far, so `tct-kit` would be the first production user of the route.

## 5. Phases

1. **Prerequisites:** A1, A2, T8.
2. **Metrics in one place:** A3, A4, A6, then T1 (closure with `tct check`), then T2.
3. **Kit:** T4, T5, T6, plus the B1 upstream PR. A first local test runs a tiny toy study through the
   kit (e.g. one knob, `bkg_groups` = 1).
4. **Pilot:** the `tz_thresh` BO study. Compare against TCT's greedy result and a grid scan, then
   re-check the winner on the holdout sample (T7).
5. **Offline tuning:** A5, T3 and A9. Do not optimize Offline efficiency until a fake-track constraint
   exists.

## 6. Open questions

- ~~Timing per point: (a) re-time the nominal with every point, or (b) re-time only the finalists?~~
  Answered 2026-12-20: (a), one side-by-side pair per point, but its scatter is ~4-7% (not 1.4%, see the
  pre-PR findings), so re-time the finalists with repeats as well.
- Should `tct-kit` live in TCT, or as a separate small repo that imports TCT?
- How many parameters (dimensions) are practical per study, given the cost of a trigger-only point
  (signal 3 × 10k events + 200k background microbunches + timing)? Measure the time per point in the
  pilot.
- Should the TCT greedy exploration stay for discrete candidates, with BO run on top for continuous
  parameters, or should both be one Mu2eBO study with categorical knobs (B3)?

## 7. Grid backend: TCT jobs through the prodtools MCP (approach A, added 2026-12-21)

### 7.1 Why, and the choice

The pilot (2026-12-20) ran 40 points in 2 h 15 min on 15 local cores, and its utility resolution was
limited by background statistics (about 68 triggered NoPrimary events per point). Studies with many
knobs need about 10 evaluations per knob, many points per round and several times more background.
That does not fit the 20-core interactive node.

Mu2eBO's own grid path is its `prodtools` kit (`core/adapters/prodtools.py`). It drives the prodtools
write and read MCP servers (`push_cnf` / `run_submissions` / `run_status`) for production-style steps:
code tarball + `dsconf`, knobs only on geometry and job size, outputs to SAM-declared datasets. It has
no fcl-parameter knobs, no arbitrary input lists and no paired evaluation.

- **Approach A (chosen):** TCT's runner gets a second backend that sends its jobs through the prodtools
  MCP. Mu2eBO keeps calling `tct-kit` unchanged; only where the mu2e jobs run changes. Everything in
  section 2 stays in TCT.
- Approach B (rejected): teach Mu2eBO's prodtools kit fcl knobs and paired analysis. It would duplicate
  TCT's fcl composition and pairing.

### 7.2 Constraints

- **No SAM declarations of any kind** for TCT runs: no datasets, no definitions, no file declarations.
  Use prodtools `submit_once` with `outloc` = `outstage` (outputs to a scratch directory, nothing
  declared; see prodtools `mcp/SUBMIT.md`, "Try something without touching SAM"). Check whether
  `submit_once` declares the job package (cnf) itself; if it does, that has to be solved in prodtools
  before TCT uses it.
- **Inputs as explicit file lists** (TCT's `samples/*.txt`), passed as xrootd URLs. No SAM definition
  made to wrap them.
- **The code is a private build.** It goes as a `muse tarball` of the TCT work area (`Config.musework`),
  made once per build hash and reused.
- **Talk to prodtools through MCP**, using the stdio servers of a prodtools checkout found from the
  environment (e.g. `TCT_PRODTOOLS`, falling back to `MU2EBO_PRODTOOLS`). No personal paths in code.
- **Timing stays local.** `cpu_ratio` needs the baseline and the point side by side on one node. On the
  grid backend, `kinds=trig` (and later `reco`) runs on the grid; timing runs as a separate local
  stage, mainly as repeated pairs for finalists.
- **Each `desc` + `dsconf` is used once** (prodtools rule). Derive the dsconf from the job's hash plus an
  attempt number, so a resubmission gets a new name.

### 7.3 Design sketch

- **Same job unit.** A TCT `Job` is a directory with `job.fcl`, `inputs.txt` and `cmd.sh`, cached by
  hash. The grid backend takes the same `submit(jobs) -> results` interface as `Runner`.
- **Grouping.** One `submit_once` per (config, sample) batch, one grid job per TCT job (a signal file or
  a background group), if prodtools entries allow per-job input lists. Otherwise one run per TCT job.
- **Outputs back into the job directory.** When `run_status` says `done`, copy each job's outputs
  (art log and the trigger/ntuple files TCT reads) from `outstage` into the TCT job directory and write
  `status.json` as the local runner does. `explore`, `evalpoint` and the cache then work unchanged.
- **Failures.** `submit_once` has no recovery: resubmit failed jobs under a new dsconf, up to a limit,
  then fail the point with a clear error. `unknown` from `run_status` is never a failure.
- **Selection.** A `--backend local|grid` option on `run`/`eval-point` and a study or kit setting; the
  kit server passes it through. Mu2eBO's executor check for native kits then needs `grid` allowed for
  `tct-kit` (`kits.toml` entry).
- **Credentials.** Kerberos ticket and token as prodtools needs them; a clear error when missing.

### 7.4 Work items

| Id | Item |
|---|---|
| G1 | **Done 2026-12-21 (7.6).** Survey prodtools `submit_once` / `run_status` / entry JSON: per-job input lists, user fcl, code tarball, outstage layout, whether anything touches SAM. Record the findings here. |
| G2 | **Done** (`gridmcp.py`). Minimal MCP client in TCT for the prodtools stdio servers (spawn, initialize, call one tool), path from the environment. |
| G3 | **Done** (`gridentry.py`; relies on prodtools changes P1, P2, see 7.6). Entry JSON writer: a TCT job batch -> a prodtools entry (fcl, inputs, tarball, outstage). |
| G4 | **Done** (`gridrunner.py`). Grid backend with the `Runner` interface: submit, poll, fetch outputs, write status, resubmit. |
| G5 | **Done** (`tests/test_grid.py`). Unit tests with a mocked MCP client (no grid, no local mu2e jobs). |
| G6 | Grid smoke test, **only after the user approves it**: one signal file and one background group for the baseline config, compared with the cached local results (same trigger bits). **Ran 2026-12-21 (s2_loss, CeM f000 + NoPrimary g00; /scratch/mu2e/users/$USER/tct/grid_smoke).** All grid jobs succeeded, but TCT resubmitted them 3x and failed them: run_status `outputs` lists only nts, so `_fetch` found no log (fixed: `_files_of` also lists the outstage job dir). Re-fetched attempt 1 with the fix and compared with tz_thresh_2026_12 (same fcl/inputs): NoPrimary g00 identical (20000 events, 46 branches, all 42 TrigReport paths); CeM f000 identical on all 1998 shared events, but the grid job ran the whole file (8183 events): the `-n 2000` cap in grid.fcl is overridden by prodtools' appended `source.maxEvents: 2147483647`. Entry `events` (uncommitted gridentry change) is rejected by prodtools for RootInput (`--events-per-job is not compatible`): needs a prodtools change (allow events_per_job for RootInput; jobdef.py already applies it). **Rerun 2026-12-21 with TCT 8d3fb16 + prodtools-tct 3c18d5d (CeM f000 only, wd_cap):** ok on the first attempt, 201 s submit-to-done, job log `source.maxEvents: 2000`; vs local: 1998/1998 events in the same order, all 46 branches and all 42 TrigReport paths identical. Open: `status.json` node/host/cpu are null (parse_node finds nothing in the grid log). |
| G7 | **Done in TCT** (`--backend` on `run` / `eval-point`, kit param `backend`); Mu2eBO side in 7.8. `--backend` in the CLI and `tct-kit`; `kits.toml` / Mu2eBO executor for `grid`. |
| G8 | **Done.** Docs: `docs/tct_kit.md`, PLAN.md item 7 ("local runner only") updated. |

### 7.5 Open questions

- Grid latency per round versus Mu2eBO batch size `q`: how large must `q` be for the grid to pay?
  Check how Mu2eBO's pickers behave at q = 10-50.
- Muse tarball size and upload per build; where the tarball lives.
- Whether outputs should stay on pnfs scratch and be read there (no copy) once TCT's readers accept
  remote paths.

### 7.6 G1 findings (2026-12-21)

Source: prodtools checkout (`$TCT_PRODTOOLS`), read-only survey; the two servers' `--check` pass, and one
read-only `run_status` of a nonexistent run came back as `{"error": {"kind": "not_found", ...}}` (a refusal
is a normal reply with an `error` block, not an MCP error; `GridError.kind` carries it).

**SAM-free: yes for `submit_once` with outstage.**
- `submit_once` is `json2jobdef --once` (`mcp/src/prodtools_mcp_write/tools.py:377-422`, run_as="self" only).
  `utils/json2jobdef.py:891-1003`: "Nothing reaches SAM, the cnf included": the cnf ships with the jobs
  (`-f dropbox://`), no ledger, no recovery; every `outloc` must be `outstage` (`:924-933`).
- Worker: `utils/runmu2e.py:341-399` outstage outputs are copied to `$MU2EGRID_WFOUTSTAGE/<cluster>/<proc>/`
  and never reach pushOutput; the log is copied the same way (`:466-467`); `dir:` inloc sets
  `track_parents=False` (`:962`), so no SAM lookup of inputs either.
- Code tarball: `code` entries (no `simjob_setup`) are accepted by `submit_once` (`tools.py:109-136`,
  `_code_setup`; `push_cnf` refuses them). A private `muse tarball` works, unpacked once per sha256 under
  `/exp/mu2e/data/users/$USER/prodtools/code/`. Writing the tarball under the work directory is fine.
- `run_status(name, user)` (`mcp/src/prodtools_mcp/tools/runs.py:60-120`): `running`, `done`, `short` (with
  `jobs.failed`, `jobs.exit_codes`), `unknown` ("not a failure", `:113-117`), `failed`; `outputs` maps job
  index -> files under `<outstage>/<cluster>/<proc>/`, capped (`INDEX_CAP`); TCT falls back to listing the
  directory. Max 10000 jobs per entry. Name = `cnf.<user>.<desc>.<dsconf>.0`; a desc+dsconf pair is single-use
  per user, also after a failed attempt (`SUBMIT.md`, "Things that bite").
- Outputs: a TFileService file named like `nts.owner.<desc>.version.sequencer.root` is templated into the
  output list (`utils/jobdef.py:500-503`, `_replace_placeholders`), so `ana.root` must be renamed in the grid fcl.

**Update 2026-12-21: P1 and P2 are implemented on prodtools branch `tct-abs-inputs-local-fcl`
(not yet merged; see below for the shape TCT now sends).** P1: under a `dir:` inloc an input may be an
absolute path (under the dir: path) or a URL; TCT uses inloc `dir:/pnfs/`, so the worker streams the
/pnfs paths via xrootd (an inloc of `dir:/` would have read them as POSIX paths, which fails on the
grid). Sequencers come from basenames; `check_inputs` stats the absolute paths. P2: an opt-in entry key
`"fcl_embed": true` embeds an absolute, local `fcl` instead of `#include`-ing it; without the key nothing
changes. The original findings follow; the `dir:/` and "absolute fcl is embedded" shapes in them are
superseded by the above.

**Blockers (nothing declared to work around them; the minimal prodtools change is given).** TCT's code is
written against this intended interface; G6 cannot run until both exist.
- **P1, explicit input lists without SAM.** `input_data` keys are SAM dataset names resolved by a SAM query
  (`json2jobdef.py:198-246`, `_write_sam_inputs`; a query of existing data is a read, not a declaration, but it
  returns the whole dataset, not TCT's subset, e.g. the holdout files 6-12). The SAM-free shape is `dir:<path>`
  inloc with bare basenames (`:187-196`), joined literally to one directory (`utils/file_resolver.py:498-503`);
  dCache keeps a dataset's files in hashed subdirectories, so one `dir:` cannot name them, and
  `inloc "dir:/"` would give `//pnfs/...`. *Change:* in `FileResolver.locate`/`url`, under a `dir:` inloc
  a filename that starts with `/` is used as is. TCT then sends `inloc "dir:/"` and `input_data`
  {absolute /pnfs path: merge_factor}. Unchecked: whether the sequencer derivation (`apply_sequencer_suffix`,
  `job_common.sequencer`) accepts path-shaped inputs; the same patch must keep basenames there.
- **P2, a custom fcl.** `fcl` is only `#include`d into `template.fcl` (`utils/prod_utils.py:175-215`) and the
  worker resolves it on the tarball's FHICL_FILE_PATH (`json2jobdef.py:573-626`, `jobdef.py` embeds `template.fcl`,
  not an expanded fcl). TCT's per-point fcl lives in the job directory (settings rendered from fragments, found
  through `MU2E_SEARCH_PATH`), which a worker cannot see, and rebuilding a code tarball per point is not
  workable. *Change:* an absolute `fcl` path to an existing local file is embedded verbatim instead of included.
  TCT writes a self-contained `grid.fcl` (`fhicl-dump job.fcl` + the renamed TFileService output).
- Not blockers, to confirm in G6: merge-type jobs without `events`; the job's art stdout log is
  `log.<owner>.<desc>.<dsconf>.<seq>.log` on outstage and carries the TrigReport; all jobs of an entry share one
  merge factor (TCT groups jobs by input count, so the shorter last background group is its own entry).

### 7.7 Variable node speed (grid nodes differ by several x)

Design (all in `gridrunner.py`, configurable through `GridConfig` / `TCT_GRID_*`):
1. **Job size and stragglers.** A point finishes with its slowest job, so background is split finer on the
   grid: `files_per_job` (`TCT_GRID_FILES_PER_JOB`) replaces the study's `ngroups` (`jobs._split`; the runner
   attribute `bkg_files_per_job` is read by `jobs.run`). Signal jobs are already one file each. Job
   directories of a finer split differ from the local ones (`g00..gNN`): use a separate `--workdir` per
   split, or stale directories are summed.
2. **Requested lifetime.** `expected_lifetime` = median local wall time per input file of finished *local*
   jobs of the same (kind, sample) in the work directory (status.json `seconds` and `inputs.txt`; grid jobs are
   excluded) x files x `slow_factor` (default 4, `TCT_GRID_SLOW_FACTOR`), at least 1 h; with no local
   measurement, a 12 h fallback and a printed note. Memory (default 4000MB) cannot be derived: the local runner
   does not record peak memory. A resubmission multiplies memory and lifetime by `retry_scale` (1.5); jobs killed
   for exceeding either are ordinary failures (nonzero exit code in `run_status`) and are resubmitted.
3. **A slow job is not a failed job.** No wall-clock failure. A batch is only reported stalled `stall_s` after
   submission (default 72 h, `TCT_GRID_STALL_H`): its jobs fail with a "stalled" reason, the run is not
   cancelled and a later `submit()` adopts it. `unknown` and transient `run_status` errors keep polling;
   `auth_expired` stops (never retried). Not implemented: duplicating stragglers (second copy of the slowest
   jobs under a new dsconf, first result wins); the batch/state layout allows it.
4. **No grid timing as a metric.** `cpu_ratio` and every timing metric come only from the local `timing` kind
   (`GridRunner` sends non-grid kinds to the local runner; `GRID_KINDS = ("trig",)`). status.json of a grid job
   has `backend: "grid"`, `run`, `attempt`, `tries`, `index`, `seconds` (wall since submission, informative) and
   `node` {host, site, cpu} parsed best-effort from the job log (`gridentry.parse_node`; whether the jobsub log
   carries them is for G6 to show). Local-measured seconds ignore `backend: grid`.
5. **Mu2eBO polling and stall limits** (Mu2eBO-kits worktree; not edited):
   - Steps (`core/scheduler.py:340-368`): `status` is polled until a terminal state, at the kit's `poll_ms` hint
     clamped to `poll_s` from kits.toml; there is no age limit on a point. The only per-call limits are the kit's
     `timeouts` (per tool call, not per point). `UNKNOWN_LIMIT_S = 6 h` (`core/adapters/prodtools.py:52`) belongs
     to the prodtools adapter, not to native kits. `graph/pool.py:32-37` `STALL_WARN_S = 24 h` only upgrades a
     heartbeat to a WARNING (REPORT-ONLY, `:48`); it never abandons a child. A slow but healthy grid point is
     not abandoned.
   - `progress {done,total,ok}` is written for the dashboard only (a missing update shows the step as stalled,
     it does not stop it). tct-kit reports it from the runner's `[n/total]` lines (grid: one line per finished
     grid job) and keeps `state: "working"` while any job is out. The local timing runner's own `[n/m]` lines
     share the counter (open, cosmetic).
   - `--q`: `graph/pool.py` `run_rolling` keeps `q` points in flight and refills as each finishes
     (asynchronous, with a launch stagger of `launch_stagger_s`), so uneven point latency costs little; the
     closed-loop *barrier* only waits for the whole graph run. Point it at q large enough that the grid, not
     the pool, is the limit.

### 7.8 Mu2eBO side of `--backend grid` (notes only)

- tct-kit is a native kit in `kits.toml` (`executors = ["local"]` today). For the grid backend: add `"grid"` to
  `executors` (`core/kit_config.py:32` fields; `core/contract.py:357-375` `executor_problems` refuses a kit
  without the executor), or keep `local` and select the backend by param `backend: "grid"` / `TCT_BACKEND=grid` in
  the kit's `set`. Mu2eBO's `--executor` is not passed to a native kit (`core/contract.py:316-335`), so TCT
  cannot see it: the study's fixed key `backend` (or the env) is the switch.
- The kit server's environment needs: `TCT_PRODTOOLS` (`= ${MU2EBO_PRODTOOLS}` in `set`), and in
  `env_passthrough` `KRB5CCNAME`, `XDG_RUNTIME_DIR`, `JOBSUB_DROPBOX_SERVER_LIST` (as the prodtools write server in
  `kits.toml`; each listed variable must be set). Native kits get `requires_kerberos=False`
  (`core/kit_registry.py`, native block), so `--executor grid` will not check the ticket: tct-kit's `check`
  should do it (open item) or Mu2eBO should read a per-kit flag from kits.toml (generic change).
- The kit's detached child inherits the server's environment, so the same variables reach `tct eval-point`.

### 7.9 G6 smoke test (ran 2026-12-21; results in the G6 row above)

Preconditions: prodtools changes P1 and P2 merged in the checkout `$TCT_PRODTOOLS` points at (or a branch of
it); `getToken` and `klist` valid; `pyenv ana 2.8.0` with `TCT_PRODTOOLS` set; the baseline of the study already
evaluated locally (cached trigger bits in its work directory). Use a fresh `--workdir` for the grid run and the
same study / configuration; nothing is declared in SAM (outstage only).
1. `tct run` has no per-job filter, so use the Python API (under `pyenv ana 2.8.0`): `jobs.run(study, [baseline],
   ["trig"], wd_grid, GridRunner(wd_grid, ProdtoolsClient(), local=None), samples=[sig, bkg],
   job_filter=lambda j: j.name in ("f000", "g00"))`: one signal file (1 grid job) and background group g00.
2. Dry run first: `tct run ... --backend grid --dry-run` lists the batches without a client.
3. Expected grid calls: 2 `submit_once` (`run_as="self"`, entries with `outloc {"*.root": "outstage"}`), `run_status`
   polls; no `push_cnf`, `run_submissions`, `run_local`. Read the entry JSON in `<wd>/grid/<batch>/entry.a1.json`
   before the first submit and confirm `code`, `fcl`, `input_data` and the 1 file / 1 group inputs.
4. Compare with the cached local results of the same two jobs: `ana.root` run/subrun/event of both runs identical
   and the trigger bits equal event by event (a tolerance of 0 for trigger decisions, the helices should be
   bit-identical because the same code and inputs are used); the TrigReport counts in `job.log` equal.
5. Record, to size the production use: queue time, run time and requested lifetime of each job, the worker
   node/CPU found in `status.json`, outstage size; and check that `ls <outstage>` shows only the expected files.
