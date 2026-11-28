# Native vs thread-backed async batch: local kind benchmark prompt (2026-11-28, v2)

Paste the block below into a new Claude Code chat started at the root of your `agent-sandbox` checkout. It needs no earlier chat. Expect about 45 minutes, most of it unattended: about 10 minutes of checks and setup, a 3 minute smoke test, and about 25 minutes for the 6 runs. Pasting it again after an interruption is safe, because finished runs are skipped and the suite deletes stale claims and Leases when it starts.

```
You are running one benchmark in the agent-sandbox repo, on the local kind cluster batch-bench. The RL library (examples/agent-sandbox-rl) has two ways for AsyncSandboxFleet to claim sandboxes in claim_mode="batch":
- native: AsyncBatchClaims drives the SDK's AsyncSandboxBatch on the event loop, and handle.aexec runs each exec over an async WebSocket client. No thread per task.
- threaded: the older path. Each await runs the sync fleet's batch acquire, and each exec runs handle.exec, on the fleet's thread pool (agent_sandbox_rl/async_fleet.py, _to_thread and _thread_pool).
Native was only ever measured against per_claim, so nobody knows how much of its gain comes from being native and how much from batch itself. This run compares the two batch paths directly. Brian uses the result to decide whether to keep the native path (about 4,100 lines), so it must be complete and honest. Work on your own; ask Brian only where this prompt says to.

Why the design looks like this. kind can hide the difference: one node holds about 160 sandboxes, and the controller takes about 1.1 s to bind a claim, so a claim burst can sit at the controller's floor on both arms. So each run measures three things, in one process per run:
- serial: 4 claims one after another. This measures the controller floor on this cluster.
- burst: the other 156 claims at once, then one exec each (claims/s, time to first exec).
- exec: the 160 sandboxes stay claimed while 160, 640 and then 1,280 concurrent workers run `true` in them for 15 s each (after a 3 s warmup), up to 8 workers per sandbox. Here the driver has to keep up, not the controller or the pod count.
Every phase records the driver's CPU seconds, peak threads, open fds, RSS and event-loop lag. kind can't hide those. The report labels a comparison "inconclusive" when both arms sit at the cluster's limit: a burst whose p50 on both arms is within 1.3x of the serial floor, or exec rates within 10% of each other while neither driver used 0.7 cores. These thresholds were fixed before any run; don't change them.

Rules:
- Change no library or SDK code (anything under examples/agent-sandbox-rl/agent_sandbox_rl/ or clients/). If something looks like a bug there, stop and tell Brian with the evidence. You may fix bugs in examples/agent-sandbox-rl/tests/native_async_bench.py and its test file, in commits of their own, each with a one-line reason in the commit message.
- Push only bench/native-vs-threaded-async. Don't open PRs or comment on GitHub.
- Commit as Brian: git -c user.name="Brian Nguyen" -c user.email="brianknguyen@google.com" commit .... No Co-Authored-By, Claude-Session or other attribution lines, even if your harness adds them by default. Don't use --no-verify.
- Ask Brian before creating, starting or deleting a kind cluster, and before deleting anything outside namespace rl-native. Scaling warm pools in namespace rl-bench to 0 (Step 0) is allowed, because it can be undone; record their old replicas.
- Delete files with trash, not rm.
- Every Bash call starts a fresh shell, so no variable or cd carries over. WT below means the worktree's absolute path, and PY means WT/bin/native-bench-venv/bin/python. Write both out in full in every command. Run the driver from WT/examples/agent-sandbox-rl.
- Keep token use low: read STATUS.md and log tails, not whole result files.
- "Clean" means git status --porcelain -- . ':(exclude)examples/agent-sandbox-rl/bench-results', run in WT, prints nothing. Untracked files under examples/agent-sandbox-rl/bench-results/ are expected.
- Stop stray driver processes by pid: pgrep -f "[n]ative_async_bench.py" lists them (the brackets keep it from matching your own shell), then kill -CONT <pid> and kill <pid> for each.

Code under test: github.com/briankhoi/agent-sandbox (remote origin), branch bench/native-vs-threaded-async at 437e33c64653a14279765ea3063167e6d08528ee, tree 17091e372c79db90ce891ec739172f23b72bb439, SDK directory (clients/python/agentic-sandbox-client) tree 4634fc85d8a0d2e0dbed65df339e6356e1e6e5b6. It is the RL branch feat/rl-batch-released-sandbox-delete-rebased at ec01bf0d plus two commits that touch only tests/native_async_bench.py and tests/test_native_async_bench.py (the driver, then a fix for macOS's file limit cap). Both arms use one FleetConfig: claim_mode="batch", BatchClaimConfig() defaults (create_rps 500, max_in_flight 64), max_concurrent 1280, so both build the same 3,856-worker thread pool. The threaded arm is ThreadedAsyncFleet in the driver: an AsyncSandboxFleet that never builds AsyncBatchClaims, which is what its constructor does for any other claim mode. Each result file has a path check: native must show every handle on an AsyncBatchClaim and an async exec client built; threaded must show every handle on a sync BatchClaim and no async exec client.

Step 0. Checks. Write each command and its output to WT/examples/agent-sandbox-rl/bench-results/native-async/PROVENANCE.md (create the directory). On a re-paste, append under a new dated heading.
- git fetch origin bench/native-vs-threaded-async. The worktree is .claude/worktrees/native-async-bench. If it's missing, create it with git worktree add .claude/worktrees/native-async-bench origin/bench/native-vs-threaded-async, then git -C .claude/worktrees/native-async-bench checkout -B bench/native-vs-threaded-async origin/bench/native-vs-threaded-async. WT is its absolute path (git -C .claude/worktrees/native-async-bench rev-parse --show-toplevel).
- In WT: it must be clean (if not, tell Brian), then git merge --ff-only origin/bench/native-vs-threaded-async. On a first paste, git rev-parse HEAD HEAD^{tree} HEAD:clients/python/agentic-sandbox-client must print 437e33c64653a14279765ea3063167e6d08528ee, 17091e372c79db90ce891ec739172f23b72bb439 and 4634fc85d8a0d2e0dbed65df339e6356e1e6e5b6. On a re-paste, git merge-base --is-ancestor 437e33c64653a14279765ea3063167e6d08528ee HEAD must succeed, and git log --oneline 437e33c64653a14279765ea3063167e6d08528ee..HEAD must show only your own driver fixes and result commits. If a check fails, stop and tell Brian.
- kubectl config current-context must be kind-batch-bench, and kubectl get nodes must show every node Ready. If kind get clusters doesn't list batch-bench, or docker ps doesn't list batch-bench-control-plane, stop and ask Brian. Starting or creating it needs his OK.
- The controller is Running with the extensions: kubectl get deploy -A | grep -i sandbox, and kubectl get crd | grep -E 'sandboxclaims|sandboxwarmpools|sandboxtemplates' lists all three. Record the controller's image and imageID (kubectl get pods -A -l <its labels> -o jsonpath='{..imageID}', or describe the pod).
- Nothing else is using the cluster: pgrep -fl "bench.py" prints nothing, and docker ps --format '{{.Names}}' shows only batch-bench nodes. Otherwise ask Brian.
- Record the CPU split, because kind and the driver share this Mac: sysctl -n hw.ncpu, and docker info --format '{{.NCPU}} {{.MemTotal}}'.
- Pod slots: a run needs 340 (160 warm sandboxes, their 160 refills after release, 20 headroom). Allocatable pods: kubectl get node -o jsonpath='{.items[*].status.allocatable.pods}' (sum them). Pods scheduled outside rl-native: kubectl get pods -A --field-selector spec.nodeName!= --no-headers | grep -v '^rl-native ' | wc -l. If allocatable minus that is below 340 and namespace rl-bench holds warm pools from earlier benchmarks, record kubectl get sandboxwarmpool -n rl-bench -o custom-columns=NAME:.metadata.name,REPLICAS:.spec.replicas --no-headers in PROVENANCE.md, then scale each to 0 with kubectl patch sandboxwarmpool <name> -n rl-bench --type merge -p '{"spec":{"replicas":0}}' and wait until kubectl get pods -n rl-bench --no-headers | wc -l prints 0. If it's still below 340, ask Brian.

Step 1. Environment.
- The SDK takes its version from git tags, and the RL package needs k8s-agent-sandbox>=1.0.6. A fork clone without upstream tags versions it 0.1.devN and pip then fails with ResolutionImpossible. Check git -C WT tag --merged HEAD | grep -x v1.0.7. If that prints nothing, run git -C WT fetch https://github.com/kubernetes-sigs/agent-sandbox tag v1.0.7 and check again (v1.0.7 is an ancestor of this branch). Write the result in PROVENANCE.md.
- Create WT/bin/native-bench-venv with a Python of 3.11 or newer (try python3, python3.14, python3.13, python3.12, python3.11): <python> -m venv WT/bin/native-bench-venv, then WT/bin/native-bench-venv/bin/pip install -e "WT/clients/python/agentic-sandbox-client[async]" -e "WT/examples/agent-sandbox-rl[test,async]" psutil. Skip this if the venv already exists in WT. The [async] extras are required: without kubernetes_asyncio the native arm silently falls back to threads (the path check would then fail).
- PY -c "import k8s_agent_sandbox, agent_sandbox_rl, kubernetes_asyncio, psutil; print(k8s_agent_sandbox.__file__, agent_sandbox_rl.__file__)" must print two paths inside WT. PY -c "import importlib.metadata as m; print(m.version('k8s-agent-sandbox'))" must print 1.0.6 or higher, with a dev suffix at most (0.1.dev... means the tag is missing).
- From WT/examples/agent-sandbox-rl: PY -m pytest -q tests/test_native_async_bench.py tests/test_async_fleet.py tests/test_batch_claims.py. All 109 must pass (7, 21 and 81). Don't run the full suites.
- WT must still be clean.

Step 2. Images and pools.
- From WT/examples/agent-sandbox-rl: PY tests/native_async_bench.py images. It tags docker.io/library/python:3.12-slim as bench.local/rl-task:b00 to b39 on every kind node (earlier benchmarks used the same names, so this usually only re-tags). If it fails because python:3.12-slim is missing from a node, run docker pull docker.io/library/python:3.12-slim and kind load docker-image docker.io/library/python:3.12-slim --name batch-bench, then run images again. If kind load fails, ask Brian.
- Pools: if kubectl get sandboxwarmpool -n rl-native --no-headers | wc -l prints 40, skip setup. Otherwise run PY tests/native_async_bench.py setup. It checks pod slots, creates namespace rl-native, 40 templates (rln-*) and 40 warm pools of 4 replicas, and waits until they are Ready. Afterwards the count must be 40 and kubectl get pods -n rl-native --no-headers | grep -c Running must print 160.

Step 3. Smoke test. Skip it if PROVENANCE.md records "smoke passed at <current HEAD>".
- From WT/examples/agent-sandbox-rl, with the Bash tool's run_in_background: RL_BENCH_SMOKE=1 RL_BENCH_RESULTS=bench-results/native-async-smoke PY tests/native_async_bench.py suite > bench-results/native-async-smoke.log 2>&1
  Smoke uses 2 images x 4 sandboxes, exec levels 8 and 16 for 3 s each, and one run per arm (native-run1, threaded-run1). It takes about 3 minutes.
- Check both JSONs in bench-results/native-async-smoke/: no "exception" key; errors is 0; path_ok is true; native-run1 has async_claims 8, sync_claims 0 and async_exec_client true; threaded-run1 has sync_claims 8, async_claims 0 and async_exec_client false; burst.acquired is 6 (8 minus 2 serial); serial.floor_s is a number; exec has keys "8" and "16", each with completed above 0, errors 0 and stuck_workers 0; leaks shows claims_left 0, leases_left 0 and pool_threads_left 0; provenance.head is HEAD and provenance.dirty is false; fd_limit is at least 4096 (record the number in PROVENANCE.md).
- If it fails because of the driver, fix the driver in its own commit and smoke again. If it fails in library code, stop and tell Brian with the traceback. When it passes, record "smoke passed at <HEAD>" in PROVENANCE.md, then trash bench-results/native-async-smoke and bench-results/native-async-smoke.log.

Step 4. The run. From WT/examples/agent-sandbox-rl, with the Bash tool's run_in_background:
RL_BENCH_RESULTS=bench-results/native-async PY tests/native_async_bench.py suite >> bench-results/native-async/suite.log 2>&1
- It runs 6 runs, one fresh process each: native-run1, threaded-run1, threaded-run2, native-run2, native-run3, threaded-run3 (the order rotates each round). Each waits for all 40 pools to be full before it starts. Expect about 4 minutes per run, about 25 minutes in all.
- Keep the Mac awake: find the pid with pgrep -f "[n]ative_async_bench.py suite" (take the last pid it prints), then run caffeinate -dimsu -w <pid> in the background.
- Check progress with tail -3 bench-results/native-async/suite.log and cat bench-results/native-async/STATUS.md every 5 minutes, not more often.
- If it stops, stop stray driver processes by pid (see the rules), check that pgrep -f "[n]ative_async_bench.py" prints nothing, then start the same command again (it resumes) and start caffeinate again.
- Errored runs: if a STATUS line shows errors=, exception or WRONG-PATH, read that run's error_samples or exception. Move the file to bench-results/native-async/superseded/ with a one-line reason in superseded/WHY.md, and run it once more with PY tests/native_async_bench.py run --arm <arm> --run <k> (same RL_BENCH_RESULTS). Don't retry a third time. The report leaves runs with errors or an exception out of every median, so a variant with no clean run reads "missing". WRONG-PATH means an arm didn't take the path it names: stop and tell Brian, because then the comparison is void. Errors that appear only at exec level 1280, on one arm or both, are a finding, not noise: quote them; they show where that arm or the cluster gives out.

Step 5. Report and push.
- RL_BENCH_RESULTS=bench-results/native-async PY tests/native_async_bench.py report writes bench-results/native-async/summary.md and prints its tables.
- Record kubectl get sandboxclaim,lease -n rl-native --no-headers | wc -l once more, after the last run and before anything else touches the cluster. It should print 0.
- If you scaled rl-bench pools in Step 0, leave them at 0 and say so; Brian decides whether to restore them.
- Stop caffeinate. git add bench-results/native-async (JSONs, STATUS.md, PROVENANCE.md, summary.md, suite.log, superseded/ if any). Commit "bench(agent-sandbox-rl): native vs threaded async batch on kind" with the identity from the rules, then git push origin bench/native-vs-threaded-async.

Reading the result. Medians are of 3 runs, with min-max; if the two ranges overlap the report says "inside noise", not a win. Apply these in order and write down which hold, with the numbers:
1. Client cost, which kind can't hide: burst cpu_ms_per_claim, exec cpu_ms_per_exec at each level, and peak_threads, peak_fds and peak_rss_mb. If native is lower outside noise, that holds on any cluster. Expect threaded peak threads near the exec level (one pool thread per in-flight exec) and native in the tens.
2. Burst claims: the acquire_p50_s verdict. "inconclusive: both arms at the controller floor" means this cluster can't show a claim-path difference; say so and don't read claims_per_s or ttfi as a win either way. Otherwise report the verdicts for acquire_p50_s, ttfi_p50_s and claims_per_s.
3. Exec throughput at each level (known asymmetry: the native exec client's connection pool is 1,000 (cluster.py pool_maxsize), so at level 1,280 native has at most 1,000 execs in flight and threaded has 1,280. If native is lower only at 1,280, say that this cap is a candidate cause and decide on the 160 and 640 levels): the execs_per_s verdict and native/threaded ratio. "inconclusive: cluster-bound" at a level means the cluster capped both arms there. A real client-side result looks like: threaded cpu_util near or above 1.0 (a saturated driver) and a lower rate or higher latency_p99_s outside noise. Also give exec_plateau: a value near 1.0 for both arms means going from 640 to 1,280 workers added nothing, so the cluster was the ceiling at the top level.
4. loop_lag_p99_s on the native arm: above 0.1 s at a level means the event loop itself is the bottleneck there. Say which levels.
5. Leaks: any non-zero claims_left, leases_left or pool_threads_left is a finding. Quote it.
Then answer in one line each: "Native is cheaper on the client: yes / no / inside noise", "Native is faster on kind: yes / no / inconclusive (cluster-bound)", and "A meaningful speed measurement was possible on kind: yes / no", each with the deciding numbers. If speed is inconclusive but client cost clearly favors native, say plainly that the speed question needs a bigger cluster (GKE), and that the client-cost result already stands.

Paste back, in this order and nothing else:
(a) the five reading-guide items with their numbers, then the three one-line answers;
(b) the Burst claims table and the three Exec tables from summary.md, as printed;
(c) run accounting: planned 6, files present, clean, errored, superseded, retried;
(d) the claim and Lease counts after the smoke run and after the last run;
(e) the CPU split from Step 0 (Mac cores, Docker VM cores), and whether you scaled rl-bench pools;
(f) the commit SHA you pushed, and https://github.com/briankhoi/agent-sandbox/compare/437e33c64653a14279765ea3063167e6d08528ee...bench/native-vs-threaded-async;
(g) wall-clock time, any driver fix with its reason, and anything you did differently from this prompt, with the reason.
```

