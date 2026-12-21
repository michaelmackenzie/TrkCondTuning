#!/usr/bin/env python3
"""
tct-kit: a Mu2eBO native contract kit (MCP server over stdio) on top of `tct eval-point`.

Contract (Mu2eBO core/contract.py): tools submit, status, results, check, describe, cancel. A
point is evaluated by a detached `tct eval-point` process (trkcondtuning.evalpoint), so it
survives a restart of this server; the kit keeps only a small registry of submitted names.

params of a submit (all in one flat dict):
  study keys   tct_study   study file or name under studies/ (required)
               tct_workdir work directory (default: $TCT_WORKDIR/<study>, else the TCT default)
  fixed keys   template    name of a SettingTemplate of the study (required)
               sample_set  tune (default) | holdout
               kinds       comma-separated subset of trig,timing,offline (default trig)
               bkg_groups  only the first N background groups (default: all)
               cores       max cores of the point's runner (default 8; the node-aware runner also
                           counts the user's other mu2e processes, hard limit 20)
               backend     local (default, else $TCT_BACKEND) | grid: the trig jobs run on the grid through
                           the prodtools MCP servers ($TCT_PRODTOOLS; nothing declared in SAM), timing
                           stays on this node. Not part of the point's identity: same params, same point.
  knobs        every other key: the template's parameters (all of them, no extras)
The handle is the submitted name (the contract requires it); the same name with the same params is
the same point, other params under an existing name are refused. files and inputs must be empty.

Environment: TCT_KIT_STATE_DIR (name registry; default <TCT base dir>/_kit), TCT_WORKDIR,
TCT_MUSEWORK (the software build of the study), TCT_KIT_STUDIES (comma-separated studies whose
template parameters `describe` lists; default: every study file with a SettingTemplate).

Interpreter: the `mcp` package with `mcp.server.mcpserver` (mcp >= 2) or FastMCP (mcp 1.x) is
needed to SERVE; the store itself (KitStore) imports without mcp. CVMFS ana 2.8.0 has mcp 2 and
numpy/uproot for the metrics:  source setupmu2e-art.sh; pyenv ana 2.8.0.  (rootana 2.5.0 has no mcp.)

No `from __future__ import annotations` here: the MCP SDK evaluates tool annotations against the
module globals.
"""
import glob
import hashlib
import json
import os
import re
import sys
import urllib.parse
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from trkcondtuning import evalpoint as ep  # noqa: E402
from trkcondtuning.study import REPO, load_study  # noqa: E402

VERSION = "1"
STUDY_KEYS = ("tct_study", "tct_workdir")
FIXED_KEYS = ("template", "sample_set", "kinds", "bkg_groups", "cores", "backend")
BACKENDS = ("local", "grid")
RESERVED = STUDY_KEYS + FIXED_KEYS
METRICS = ("eff_or", "eff_or_rel_err", "eff_or_err", "eff_or_baseline", "rate_or_hz", "rate_or_rel_err",
           "rate_or_err_hz", "rate_or_baseline_hz", "rate_cost_hz", "utility", "utility_rel_err", "utility_err",
           "cpu_mean_ms", "cpu_mean_ms_baseline", "cpu_ratio", "offline_quality_eff",
           "offline_quality_eff_rel_err", "offline_reco_eff", "sigma68", "sigma68_baseline", "tail_frac")
POLL_MS = 20000
DEFAULT_CORES = 8


def load_quiet(ref: str):
    """load_study with stdout redirected to stderr (study files may print; stdout is the MCP channel)."""
    import contextlib
    with contextlib.redirect_stdout(sys.stderr):
        return load_study(ref)


def default_wd(study) -> str:
    from trkcondtuning.cli import default_workdir
    return os.path.abspath(default_workdir(study))


def state_root() -> str:
    d = os.environ.get("TCT_KIT_STATE_DIR")
    if not d:
        base = os.environ.get("TCT_WORKDIR") or f"/exp/mu2e/data/users/{os.environ.get('USER', 'user')}/tct"
        d = os.path.join(base, "_kit")
    return d


