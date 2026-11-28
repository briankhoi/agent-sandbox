# Copyright 2026 The Kubernetes Authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Native async batch path against the thread-backed one, on a kind cluster.

Not a unit test (it needs a live cluster); the filename keeps pytest from
collecting it. Pure helpers are unit-tested in ``test_native_async_bench.py``.

Both arms are ``AsyncSandboxFleet`` with ``claim_mode="batch"`` and the same
``FleetConfig``, so the same batch settings, ``max_concurrent`` and thread pool size:
  native    as shipped. Claims go through ``AsyncBatchClaims`` on the event loop
            and every exec through ``handle.aexec``.
  threaded  ``ThreadedAsyncFleet`` below. It never builds ``AsyncBatchClaims``, so
            each acquire runs the sync fleet's batch acquire on the fleet's thread
            pool (the path every async user had before the native one), and every
            exec runs ``handle.exec`` on that same pool.

kind caps what a claim can show: one node holds about 160 sandboxes and the
controller takes about 1.1 s to bind a claim, so a burst of claims can sit at the
controller's floor on both arms. Each run therefore has three phases:
  serial   4 claims one after another, which measures that floor on this cluster
  burst    the other 156 claims at once, then one exec each (claims/s, time to
           first exec)
  exec     the 160 sandboxes stay claimed while ``EXEC_LEVELS`` concurrent workers
           run ``true`` in them for ``EXEC_MEASURE_S`` (up to 8 workers per sandbox),
           so the driver, not the controller or pod count, has to keep up
Every phase records the driver's CPU seconds, peak threads, open fds and RSS, which
kind cannot hide. The report labels a comparison inconclusive when both arms sit
at the cluster's limit (see ``claim_verdict`` and ``exec_verdict``).

Subcommands:
  images   tag the loaded source image once per task image on every kind node
  setup    create the namespace, templates and warm pools
  run      one arm, one run, in this process (``suite`` starts one per run)
  suite    every planned run that has no result file yet, each in a fresh process
  status   regenerate STATUS.md from the result files
  report   write summary.md from the result files

Each run writes ``<results>/<label>.json`` once it finishes and never overwrites
one, so a stopped suite resumes where it left off. The arm order is rotated each
round, so drift in the cluster spreads evenly across arms.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import resource
import statistics
import subprocess
import sys
import threading
import time
from dataclasses import dataclass

NAMESPACE = "rl-native"
CONTEXT = "kind-batch-bench"
KIND_CLUSTER = "batch-bench"
RUN_ID = "rlnative"
SOURCE_IMAGE = "docker.io/library/python:3.12-slim"
IMAGE_REPO = "bench.local/rl-task"
TEMPLATE_PREFIX = "rln-"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
RESULTS = os.environ.get("RL_BENCH_RESULTS",
                         os.path.join(PKG, "bench-results", "native-async"))
SMOKE = os.environ.get("RL_BENCH_SMOKE") == "1"
# Exits at once on SIGTERM, so released pods don't hold node slots for the
# 30 s grace period (sleep as PID 1 ignores SIGTERM).
KEEPALIVE = ["bash", "-c", "trap 'exit 0' TERM; sleep infinity & wait"]
POD_HEADROOM = 20

IMAGES = 2 if SMOKE else 40
PER_IMAGE = 4
SERIAL_CLAIMS = 2 if SMOKE else 4
EXEC_LEVELS = [8, 16] if SMOKE else [160, 640, 1280]
EXEC_WARMUP_S = 1.0 if SMOKE else 3.0
EXEC_MEASURE_S = 3.0 if SMOKE else 15.0
EXEC_TIMEOUT_S = 60.0
RUNS = 1 if SMOKE else 3
ARMS = ["native", "threaded"]

# Verdict thresholds, fixed before any run.
FLOOR_FACTOR = 1.3      # a burst p50 within 1.3x of the serial floor is at the floor
SERVER_BOUND_UTIL = 0.7  # driver CPU below 0.7 cores means the driver was not the limit
SAME_RATE = 0.1          # throughputs within 10% of each other count as the same


def image(i: int) -> str:
    return f"{IMAGE_REPO}:b{i:02d}"


def image_list() -> list[str]:
    return [image(i) for i in range(IMAGES)]


def task_images() -> list[str]:
    return [img for img in image_list() for _ in range(PER_IMAGE)]


