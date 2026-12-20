# tct-kit: TCT as a Mu2eBO native contract kit

`trkcondtuning/kit_server.py` (`bin/tct-kit`) is an MCP server (stdio) that implements Mu2eBO's native
kit contract (`submit` / `status` / `results` / `check` / `describe` / `cancel`) on top of
`tct eval-point` (`trkcondtuning/evalpoint.py`). Mu2eBO needs no TCT code and no change except the generic
`MU2EBO_KITS_PATH` registry: any user can add a kit of their own the same way.

## Pieces

- **Parametric settings** (`study.SettingTemplate`): an fcl fragment with `{name}` placeholders plus
  `Param(name, "real"|"int", min, max, nominal)`; a study lists them in `Study(templates=[...])`.
  `template.render(values)` gives an ordinary `Setting` named `<template>-<hash of the canonical values>`.
  Pilot: `TZ_THRESH` in `studies/tz_thresh_2026_12.py` (clusterThresh, recoverWindow, chunkFitThresh of the
  shared `TrigTZClusterFinder`; applied after the baseline's `s2_loss` include).
- **`tct eval-point`**: Config = study baseline + rendered setting; the jobs run through the normal runner
  (cached by job key, the baseline's jobs shared by all points); one JSON of flat metrics.

```bash
tct eval-point tz_thresh_2026_12 --template tz_thresh \
    --param cluster_thresh=12 --param recover_window=50 --param chunk_fit_thresh=6 \
    --kinds trig,timing --bkg-groups 4 --cores 8 [--out point.json]
tct eval-point tz_thresh_2026_12 --template tz_thresh --params-json '{"cluster_thresh": 12, ...}' --dry-run
tct eval-point STUDY --template T --param ... --submit        # detached; prints {"handle": ...}
tct eval-point STUDY --status HANDLE      # state working|completed|failed|cancelled, progress, message
tct eval-point STUDY --results HANDLE     # {metrics, files, metadata}
```

  State lives in `<workdir>/evalpoints/<handle>/` (request.json, state.json, eval.log, results.json).
  The handle hashes the study, the config's job keys, kinds, sample set and `bkg_groups` (not `cores`).
  `--sample-set holdout` needs `Study.holdout_samples` (disjoint inputs, distinct sample names) and refuses
  clearly without them (none are defined yet: plan item T7).

## Metrics (all finite floats; relative errors are paired sigma / |value|)

| name | meaning |
|---|---|
| `eff_or`, `eff_or_rel_err`, `eff_or_err`, `eff_or_baseline` | efficiency of the OR of all objective paths of the MC-triggerable events, mean over signal samples; paired (McNemar) sigma sqrt(gain + loss)/N vs the baseline, at least 1 event |
| `rate_or_hz`, `rate_or_rel_err`, `rate_or_err_hz`, `rate_or_baseline_hz` | total background rate of the OR of the rate paths, paired error on the same microbunches |
| `utility`, `utility_rel_err`, `utility_err`, `rate_cost_hz` | `eff_or - rate_or_hz / rate_cost_hz` (`study.explore.rate_cost_hz`); errors of the two terms in quadrature |
| `cpu_mean_ms`, `cpu_mean_ms_baseline`, `cpu_ratio` | with `timing`: mean CPU per event of the studied paths' modules, point vs baseline (first background sample, `study.timing_events` events) |
| `offline_quality_eff`, `offline_quality_eff_rel_err`, `offline_reco_eff`, `sigma68`, `sigma68_baseline`, `tail_frac` | with `offline` |

Use `utility` (or `eff_or`) as the objective with `noise_rel_from` = its `_rel_err`; do not use a paired
difference as the objective (its relative error blows up near zero and the common-random-number gain is
kept anyway).

## Registering the kit with Mu2eBO

`docs/examples/tct_kits.toml` is the entry (validated with Mu2eBO's `load_external_kit_configs`);
`docs/examples/tct_tz_thresh_bo.json` is a study that passes `mu2ebo check --executor local` with Mu2eBO
v00_19_00 plus the `MU2EBO_KITS_PATH` change (2026-12-20; not yet run as a campaign).

```bash
source /cvmfs/mu2e.opensciencegrid.org/setupmu2e-art.sh; pyenv ana 2.8.0   # has mcp 2 + numpy/uproot
export TCT_KIT_PYTHON=$(pyenv which python3) TCT_ROOT=<this repo> TCT_MUSEWORK=<muse work area of the study>
export TCT_WORKDIR=<base of the TCT work directories>
export MU2EBO_KITS_PATH=$TCT_ROOT/docs/examples/tct_kits.toml
cd <Mu2eBO checkout>; source activate.sh
bin/mu2ebo check $TCT_ROOT/docs/examples/tct_tz_thresh_bo.json --executor local
```

Mu2eBO study rules that the TCT example had to follow:
- the study `name` must equal the file name (hence `tct_tz_thresh_bo.json`);
- int knobs need a float format (`"{:.0f}"`, not `"{:d}"`), and their values reach the kit as floats (`17.0`):
  `study.Param.check` turns an integral float into an int;
- a constraint must name an objective (at most one), so `cpu_ratio` is a second objective (`min`, constraint
  `max` 1.2) rather than an extra metric;
- every variable in `env_passthrough` must be set, or the kit is not started: list only the ones you set;
- the kit runs only with `--executor local`.

- **Interpreter**: serving needs the `mcp` package (`mcp.server.mcpserver`, mcp >= 2; mcp 1.x FastMCP is a
  fallback). rootana 2.5.0 has no `mcp`; ana 2.8.0 does (ana 2.7.0 has mcp 1.x). The TCT core and `KitStore`
  import without `mcp`. The kit starts `tct eval-point` with its own interpreter; mu2e jobs run in the muse
  environment `env.py` builds, never in this one.
- **params**: study key `tct_study`; fixed keys `template`, `sample_set` (tune), `kinds` (trig), `bkg_groups`,
  `cores` (8), `tct_workdir`; every other key is a template parameter (all of them, no extras). `describe`
  lists the parameter names of every study file that defines a template (or `$TCT_KIT_STUDIES`).
- **handle = name** (contract); same name + same params -> same point; other params under a used name refused;
  `files` / `inputs` must be empty. `check` renders and validates (params, bounds, template, sample lists,
  the generated fcls) without starting a process; `cancel` SIGTERMs the detached process group, whose runner
  kills its jobs.
- **Cores**: each point's runner is node-aware (counts the user's other mu2e processes against `cores`); with
  q concurrent points the sum still obeys the 20-core limit through that count. Verify with q = 2-4.
