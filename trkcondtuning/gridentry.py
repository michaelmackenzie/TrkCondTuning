"""
Pure helpers of the grid backend: batches of TCT jobs, prodtools entry JSON, names, resource requests.

A *batch* is the TCT jobs of one (kind, config, sample) that share job.fcl and the number of input files:
one prodtools entry, one `submit_once`, one grid job per TCT job (grid job i = jobs[i], i.e. the i-th group
of `per_job` files of the entry's input list).

Nothing here talks to prodtools or the grid. The entry shape relies on two prodtools features that the
G1 survey (plan section 7.6) found missing; they are marked PRODTOOLS-CHANGE below:
  P1  input_data keyed by absolute /pnfs paths under inloc "dir:/pnfs/": an explicit file list, no SAM
      query; the worker streams them via xrootd (prodtools branch tct-abs-inputs-local-fcl)
  P2  "fcl_embed": true with `fcl` an absolute path to a self-contained local file: embedded, not #included
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import statistics
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from .runner import Job

OUTSTAGE = "outstage"
GRID_KINDS = ("trig",)          # kinds whose outputs are ana.root + the art log; the rest run locally
TFILE_PATTERN = "nts.owner.{desc}.version.sequencer.root"   # TFileService name prodtools substitutes
MAX_JOBS_PER_ENTRY = 10000      # prodtools submit_once limit


@dataclass
class Batch:
    """TCT jobs sharing (kind, config, sample, files per job, event cap): one prodtools entry."""
    kind: str
    config: str
    sample: str
    per_job: int
    jobs: List[Job]
    max_events: Optional[int] = None   # the local job's `-n` (None: all events)

    @property
    def files(self) -> List[str]:
        return [f for j in self.jobs for f in j.inputs]

    @property
    def batch_id(self) -> str:
        """12 hex digits from the member jobs' keys (what the batch computes)."""
        h = hashlib.sha1("\n".join(sorted(j.key for j in self.jobs)).encode())
        return h.hexdigest()[:12]

    @property
    def desc(self) -> str:
        return "tct" + self.kind


def plan_batches(jobs: Sequence[Job]) -> List[Batch]:
    """Group jobs by (kind, config, sample, number of input files), in job order, at most
    MAX_JOBS_PER_ENTRY jobs per batch. Jobs of one batch must share job.fcl (checked)."""
    groups: Dict[Tuple, List[Job]] = {}
    for j in jobs:
        if j.kind not in GRID_KINDS:
            raise ValueError(f"job {j.label}: kind {j.kind!r} cannot run on the grid (grid kinds: {GRID_KINDS})")
        if not j.inputs:
            raise ValueError(f"job {j.label} has no input files")
        groups.setdefault((j.kind, j.config, j.sample, len(j.inputs), event_cap(j)), []).append(j)
    out = []
    for (kind, config, sample, per, cap), js in groups.items():
        fcls = {j.files.get("job.fcl") for j in js}
        if len(fcls) != 1:
            raise ValueError(f"jobs of {kind}/{config}/{sample} have different job.fcl; cannot share an entry")
        for i in range(0, len(js), MAX_JOBS_PER_ENTRY):
            out.append(Batch(kind, config, sample, per, js[i:i + MAX_JOBS_PER_ENTRY], cap))
    return out


def event_cap(job: Job) -> Optional[int]:
    """The `-n N` of a job's mu2e command (sample.nevents), or None. On the grid it becomes the
    prodtools entry's `events` (--events-per-job: source.maxEvents in each job's fcl), the same cap.
    It cannot go in the batch fcl: prodtools appends its own source.maxEvents after the fcl."""
    m = re.search(r"inputs\.txt\s+-n\s+(\d+)", job.cmd)
    return int(m.group(1)) if m else None


def dsconf_of(batch_id: str, attempt: int) -> str:
    """A desc+dsconf pair is single-use: the batch hash plus the attempt number."""
    if attempt < 1:
        raise ValueError("attempt starts at 1")
    return f"tct{batch_id}a{attempt}"


def run_name(user: str, desc: str, dsconf: str) -> str:
    """The name run_status takes (prodtools: the cnf name without .tar)."""
    return f"cnf.{user}.{desc}.{dsconf}.0"


def user_name(environ: Optional[Dict[str, str]] = None) -> str:
    env = os.environ if environ is None else environ
    user = env.get("USER") or env.get("LOGNAME")
    if not user:
        raise ValueError("cannot tell the user name ($USER is not set)")
    return user


def lifetime_string(seconds: float) -> str:
    """jobsub expected_lifetime: whole hours ('6h'), at least 1 h."""
    return f"{max(1, math.ceil(seconds / 3600.0))}h"