# --------------------------------------------------------------------------- #
# Pure helpers (unit-tested)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class PlannedRun:
    arm: str
    run: int

    @property
    def label(self) -> str:
        return f"{self.arm}-run{self.run}"


def run_plan(runs: int = RUNS, arms: list[str] | None = None) -> list[PlannedRun]:
    """Round k runs every arm once, the order rotated by k."""
    arms = list(arms or ARMS)
    plan = []
    for k in range(runs):
        order = arms[k % len(arms):] + arms[:k % len(arms)]
        plan += [PlannedRun(a, k + 1) for a in order]
    return plan


def percentile(values, p):
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * p / 100
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def dist(values) -> dict:
    return {"n": len(values), "p50": percentile(values, 50), "p90": percentile(values, 90),
            "p99": percentile(values, 99), "max": max(values) if values else None}


def spread(values) -> dict:
    """Median and min-max of one metric over runs, ignoring missing values."""
    vs = [v for v in values if v is not None]
    if not vs:
        return {"median": None, "min": None, "max": None, "n": 0}
    return {"median": statistics.median(vs), "min": min(vs), "max": max(vs), "n": len(vs)}


def overlap(a: dict, b: dict) -> bool:
    return (a["min"] is not None and b["min"] is not None
            and a["min"] <= b["max"] and b["min"] <= a["max"])


def ratio(num, den):
    if num is None or den in (None, 0):
        return None
    return num / den


def compare(native: dict, threaded: dict, *, higher_is_better: bool) -> str:
    """Which arm wins one metric, given each arm's spread over runs."""
    if native["median"] is None or threaded["median"] is None:
        return "missing"
    if overlap(native, threaded):
        return "inside noise"
    native_wins = native["median"] > threaded["median"]
    if not higher_is_better:
        native_wins = not native_wins
    return "native better" if native_wins else "threaded better"


def claim_verdict(floor: dict, native_p50: dict, threaded_p50: dict) -> str:
    """Burst claim latency. If both arms' p50 is within FLOOR_FACTOR of the serial
    floor, the controller set the pace and the claim path cannot show a difference
    on this cluster."""
    if floor["median"] is None:
        return "missing"
    limit = FLOOR_FACTOR * floor["median"]
    if (native_p50["median"] is not None and threaded_p50["median"] is not None
            and native_p50["median"] <= limit and threaded_p50["median"] <= limit):
        return "inconclusive: both arms at the controller floor"
    return compare(native_p50, threaded_p50, higher_is_better=False)


def exec_verdict(native_rate: dict, threaded_rate: dict,
                 native_util: dict, threaded_util: dict) -> str:
    """Exec throughput at one level. Equal rates while neither driver used
    SERVER_BOUND_UTIL cores means the cluster, not the client, set the rate."""
    nr, tr = native_rate["median"], threaded_rate["median"]
    if nr is None or tr is None:
        return "missing"
    same = abs(nr - tr) <= SAME_RATE * max(nr, tr)
    idle = ((native_util["median"] or 0) < SERVER_BOUND_UTIL
            and (threaded_util["median"] or 0) < SERVER_BOUND_UTIL)
    if same and idle:
        return "inconclusive: cluster-bound, neither driver busy"
    return compare(native_rate, threaded_rate, higher_is_better=True)


