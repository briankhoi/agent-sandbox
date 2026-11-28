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

"""Unit tests for the pure parts of ``native_async_bench.py`` and its threaded arm."""

import native_async_bench as nb
from test_batch_claims import _batch_cluster

from agent_sandbox_rl import FleetConfig
from agent_sandbox_rl.cluster import ClusterRegistry


def _s(median, lo=None, hi=None):
  return {"median": median, "min": median if lo is None else lo,
          "max": median if hi is None else hi, "n": 3}


def test_run_plan_rotates_the_arm_order_each_round():
  assert [p.label for p in nb.run_plan(3, ["native", "threaded"])] == [
      "native-run1", "threaded-run1", "threaded-run2", "native-run2",
      "native-run3", "threaded-run3"]


def test_claim_verdict_is_inconclusive_when_both_arms_sit_at_the_floor():
  floor = _s(1.1)
  assert nb.claim_verdict(floor, _s(1.2), _s(1.4)).startswith("inconclusive")
  # One arm above the floor makes the claim path visible, so the arms are compared.
  assert nb.claim_verdict(floor, _s(1.2), _s(3.0, 2.8, 3.2)) == "native better"
  assert nb.claim_verdict(floor, _s(2.0, 1.8, 2.2), _s(2.1, 2.0, 2.3)) == "inside noise"


def test_exec_verdict_needs_a_busy_driver_to_call_equal_rates_a_tie():
  idle, busy = _s(0.3), _s(0.95)
  assert nb.exec_verdict(_s(500), _s(480), idle, idle).startswith("inconclusive")
  # Equal rates with a saturated driver is a real result, not the cluster's cap.
  assert nb.exec_verdict(_s(500, 490, 510), _s(480, 470, 489), idle, busy) == \
      "native better"
  assert nb.exec_verdict(_s(900, 880, 920), _s(400, 390, 410), idle, idle) == \
      "native better"


def test_summarize_leaves_failed_runs_out_of_the_spreads():
  def run(arm, rate, **extra):
    return {"arm": arm, "path_ok": True,
            "serial": {"floor_s": 1.0},
            "burst": {"acquire_p50_s": 2.0},
            "exec": {str(level): {"execs_per_s": rate, "cpu_util": 0.9}
                     for level in nb.EXEC_LEVELS}, **extra}
  results = [run("native", 900), run("threaded", 400),
             run("threaded", 10_000, errors=3), run("native", 10_000, exception="x")]
  s = nb.summarize(results)
  top = s["exec"][str(nb.EXEC_LEVELS[-1])]["execs_per_s"]
  assert top["native"]["max"] == 900 and top["threaded"]["max"] == 400
  assert s["clean_runs"] == {"native": 1, "threaded": 1}


def test_threaded_arm_never_builds_the_async_batch(make_cluster):
  c = _batch_cluster(make_cluster)
  c.supports_native_async_batch = True
  cls = nb.threaded_fleet_class()
  af = cls(FleetConfig(claim_mode="batch", max_concurrent=4), registry=ClusterRegistry([c]))
  assert af._async_batch_claims is None and af._fleet._async_batch_claims is None
  assert not af._can_use_native_async_batch(c)
  assert af._fleet._defer_sync_batch_prepare is False
  af.close()


async def test_threaded_arm_acquires_through_the_sync_batch(make_cluster):
  c = _batch_cluster(make_cluster)
  af = nb.threaded_fleet_class()(FleetConfig(claim_mode="batch", max_concurrent=4),
                                 registry=ClusterRegistry([c]))
  af.load_tasks(["img"] * 2)
  af._fleet.plan()
  handles = [await af.acquire(t) for t in af.tasks]
  assert len(c.batches) == 1 and len(c.batches[0].acquired) == 2
  await af.teardown()
  af.close()
  assert len(handles) == 2


def test_raise_fd_limit_falls_back_when_the_os_rejects_a_value(monkeypatch):
  """macOS refuses a soft limit above kern.maxfilesperproc, so the first tries fail."""
  calls = []

  def fake_set(_which, limits):
    calls.append(limits[0])
    if limits[0] > 10240:
      raise ValueError("current limit exceeds maximum limit")

  monkeypatch.setattr(nb.resource, "getrlimit", lambda _w: (256, nb.resource.RLIM_INFINITY))
  monkeypatch.setattr(nb.resource, "setrlimit", fake_set)
  nb.raise_fd_limit()
  assert calls == [65536, 32768, 16384, 10240]