def backend_of(value: Any = None) -> str:
    """local | grid: the param, else $TCT_BACKEND, else local."""
    backend = str(value or os.environ.get("TCT_BACKEND") or "local")
    if backend not in BACKENDS:
        raise ValueError(f"tct-kit: backend must be one of {BACKENDS}, got {backend!r}")
    return backend


def split_params(params: Dict[str, Any]):
    """(study ref, workdir or None, template, sample_set, kinds, bkg_groups, cores, knob values)."""
    p = dict(params)
    study = p.pop("tct_study", None)
    if not study:
        raise ValueError("tct-kit: params need tct_study")
    wd = p.pop("tct_workdir", None) or None
    template = p.pop("template", None)
    if not template:
        raise ValueError("tct-kit: params need template (a SettingTemplate of the study)")
    sample_set = p.pop("sample_set", "tune") or "tune"
    kinds = p.pop("kinds", "trig") or "trig"
    bkg = p.pop("bkg_groups", None)
    cores = p.pop("cores", DEFAULT_CORES)
    backend_of(p.pop("backend", None))   # validated here, used by submit
    for k, v in (("bkg_groups", bkg), ("cores", cores)):
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v) or v < 1):
            raise ValueError(f"tct-kit: {k} must be a positive integer, got {v!r}")
    bkg = int(bkg) if bkg not in (None, "") else None
    return str(study), wd, str(template), str(sample_set), str(kinds), bkg, int(cores), p


