"""
tct: command-line interface.

  tct run STUDY [--configs C ...] [--kinds trig offline stage timing] [--samples S ...]
                [--cores N] [--workdir WD] [--keep-art] [--dry-run] [--allow-mixed]
                [--no-node-aware] [--backend local|grid]
  tct status STUDY [--workdir WD]
  tct fcl STUDY --config C --kind K --sample S [--workdir WD]
  tct eval-point STUDY --template T (--param k=v ... | --params-json J) [--kinds trig,timing,offline]
                [--sample-set tune|holdout] [--bkg-groups N] [--cores N] [--dry-run] [--out FILE]
                [--submit | --status HANDLE | --results HANDLE] [--backend local|grid]  (trkcondtuning.evalpoint)
  tct explore STUDY [--phases reco trigger] [--cores N] [--no-node-aware]   (trkcondtuning.explore)
  tct evaluate STUDY [--configs ...]             (trkcondtuning.report)
  tct report STUDY [--configs ...]               (trkcondtuning.report)
  tct check STUDY --reference summary.json       (trkcondtuning.report)
  tct conditions STUDY [--configs ...] [--add OTHER_STUDY:CONFIG ...] [--run N]
                                                 (trkcondtuning.conditions: tracker tables, gain,
                                                 response; re-digitization validity vs nominal)
STUDY: a study file or a name under studies/.
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
from typing import List, Optional

from . import env as envmod
from . import fclgen, jobs
from .runner import Runner, read_status
from .study import Config, Study, load_study

ALL_KINDS = list(jobs.KINDS)


def default_workdir(study: Study) -> str:
    base = os.environ.get("TCT_WORKDIR")
    if base:
        return os.path.join(base, study.name)
    user = os.environ.get("USER") or getpass.getuser()
    return f"/exp/mu2e/data/users/{user}/tct/{study.name}"


def _configs(study: Study, names: Optional[List[str]], wd: Optional[str] = None) -> List[Config]:
    """Configurations by name; 'proposed' = the proposal of `tct explore` (results/explore.json)."""
    if not names:
        return study.configs()
    allc = {c.name: c for c in study.configs()}
    out = []
    for n in names:
        if n == "proposed":
            from . import explore
            out.append(explore.proposed_config(study, wd or os.path.abspath(default_workdir(study))))
            continue
        if n not in allc:
            sys.exit(f"unknown config {n}; known: {', '.join(allc)}")
        out.append(allc[n])
    return out


def _prepare(args, study: Study, record: bool = True):
    """Work directory, environment, study.json and a provenance record."""
    wd = os.path.abspath(args.workdir or default_workdir(study))
    os.makedirs(wd, exist_ok=True)
    # one environment / provenance record per work area of the study's configurations
    envs = envmod.envs_for(study.configs(), wd)
    env = envmod.mu2e_env(workdir=wd) if None in study.museworks() else next(iter(envs.values()))
    try:
        provs = envmod.check_provenances(wd, list(envs.values()), allow_mixed=getattr(args, "allow_mixed", False),
                                         command=" ".join(sys.argv[1:]), record=record)
    except envmod.ProvenanceError as e:
        sys.exit(str(e))
    if record:
        with open(os.path.join(wd, "study.json"), "w") as f:
            json.dump(study.to_json(), f, indent=1)
    print(envmod.format_provenances([p for p, _ in provs]), flush=True)
    return wd, env


def make_runner(args, wd: str, env, **kw):
    """The runner of --backend local (default) or grid. Grid: mu2e jobs of the grid kinds run through the
    prodtools MCP servers (needs mcp + $TCT_PRODTOOLS); other kinds (timing) run on this node."""
    local = Runner(max_cores=args.cores, env=env, dry_run=args.dry_run, node_aware=not args.no_node_aware)
    if getattr(args, "backend", "local") == "local":
        return local
    from .gridmcp import GridError, ProdtoolsClient
    from .gridrunner import GridConfig, GridRunner
    try:
        client = None if args.dry_run else ProdtoolsClient()
        return GridRunner(wd, client=client, config=GridConfig.from_env(), local=local, env=env,
                          dry_run=args.dry_run)
    except (GridError, ValueError) as e:
        sys.exit(f"ERROR: {e}")


def cmd_run(args) -> None:
    study = load_study(args.study)
    wd, env = _prepare(args, study)
    configs = _configs(study, args.configs, wd)
    kinds = args.kinds or ALL_KINDS
    try:
        runner = make_runner(args, wd, env)
    except ValueError as e:
        sys.exit(f"ERROR: {e}")
    print(f"work directory {wd}", flush=True)
    try:
        names = set(args.jobs or [])
        jobs.run(study, configs, kinds, wd, runner, samples=args.samples, keep_art=args.keep_art,
                 allow_mixed=args.allow_mixed, job_filter=(lambda j: j.name in names) if names else None)
    except (RuntimeError, ValueError, FileNotFoundError) as e:
        sys.exit(f"ERROR: {e}")


def _point_values(args, study: Study) -> dict:
    """{param: value} from --params-json (JSON text or @file) and --param k=v (the latter win)."""
    vals = {}
    if args.params_json:
        txt = args.params_json
        if txt.startswith("@"):
            txt = open(txt[1:]).read()
        vals.update(json.loads(txt))
    for kv in args.param or []:
        k, sep, v = kv.partition("=")
        if not sep:
            sys.exit(f"--param expects name=value, got {kv!r}")
        try:
            vals[k] = float(v) if any(c in v for c in ".eE") else int(v)
        except ValueError:
            sys.exit(f"--param {kv}: not a number")
    return vals


def cmd_eval_point(args) -> None:
    from . import evalpoint
    study = load_study(args.study)
    wd = os.path.abspath(args.workdir or default_workdir(study))
    try:
        if args.status or args.results:
            h = args.status or args.results
            if args.status:
                out = evalpoint.read_state(wd, h)
            else:
                out = evalpoint.read_results(wd, h)
            print(json.dumps(out, indent=1, sort_keys=True))
            return
        if not args.template:
            sys.exit("--template is required (known: " + ", ".join(t.name for t in study.templates) + ")")
        values = _point_values(args, study)
        kinds = evalpoint.parse_kinds(args.kinds)
        req = evalpoint.request_dict(study, args.template, values, kinds, args.sample_set, args.bkg_groups)
        if args.submit:
            extra = ["--no-node-aware"] if args.no_node_aware else []
            extra += ["--allow-mixed"] if args.allow_mixed else []
            extra += ["--backend", args.backend] if args.backend != "local" else []
            print(json.dumps(evalpoint.submit(study, args.study, wd, args.template, values, kinds, args.sample_set,
                                              args.bkg_groups, args.cores, extra), indent=1))
            return
        existing = evalpoint._read_json(os.path.join(evalpoint.point_dir(wd, req["handle"]), "state.json"))
        done = bool(existing and existing["state"] == "completed" and not args.force and not args.dry_run)
        if not done:
            wd, env = _prepare(args, study, record=not os.path.exists(os.path.join(wd, "study.json")))
        runner = make_runner(args, wd, None if done else env)
        if args.dry_run:
            res = evalpoint.evaluate(study, wd, args.template, values, kinds, args.sample_set, args.bkg_groups, runner)
            print(json.dumps({"dry_run": True, **res["metadata"]}, indent=1))
            return
        res = evalpoint.run_point(study, wd, args.template, values, kinds, args.sample_set, args.bkg_groups,
                                  runner, force=args.force)
    except (evalpoint.EvalError, ValueError, KeyError, FileNotFoundError) as e:
        sys.exit(f"ERROR: {e}")
    if args.out:
        with open(args.out, "w") as f:
            json.dump(res, f, indent=1, sort_keys=True)
    print(json.dumps({"handle": req["handle"], "metrics": res["metrics"]}, indent=1, sort_keys=True))


def cmd_status(args) -> None:
    study = load_study(args.study)
    wd = os.path.abspath(args.workdir or default_workdir(study))
    print(f"work directory {wd}")
    print(f"{'kind':8s} {'config':44s} {'sample':16s} {'ok':>4s} {'failed':>7s} {'missing':>8s}")
    for kind in ALL_KINDS:
        for c in study.configs():
            for s in study.samples:
                if kind not in jobs.applicable_kinds(s):
                    continue
                try:
                    expected = jobs.build_jobs(study, [c], [kind], wd, [s.name])
                except Exception as e:   # input list not resolvable etc.
                    print(f"{kind:8s} {c.name:44s} {s.name:16s}  cannot build jobs: {e}")
                    continue
                ok = failed = missing = 0
                for j in expected:
                    st = read_status(j.dir)
                    if st is None:
                        missing += 1
                    elif st.get("ok") and st.get("key") == j.key:
                        ok += 1
                    elif st.get("ok"):
                        missing += 1      # stale: key changed
                    else:
                        failed += 1
                print(f"{kind:8s} {c.name:44s} {s.name:16s} {ok:4d} {failed:7d} {missing:8d}")


def cmd_fcl(args) -> None:
    study = load_study(args.study)
    wd = os.path.abspath(args.workdir or default_workdir(study))
    config = _configs(study, [args.config], wd)[0]
    sample = study.sample(args.sample)
    k = args.kind
    if k in ("trig", "stage", "timing"):
        text = fclgen.trig_fcl(study, config, sample, wd, k)
    elif k == "redigi":
        text = fclgen.redigi_fcl(study, config, sample, wd)
    elif k == "reco":
        text = fclgen.reco_fcl(study, config, wd)
    elif k == "ntuple":
        text = fclgen.ntuple_fcl(study, config, wd)
    elif k == "offline":
        text = "\n".join(f"# ######## {n}\n" + t for n, t in
                         (("redigi.fcl", fclgen.redigi_fcl(study, config, sample, wd)),
                          ("reco.fcl", fclgen.reco_fcl(study, config, wd)),
                          ("ntuple.fcl", fclgen.ntuple_fcl(study, config, wd))))
    else:
        sys.exit("kind must be one of trig, stage, timing, offline, redigi, reco, ntuple")
    sys.stdout.write(text)


def _lazy(modname: str):
    import importlib
    try:
        return importlib.import_module(f"trkcondtuning.{modname}")
    except ImportError as e:
        sys.exit(f"trkcondtuning.{modname} is not available: {e}")


def cmd_explore(args) -> None:
    study = load_study(args.study)
    wd, env = _prepare(args, study)
    explore = _lazy("explore")
    runner = Runner(max_cores=args.cores, env=env, node_aware=not args.no_node_aware)
    explore.explore(study, wd, runner, tuple(args.phases))


def cmd_evaluate(args) -> None:
    study = load_study(args.study)
    wd, env = _prepare(args, study)
    report = _lazy("report")
    report.evaluate(study, wd, _configs(study, args.configs, wd))


def cmd_report(args) -> None:
    study = load_study(args.study)
    wd, env = _prepare(args, study)
    report = _lazy("report")
    print(report.report(study, wd, _configs(study, args.configs, wd)))


def cmd_check(args) -> None:
    study = load_study(args.study)
    wd, env = _prepare(args, study, record=False)
    report = _lazy("report")
    res = report.check(study, wd, args.reference)
    print(res)


def cmd_conditions(args) -> None:
    from . import conditions
    study = load_study(args.study)
    wd = os.path.abspath(args.workdir or default_workdir(study))
    os.makedirs(wd, exist_ok=True)
    cfgs = [(c.name, c) for c in _configs(study, args.configs, wd)]
    if cfgs[0][1] is not study.nominal:
        cfgs.insert(0, (study.nominal.name, study.nominal))   # reference for the redigi checks
    for spec in args.add or []:
        other, _, name = spec.partition(":")
        ostudy = load_study(other)
        c = {x.name: x for x in ostudy.configs()}.get(name or ostudy.baseline.name)
        if c is None:
            sys.exit(f"unknown config {name} in {other}")
        cfgs.append((f"{ostudy.name}:{c.name}", c))
    run = args.run or conditions.sample_run(study)
    res = conditions.compare(cfgs, run, lambda c: envmod.config_env(c, wd), wd, input_use_status=args.input_use_status)
    j, m = conditions.write(res, wd)
    print(open(m).read())
    print(f"written: {j}\n         {m}")


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(prog="tct", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, configs=False):
        p.add_argument("study")
        p.add_argument("--workdir", help="work directory (default $TCT_WORKDIR/<study> or /exp/mu2e/data/users/$USER/tct/<study>)")
        p.add_argument("--allow-mixed", action="store_true",
                       help="continue although Offline / mu2e-trig-config / the build changed since the last command")
        if configs:
            p.add_argument("--configs", nargs="+", help="configuration names (default: study.configs())")

    def backend(p):
        p.add_argument("--backend", choices=["local", "grid"], default="local",
                       help="where the mu2e jobs run: this node (default) or the grid through the prodtools MCP "
                       "servers (trig jobs only; timing stays local). Grid needs TCT_PRODTOOLS, the `mcp` package "
                       "(pyenv ana 2.8.0) and a Kerberos ticket; nothing is declared in SAM. See docs/tct_kit.md")

    def node_aware(p):
        p.add_argument("--no-node-aware", action="store_true",
                       help="do not count the user's other mu2e processes on the node against --cores "
                       "(only this command's jobs; the 20-core hard limit still applies to them)")

    p = sub.add_parser("run", help="build and run jobs")
    common(p, True)
    p.add_argument("--kinds", nargs="+", choices=ALL_KINDS, help="job kinds (default: all applicable)")
    p.add_argument("--samples", nargs="+")
    p.add_argument("--jobs", nargs="+", metavar="NAME",
                   help="only the jobs of these names within each sample (e.g. f000 g00; default: all)")
    p.add_argument("--cores", type=int, default=16, help="max cores at once (default 16; hard limit 20)")
    p.add_argument("--keep-art", action="store_true", help="keep dig.art / mcs.art of offline jobs")
    p.add_argument("--dry-run", action="store_true")
    backend(p)
    node_aware(p)
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("eval-point", help="evaluate one parametric point (study template + values) vs the baseline")
    common(p)
    p.add_argument("--template", help="name of a SettingTemplate of the study")
    p.add_argument("--param", action="append", metavar="NAME=VALUE", help="a template parameter (repeat)")
    p.add_argument("--params-json", help="template parameters as a JSON object (text, or @file)")
    p.add_argument("--kinds", default="trig", help="comma-separated subset of trig,timing,offline (default trig)")
    p.add_argument("--sample-set", default="tune", choices=["tune", "holdout"])
    p.add_argument("--bkg-groups", type=int, help="only the first N background groups (cheap screen)")
    p.add_argument("--cores", type=int, default=8, help="max cores at once (default 8; hard limit 20)")
    p.add_argument("--dry-run", action="store_true", help="list the jobs that would run; no metrics")
    p.add_argument("--force", action="store_true", help="recompute a completed point")
    p.add_argument("--out", help="also write the results JSON here")
    p.add_argument("--submit", action="store_true", help="start detached; print the handle")
    p.add_argument("--status", metavar="HANDLE", help="state of a submitted point")
    p.add_argument("--results", metavar="HANDLE", help="results of a completed point")
    backend(p)
    node_aware(p)
    p.set_defaults(func=cmd_eval_point)

    p = sub.add_parser("status", help="job counts per kind / config / sample")
    common(p)
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("fcl", help="print a generated fcl")
    common(p)
    p.add_argument("--config", required=True)
    p.add_argument("--kind", required=True, help="trig, stage, timing, offline (all three steps), redigi, reco, ntuple")
    p.add_argument("--sample", required=True)
    p.set_defaults(func=cmd_fcl)

    p = sub.add_parser("explore", help="greedy reco + trigger exploration (explore.py)")
    common(p)
    p.add_argument("--phases", nargs="+", default=["reco", "trigger"], choices=["reco", "trigger"])
    p.add_argument("--cores", type=int, default=16)
    node_aware(p)
    p.set_defaults(func=cmd_explore)

    p = sub.add_parser("evaluate", help="compute all metrics (report.evaluate)")
    common(p, True)
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("report", help="write report.md + summary.json (report.report)")
    common(p, True)
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("check", help="compare the work directory's summary with a reference summary.json")
    common(p)
    p.add_argument("--reference", required=True)
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("conditions", help="compare the tracker conditions of the configurations "
                       "(DB tables, gain/noise, straw response) and check re-digitization validity")
    common(p, True)
    p.add_argument("--add", nargs="+", metavar="STUDY:CONFIG",
                   help="configurations of other studies to compare with (CONFIG default: baseline)")
    p.add_argument("--run", type=int, help="run for the DB IOVs (default: from the sample file names)")
    p.add_argument("--input-use-status", action="store_true",
                   help="the inputs were digitized with UseStatus (production: no)")
    p.set_defaults(func=cmd_conditions)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
