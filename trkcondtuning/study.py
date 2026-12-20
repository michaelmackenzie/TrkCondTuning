"""
Study definition: the detector condition under study, the nominal reference, the samples, the
trigger paths and metrics, and the candidate reco / trigger settings to explore.

A study is a Python file (studies/<name>.py) that defines a module-level ``STUDY`` (a Study).
Everything a job needs is derived from it, so a study file plus a software build fully
determines the results.

Paths in a study (fcl fragments, condition tables, sample lists) are relative to the repository
root unless absolute.
"""
from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import json
import math
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCOPES = ("trigger", "reco", "both")
ROLES = ("signal", "background", "cosmic")


def repo_path(p: str) -> str:
    """Absolute path of a repository-relative path (absolute paths are returned as they are)."""
    return p if os.path.isabs(p) else os.path.join(REPO, p)


# --------------------------------------------------------------------------- conditions
@dataclass(frozen=True)
class Condition:
    """
    Detector / calibration conditions, applied to the re-digitization AND the reconstruction
    (trigger and Offline).

    db_purpose, db_version : DbService purpose / version (e.g. "Sim_best", "v1_3")
    text_tables : DbService text tables overriding the database (repo-relative or absolute);
                  copied into the work directory and found through MU2E_SEARCH_PATH
    fcl         : fcl fragment with any other overrides (ProditionsService gain, noise, straw
                  response, ...). It must NOT set services.DbService.textFile (use text_tables).
    use_status  : re-digitize with makeSD.UseStatus true (no digis on straws without signal)
    redigi_ok   : the condition only LOWERS the straw hit efficiency w.r.t. the input sample's
                  conditions, so re-digitizing from the kept StrawGasSteps is valid (see README)
    redigitize  : True (default): re-digitize the tracker from the kept StrawGasSteps with this
                  condition. False: "retrigger" mode, the input StrawDigis are used as they are
                  and only the trigger / reco are re-run (Production digitize/OnSpillRetrigger).
                  Use it only when the condition IS the one the inputs were digitized with (a
                  study of code / configuration changes): re-digitizing at unchanged conditions
                  loses hits (only the steps that made a digi were kept, and the threshold noise
                  is re-thrown; ~4.5% of hits at 3.5 mV noise, reduced_tracker_v02 closure test).
    """
    name: str
    db_purpose: str
    db_version: str
    text_tables: Tuple[str, ...] = ()
    fcl: Optional[str] = None
    use_status: bool = True
    redigi_ok: bool = True
    redigitize: bool = True
    description: str = ""


# --------------------------------------------------------------------------- settings
@dataclass(frozen=True)
class Setting:
    """
    One named reco / trigger configuration change: an fcl fragment (file or inline text).

    scope    : "trigger" (trigger jobs only), "reco" (Offline reco only) or "both" (e.g. a
               straw-response calibration used by trigger and Offline)
    requires : names of settings that must be applied too (exploration adds this one only
               after them)
    group    : mutually exclusive group (at most one setting of a group in a configuration)
    order    : include order among the settings of a configuration (low first); later
               fragments override earlier ones
    reco_base   : (reco / both scope) a Production fcl that replaces the base of the Offline reco
                  job (default Production/JobConfig/recoMC/OnSpill.fcl). Needed for a reco
                  configuration that is its own job fcl (it includes OnSpill.fcl and adds to
                  it), since FHiCL does not allow including a file with a prolog after the body.
    ntuple_base : (reco / both scope) an EventNtuple fcl that replaces the base of the ntuple step
                  (default EventNtuple/fcl/from_mcs-mixed.fcl), e.g. one with more track branches
    offline_branches : (reco / both scope) ((pdg, branch), ...): the EventNtuple track branch the
                  Offline metrics read for signal samples of that pdg (default "trk"), e.g.
                  ((11, "minus"), (-11, "plus")) for per-charge representative branches
    At most one setting of a configuration may give each of reco_base / ntuple_base /
    offline_branches.
    """
    name: str
    fcl: Optional[str] = None
    text: Optional[str] = None
    scope: str = "trigger"
    requires: Tuple[str, ...] = ()
    group: Optional[str] = None
    order: int = 0
    description: str = ""
    reco_base: Optional[str] = None
    ntuple_base: Optional[str] = None
    offline_branches: Tuple[Tuple[int, str], ...] = ()

    def __post_init__(self):
        if (self.reco_base or self.ntuple_base or self.offline_branches) and self.scope == "trigger":
            raise ValueError(f"setting {self.name}: reco_base / ntuple_base / offline_branches need scope reco or both")
        if (self.fcl is None) == (self.text is None):
            raise ValueError(f"setting {self.name}: give exactly one of fcl / text")
        if self.scope not in SCOPES:
            raise ValueError(f"setting {self.name}: scope must be one of {SCOPES}")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", self.name):
            raise ValueError(f"setting {self.name}: name must be [A-Za-z0-9_.-]")

    def render(self) -> str:
        """The fcl text of this setting, with a header comment."""
        body = self.text if self.text is not None else open(repo_path(self.fcl)).read()
        src = self.fcl if self.fcl else "inline"
        extra = "".join(f"# {k}: {v}\n" for k, v in (("reco_base", self.reco_base), ("ntuple_base", self.ntuple_base),
                                                       ("offline_branches", self.offline_branches)) if v)
        return f"# ---- setting {self.name} ({self.scope}; {src})\n{extra}{body.rstrip()}\n"

    def applies_to(self, kind: str) -> bool:
        """kind: 'trigger' or 'reco'."""
        return self.scope in (kind, "both")