def summarize(results: list[dict]) -> dict:
    """Per-arm spreads and the verdicts. Runs with errors or an exception are left
    out of the spreads and counted, so a failed run can't look fast."""
    by_arm = {a: [r for r in results if r.get("arm") == a] for a in ARMS}
    clean = {a: [r for r in rs if not r.get("exception") and not r.get("errors")]
             for a, rs in by_arm.items()}
    out: dict = {"runs": {a: len(rs) for a, rs in by_arm.items()},
                 "clean_runs": {a: len(rs) for a, rs in clean.items()},
                 "path_checks_ok": all(r.get("path_ok") for rs in clean.values() for r in rs)}

    def arm_spread(arm, *keys):
        vals = []
        for r in clean[arm]:
            v = r
            for k in keys:
                v = v.get(k) if isinstance(v, dict) else None
            vals.append(v)
        return spread(vals)

    floor = spread([r["serial"]["floor_s"] for rs in clean.values() for r in rs
                    if r.get("serial", {}).get("floor_s") is not None])
    claims = {}
    for key, better in (("acquire_p50_s", False), ("ttfi_p50_s", False),
                        ("last_acquire_s", False), ("claims_per_s", True),
                        ("cpu_ms_per_claim", False), ("peak_threads", False),
                        ("peak_fds", False)):
        n, t = arm_spread("native", "burst", key), arm_spread("threaded", "burst", key)
        claims[key] = {"native": n, "threaded": t, "verdict": compare(
            n, t, higher_is_better=better)}
    claims["acquire_p50_s"]["verdict"] = claim_verdict(
        floor, claims["acquire_p50_s"]["native"], claims["acquire_p50_s"]["threaded"])
    out["serial_floor_s"] = floor
    out["burst"] = claims

    execs = {}
    for level in EXEC_LEVELS:
        row = {}
        for key, better in (("execs_per_s", True), ("latency_p50_s", False),
                            ("latency_p99_s", False), ("cpu_ms_per_exec", False),
                            ("cpu_util", False), ("peak_threads", False),
                            ("peak_fds", False), ("peak_rss_mb", False),
                            ("loop_lag_p99_s", False)):
            n = arm_spread("native", "exec", str(level), key)
            t = arm_spread("threaded", "exec", str(level), key)
            row[key] = {"native": n, "threaded": t,
                        "verdict": compare(n, t, higher_is_better=better)}
        row["execs_per_s"]["verdict"] = exec_verdict(
            row["execs_per_s"]["native"], row["execs_per_s"]["threaded"],
            row["cpu_util"]["native"], row["cpu_util"]["threaded"])
        row["rate_ratio_native_over_threaded"] = ratio(
            row["execs_per_s"]["native"]["median"], row["execs_per_s"]["threaded"]["median"])
        execs[str(level)] = row
    out["exec"] = execs
    # The cluster's exec ceiling: if neither arm gains from the second-highest to the
    # highest level, more concurrency only queued on the cluster.
    if len(EXEC_LEVELS) >= 2:
        hi, lo = str(EXEC_LEVELS[-1]), str(EXEC_LEVELS[-2])
        out["exec_plateau"] = {
            a: ratio(execs[hi]["execs_per_s"][a]["median"],
                     execs[lo]["execs_per_s"][a]["median"]) for a in ARMS}
    out["leaks"] = {a: {"claims_left": sum((r.get("leaks") or {}).get("claims_left") or 0
                                           for r in by_arm[a]),
                        "leases_left": sum((r.get("leaks") or {}).get("leases_left") or 0
                                           for r in by_arm[a]),
                        "pool_threads_left": sum(
                            (r.get("leaks") or {}).get("pool_threads_left") or 0
                            for r in by_arm[a])}
                    for a in ARMS}
    return out


# --------------------------------------------------------------------------- #
# Driver process measurements
# --------------------------------------------------------------------------- #
class Sampler:
    """Samples the driver's threads, open fds and RSS every 50 ms on its own
    thread, so a busy event loop or a full thread pool can't skip samples. The
    peaks reset at each phase."""

    def __init__(self):
        import psutil
        self._proc = psutil.Process()
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self.peak_threads = 0
        self.peak_fds = 0
        self.peak_rss_mb = 0.0
        self._t = threading.Thread(target=self._loop, name="bench-sampler", daemon=True)

    def reset(self) -> None:
        with self._lock:
            self.peak_threads = 0
            self.peak_fds = 0
            self.peak_rss_mb = 0.0

    def _sample(self) -> None:
        p = self._proc
        threads = p.num_threads()
        fds = p.num_fds() if hasattr(p, "num_fds") else 0
        rss = p.memory_info().rss / (1024 * 1024)
        with self._lock:
            self.peak_threads = max(self.peak_threads, threads)
            self.peak_fds = max(self.peak_fds, fds)
            self.peak_rss_mb = max(self.peak_rss_mb, rss)

    def _loop(self) -> None:
        while not self._stop.wait(0.05):
            self._sample()

    def start(self) -> None:
        self._t.start()

    def stop(self) -> None:
        self._stop.set()

    def peaks(self) -> dict:
        self._sample()
        with self._lock:
            return {"peak_threads": self.peak_threads, "peak_fds": self.peak_fds,
                    "peak_rss_mb": round(self.peak_rss_mb, 1)}


def cpu_seconds() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime + r.ru_stime


