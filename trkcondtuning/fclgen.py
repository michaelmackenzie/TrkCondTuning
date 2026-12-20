"""
Job fcl generation. Generated fcls are SELF-CONTAINED: the repository templates, the condition
fragment and the setting fragments are inlined as text, so the only #includes left are of
Offline / Production / mu2e-trig-config / EventNtuple files (found through the muse work area).

Order in a job fcl:
    core template -> condition -> settings (Config.ordered(kind) order) -> job overrides
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
from typing import Dict, List, Optional

from .study import Condition, Config, Sample, Study, repo_path, REPO

TEMPLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")

# AprHelixTruthAna inputs: the APR merged helices and the finder's input combo hits (labels
# checked with fhicl-dump of a generated job; see tests/test_fclgen.py)
APR_HELIX_TAG = "TrigAprHelixMerger"
APR_COMBOHIT_TAG = "TrigFlagPH"
STRAWDIGIMC_TAG = "makeSD"
# retrigger mode (Condition.redigitize False): the input's StrawDigiMCs, and the process name
RETRIGGER_STRAWDIGIMC_TAG = "compressDigiMCs"
DEFAULT_RECO_BASE = "Production/JobConfig/recoMC/OnSpill.fcl"
DEFAULT_NTUPLE_BASE = "EventNtuple/fcl/from_mcs-mixed.fcl"


def core_template(cond: Condition) -> str:
    """Trigger-job template of a condition: re-digitization (default) or retrigger."""
    return "redigi_core.fcl" if cond.redigitize else "retrigger_core.fcl"


def trigger_process(cond: Condition) -> str:
    """process_name of the trigger step (the ntuple reads its TriggerResults)."""
    return "Redigitize" if cond.redigitize else "Retrigger"


def template(name: str) -> str:
    with open(os.path.join(TEMPLATES, name)) as f:
        return f.read()


def section(title: str) -> str:
    return f"\n# ================ {title}\n"


# --------------------------------------------------------------------------- conditions
def condition_dir(wd: str, cond: Condition) -> str:
    return os.path.join(wd, "conditions", cond.name)


def install_condition_tables(wd: str, cond: Condition) -> List[str]:
    """Copy the condition's text tables to <wd>/conditions/<name>/; returns the relative paths
    ("conditions/<name>/<file>") DbService finds through MU2E_SEARCH_PATH (which contains wd).
    Copying is skipped when the destination is identical."""
    out = []
    d = condition_dir(wd, cond)
    for t in cond.text_tables:
        src = repo_path(t)
        if not os.path.exists(src):
            raise FileNotFoundError(f"condition {cond.name}: text table {src} not found")
        os.makedirs(d, exist_ok=True)
        dst = os.path.join(d, os.path.basename(src))
        if not (os.path.exists(dst) and _same(src, dst)):
            shutil.copyfile(src, dst)
        out.append(f"conditions/{cond.name}/{os.path.basename(src)}")
    return out


def _same(a: str, b: str) -> bool:
    with open(a, "rb") as fa, open(b, "rb") as fb:
        return fa.read() == fb.read()


def condition_fcl(cond: Condition, wd: str, redigi: bool) -> str:
    """The condition as fcl text. redigi: also set makeSD.UseStatus (the re-digitization step)."""
    if cond.fcl and re.search(r"DbService\.textFile", open(repo_path(cond.fcl)).read()):
        raise ValueError(f"condition {cond.name}: its fcl must not set DbService.textFile (use text_tables)")
    tables = install_condition_tables(wd, cond)
    lines = [section(f"condition {cond.name}")]
    lines.append(f'services.DbService.purpose : "{cond.db_purpose}"')
    lines.append(f'services.DbService.version : "{cond.db_version}"')
    if tables:
        lines.append("services.DbService.textFile : [ " + ", ".join(f'"{t}"' for t in tables) + " ]")
    if cond.fcl:
        lines.append(f"# ---- condition fragment ({cond.fcl})")
        lines.append(open(repo_path(cond.fcl)).read().rstrip())
    if redigi and cond.redigitize:
        lines.append(f"physics.producers.makeSD.UseStatus : {'true' if cond.use_status else 'false'}")
    return "\n".join(lines) + "\n"


def settings_fcl(config: Config, kind: str) -> str:
    """The applicable settings (kind: 'trigger' or 'reco') in include order."""
    s = config.ordered(kind)
    if not s:
        return ""
    return section(f"settings ({kind}) of {config.name}") + "\n".join(x.render() for x in s)


# --------------------------------------------------------------------------- helpers
def filter_label(path: str) -> str:
    """cpr_TrkDe_75m70p_D0200 -> CprTrkDe75m70pD0200"""
    p = path.replace("_", "")
    return p[:1].upper() + p[1:]


def _trigger_paths_line(paths: List[str]) -> str:
    return "physics.trigger_paths : [ TriggerablePath, " + ", ".join(paths) + " ]"


def _quote_list(items: List[str]) -> str:
    return "[ " + ", ".join(f'"{i}"' for i in items) + " ]"


def _no_art_output() -> str:
    return ("outputs : {}\n"
            "physics.OutputPath : []\n"
            "end_paths : []\n"
            "physics.end_paths : []")


def _only_ana_end_path() -> str:
    return "outputs : {}\nphysics.OutputPath : []"


def _ana_block(study: Study, cond: Condition) -> str:
    sdmc = STRAWDIGIMC_TAG if cond.redigitize else RETRIGGER_STRAWDIGIMC_TAG
    return f"""
