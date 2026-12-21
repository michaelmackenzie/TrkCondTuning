"""
GridRunner: the same `submit(jobs) -> List[JobResult]` interface as runner.Runner, but the mu2e jobs run
on the grid through the prodtools MCP servers (`submit_once`, `run_status`; outputs on outstage, nothing
declared in SAM). Job directories end up exactly as after a local run (job.fcl / inputs.txt / cmd.sh,
job.log, ana.root, status.json with the same `key`), so metrics, explore, evalpoint and the cache work
unchanged. Plan: docs/plans/2026-12-19-mu2ebo-analysis-mcp-integration.md section 7.

Rules (the grid differs from the node):
  * a slow job is not a failed job: no wall-clock failure; a batch is only called stalled after
    `stall_s` (default 72 h), and `unknown` from run_status is never a failure;
  * a failed job is resubmitted (new dsconf: batch hash + attempt number) up to `max_attempts` times with
    larger memory / lifetime, then the job fails with a clear message;
  * the lifetime requested is the measured local time per file x files x `slow_factor`;
  * grid wall times are never a performance metric (timing stays local); status.json records the worker
    node for monitoring;
  * submitting is idempotent: every batch has <wd>/grid/<batch id>/state.json, a restarted process adopts
    the run it finds there instead of submitting again.
Kinds that are not grid kinds (timing, offline, stage) go to the `local` Runner if one is given.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

from . import gridentry as ge
from .gridmcp import GridError
from .runner import Job, JobResult, is_cached, log_ok

GRID_DIR = "grid"


def _env_num(environ: Dict[str, str], name: str, default, cast=float):
    v = environ.get(name)
    return default if v in (None, "") else cast(v)


@dataclass
class GridConfig:
    """slow_factor     requested lifetime = local seconds per file x files x slow_factor (slow-node margin)
    min_lifetime_s    floor of the requested lifetime
    fallback_lifetime_s  used when no local job time was measured for the (kind, sample)
    files_per_job     background: at most this many input files per grid job (None: the study's groups);
                      smaller jobs lose less to one slow node
    max_attempts      submissions per batch in one run (the first plus resubmissions)
    retry_scale       memory and lifetime factor per resubmission
    poll_s            seconds between run_status rounds
    stall_s           a batch still not finished this long after submission is reported stalled
    stagger_s         pause between two submissions (concurrent grid submits race on the token)
    tarball           a ready `muse tarball` (None: build one per software build with `muse tarball`)
    prodtools_dir     a prodtools checkout whose worker code ships with the jobs (submit_once's
                      prodtools_dir); None: the jobs run the CVMFS prodtools release"""
    slow_factor: float = 4.0
    min_lifetime_s: float = 3600.0
    fallback_lifetime_s: float = 12 * 3600.0
    files_per_job: Optional[int] = None
    max_attempts: int = 3
    retry_scale: float = 1.5
    poll_s: float = 120.0
    stall_s: float = 72 * 3600.0
    stagger_s: float = 5.0
    memory: str = "4000MB"
    disk: str = "10GB"
    tarball: Optional[str] = None
    prodtools_dir: Optional[str] = None

    def __post_init__(self):
        if self.slow_factor < 1 or self.max_attempts < 1 or self.retry_scale < 1:
            raise ValueError("grid config: slow_factor >= 1, max_attempts >= 1, retry_scale >= 1 required")
        if self.files_per_job is not None and self.files_per_job < 1:
            raise ValueError("grid config: files_per_job must be >= 1")

    @classmethod
    def from_env(cls, environ: Optional[Dict[str, str]] = None) -> "GridConfig":
        """TCT_GRID_SLOW_FACTOR, _FILES_PER_JOB, _MAX_ATTEMPTS, _STALL_H, _POLL_S, _MEMORY, _TARBALL,
        _PRODTOOLS_DIR."""
        e = os.environ if environ is None else environ
        return cls(slow_factor=_env_num(e, "TCT_GRID_SLOW_FACTOR", 4.0),
                   files_per_job=_env_num(e, "TCT_GRID_FILES_PER_JOB", None, int),
                   max_attempts=_env_num(e, "TCT_GRID_MAX_ATTEMPTS", 3, int),
                   stall_s=3600.0 * _env_num(e, "TCT_GRID_STALL_H", 72.0),
                   poll_s=_env_num(e, "TCT_GRID_POLL_S", 120.0),
                   memory=e.get("TCT_GRID_MEMORY") or "4000MB",
                   tarball=e.get("TCT_GRID_TARBALL") or None,
                   prodtools_dir=e.get("TCT_GRID_PRODTOOLS_DIR") or None)


@dataclass
class _Track:
    batch: ge.Batch
    name: str
    dsconf: str
    attempt: int
    tries: int
    submitted_at: float
    jobs: List[Job] = field(default_factory=list)


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _read_json(path: str) -> Optional[Dict]:
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _write_json(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def fhicl_dump(job: Job, env: Optional[Dict[str, str]] = None) -> str:
    """Self-contained text of job.fcl (fhicl-dump in the job's environment, else `env` (the runner's,
    as the local Runner does), and the job's search path)."""
    exports = [ln for ln in job.cmd.splitlines() if ln.startswith("export ")]
    script = "\n".join(exports + ["fhicl-dump job.fcl"]) + "\n"
    use = job.env if job.env is not None else env
    if use is None:
        raise GridError(f"job {job.label} has no environment to run fhicl-dump in")
    r = subprocess.run(["bash", "-c", script], cwd=job.dir, env=use, capture_output=True, text=True)
    if r.returncode != 0:
        raise GridError(f"fhicl-dump job.fcl failed in {job.dir}: {r.stderr[-500:]}")
    return r.stdout


def make_tarball(wd: str, job: Job, env: Optional[Dict[str, str]] = None) -> str:
    """`muse tarball` of the job's muse work area, once per software build (cached under <wd>/grid/tarballs).
    Runs in the job's environment, else `env` (the runner's)."""
    from . import env as envmod
    use = job.env if job.env is not None else env
    if use is None:
        raise GridError(f"job {job.label} has no environment to build the code tarball in")
    # only what goes into the tarball: not the time, host, user or TCT's own state (one tarball per build)
    full = envmod.provenance(use)
    prov = json.dumps({k: full.get(k) for k in ("musework", "build", "repos", "backing")},
                      sort_keys=True, default=str)
    h = hashlib.sha1(prov.encode()).hexdigest()[:12]
    dest = os.path.join(wd, GRID_DIR, "tarballs", f"Code.{h}.tar.bz2")
    if os.path.exists(dest):
        return dest
    work = job.musework or use.get("MUSE_WORK_DIR")
    if not work:
        raise GridError("cannot tell the muse work area to tar (job.musework / MUSE_WORK_DIR)")
    r = subprocess.run(["muse", "tarball"], cwd=work, env=use, capture_output=True, text=True)
    path = None
    for line in r.stdout.splitlines():
        if line.startswith("Tarball:"):
            path = line.split(":", 1)[1].strip()
    if r.returncode != 0 or not path or not os.path.exists(path):
        raise GridError(f"muse tarball failed in {work}: {(r.stderr or r.stdout)[-500:]}")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copy(path, dest + ".tmp")
    os.replace(dest + ".tmp", dest)
    return dest


class GridRunner:
    def __init__(self, wd: str, client=None, config: Optional[GridConfig] = None, local=None,
                 env: Optional[Dict[str, str]] = None, dry_run: bool = False,
                 progress: Callable[[str], None] = None, user: Optional[str] = None,
                 sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.time,
                 dump_fcl: Optional[Callable[[Job], str]] = None,
                 tarball: Optional[Callable[[Job], str]] = None):
        self.wd = os.path.abspath(wd)
        self.client = client
        self.config = config or GridConfig.from_env()
        self.local = local
        self.env = env
        self.dry_run = dry_run
        self._print_fn = progress or (lambda s: print(s, flush=True))
        self.user = user or ge.user_name()
        self._sleep, self._clock = sleep, clock
        self._dump = dump_fcl or (lambda job: fhicl_dump(job, self.env))
        self._tarball = tarball or (lambda job: self.config.tarball or make_tarball(self.wd, job, self.env))
        self._stop = False
        self.max_cores = None
        # jobs.build_jobs reads this: split background samples into grid-sized jobs
        self.bkg_files_per_job = self.config.files_per_job

    @property
    def _print(self) -> Callable[[str], None]:
        return self._print_fn

    @_print.setter
    def _print(self, fn: Callable[[str], None]) -> None:   # evalpoint redirects progress lines here
        self._print_fn = fn
        if self.local is not None:
            self.local._print = fn

    # ------------------------------------------------------------------ state of a batch
    def _batch_dir(self, batch: ge.Batch) -> str:
        return os.path.join(self.wd, GRID_DIR, batch.batch_id)

    def _history(self, batch: ge.Batch) -> List[Dict]:
        return (_read_json(os.path.join(self._batch_dir(batch), "state.json")) or {}).get("attempts", [])

    def _save_history(self, batch: ge.Batch, attempts: List[Dict]) -> None:
        _write_json(os.path.join(self._batch_dir(batch), "state.json"),
                    {"batch": batch.batch_id, "kind": batch.kind, "config": batch.config,
                     "sample": batch.sample, "attempts": attempts})

    def _set_attempt(self, batch: ge.Batch, attempt: int, **kw) -> None:
        hist = self._history(batch)
        for a in hist:
            if a["attempt"] == attempt:
                a.update(kw)
        self._save_history(batch, hist)

    # ------------------------------------------------------------------ submitting
    def _resources(self, batch: ge.Batch, tries: int) -> Tuple[str, str, str]:
        c = self.config
        scale = c.retry_scale ** (tries - 1)
        per_file = ge.local_seconds_per_file(self.wd, batch.kind, batch.sample)
        life, measured = ge.request_lifetime(per_file, batch.per_job, c.slow_factor, min_s=c.min_lifetime_s,
                                             fallback_s=c.fallback_lifetime_s, scale=scale)
        if not measured and tries == 1:
            self._print(f"grid: no local job time measured for {batch.kind}/{batch.sample}; "
                        f"requesting the fallback lifetime {ge.lifetime_string(life)}")
        return ge.scale_size(c.memory, scale), ge.scale_size(c.disk, 1.0), ge.lifetime_string(life)

    def _prepare(self, batch: ge.Batch, dsconf: str, attempt: int, tries: int) -> str:
        """Write grid.fcl and the entry JSON; returns the entry path."""
        d = self._batch_dir(batch)
        fcl = os.path.join(d, "grid.fcl")
        if not os.path.exists(fcl):
            os.makedirs(d, exist_ok=True)
            with open(fcl, "w") as f:
                f.write(ge.grid_fcl_text(self._dump(batch.jobs[0]), batch.desc))
        mem, disk, life = self._resources(batch, tries)
        entry = ge.make_entry(batch, dsconf, fcl, self._tarball(batch.jobs[0]), memory=mem, disk=disk,
                              expected_lifetime=life)
        path = os.path.join(d, f"entry.a{attempt}.json")
        ge.write_entry(path, entry)
        return path

    def _known_to_grid(self, name: str) -> bool:
        """True if run_status knows the run (it was submitted); a missing run or an error is False."""
        try:
            return self.client.call("read", "run_status", name=name, user=self.user).get("state") in (
                "running", "done", "short", "unknown")
        except GridError:
            return False

    def _start(self, batch: ge.Batch, tries: int) -> Optional[_Track]:
        """Adopt the batch's live run, else submit a new one under a new dsconf. None: could not submit."""
        hist = self._history(batch)
        if hist and hist[-1]["state"] == "submitting" and self._known_to_grid(hist[-1]["name"]):
            self._set_attempt(batch, hist[-1]["attempt"], state="submitted")   # we died after the grid accepted it
            hist = self._history(batch)
        if hist and hist[-1]["state"] == "submitted":
            a = hist[-1]
            self._print(f"grid: {batch.kind}/{batch.config}/{batch.sample}: adopting {a['name']}")
            return _Track(batch, a["name"], a["dsconf"], a["attempt"], tries, a.get("t_submit", self._clock()),
                          batch.jobs)
        attempt = len(hist) + 1
        dsconf = ge.dsconf_of(batch.batch_id, attempt)
        name = ge.run_name(self.user, batch.desc, dsconf)
        # record first: a crash between the grid accepting the jobs and our note must not reuse the dsconf
        hist.append({"attempt": attempt, "dsconf": dsconf, "name": name, "state": "submitting",
                     "t_submit": self._clock(), "utc": _now(), "njobs": len(batch.jobs)})
        self._save_history(batch, hist)
        try:
            entry = self._prepare(batch, dsconf, attempt, tries)
            extra = {"prodtools_dir": self.config.prodtools_dir} if self.config.prodtools_dir else {}
            reply = self.client.call("write", "submit_once", json=entry, desc=batch.desc, dsconf=dsconf,
                                     run_as="self", **extra)
        except (GridError, ValueError, OSError) as e:
            self._set_attempt(batch, attempt, state="submit_error", error=str(e))
            self._print(f"grid: submit of {name} failed: {e}")
            return None
        name = reply.get("name", name)
        self._set_attempt(batch, attempt, state="submitted", name=name, cluster=reply.get("cluster_id"),
                          jobid=reply.get("jobid"), outstage=reply.get("outstage"))
        self._print(f"grid: submitted {name}: {len(batch.jobs)} jobs ({batch.kind}/{batch.config}/{batch.sample})")
        if self.config.stagger_s:
            self._sleep(self.config.stagger_s)
        return _Track(batch, name, dsconf, attempt, tries, self._clock(), batch.jobs)

    # ------------------------------------------------------------------ polling and fetching
    def _status(self, t: _Track) -> Dict:
        try:
            return self.client.call("read", "run_status", name=t.name, user=self.user)
        except GridError as e:
            if e.kind == "auth_expired":
                raise   # never retried: the user must renew the ticket / token in their own shell
            return {"state": "unknown", "note": f"run_status failed: {e}"}   # never a failure

    @staticmethod
    def _files_of(reply: Dict, i: int) -> List[str]:
        """Job i's files on outstage. run_status' `outputs` lists only the data files (not the
        log), so the job's outstage directory is always listed too."""
        if i in ((reply.get("jobs") or {}).get("failed") or []):
            return []   # a failed job's outputs (if any) are not trusted
        outs = reply.get("outputs") or {}
        got = list(outs.get(i, outs.get(str(i))) or [])
        base = os.path.join(reply.get("outstage") or "", str(reply.get("cluster_id")), str(i))
        try:
            listed = [os.path.join(base, n) for n in sorted(os.listdir(base))]
        except OSError:
            listed = []
        return got + [f for f in listed if f not in got]

    @staticmethod
    def _copy(src: str, dst: str) -> None:
        shutil.copyfile(src, dst + ".tmp")
        os.replace(dst + ".tmp", dst)

    def _fetch(self, t: _Track, i: int, job: Job, reply: Dict) -> Tuple[bool, str]:
        """Copy job i's outputs into its directory (ana.root, job.log); (ok, reason if not)."""
        files = self._files_of(reply, i)
        root = [f for f in files if os.path.basename(f).startswith("nts.") and f.endswith(".root")]
        logs = [f for f in files if os.path.basename(f).startswith("log.")]
        if not logs:
            return False, "no log file on outstage"
        try:
            self._copy(logs[0], os.path.join(job.dir, "job.log"))
            if root:
                self._copy(root[0], os.path.join(job.dir, "ana.root"))
        except OSError as e:
            return False, f"cannot copy outputs: {e}"
        if not log_ok(os.path.join(job.dir, "job.log"), job.nsteps):
            return False, "art did not exit cleanly (see job.log)"
        if not root:
            return False, "no ana.root on outstage"
        return True, ""

    def _write_status(self, t: _Track, job: Job, ok: bool, reply: Dict, i: int, why: str) -> None:
        node = {}
        try:
            with open(os.path.join(job.dir, "job.log"), errors="replace") as f:
                node = ge.parse_node(f.read())
        except OSError:
            pass
        codes = (reply.get("jobs") or {}).get("exit_codes") or {}
        st = {"exit": codes.get(i, codes.get(str(i), 0 if ok else None)), "ok": ok, "end": _now(),
              "seconds": round(self._clock() - t.submitted_at, 1), "key": job.key, "backend": "grid",
              "run": t.name, "attempt": t.attempt, "tries": t.tries, "index": i, "node": node, "host": node.get("host")}
        if not ok:
            st["reason"] = why
        _write_json(os.path.join(job.dir, "status.json"), st)

    def _finish(self, t: _Track, reply: Dict) -> Tuple[List[JobResult], List[Job]]:
        """Fetch every job of a done / short run: (results, jobs to resubmit)."""
        results: List[JobResult] = []
        failed: List[Job] = []
        for i, job in enumerate(t.jobs):
            ok, why = self._fetch(t, i, job, reply)
            self._write_status(t, job, ok, reply, i, why)
            if ok:
                results.append(JobResult(True, job.dir, False, job, self._clock() - t.submitted_at, 0))
            else:
                failed.append(job)
        return results, failed

    def _fail(self, job: Job, why: str, t: Optional[_Track] = None) -> JobResult:
        os.makedirs(job.dir, exist_ok=True)
        _write_json(os.path.join(job.dir, "status.json"),
                    {"exit": None, "ok": False, "end": _now(), "key": job.key, "backend": "grid",
                     "run": t.name if t else None, "reason": why})
        self._print(f"grid: FAILED {job.label}: {why}")
        return JobResult(False, job.dir, False, job, 0.0, None)

    # ------------------------------------------------------------------ the queue
    def _kill_all(self) -> None:
        """Stop polling. Jobs already on the grid are NOT removed (no cancel tool); they finish, their
        outputs stay on outstage, and a later submit() of the same batch adopts the run."""
        self._stop = True
        if self.local is not None:
            self.local._kill_all()

    def submit(self, jobs: List[Job]) -> List[JobResult]:
        results: Dict[int, JobResult] = {}
        grid_todo: List[Tuple[int, Job]] = []
        other: List[Tuple[int, Job]] = []
        for i, j in enumerate(jobs):
            if is_cached(j):
                results[i] = JobResult(True, j.dir, True, j)
            elif j.kind in ge.GRID_KINDS:
                grid_todo.append((i, j))
            else:
                other.append((i, j))
        self._print(f"{len(jobs)} jobs: {len(jobs) - len(grid_todo) - len(other)} cached, "
                    f"{len(grid_todo)} to run on the grid, {len(other)} local")
        if other:
            if self.local is None:
                raise GridError(f"jobs of kinds {sorted({j.kind for _, j in other})} cannot run on the grid "
                                f"and no local runner was given (timing runs locally)")
            for (i, _), r in zip(other, self.local.submit([j for _, j in other])):
                results[i] = r
        if self.dry_run:
            for _, j in grid_todo:
                self._print(f"  would run on the grid {j.label}")
            return [results.get(i, JobResult(False, j.dir, False, j)) for i, j in enumerate(jobs)]
        if grid_todo:
            for (i, _), r in zip(grid_todo, self._run_grid([j for _, j in grid_todo])):
                results[i] = r
        return [results[i] for i in range(len(jobs))]

    def _run_grid(self, jobs: List[Job]) -> List[JobResult]:
        done: Dict[str, JobResult] = {}
        total, counter = len(jobs), [0]

        def record(r: JobResult) -> None:
            done[r.dir] = r
            counter[0] += 1
            self._print(f"[{counter[0]}/{total}] {'ok    ' if r.ok else 'FAILED'} {r.job.label}"
                        + ("" if r.ok else f"  (see {os.path.join(r.dir, 'status.json')})"))

        for j in jobs:
            j.write()
            st = os.path.join(j.dir, "status.json")
            if os.path.exists(st):
                os.remove(st)
        active: List[_Track] = []

        def launch(batch: ge.Batch, tries: int) -> None:
            while tries <= self.config.max_attempts:
                t = self._start(batch, tries)
                if t is not None:
                    active.append(t)
                    return
                tries += 1
            for j in batch.jobs:
                record(self._fail(j, f"could not submit after {self.config.max_attempts} attempts"))

        for b in ge.plan_batches(jobs):
            launch(b, 1)
        while active and not self._stop:
            for t in list(active):
                reply = self._status(t)
                state = reply.get("state")
                if state in ("done", "short"):
                    active.remove(t)
                    self._set_attempt(t.batch, t.attempt, state="finished", result=state)
                    ok_results, failed = self._finish(t, reply)
                    for r in ok_results:
                        record(r)
                    self._retry_or_fail(t, failed, "job failed on the grid", launch, record)
                elif state == "failed":
                    active.remove(t)
                    self._set_attempt(t.batch, t.attempt, state="finished", result="failed")
                    self._retry_or_fail(t, list(t.jobs), reply.get("error") or reply.get("note") or "run failed",
                                        launch, record)
                elif self._clock() - t.submitted_at > self.config.stall_s:
                    active.remove(t)
                    self._print(f"grid: {t.name} still {state} after {self.config.stall_s / 3600:.0f} h: "
                                "reporting it stalled (it is not cancelled)")
                    for j in t.jobs:
                        record(self._fail(j, f"stalled: {t.name} not finished after "
                                          f"{self.config.stall_s / 3600:.0f} h", t))
            if active:
                self._sleep(self.config.poll_s)
        for t in active:   # stopped by _kill_all
            for j in t.jobs:
                record(self._fail(j, "cancelled", t))
        return [done[j.dir] for j in jobs]

    def _retry_or_fail(self, t: _Track, failed: List[Job], why: str, launch, record) -> None:
        if not failed:
            return
        if t.tries < self.config.max_attempts:
            self._print(f"grid: {len(failed)} of {len(t.jobs)} jobs of {t.name} failed ({why}); "
                        f"resubmitting (attempt {t.tries + 1} of {self.config.max_attempts})")
            for b in ge.plan_batches(failed):
                launch(b, t.tries + 1)
        else:
            for j in failed:
                record(self._fail(j, f"{why}; gave up after {self.config.max_attempts} attempts", t))