def raise_fd_limit() -> int:
    """1,280 concurrent execs hold at least as many sockets, past macOS's default
    soft limit of 256 open files. macOS rejects a soft limit above its per-process
    cap (kern.maxfilesperproc) even when the hard limit is unlimited, so try
    smaller values until one is accepted."""
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    for want in (65536, 32768, 16384, 10240, 8192, 4096):
        if soft >= want:
            break
        if hard != resource.RLIM_INFINITY and want > hard:
            continue
        try:
            resource.setrlimit(resource.RLIMIT_NOFILE, (want, hard))
            break
        except (ValueError, OSError):
            continue
    return resource.getrlimit(resource.RLIMIT_NOFILE)[0]


async def loop_lag(samples: list[float]) -> None:
    while True:
        t = time.monotonic()
        await asyncio.sleep(0.01)
        samples.append(max(0.0, time.monotonic() - t - 0.01))


# --------------------------------------------------------------------------- #
# Cluster plumbing
# --------------------------------------------------------------------------- #
def _cluster_config(args):
    from agent_sandbox_rl import ClusterConfig
    return ClusterConfig(name="kind", context=args.context, namespace=args.namespace)


def fleet_config(args):
    """One config for both arms. max_concurrent is the top exec level, so the fleet's
    thread pool (sized from it) never caps the threaded arm's execs."""
    from agent_sandbox_rl import (BatchClaimConfig, FleetConfig, ObservabilityConfig,
                                  ResourceSpec, TemplateSpec)
    return FleetConfig(
        clusters=[_cluster_config(args)], run_id=RUN_ID,
        template_name_prefix=TEMPLATE_PREFIX, warm_per_task=True,
        max_warmpool_size=PER_IMAGE, max_concurrent=max(EXEC_LEVELS),
        ready_timeout=300, claim_mode="batch", batch_claims=BatchClaimConfig(),
        # The breaker counts this run's pods, warm ones included, against the plan;
        # the bench bounds its own pods instead.
        overcommit_factor=0, install_teardown_hooks=False,
        observability=ObservabilityConfig(enable_metrics=False),
        template=TemplateSpec(keepalive_command=list(KEEPALIVE),
                              resources=ResourceSpec(cpu="10m", memory="8Mi")))


def k8s(args):
    from agent_sandbox_rl.cluster import build_api_client
    from kubernetes import client
    api = build_api_client(_cluster_config(args))
    return client.CoreV1Api(api), client.CustomObjectsApi(api), api


def pools(args) -> list[str]:
    cfg = fleet_config(args)
    return [cfg.pool_name(img) for img in image_list()]


def run_claims(custom, args) -> int:
    from agent_sandbox_rl import constants
    return len(custom.list_namespaced_custom_object(
        constants.GROUP, constants.VERSION, args.namespace, constants.CLAIMS_PLURAL,
        label_selector=f"{constants.RUN_ID_LABEL}={RUN_ID}").get("items", []))


def run_leases(api, args) -> int:
    from kubernetes import client

    from agent_sandbox_rl import constants
    return len(client.CoordinationV1Api(api).list_namespaced_lease(
        args.namespace, label_selector=f"{constants.RUN_ID_LABEL}={RUN_ID}").items)


def wait_warm(args, timeout: float = 900) -> dict:
    """Blocks until every pool is at full readyReplicas, no claim of this run exists
    and no pod in the namespace is terminating, then settles."""
    from agent_sandbox_rl import constants
    core, custom, _ = k8s(args)
    names = pools(args)
    t0 = time.monotonic()
    while True:
        states = {}
        for p in names:
            obj = custom.get_namespaced_custom_object(
                constants.GROUP, constants.VERSION, args.namespace,
                constants.WARMPOOLS_PLURAL, p)
            states[p] = (int((obj.get("spec") or {}).get("replicas") or 0),
                         int((obj.get("status") or {}).get("readyReplicas") or 0))
        claims = run_claims(custom, args)
        pods = core.list_namespaced_pod(args.namespace).items
        terminating = sum(1 for p in pods if p.metadata.deletion_timestamp)
        full = all(ready >= spec == PER_IMAGE for spec, ready in states.values())
        if full and claims == 0 and terminating == 0:
            break
        if time.monotonic() - t0 > timeout:
            raise RuntimeError(f"warm state not reached in {timeout}s: claims={claims} "
                               f"terminating={terminating} pools={states}")
        time.sleep(2)
    time.sleep(5)
    return {"warm_wait_s": time.monotonic() - t0, "pods_in_namespace": len(pods)}