# end-path analyzer: per-event trigger bits (trig_<path>) and signal-particle truth
physics.analyzers.aprAna : {{
  module_type    : AprHelixTruthAna
  helixSeedTag   : "{APR_HELIX_TAG}"
  comboHitTag    : "{APR_COMBOHIT_TAG}"
  strawDigiMCTag : "{sdmc}"
  triggerPaths   : {_quote_list(study.trigger_paths)}
  # only MC-triggerable events (makeSD doesn't run on the others): the tree entries are the
  # efficiency denominator
  SelectEvents   : [ TriggerablePath ]
}}
physics.AnaPath : [ aprAna{', ' + MATCH_LABEL if study.truth_match else ''} ]
physics.end_paths : [ AnaPath ]
end_paths : [ AnaPath ]
services.TFileService : {{ fileName : "ana.root" }}
""" + (_match_block(study, sdmc) if study.truth_match else "")


MATCH_LABEL = "trigMCMatch"   # tree trigMCMatch/events in ana.root (metrics/trigger.py MATCH_TREE)


def _match_block(study: Study, sdmc: str) -> str:
    """TriggerMCMatch (ArtAnalysis TriggerDiag): per path, how much of the object that fired it
    came from the primary; same events as aprAna (SelectEvents TriggerablePath)."""
    return f"""