# --------------------------------------------------------------------------- parametric settings
PARAM_TYPES = ("real", "int")


@dataclass(frozen=True)
class Param:
    """One named parameter of a SettingTemplate: type "real" or "int", optional bounds and nominal."""
    name: str
    type: str = "real"
    min: Optional[float] = None
    max: Optional[float] = None
    nominal: Optional[float] = None
    description: str = ""

    def __post_init__(self):
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", self.name):
            raise ValueError(f"parameter {self.name!r}: name must be an identifier")
        if self.type not in PARAM_TYPES:
            raise ValueError(f"parameter {self.name}: type must be one of {PARAM_TYPES}")
        if self.min is not None and self.max is not None and self.min > self.max:
            raise ValueError(f"parameter {self.name}: min > max")
        if self.nominal is not None:
            self.check(self.nominal)

    def check(self, v) -> float:
        """The value as the parameter's python type; ValueError if not finite / integral / in bounds."""
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"parameter {self.name}: {v!r} is not a number")
        if not math.isfinite(v):
            raise ValueError(f"parameter {self.name}: {v!r} is not finite")
        if self.type == "int":
            if v != int(v):
                raise ValueError(f"parameter {self.name}: {v!r} is not an integer")
            v = int(v)
        else:
            v = float(v)
        if (self.min is not None and v < self.min) or (self.max is not None and v > self.max):
            raise ValueError(f"parameter {self.name}: {v} outside [{self.min}, {self.max}]")
        return v

    def format(self, v) -> str:
        """Canonical text of a value (the same value always gives the same text): ints as they are,
        reals with 10 significant digits and always with a '.' or exponent (fcl real)."""
        v = self.check(v)
        if self.type == "int":
            return str(v)
        t = format(v, ".10g")
        if t == "-0":
            t = "0"
        return t if any(c in t for c in ".eE") else t + ".0"