def provenance() -> dict:
    def git(*a):
        try:
            return subprocess.run(["git", *a], cwd=PKG, check=True, capture_output=True,
                                  text=True).stdout.strip()
        except Exception as e:  # noqa: BLE001 — record what failed instead
            return f"error: {e}"
    import k8s_agent_sandbox
    import agent_sandbox_rl
    return {"head": git("rev-parse", "HEAD"), "tree": git("rev-parse", "HEAD^{tree}"),
            "dirty": bool(git("status", "--porcelain", "--", ".", "../../clients",
                              ":(exclude)bench-results")),
            "sdk_file": k8s_agent_sandbox.__file__,
            "rl_file": agent_sandbox_rl.__file__, "smoke": SMOKE,
            "python": sys.version.split()[0], "platform": sys.platform,
            "cpu_count": os.cpu_count()}


# --------------------------------------------------------------------------- #
# Arms
# --------------------------------------------------------------------------- #
def threaded_fleet_class():
    from agent_sandbox_rl import AsyncSandboxFleet

    class ThreadedAsyncFleet(AsyncSandboxFleet):
        """``AsyncSandboxFleet`` without ``AsyncBatchClaims``: the state its
        constructor leaves for any other claim mode, so every acquire and release
        takes the thread-pool branch. ``_sync_acquire_unpatched`` returning False
        keeps ``setup`` from deferring the sync batch's preparation to an async
        batch that no longer exists."""

        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self._async_batch_claims = None
            self._fleet._async_batch_claims = None
            self._fleet._defer_sync_batch_prepare = False

        def _sync_acquire_unpatched(self) -> bool:
            return False

    return ThreadedAsyncFleet


def build_fleet(args, arm: str):
    """A fleet over the pools ``setup`` created: it plans the same names and creates
    nothing, and under the shared run id its teardown deletes no pool."""
    from agent_sandbox_rl import AsyncSandboxFleet, SandboxFleet
    sync = SandboxFleet(fleet_config(args))
    sync.load_tasks(task_images())
    sync.plan()
    cls = AsyncSandboxFleet if arm == "native" else threaded_fleet_class()
    return cls(sync_fleet=sync)


def exec_fn(fleet, arm: str):
    if arm == "native":
        return lambda h: h.aexec(["true"], timeout=EXEC_TIMEOUT_S)
    return lambda h: fleet._to_thread(h.exec, ["true"], timeout=EXEC_TIMEOUT_S)


def path_check(fleet, handles, arm: str) -> dict:
    """Proves each arm took the path it names: the handles' batch claim type, and
    whether the cluster built its async exec client."""
    from agent_sandbox_rl.batch_claims import AsyncBatchClaim, BatchClaim
    async_claims = sum(isinstance(h._batch_claim, AsyncBatchClaim) for h in handles)
    sync_claims = sum(isinstance(h._batch_claim, BatchClaim) for h in handles)
    async_exec = any(getattr(c, "_async_exec_core_api", None) is not None
                     for c in fleet._fleet.registry)
    if arm == "native":
        ok = async_claims == len(handles) and async_exec
    else:
        ok = sync_claims == len(handles) and not async_exec
    return {"async_claims": async_claims, "sync_claims": sync_claims,
            "async_exec_client": async_exec, "path_ok": ok}