# end-path analyzer: truth matching of the objects that fired the paths (Study.truth_match)
physics.analyzers.{MATCH_LABEL} : {{
  module_type        : TriggerMCMatch
  primaryParticleTag : "{RETRIGGER_STRAWDIGIMC_TAG}"
  strawDigiMCTag     : "{sdmc}"
  caloShowerSimTag   : "{RETRIGGER_STRAWDIGIMC_TAG}"
  triggerPaths       : {_quote_list(study.trigger_paths)}
  SelectEvents       : [ TriggerablePath ]
}}
"""


def _selection(sample: Sample) -> str:
    """Signal / cosmic keep the MC-triggerable events; background keeps all (DigitizePath)."""
    if sample.role == "background":
        return 'physics.filters.TriggerableTrigger.TriggerNames : [ "DigitizePath" ]\n'
    return ""


# --------------------------------------------------------------------------- generators
def trig_fcl(study: Study, config: Config, sample: Sample, wd: str, mode: str = "trig") -> str:
    """
    mode "trig"   : trigger-only job, no art output, end-path AprHelixTruthAna -> ana.root
          "stage" : as trig without the analyzer; TC/HS/KS filters of the objective paths in
                    debug mode and an ArtReport line per event
          "timing": as trig without the analyzer; TimeTracker sqlite timing.db
    """
    if mode not in ("trig", "stage", "timing"):
        raise ValueError(mode)
    t = [f"# TrkCondTuning job: {mode}  study={study.name}  config={config.name}  sample={sample.name}\n"
         "# generated; do not edit (see trkcondtuning/fclgen.py)\n",
         section(f"template {core_template(config.condition)}"), template(core_template(config.condition)),
         condition_fcl(config.condition, wd, redigi=True),
         settings_fcl(config, "trigger"),
         section("job overrides"),
         _trigger_paths_line(study.trigger_paths),
         _selection(sample)]
    if mode == "trig":
        t.append(_only_ana_end_path())
        t.append(_ana_block(study, config.condition))
    else:
        t.append(_no_art_output())
    if mode == "stage":
        t.append("services.message.destinations.log.categories.ArtReport.reportEvery : 1\n"
                 "services.message.destinations.log.categories.ArtReport.limit : -1")
        for p in Study.all_paths(study.objective_paths):
            L = filter_label(p)
            t.append(f"physics.filters.{L}TCFilter.debugLevel : 2\n"
                     f"physics.filters.{L}HSFilter.debugLevel : 3\n"
                     f"physics.filters.{L}KSFilter.debugLevel : 3")
    if mode == "timing":
        t.append("services.TimeTracker : { dbOutput : { filename : \"timing.db\" overwrite : true } }\n"
                 "services.scheduler.wantSummary : true")
    return "\n".join(x for x in t if x) + "\n"


def redigi_fcl(study: Study, config: Config, sample: Sample, wd: str, out: str = "dig.art") -> str:
    """Re-digitization (or retrigger) step of an offline job: trigger-scope settings, keeps the
    triggerable events."""
    t = [f"# TrkCondTuning job: offline/redigi  study={study.name}  config={config.name}  sample={sample.name}\n",
         section(f"template {core_template(config.condition)}"), template(core_template(config.condition)),
         condition_fcl(config.condition, wd, redigi=True),
         settings_fcl(config, "trigger"),
         section("job overrides"),
         _trigger_paths_line(study.trigger_paths),
         _selection(sample),
         f'outputs.Output.fileName : "{out}"']
    return "\n".join(x for x in t if x) + "\n"


def reco_fcl(study: Study, config: Config, wd: str, out: str = "mcs.art") -> str:
    """Offline reconstruction step (reco-scope settings)."""
    t = [f"# TrkCondTuning job: offline/reco  study={study.name}  config={config.name}\n",
         section("template reco_core.fcl"), reco_template(config),
         condition_fcl(config.condition, wd, redigi=False),
         settings_fcl(config, "reco"),
         section("job overrides"),
         f'outputs.LoopHelixOutput.fileName : "{out}"']
    return "\n".join(x for x in t if x) + "\n"


def ntuple_fcl(study: Study, config: Config, wd: str) -> str:
    """EventNtuple step (condition applies: ntuple reads the geometry / conditions too)."""
    t = [f"# TrkCondTuning job: offline/ntuple  study={study.name}  config={config.name}\n",
         section("template ntuple.fcl"), ntuple_template(config),
         condition_fcl(config.condition, wd, redigi=False)]
    return "\n".join(t) + "\n"


def _replace_include(text: str, old: str, new: str) -> str:
    line = f'#include "{old}"'
    if text.count(line) != 1:
        raise RuntimeError(f"template: expected one '{line}'")
    return text.replace(line, f'#include "{new}"')


def reco_template(config: Config) -> str:
    """reco_core.fcl with the config's reco base; in retrigger mode without the makeSD StrawDigiMC
    re-labelling (the input's compressDigiMCs are the Production default)."""
    text = template("reco_core.fcl")
    if config.reco_base() != DEFAULT_RECO_BASE:
        text = _replace_include(text, DEFAULT_RECO_BASE, config.reco_base())
    if not config.condition.redigitize:
        head, sep, _ = text.partition("# Re-digitized files have their StrawDigiMCs")
        if not sep:
            raise RuntimeError("reco_core.fcl: StrawDigiMC block not found")
        text = head.rstrip() + "\n# retrigger mode: the input's StrawDigiMCs (compressDigiMCs), Production defaults\n"
    return text


def ntuple_template(config: Config) -> str:
    """ntuple.fcl with the config's ntuple base and the trigger process of the condition's mode."""
    text = template("ntuple.fcl")
    if config.ntuple_base() != DEFAULT_NTUPLE_BASE:
        text = _replace_include(text, DEFAULT_NTUPLE_BASE, config.ntuple_base())
    if not config.condition.redigitize:
        text = text.replace('TriggerProcessName : "Redigitize"', f'TriggerProcessName : "{trigger_process(config.condition)}"')
    return text


def includes(fcl_text: str) -> List[str]:
    """The #include targets of a fcl text."""
    return re.findall(r'^\s*#include\s+"([^"]+)"', fcl_text, flags=re.M)


def check_self_contained(fcl_text: str) -> List[str]:
    """Includes that are not Offline / Production / mu2e-trig-config / EventNtuple files."""
    ok = ("Offline/", "Production/", "mu2e-trig-config/", "EventNtuple/")
    return [i for i in includes(fcl_text) if not i.startswith(ok)]