@dataclass(frozen=True)
class SettingTemplate:
    """
    A parametric Setting: an fcl fragment (inline text or a file) with named placeholders
    ``{name}`` (only the names of ``params`` are substituted; other braces, e.g. fcl tables, are
    left alone) plus the parameter metadata. ``render(values)`` gives an ordinary Setting, so a
    rendered setting behaves exactly like a hand-written one (scope, requires, group, order,
    reco_base, ntuple_base, offline_branches are carried over from the template).

    The rendered setting's name is ``<template name>-<8 hex digits>``, the hash of the canonical
    value text, and its fcl text carries a header comment with the values, so the same values
    always give the same name, fcl text and job keys.
    """
    name: str
    params: Tuple[Param, ...]
    text: Optional[str] = None
    fcl: Optional[str] = None
    scope: str = "trigger"
    requires: Tuple[str, ...] = ()
    group: Optional[str] = None
    order: int = 0
    description: str = ""
    reco_base: Optional[str] = None
    ntuple_base: Optional[str] = None
    offline_branches: Tuple[Tuple[int, str], ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "params", tuple(self.params))
        if (self.text is None) == (self.fcl is None):
            raise ValueError(f"template {self.name}: give exactly one of fcl / text")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", self.name):
            raise ValueError(f"template {self.name}: name must be [A-Za-z0-9_.-]")
        names = [p.name for p in self.params]
        if not names or len(set(names)) != len(names):
            raise ValueError(f"template {self.name}: need at least one parameter, names must be unique: {names}")
        body = self.body()
        unused = [n for n in names if "{" + n + "}" not in body]
        if unused:
            raise ValueError(f"template {self.name}: placeholders of {unused} not in the fragment")
        # validate the Setting fields once (scope, name, reco_base ...) with the nominal / min values
        self.render(self.nominal_values(strict=False))

    def body(self) -> str:
        return self.text if self.text is not None else open(repo_path(self.fcl)).read()

    def param(self, name: str) -> Param:
        for p in self.params:
            if p.name == name:
                return p
        raise KeyError(f"template {self.name} has no parameter {name}")

    def nominal_values(self, strict: bool = True) -> Dict[str, float]:
        """{name: nominal} (parameters without a nominal take the lower bound, then 0, unless strict)."""
        out = {}
        for p in self.params:
            v = p.nominal
            if v is None:
                if strict:
                    raise ValueError(f"template {self.name}: parameter {p.name} has no nominal")
                v = p.min if p.min is not None else (p.max if p.max is not None else 0)
            out[p.name] = v
        return out

    def canonical(self, values: Dict[str, float]) -> Dict[str, str]:
        """{param: canonical text}; ValueError for missing / unknown / invalid values."""
        missing = [p.name for p in self.params if p.name not in values]
        extra = [k for k in values if k not in {p.name for p in self.params}]
        if missing or extra:
            raise ValueError(f"template {self.name}: missing parameters {missing}, unknown parameters {extra}")
        return {p.name: p.format(values[p.name]) for p in self.params}

    def render(self, values: Dict[str, float]) -> Setting:
        """The Setting of these parameter values."""
        canon = self.canonical(values)
        h = hashlib.sha1(json.dumps(canon, sort_keys=True).encode()).hexdigest()[:8]
        body = re.sub(r"\{([A-Za-z_][A-Za-z0-9_]*)\}",
                      lambda m: canon[m.group(1)] if m.group(1) in canon else m.group(0), self.body())
        vals = ", ".join(f"{k}={v}" for k, v in canon.items())
        text = f"# template {self.name}: {vals}\n{body.rstrip()}\n"
        desc = f"{self.description + ': ' if self.description else ''}{vals}"
        return Setting(f"{self.name}-{h}", text=text, scope=self.scope, requires=self.requires, group=self.group,
                       order=self.order, description=desc, reco_base=self.reco_base,
                       ntuple_base=self.ntuple_base, offline_branches=self.offline_branches)