async def run_arm(args, arm: str, sampler: Sampler) -> dict:
    fleet = build_fleet(args, arm)
    run = exec_fn(fleet, arm)
    tasks = list(fleet.tasks)
    lags: list[float] = []
    lag_task = asyncio.create_task(loop_lag(lags))
    out: dict = {"pool_workers": fleet._thread_pool()._max_workers}
    handles = []
    errors: list[str] = []
    try:
        # Serial: one claim at a time, each from a different image. The first pays
        # for opening the batch, so the floor is the median of the rest.
        seen, serial, serial_idx = set(), [], set()
        for i, t in enumerate(tasks):
            if len(serial) == SERIAL_CLAIMS:
                break
            if t.image in seen:
                continue
            seen.add(t.image)
            serial_idx.add(i)
            t0 = time.monotonic()
            h = await fleet.acquire(t)
            serial.append(time.monotonic() - t0)
            handles.append(h)
            await run(h)
        out["serial"] = {"acquire_s": serial,
                         "floor_s": statistics.median(serial[1:]) if len(serial) > 1 else None}

        # Burst: the remaining claims at once, then one exec each.
        rest = [t for i, t in enumerate(tasks) if i not in serial_idx]
        acquired, ttfi = [], []
        sampler.reset()
        lags.clear()
        cpu0 = cpu_seconds()
        t0 = time.monotonic()

        async def one(t):
            try:
                h = await fleet.acquire(t)
            except Exception as e:  # noqa: BLE001 — recorded, the step carries on
                errors.append(f"acquire {type(e).__name__}: {e}"[:300])
                return
            acquired.append(time.monotonic() - t0)
            handles.append(h)
            try:
                await run(h)
                ttfi.append(time.monotonic() - t0)
            except Exception as e:  # noqa: BLE001
                errors.append(f"first exec {type(e).__name__}: {e}"[:300])

        await asyncio.wait_for(asyncio.gather(*(one(t) for t in rest)), timeout=600)
        wall = time.monotonic() - t0
        cpu = cpu_seconds() - cpu0
        last = max(acquired) if acquired else None
        out["burst"] = {"n": len(rest), "acquired": len(acquired), "wall_s": wall,
                        "acquire_s": dist(acquired), "ttfi_s": dist(ttfi),
                        "acquire_p50_s": percentile(acquired, 50),
                        "ttfi_p50_s": percentile(ttfi, 50), "last_acquire_s": last,
                        "claims_per_s": (len(acquired) / last) if last else None,
                        "cpu_s": cpu,
                        "cpu_ms_per_claim": 1000 * cpu / max(1, len(acquired)),
                        "loop_lag_s": dist(lags), **sampler.peaks()}
        out.update(path_check(fleet, handles, arm))

        # Exec: every level runs on all claimed sandboxes.
        out["exec"] = {}
        for level in EXEC_LEVELS:
            out["exec"][str(level)] = await exec_level(handles, level, run, sampler, lags,
                                                       errors)
    finally:
        lag_task.cancel()
        t0 = time.monotonic()
        rel = await asyncio.gather(*(fleet.release(h) for h in handles),
                                   return_exceptions=True)
        errors += [f"release {type(e).__name__}: {e}"[:300] for e in rel
                   if isinstance(e, BaseException)]
        out["release_s"] = time.monotonic() - t0
        await fleet.teardown()
        await fleet.aclose()
    out["errors"] = len(errors)
    out["error_samples"] = errors[:10]
    return out


async def exec_level(handles, level: int, run, sampler: Sampler, lags: list[float],
                     errors: list[str]) -> dict:
    """``level`` workers, worker i on sandbox i mod len(handles), each running one
    exec after another. Only execs that start inside the measured window count."""
    t_start = time.monotonic()
    t_measure = t_start + EXEC_WARMUP_S
    t_end = t_measure + EXEC_MEASURE_S
    lat: list[float] = []
    level_errors = 0

    async def worker(i: int):
        nonlocal level_errors
        h = handles[i % len(handles)]
        while True:
            t = time.monotonic()
            if t >= t_end:
                return
            try:
                await run(h)
            except Exception as e:  # noqa: BLE001
                if t >= t_measure:
                    level_errors += 1
                    errors.append(f"exec@{level} {type(e).__name__}: {e}"[:300])
                # A failure that returns without suspending would otherwise spin
                # and starve the loop for the rest of the level.
                await asyncio.sleep(0.05)
                continue
            if t >= t_measure:
                lat.append(time.monotonic() - t)

    workers = [asyncio.create_task(worker(i)) for i in range(level)]
    await asyncio.sleep(max(0.0, t_measure - time.monotonic()))
    cpu0, w0 = cpu_seconds(), time.monotonic()
    sampler.reset()
    lags.clear()
    await asyncio.sleep(max(0.0, t_end - time.monotonic()))
    # The loop may wake late on a busy arm, so CPU use is per second actually measured.
    cpu, window = cpu_seconds() - cpu0, time.monotonic() - w0
    peaks = sampler.peaks()
    lag = dist(list(lags))
    _, stuck = await asyncio.wait(workers, timeout=EXEC_TIMEOUT_S + 30)
    for w in stuck:
        w.cancel()
    return {"level": level, "sandboxes": len(handles), "completed": len(lat),
            "errors": level_errors, "stuck_workers": len(stuck),
            "execs_per_s": len(lat) / EXEC_MEASURE_S,
            "latency_p50_s": percentile(lat, 50), "latency_p99_s": percentile(lat, 99),
            "cpu_s": cpu, "cpu_window_s": window, "cpu_util": cpu / window,
            "cpu_ms_per_exec": 1000 * cpu / max(1, len(lat)),
            "loop_lag_p99_s": lag["p99"], **peaks}