class KitStore:
    """The kit's logic (no MCP): a registry of submitted names plus evalpoint state in work directories."""

    def __init__(self, root: Optional[str] = None):
        self.root = root or state_root()
        os.makedirs(os.path.join(self.root, "names"), exist_ok=True)

    # -- registry
    def _path(self, name: str) -> str:
        return os.path.join(self.root, "names", urllib.parse.quote(name, safe="") + ".json")

    def _load(self, handle: str) -> Dict:
        try:
            with open(self._path(handle)) as f:
                return json.load(f)
        except OSError:
            raise ValueError(f"tct-kit: no point {handle!r}")

    def _prepare(self, params: Dict[str, Any]):
        study_ref, wd, template, sample_set, kinds, bkg, cores, values = split_params(params)
        study = load_quiet(study_ref)
        wd = os.path.abspath(wd) if wd else default_wd(study)
        req = ep.request_dict(study, template, values, kinds, sample_set, bkg)   # validates everything
        return study, study_ref, wd, req, values, cores, kinds, sample_set, bkg

    @staticmethod
    def _no_files(files, inputs) -> None:
        if files or inputs:
            raise ValueError("tct-kit takes no files or inputs (a point is defined by params alone)")

    # -- contract
    def submit(self, name: str, params: Dict[str, Any], files, inputs) -> Dict:
        self._no_files(files, inputs)
        study, study_ref, wd, req, values, cores, kinds, sample_set, bkg = self._prepare(params)
        rec = {"name": name, "params": params, "wd": wd, "point": req["handle"]}
        path = self._path(name)
        if os.path.exists(path):
            old = self._load(name)
            if old["params"] != params:
                raise ValueError(f"tct-kit: {name!r} was already submitted with different params")
        else:
            tmp = f"{path}.{os.getpid()}.tmp"
            with open(tmp, "w") as f:
                json.dump(rec, f, sort_keys=True)
            os.replace(tmp, path)
        backend = backend_of(params.get("backend"))
        extra = ["--backend", backend] if backend != "local" else []
        ep.submit(study, study_ref, wd, req["template"], values, kinds, sample_set, bkg, cores, extra)   # idempotent
        return {"handle": name}

    def status(self, handle: str) -> Dict:
        rec = self._load(handle)
        st = ep.read_state(rec["wd"], rec["point"])
        prog = st.get("progress")
        if prog is not None:
            prog = {k: int(prog[k]) for k in ("done", "total", "ok")}
        msg = st.get("message") or ""
        return {"state": st["state"], "message": msg if st["state"] != "completed" else "", "poll_ms": POLL_MS,
                "progress": prog}

    def results(self, handle: str) -> Dict:
        rec = self._load(handle)
        res = ep.read_results(rec["wd"], rec["point"])
        meta = dict(res.get("metadata", {}))
        meta["name"] = handle
        meta["workdir"] = rec["wd"]
        return {"metrics": res["metrics"], "files": res["files"], "metadata": meta}

    def cancel(self, handle: str) -> Dict:
        rec = self._load(handle)
        return {"state": ep.cancel(rec["wd"], rec["point"])}

    def check(self, name: str, params: Dict[str, Any], files, inputs) -> Dict:
        """Render and validate without starting anything: params, template values, sample set, the
        generated fcls of the first signal sample (and the offline chain) and that the sample lists exist."""
        try:
            self._no_files(files, inputs)
            study, study_ref, wd, req, values, cores, kinds, sample_set, bkg = self._prepare(params)
            from trkcondtuning import fclgen
            from trkcondtuning.study import repo_path
            st = ep.study_for_set(study, sample_set)
            setting, config = ep.point_config(st, req["template"], values)
            sig = st.samples_by_role("signal")
            missing = [s.files for s in st.samples if not os.path.exists(repo_path(s.files))]
            if missing:
                return {"ok": False, "message": f"sample lists not found: {missing}"}
            n = 0
            for s in sig[:1] + st.samples_by_role("background")[:1]:
                fclgen.trig_fcl(st, config, s, wd, "trig")
                n += 1
            if "offline" in req["kinds"] and sig:
                fclgen.redigi_fcl(st, config, sig[0], wd)
                fclgen.reco_fcl(st, config, wd)
                fclgen.ntuple_fcl(st, config, wd)
                n += 3
            return {"ok": True, "message": f"{config.name}: {n} fcls render; point {req['handle']}"}
        except (ValueError, KeyError, FileNotFoundError, ep.EvalError) as e:
            return {"ok": False, "message": f"tct-kit: {e}"}

    @staticmethod
    def describe() -> Dict:
        names: List[str] = []
        studies = [s for s in os.environ.get("TCT_KIT_STUDIES", "").split(",") if s]
        if not studies:   # every study file that defines a template (cheap text test, then load it)
            for f in sorted(glob.glob(os.path.join(REPO, "studies", "*.py"))):
                if "SettingTemplate(" in open(f).read():
                    studies.append(f)
        for s in studies:
            try:
                for t in load_quiet(s).templates:
                    names += [p.name for p in t.params if p.name not in names]
            except Exception as e:   # a broken study file must not break describe
                sys.stderr.write(f"tct-kit: describe: cannot load {s}: {e}\n")
        return {"params": list(RESERVED) + [n for n in names if n not in RESERVED], "metrics": list(METRICS),
                "accepts_lists": False}


def make_server(store: KitStore):
    try:
        from mcp.server.mcpserver import MCPServer
        server = MCPServer(name="tct-kit", version=VERSION)
    except ImportError:   # mcp 1.x
        from mcp.server.fastmcp import FastMCP
        server = FastMCP("tct-kit")

    @server.tool(structured_output=True)
    def submit(name: str, params: dict[str, Any], files: list[dict[str, Any]],
               inputs: list[dict[str, Any]]) -> dict[str, Any]:
        return store.submit(name, params, files, inputs)

    @server.tool(structured_output=True)
    def status(handle: str) -> dict[str, Any]:
        return store.status(handle)

    @server.tool(structured_output=True)
    def results(handle: str) -> dict[str, Any]:
        return store.results(handle)

    @server.tool(structured_output=True)
    def check(name: str, params: dict[str, Any], files: list[dict[str, Any]],
              inputs: list[dict[str, Any]]) -> dict[str, Any]:
        return store.check(name, params, files, inputs)

    @server.tool(structured_output=True)
    def describe() -> dict[str, Any]:
        return store.describe()

    @server.tool(structured_output=True)
    def cancel(handle: str) -> dict[str, Any]:
        return store.cancel(handle)

    return server


def main() -> int:
    make_server(KitStore()).run("stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