# --------------------------------------------------------------------------- configurations
@dataclass(frozen=True)
class Config:
    """A condition plus an ordered set of settings. Its name is the work-directory key.

    musework : muse work area (software build) the jobs of this configuration run in; environment
               variables ($USER, ...) are expanded when it is used. None (default): the study's
               default work area ($TCT_MUSEWORK). Lets one study compare two software builds
               (e.g. a CI build of main vs a build with a PR) on the same input events.
    """
    name: str
    condition: Condition
    settings: Tuple[Setting, ...] = ()
    musework: Optional[str] = None

    def __post_init__(self):
        if not re.fullmatch(r"[A-Za-z0-9_.+-]+", self.name):
            raise ValueError(f"config {self.name}: name must be [A-Za-z0-9_.+-]")
        names = [s.name for s in self.settings]
        if len(set(names)) != len(names):
            raise ValueError(f"config {self.name}: duplicate settings {names}")
        groups = [s.group for s in self.settings if s.group]
        if len(set(groups)) != len(groups):
            raise ValueError(f"config {self.name}: two settings of one exclusive group {groups}")
        for s in self.settings:
            missing = [r for r in s.requires if r not in names]
            if missing:
                raise ValueError(f"config {self.name}: {s.name} requires {missing}")
        for attr in ("reco_base", "ntuple_base", "offline_branches"):
            given = [s.name for s in self.settings if getattr(s, attr)]
            if len(given) > 1:
                raise ValueError(f"config {self.name}: {attr} given by several settings {given}")

    def _special(self, attr: str):
        for s in self.settings:
            if s.applies_to("reco") and getattr(s, attr):
                return getattr(s, attr)
        return None

    def reco_base(self) -> str:
        """The Production fcl the Offline reco job is based on."""
        return self._special("reco_base") or "Production/JobConfig/recoMC/OnSpill.fcl"

    def ntuple_base(self) -> str:
        """The EventNtuple fcl the ntuple step is based on."""
        return self._special("ntuple_base") or "EventNtuple/fcl/from_mcs-mixed.fcl"

    def offline_branch(self, pdg: int) -> str:
        """The EventNtuple track branch of the Offline metrics for signal particle pdg."""
        return dict(self._special("offline_branches") or ()).get(pdg, "trk")

    def ordered(self, kind: str) -> List[Setting]:
        """Settings applying to kind ('trigger' / 'reco'), in include order (stable)."""
        return sorted((s for s in self.settings if s.applies_to(kind)), key=lambda s: s.order)

    def with_settings(self, *extra: Setting, name: Optional[str] = None,
                      musework: Optional[str] = None) -> "Config":
        """This configuration plus extra settings; keeps the work area (musework=... overrides it)."""
        sets = self.settings + tuple(extra)
        return Config(name or config_name(self.condition.name, sets), self.condition, sets,
                      musework if musework is not None else self.musework)

    def musework_path(self) -> Optional[str]:
        """The work area with environment variables expanded (None: the study default)."""
        return os.path.expandvars(self.musework) if self.musework else None

    def key(self, kind: str) -> str:
        """Hash of what a job of this kind depends on (condition + applicable settings)."""
        cond = dataclasses.asdict(self.condition)
        if cond.get("redigitize", True):   # default: keep the keys of studies made before the field
            cond.pop("redigitize", None)
        d = {"condition": cond, "settings": [s.render() for s in self.ordered(kind)]}
        if self.musework:   # only when set: keys of single-build studies are unchanged
            d["musework"] = self.musework_path()
        payload = json.dumps(d, sort_keys=True)
        return hashlib.sha1(payload.encode()).hexdigest()[:12]


def config_name(condition: str, settings: Sequence[Setting]) -> str:
    """Readable config name: <condition>+<s1>+<s2>...; hashed if it gets too long."""
    name = "+".join([condition] + [s.name for s in settings])
    if len(name) > 120:
        h = hashlib.sha1(name.encode()).hexdigest()[:10]
        name = f"{condition}+{len(settings)}settings-{h}"
    return name