def leak_check(args, timeout: float = 120) -> dict:
    core, custom, api = k8s(args)
    t0 = time.monotonic()
    while True:
        claims, leases = run_claims(custom, args), run_leases(api, args)
        if (claims == 0 and leases == 0) or time.monotonic() - t0 > timeout:
            break
        time.sleep(2)
    return {"claims_left": claims, "leases_left": leases,
            "pool_threads_left": sum(t.name.startswith("asrl-async") and t.is_alive()
                                     for t in threading.enumerate())}


# --------------------------------------------------------------------------- #
# Subcommands
# --------------------------------------------------------------------------- #
def _result_path(label: str) -> str:
    return os.path.join(RESULTS, f"{label}.json")


def cmd_images(args) -> int:
    nodes = subprocess.run(["kind", "get", "nodes", "--name", args.kind_cluster], check=True,
                           capture_output=True, text=True).stdout.split()
    for node in nodes:
        for img in image_list():
            subprocess.run(["docker", "exec", node, "ctr", "-n", "k8s.io", "images", "tag",
                            "--force", SOURCE_IMAGE, img], check=True, capture_output=True)
        print(f"{node}: tagged {IMAGES} images from {SOURCE_IMAGE}")
    return 0


def cmd_setup(args) -> int:
    from kubernetes import client

    from agent_sandbox_rl import SandboxFleet
    core, _, _ = k8s(args)
    nodes = core.list_node().items
    cap = sum(int(n.status.allocatable.get("pods", "0")) for n in nodes)
    used = len(core.list_pod_for_all_namespaces(field_selector="spec.nodeName!=").items)
    # The pools plus their refills after a run's release.
    need = 2 * IMAGES * PER_IMAGE + POD_HEADROOM
    print(f"node pod capacity {cap}, pods scheduled {used}, a run needs {need} more")
    if cap - used < need:
        print("not enough pod slots on the cluster's nodes", file=sys.stderr)
        return 1
    try:
        core.create_namespace(client.V1Namespace(metadata=client.V1ObjectMeta(
            name=args.namespace)))
        print(f"created namespace {args.namespace}")
    except client.ApiException as e:
        if e.status != 409:
            raise
    f = SandboxFleet(fleet_config(args))
    f.load_tasks(task_images())
    f.setup()
    print(f"created {len(f.plan_.entries)} warm pools in {args.namespace}")
    return 0


def clean_stale(args) -> None:
    """Deletes this run's claims and Leases left by a run that stopped midway, or
    every later warm wait would time out."""
    from kubernetes import client

    from agent_sandbox_rl import constants
    _, custom, api = k8s(args)
    sel = f"{constants.RUN_ID_LABEL}={RUN_ID}"
    claims, leases = run_claims(custom, args), run_leases(api, args)
    if claims or leases:
        print(f"deleting {claims} claims and {leases} Leases left by an earlier run",
              flush=True)
        custom.delete_collection_namespaced_custom_object(
            constants.GROUP, constants.VERSION, args.namespace, constants.CLAIMS_PLURAL,
            label_selector=sel)
        client.CoordinationV1Api(api).delete_collection_namespaced_lease(
            args.namespace, label_selector=sel)


def cmd_run(args) -> int:
    label = PlannedRun(args.arm, args.run).label
    path = _result_path(label)
    if os.path.exists(path):
        print(f"{label}: result exists, skipped")
        return 0
    os.makedirs(RESULTS, exist_ok=True)
    out: dict = {"label": label, "arm": args.arm, "run": args.run,
                 "provenance": provenance(), "fd_limit": raise_fd_limit(),
                 "settings": {"images": IMAGES, "per_image": PER_IMAGE,
                              "serial_claims": SERIAL_CLAIMS, "exec_levels": EXEC_LEVELS,
                              "exec_warmup_s": EXEC_WARMUP_S,
                              "exec_measure_s": EXEC_MEASURE_S}}
    sampler = Sampler()
    sampler.start()
    try:
        out["warm"] = wait_warm(args)
        out.update(asyncio.run(run_arm(args, args.arm, sampler)))
    except Exception as e:  # noqa: BLE001 — recorded so the run counts as failed
        out["exception"] = f"{type(e).__name__}: {e}"[:1000]
    finally:
        sampler.stop()
    try:
        out["leaks"] = leak_check(args)
    except Exception as e:  # noqa: BLE001
        out["leaks"] = {"error": f"{type(e).__name__}: {e}"[:300]}
    with open(path, "w") as f:
        json.dump(out, f, indent=2, sort_keys=True)
    print(f"{label}: errors={out.get('errors')} exception={out.get('exception')}")
    return 0