def grid_fcl_text(dumped: str, desc: str) -> str:
    """The self-contained fcl of a batch: fhicl-dump of job.fcl, with the TFileService output named
    so prodtools can template it (nts.<owner>.<desc>.<dsconf>.<sequencer>.root). The event cap is
    not set here (see event_cap)."""
    return dumped.rstrip("\n") + f'\nservices.TFileService.fileName : "{TFILE_PATTERN.format(desc=desc)}"\n'


PNFS_INLOC = "/pnfs/"   # dir: inloc of the inputs: a dir: under /pnfs streams via xrootd


def make_entry(batch: Batch, dsconf: str, fcl_path: str, code: str, *, memory: str, disk: str,
               expected_lifetime: str) -> Dict:
    """The prodtools entry of a batch (one JSON object; the file holds a list of one).
    PRODTOOLS-CHANGE P1: input_data keys are absolute /pnfs paths under inloc dir:/pnfs/ (explicit
    list, no SAM; dCache is streamed via xrootd on the worker).
    PRODTOOLS-CHANGE P2: fcl_embed with fcl an absolute path to a self-contained file."""
    if not os.path.isabs(fcl_path):
        raise ValueError("fcl_path must be absolute")
    bad = [f for f in batch.files if not f.startswith(PNFS_INLOC)]
    if bad:
        raise ValueError(f"grid inputs must be /pnfs paths (streamed via xrootd), got e.g. {bad[0]}")
    entry = {"desc": batch.desc, "dsconf": dsconf, "fcl": fcl_path, "fcl_embed": True, "code": code,
             "njobs": len(batch.jobs), "inloc": "dir:" + PNFS_INLOC,
             "input_data": {f: batch.per_job for f in batch.files},
             "outloc": {"*.root": OUTSTAGE},
             "memory": memory, "disk": disk, "expected_lifetime": expected_lifetime}
    if batch.max_events is not None:
        entry["events"] = int(batch.max_events)   # per-job source.maxEvents, set by prodtools
    return entry


def write_entry(path: str, entry: Dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump([entry], f, indent=1, sort_keys=True)
        f.write("\n")


# --------------------------------------------------------------------------- resource requests
def _read_json(path: str) -> Optional[Dict]:
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _nfiles(jobdir: str) -> int:
    try:
        with open(os.path.join(jobdir, "inputs.txt")) as f:
            return max(1, sum(1 for line in f if line.strip()))
    except OSError:
        return 1


def local_seconds_per_file(wd: str, kind: str, sample: str) -> Optional[float]:
    """Median local wall time per input file of the finished LOCAL jobs of (kind, sample) in the work
    directory (any configuration); None if there are none. Grid jobs never count (node speed differs)."""
    import glob
    vals = []
    for d in glob.glob(os.path.join(wd, "jobs", kind, "*", sample, "*")):
        st = _read_json(os.path.join(d, "status.json"))
        if st and st.get("ok") and st.get("backend", "local") == "local" and st.get("seconds"):
            vals.append(st["seconds"] / _nfiles(d))
    return statistics.median(vals) if vals else None


def request_lifetime(per_file_s: Optional[float], nfiles: int, factor: float, *, min_s: float,
                     fallback_s: float, scale: float = 1.0) -> Tuple[float, bool]:
    """(requested lifetime in seconds, measured?). Measured local time per file x files x slow-node
    factor, at least min_s; no measurement: fallback_s. `scale` > 1 on a resubmission."""
    if per_file_s is None:
        return fallback_s * scale, False
    return max(min_s, per_file_s * nfiles * factor) * scale, True


def scale_size(size: str, scale: float) -> str:
    """'4000MB' x 1.5 -> '6000MB' (jobsub size strings, MB or GB)."""
    m = re.fullmatch(r"(\d+)\s*(MB|GB)", size)
    if not m:
        raise ValueError(f"size must look like '4000MB' or '4GB', got {size!r}")
    return f"{int(math.ceil(int(m.group(1)) * scale))}{m.group(2)}"


# --------------------------------------------------------------------------- worker node
NODE_PATTERNS = {"host": r"^(?:HOSTNAME|Hostname|host)\s*[:=]\s*(\S+)",
                 "site": r"^(?:GLIDEIN_Site|GLIDEIN_ResourceName)\s*[:=]\s*(\S+)",
                 "cpu": r"^model name\s*:\s*(.+?)\s*$"}


def parse_node(log_text: str) -> Dict[str, Optional[str]]:
    """Worker host / site / CPU model from a job log, as far as it carries them (None otherwise).
    For monitoring only: never a performance metric."""
    out: Dict[str, Optional[str]] = {}
    for key, pat in NODE_PATTERNS.items():
        m = re.search(pat, log_text, re.M)
        out[key] = m.group(1) if m else None
    return out