# --------------------------------------------------------------------------- samples
@dataclass(frozen=True)
class Sample:
    """
    An input digi dataset (art files with compressDigiMCs StrawGasSteps, e.g. MDC mixed digis).

    files      : text file (repo-relative) listing file names (resolved with mdh) or absolute
                 paths, one per line ('#' comments). The order is the job order: keep it fixed.
    role       : "signal" (efficiency; Offline reco; per-event MC truth), "background"
                 (trigger rates) or "cosmic" (efficiency by particle and direction)
    nfiles     : use the first nfiles of the list (None: all)
    nevents    : events read per file (signal / cosmic: one job per file; None: all)
    ngroups    : background only: the files are split into this many jobs, in list order
                 (keep it fixed: the re-digitization random numbers depend on the grouping)
    pdg        : signal particle / Offline fit hypothesis (11 CeM, -11 CeP)
    pmin       : Offline momentum threshold for 'reconstructable' [MeV/c]
    duty_factor: background: spill duty factor for rates (1BB 0.323, 2BB 0.246)
    microbunch_ns : background: microbunch period [ns] (1695)
    bins       : signal only: ((variable, edges), ...) for the binned trigger efficiency, e.g.
                 (("p", (70., 75., ..., 120.)), ("nsh", (0, 10, 13, 16, 20, 25, 30, 40, 60, 1000))).
                 variable = a truth branch of the trigger jobs' tree aprAna/helices (p [MeV/c] at
                 the tracker entrance, nsh = straw hits of the signal particle, pdg, ...);
                 bin = lo <= x < hi (the last bin includes its upper edge)
    bins2d     : signal only: ((xvariable, xedges, yvariable, yedges), ...) for 2D binned trigger
                 efficiency maps (same variables and bin convention as bins), e.g.
                 (("p", P_EDGES, "nsh", NSH_EDGES),); the report also draws efficiency vs x for
                 y >= each interior y edge (cumulative in y)
    """
    name: str
    files: str
    role: str = "signal"
    nfiles: Optional[int] = None
    nevents: Optional[int] = None
    ngroups: int = 1
    pdg: int = 11
    pmin: float = 75.
    duty_factor: float = 0.323
    microbunch_ns: float = 1695.
    description: str = ""
    bins: Optional[Tuple[Tuple[str, Tuple[float, ...]], ...]] = None
    bins2d: Optional[Tuple[Tuple[str, Tuple[float, ...], str, Tuple[float, ...]], ...]] = None

    def __post_init__(self):
        if self.role not in ROLES:
            raise ValueError(f"sample {self.name}: role must be one of {ROLES}")
        if self.bins is not None:
            if self.role != "signal":
                raise ValueError(f"sample {self.name}: bins are for signal samples")
            b = tuple((str(v), tuple(float(e) for e in edges)) for v, edges in self.bins)
            for v, edges in b:
                if len(edges) < 2 or any(b_ <= a for a, b_ in zip(edges, edges[1:])):
                    raise ValueError(f"sample {self.name}: bins of {v} need >= 2 increasing edges")
            if len({v for v, _ in b}) != len(b):
                raise ValueError(f"sample {self.name}: duplicate bin variables")
            object.__setattr__(self, "bins", b)   # hashable normal form (tuples of floats)
        if self.bins2d is not None:
            if self.role != "signal":
                raise ValueError(f"sample {self.name}: bins2d are for signal samples")
            b2 = []
            for ent in self.bins2d:
                if len(ent) != 4:
                    raise ValueError(f"sample {self.name}: bins2d entries are (xvar, xedges, yvar, yedges)")
                xv, xe, yv, ye = str(ent[0]), tuple(float(e) for e in ent[1]), str(ent[2]), tuple(float(e) for e in ent[3])
                for v, edges in ((xv, xe), (yv, ye)):
                    if len(edges) < 2 or any(b_ <= a for a, b_ in zip(edges, edges[1:])):
                        raise ValueError(f"sample {self.name}: bins2d of {v} need >= 2 increasing edges")
                if xv == yv:
                    raise ValueError(f"sample {self.name}: bins2d needs two different variables")
                b2.append((xv, xe, yv, ye))
            if len({(e[0], e[2]) for e in b2}) != len(b2):
                raise ValueError(f"sample {self.name}: duplicate bins2d variable pairs")
            object.__setattr__(self, "bins2d", tuple(b2))


# --------------------------------------------------------------------------- selections
@dataclass(frozen=True)
class OfflineSelection:
    """Offline CE track selection (EventNtuple). The track per event is the highest-nactive
    fit of the sample's pdg, downstream at TT_Front, whose main MC particle is the primary."""
    nactive_trig: int = 15        # 'reconstructable' level used for trigger-given-Offline
    nactive_loose: int = 10
    # TrkQual-input box cuts ('quality'; scripts/resolution.py of the original study)
    min_active_frac: float = 0.8
    min_fitcon: float = 1e-3
    max_t0err: float = 0.9
    max_momerr: float = 0.5
    resolution_tail: float = 1.0  # |dp| > this [MeV/c] counts as tail