def cmd_status(args) -> int:
    lines = ["# native vs threaded async bench status", ""]
    for p in run_plan():
        path = _result_path(p.label)
        if not os.path.exists(path):
            lines.append(f"- [ ] {p.label}")
            continue
        with open(path) as f:
            r = json.load(f)
        flags = []
        if r.get("errors"):
            flags.append(f"errors={r['errors']}")
        if r.get("exception"):
            flags.append("exception")
        if r.get("path_ok") is False:
            flags.append("WRONG-PATH")
        lines.append(f"- [x] {p.label} {' '.join(flags)}".rstrip())
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "STATUS.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    return 0


def cmd_suite(args) -> int:
    clean_stale(args)
    cmd_status(args)
    for p in run_plan():
        if os.path.exists(_result_path(p.label)):
            continue
        print(f"{time.strftime('%H:%M:%S')} {p.label}", flush=True)
        cmd = [sys.executable, os.path.abspath(__file__), "run", "--arm", p.arm,
               "--run", str(p.run), "--context", args.context,
               "--namespace", args.namespace]
        try:
            subprocess.run(cmd, check=False, timeout=1800)
        except subprocess.TimeoutExpired:
            print(f"{p.label}: timed out after 1800 s", flush=True)
        clean_stale(args)
        cmd_status(args)
    return 0


def _load() -> list[dict]:
    rs = []
    for p in run_plan():
        path = _result_path(p.label)
        if os.path.exists(path):
            with open(path) as f:
                rs.append(json.load(f))
    return rs


def _fmt(v, digits=2):
    if v is None:
        return "-"
    return f"{v:.{digits}f}" if isinstance(v, float) else str(v)


def _cell(s: dict, digits=2) -> str:
    return f"{_fmt(s['median'], digits)} ({_fmt(s['min'], digits)}-{_fmt(s['max'], digits)})"


def cmd_report(args) -> int:
    s = summarize(_load())
    lines = ["# Native vs threaded async batch, kind", "",
             f"Runs: {s['runs']}, clean: {s['clean_runs']}, "
             f"path checks ok: {s['path_checks_ok']}", "",
             f"Serial claim floor (median of serial claims 2..n, both arms): "
             f"{_cell(s['serial_floor_s'])} s", "",
             "## Burst claims", "", "| metric | native | threaded | verdict |",
             "| :-- | --: | --: | :-- |"]
    for k, row in s["burst"].items():
        lines.append(f"| {k} | {_cell(row['native'])} | {_cell(row['threaded'])} | "
                     f"{row['verdict']} |")
    for level, row in s["exec"].items():
        lines += ["", f"## Exec, {level} concurrent workers", "",
                  "| metric | native | threaded | verdict |", "| :-- | --: | --: | :-- |"]
        for k, cell in row.items():
            if isinstance(cell, dict):
                lines.append(f"| {k} | {_cell(cell['native'], 3)} | "
                             f"{_cell(cell['threaded'], 3)} | {cell['verdict']} |")
        lines.append(f"| native / threaded execs/s | "
                     f"{_fmt(row['rate_ratio_native_over_threaded'])} | | |")
    lines += ["", f"Exec plateau (top level / next level, execs/s): {s.get('exec_plateau')}",
              "", f"Leaks: {s['leaks']}", "", "```json",
              json.dumps(s, indent=2, sort_keys=True), "```"]
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:60]))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--context", default=CONTEXT)
    p.add_argument("--namespace", default=NAMESPACE)
    p.add_argument("--kind-cluster", default=KIND_CLUSTER)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("images", "setup", "suite", "status", "report"):
        sub.add_parser(name)
    r = sub.add_parser("run")
    r.add_argument("--arm", choices=ARMS, required=True)
    r.add_argument("--run", type=int, required=True)
    for name in ("images", "setup", "suite", "status", "report", "run"):
        sp = sub.choices[name]
        sp.add_argument("--context", default=argparse.SUPPRESS)
        sp.add_argument("--namespace", default=argparse.SUPPRESS)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return {"images": cmd_images, "setup": cmd_setup, "run": cmd_run, "suite": cmd_suite,
            "status": cmd_status, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