## What each reference was checked against (29e7071e)

| Reference | Where |
|---|---|
| Native path: `AsyncBatchClaims` built when `claim_mode == "batch"`; acquire takes `_acquire_native_batch` only if `_async_batch_claims` is set, `_sync_acquire_unpatched()` and `cluster.supports_native_async_batch` | `async_fleet.py` `__init__`, `_can_use_native_async_batch`, `acquire` |
| `supports_native_async_batch` is false without `kubernetes_asyncio`, hence the `[async]` extras | `cluster.py` `supports_native_async_batch` |
| Threaded arm: constructor's non-batch state (`_async_batch_claims = None`, sync fleet `_async_batch_claims = None`, `_defer_sync_batch_prepare = False`) | `async_fleet.py` `__init__` else branch, `fleet.py:252-253` |
| `setup` sets `_defer_sync_batch_prepare` from `_sync_acquire_unpatched()`, hence the override | `async_fleet.py` `setup` and the strategy paths |
| `release` and `teardown` take the thread branch when `_async_batch_claims` is None or the handle's claim is not an `AsyncBatchClaim` | `async_fleet.py` `release`, `teardown` |
| `handle.aexec(command, timeout=)`, native when the cluster has `async_exec_core_api`; `handle.exec(command, timeout=)` on the pool | `handles.py` |
| Both batch paths open their batch on first acquire, so neither arm is pre-opened | `batch_claims.py` `acquire` and `_batch_for` |
| Pool sizing `min(4096, max(64, mc + 64, mc + 2 x window + 16))` = 3,856 for `max_concurrent` 1280 | `_thread_pool`; built against a mock registry with this driver's `fleet_config` |
| Plan: 40 entries, 4 replicas each, pool names `pool-rln-<hash>` matching `pools()` | built against a mock registry |
| A fleet that only plans warms nothing, so its teardown deletes no pool | `fleet.py` `teardown` docstring (shared run id) |
| CLI: subcommands images, setup, run (--arm, --run), suite, status, report; `RL_BENCH_RESULTS`, `RL_BENCH_SMOKE` | `build_parser`, module constants; `--help`, `status` and `report` run in the cloud |
| 7 + 21 + 81 = 109 unit tests pass; mutations of the threaded switch, floor rule, same-rate rule, errored-run filter and order rotation each fail a test | run in the cloud, no cluster |
| `raise_fd_limit` steps down (65536 to 4096) because macOS rejects a soft limit above kern.maxfilesperproc; unit-tested with a fake setrlimit, mutation-checked | `native_async_bench.py` `raise_fd_limit` |
| Native exec pool is 1,000 connections (`pool_maxsize` 1000 into the aiohttp connector limit) against 1,280 workers | `cluster.py` `_build_fast_ws_core_api`, `kubernetes_asyncio/client/rest.py` |
| Fresh fork clone has no tags and `pip install` fails (reproduced); fetching `v1.0.7` fixes it | `agent-sandbox-rl/pyproject.toml` `k8s-agent-sandbox>=1.0.6` |
| Not run in the cloud | anything against a cluster (kind can't run pods there), so `run_arm`, `exec_level` and the suite are unexecuted end to end; the smoke step exists for that |