@dataclass(frozen=True)
class ExploreSettings:
    """
    Greedy forward selection (explore.py).

    Reco phase: from the baseline, add the reco/both-scope candidate that most increases the
    Offline objective (reconstructable efficiency, nactive >= nactive_trig, averaged over the
    signal samples) by >= min_gain (absolute) with paired significance >= min_z, while the
    quality-level sigma68 resolution worsens by <= max_res_worsening (relative).
    Trigger phase: from the reco-phase result, add the trigger-scope candidate that most
    increases the trigger objective (objective_paths efficiency of MC-triggerable events,
    averaged over the signal samples) by >= min_gain with z >= min_z, screening up to
    shortlist candidates on background. Background (rate_mode):
      "tradeoff" (default): signal efficiency is traded against the total background rate (OR
        of the rate paths, paired on the same microbunches). rate_cost_hz = rate increase worth
        a gain of 1.0 in efficiency (2000 Hz: +100 Hz is worth +5%). A candidate passes when
        dR_hi <= gain * rate_cost_hz, dR_hi = rate increase + rate_slack_sigma x its (McNemar)
        error, and (if set) the total rate stays <= rate_max_hz. Candidates are ranked by the
        utility gain - dR / rate_cost_hz. Per-path rates are reported, not cut on.
      "per_path": every rate path must keep N_bkg(candidate) <= max(N_bkg(nominal),
        N_bkg(current)) * rate_factor + rate_slack_sigma * sqrt(N_bkg(nominal)); ranked by gain.
    CPU: the proposal's trigger time must be <= cpu_factor x nominal (checked at the end;
    reported, the proposal is flagged if it fails).
    """
    min_gain: float = 0.005
    min_z: float = 2.0
    max_res_worsening: float = 0.10
    rate_mode: str = "tradeoff"
    rate_cost_hz: float = 2000.0
    rate_max_hz: Optional[float] = None
    rate_factor: float = 1.0
    rate_slack_sigma: float = 1.0
    cpu_factor: float = 1.2
    shortlist: int = 3
    max_rounds: int = 8


# --------------------------------------------------------------------------- study
@dataclass
class Study:
    """
    name          : work-directory and results key
    nominal       : the nominal reference (the conditions the input samples were made with)
    baseline      : the condition under study with default reco / trigger settings
    references    : further configurations always evaluated (e.g. an earlier recommendation)
    samples       : input samples (see Sample)
    trigger_paths : trigger paths run in every trigger job (never the whole menu)
    objective_paths : paths (or 'a|b' ORs) whose efficiency the trigger exploration maximizes
    rate_paths    : paths whose background rate is constrained (default: trigger_paths)
    report_paths  : paths / ORs shown in the report (default: trigger_paths + objective_paths)
    cosmic_paths  : paths reported for cosmic samples (default: report_paths)
    trigger_candidates, reco_candidates : Settings explored (reco_candidates may be scope 'both')
    timing_events : background events for the CPU timing job
    templates     : parametric settings (SettingTemplate) for `tct eval-point` / the tct-kit server
    holdout_samples : samples for sample_set "holdout" (disjoint inputs, distinct sample names)
    truth_match   : trigger jobs also run the TriggerMCMatch analyzer (ArtAnalysis TriggerDiag; the
                    build must have it), and signal efficiencies count a path only when the object
                    that fired it comes from the primary (see metrics/trigger.py); background
                    rates are unchanged. Changes the trigger job fcl, so jobs are not shared with
                    unmatched runs.
    """
    name: str
    nominal: Config
    baseline: Config
    samples: List[Sample]
    trigger_paths: List[str]
    objective_paths: List[str]
    references: List[Config] = field(default_factory=list)
    rate_paths: Optional[List[str]] = None
    report_paths: Optional[List[str]] = None
    cosmic_paths: Optional[List[str]] = None
    trigger_candidates: List[Setting] = field(default_factory=list)
    reco_candidates: List[Setting] = field(default_factory=list)
    offline: OfflineSelection = field(default_factory=OfflineSelection)
    explore: ExploreSettings = field(default_factory=ExploreSettings)
    timing_events: int = 16000
    description: str = ""
    templates: List[SettingTemplate] = field(default_factory=list)
    holdout_samples: List[Sample] = field(default_factory=list)
    truth_match: bool = False

    def __post_init__(self):
        bad = [p for p in self.trigger_paths if p.startswith(("tpr_", "mpr_"))]
        if bad:
            print(f"WARNING: tpr_/mpr_ paths are not part of the real trigger: {bad}")
        for p in self.all_paths(self.objective_paths + (self.rate_paths or [])):
            if p not in self.trigger_paths:
                raise ValueError(f"path {p} is not in trigger_paths")
        names = [c.name for c in self.configs()]
        if len(set(names)) != len(names):
            raise ValueError(f"duplicate configuration names {names}")
        tn = [t.name for t in self.templates]
        if len(set(tn)) != len(tn):
            raise ValueError(f"duplicate template names {tn}")

    @staticmethod
    def all_paths(exprs: Sequence[str]) -> List[str]:
        """Individual paths of path expressions ('a|b' = OR)."""
        out = []
        for e in exprs:
            for p in e.split("|"):
                if p not in out:
                    out.append(p)
        return out

    def get_rate_paths(self) -> List[str]:
        return self.rate_paths or list(self.trigger_paths)

    def get_report_paths(self) -> List[str]:
        if self.report_paths:
            return self.report_paths
        return list(self.trigger_paths) + [p for p in self.objective_paths if p not in self.trigger_paths]

    def get_cosmic_paths(self) -> List[str]:
        return self.cosmic_paths or self.get_report_paths()

    def configs(self) -> List[Config]:
        return [self.nominal, self.baseline] + list(self.references)

    def museworks(self) -> List[Optional[str]]:
        """Distinct work areas of the configurations (expanded; None = the default area), in order."""
        out: List[Optional[str]] = []
        for c in self.configs():
            w = c.musework_path()
            if w not in out:
                out.append(w)
        return out

    def samples_by_role(self, role: str) -> List[Sample]:
        return [s for s in self.samples if s.role == role]

    def sample(self, name: str) -> Sample:
        for s in self.samples:
            if s.name == name:
                return s
        raise KeyError(name)

    def candidate(self, name: str) -> Setting:
        for s in self.trigger_candidates + self.reco_candidates:
            if s.name == name:
                return s
        raise KeyError(name)

    def template(self, name: str) -> SettingTemplate:
        for t in self.templates:
            if t.name == name:
                return t
        raise KeyError(f"unknown template {name}; known: {[t.name for t in self.templates]}")

    def to_json(self) -> Dict:
        """Resolved study (fcl fragments rendered), for the work-directory record."""
        def cfg(c: Config):
            d = {"name": c.name, "condition": dataclasses.asdict(c.condition),
                 "settings": [dataclasses.asdict(s) | {"rendered": s.render()} for s in c.settings]}
            if c.musework:   # only when set: study.json of single-build studies is unchanged
                d["musework"] = c.musework_path()
            return d

        def smp(s: Sample):
            d = dataclasses.asdict(s)
            if s.bins is None:
                d.pop("bins")
            if s.bins2d is None:
                d.pop("bins2d")
            return d
        out = {"name": self.name, "description": self.description,
                "configs": [cfg(c) for c in self.configs()],
                "samples": [smp(s) for s in self.samples],
                "trigger_paths": self.trigger_paths, "objective_paths": self.objective_paths,
                "rate_paths": self.get_rate_paths(), "report_paths": self.get_report_paths(),
                "cosmic_paths": self.get_cosmic_paths(),
                "trigger_candidates": [dataclasses.asdict(s) | {"rendered": s.render()} for s in self.trigger_candidates],
                "reco_candidates": [dataclasses.asdict(s) | {"rendered": s.render()} for s in self.reco_candidates],
                "offline": dataclasses.asdict(self.offline), "explore": dataclasses.asdict(self.explore),
                "timing_events": self.timing_events}
        if self.templates:   # only when set: study.json of studies without templates is unchanged
            out["templates"] = [dataclasses.asdict(t) for t in self.templates]
        if self.holdout_samples:
            out["holdout_samples"] = [smp(s) for s in self.holdout_samples]
        if self.truth_match:   # only when set: study.json of unmatched studies is unchanged
            out["truth_match"] = True
        return out


def load_study(path: str) -> Study:
    """Load STUDY from a study file (a path, or a name under studies/)."""
    if not os.path.isfile(path):   # a work directory of the same name is not a study
        cand = os.path.join(REPO, "studies", path if path.endswith(".py") else path + ".py")
        if os.path.exists(cand):
            path = cand
    spec = importlib.util.spec_from_file_location(f"tct_study_{os.path.basename(path)[:-3]}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not isinstance(getattr(mod, "STUDY", None), Study):
        raise ValueError(f"{path} does not define STUDY = Study(...)")
    return mod.STUDY
