# Provenance

## 2026-11-28 13:00 PST — Step 0

```
$ git status --porcelain -- . ':(exclude)examples/agent-sandbox-rl/bench-results'
```

```
$ git merge --ff-only origin/bench/native-vs-threaded-async
Already up to date.
```

```
$ git rev-parse HEAD HEAD^{tree} HEAD:clients/python/agentic-sandbox-client
437e33c64653a14279765ea3063167e6d08528ee
17091e372c79db90ce891ec739172f23b72bb439
4634fc85d8a0d2e0dbed65df339e6356e1e6e5b6
```

```
$ kubectl config current-context
kind-batch-bench
```

```
$ kubectl get nodes
E1128 13:00:42.864029   75158 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:42.864185   75158 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:42.865281   75158 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:42.865380   75158 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:42.866595   75158 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
The connection to the server 127.0.0.1:55902 was refused - did you specify the right host or port?
```

```
$ kind get clusters
agent-sandbox
agent-sandbox-2
agent-sandbox-stress
batch-bench
sandbox-events-1532
```

```
$ docker ps --format '{{.Names}}'
```

```
$ kubectl get deploy -A | grep -i sandbox
E1128 13:00:43.287102   75163 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.287320   75163 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.288438   75163 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.288578   75163 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.289830   75163 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
The connection to the server 127.0.0.1:55902 was refused - did you specify the right host or port?
```

```
$ kubectl get crd | grep -E 'sandboxclaims|sandboxwarmpools|sandboxtemplates'
E1128 13:00:43.317184   75165 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.317397   75165 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.318573   75165 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.318741   75165 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.319902   75165 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
The connection to the server 127.0.0.1:55902 was refused - did you specify the right host or port?
```

```
$ pgrep -fl 'bench.py'
```

```
$ sysctl -n hw.ncpu
14
```

```
$ docker info --format '{{.NCPU}} {{.MemTotal}}'
14 16808906752
```

```
$ kubectl get node -o jsonpath='{.items[*].status.allocatable.pods}'
E1128 13:00:43.682110   75172 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.682353   75172 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.683446   75172 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.683680   75172 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.684767   75172 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
The connection to the server 127.0.0.1:55902 was refused - did you specify the right host or port?
```

```
$ kubectl get pods -A --field-selector spec.nodeName!= --no-headers | grep -v '^rl-native ' | wc -l
E1128 13:00:43.711557   75173 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.711769   75173 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.712861   75173 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.713002   75173 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.714196   75173 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
The connection to the server 127.0.0.1:55902 was refused - did you specify the right host or port?
       0
```

```
$ kubectl get sandboxwarmpool -n rl-bench -o custom-columns=NAME:.metadata.name,REPLICAS:.spec.replicas --no-headers
E1128 13:00:43.738356   75177 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.738557   75177 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.739746   75177 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.739892   75177 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
E1128 13:00:43.741065   75177 memcache.go:265] "Unhandled Error" err="couldn't get current server API group list: Get \"https://127.0.0.1:55902/api?timeout=32s\": dial tcp 127.0.0.1:55902: connect: connection refused"
The connection to the server 127.0.0.1:55902 was refused - did you specify the right host or port?
```

```
$ docker ps -a --filter name=batch-bench --format '{{.Names}}\t{{.Status}}'
batch-bench-control-plane	Exited (137) 5 weeks ago
```

Stopped at Step 0: batch-bench-control-plane is not running (docker ps does not list it). Waiting on Brian before starting it.

## 2026-11-28 13:02 PST — Step 0, after Brian approved starting the cluster

```
$ docker start batch-bench-control-plane
batch-bench-control-plane
```

```
$ kubectl config current-context
kind-batch-bench
```

```
$ kubectl get nodes
NAME                        STATUS   ROLES           AGE   VERSION
batch-bench-control-plane   Ready    control-plane   39d   v1.35.0
```

```
$ docker ps --format '{{.Names}}'
batch-bench-control-plane
```

```
$ kubectl get deploy -A | grep -i sandbox
agent-sandbox-system   agent-sandbox-controller   1/1     1            1           39d
```

```
$ kubectl get crd | grep -E 'sandboxclaims|sandboxwarmpools|sandboxtemplates'
sandboxclaims.extensions.agents.x-k8s.io      2026-10-20T02:51:52Z
sandboxtemplates.extensions.agents.x-k8s.io   2026-10-20T02:51:52Z
sandboxwarmpools.extensions.agents.x-k8s.io   2026-10-20T02:51:52Z
```

```
$ kubectl get pods -n agent-sandbox-system -o jsonpath='{range .items[*]}{.metadata.name} {.status.phase} {..image} {..imageID}{"
"}{end}'
agent-sandbox-controller-7b6488bc95-9f295 Running kind.local/agent-sandbox-controller:bench kind.local/agent-sandbox-controller:bench sha256:1cdd9b021600b9081bb0c26274b4e7f5b9d2b1149b84124809bb8a4771768d59
```

```
$ kubectl get deploy agent-sandbox-controller -n agent-sandbox-system -o jsonpath='{.spec.template.spec.containers[*].args}'
["--leader-elect=true","--extensions"]```

```
$ pgrep -fl 'bench.py'
```

```
$ kubectl get node -o jsonpath='{.items[*].status.allocatable.pods}'
400```

```
$ kubectl get pods -A --field-selector spec.nodeName!= --no-headers | grep -v '^rl-native ' | wc -l
     171
```

```
$ kubectl get pods -A --no-headers | awk '{print $1}' | sort | uniq -c
   1 agent-sandbox-system
   1 batch-bench-driver
   8 kube-system
   1 local-path-storage
 160 rl-bench
```

```
$ kubectl get sandboxwarmpool -n rl-bench -o custom-columns=NAME:.metadata.name,REPLICAS:.spec.replicas --no-headers
pool-rlb-199723320acc   4
pool-rlb-213f903d4d68   4
pool-rlb-2a8a92f5cea7   4
pool-rlb-37daf1e8f145   4
pool-rlb-4223b199c058   4
pool-rlb-443d941acd83   4
pool-rlb-44739ccefb9e   4
pool-rlb-44e0b4e321c6   4
pool-rlb-49f105f8659c   4
pool-rlb-4bec704debc5   0
pool-rlb-4e759facdb2d   4
pool-rlb-54dfaf3716b2   4
pool-rlb-587db59850f4   4
pool-rlb-58c10771fa3d   0
pool-rlb-5bd6552ba387   4
pool-rlb-641d068b8996   4
pool-rlb-6f8d14a832a5   4
pool-rlb-77568a6192a6   4
pool-rlb-7b7058f5e53a   4
pool-rlb-841b8c58c3b6   4
pool-rlb-85450afaedfb   0
pool-rlb-8586efb1902c   4
pool-rlb-865ed799f581   4
pool-rlb-88392dd1c6bb   4
pool-rlb-8a4aa6184601   0
pool-rlb-90afba08dce3   0
pool-rlb-91b793126116   0
pool-rlb-92ddad681063   4
pool-rlb-95988349ae84   0
pool-rlb-99af955bf22d   4
pool-rlb-9a72be8eb026   0
pool-rlb-9cfed26f9784   4
pool-rlb-a78145c0b98d   4
pool-rlb-a90865126130   0
pool-rlb-aa8b33fa5ab5   4
pool-rlb-ae91a2a24e86   4
pool-rlb-b06f112c5955   4
pool-rlb-b8647ba77ee3   4
pool-rlb-b8b148492fc8   4
pool-rlb-bc8d7759fd8e   4
pool-rlb-bebeee498518   4
pool-rlb-c9470e4793ae   4
pool-rlb-cc6096b6059f   4
pool-rlb-d538c1b2f217   4
pool-rlb-db545d34be58   0
pool-rlb-dcb158053698   4
pool-rlb-ee7404415de7   4
pool-rlb-f2eac1d266b9   4
pool-rlb-f997d86bb977   4
pool-rlb-fcd39402680d   4
```

```
$ kubectl get sandboxwarmpool -A --no-headers | wc -l
      52
```

```
$ kubectl get sandboxclaim -A --no-headers | wc -l
No resources found
       0
```

Pod slots: 400 allocatable - 171 scheduled outside rl-native = 229 < 340. The pod in batch-bench-driver (bench-driver, python:3.12-slim) runs `sleep infinity`, so it is idle. The table above lists the old rl-bench warm pool replicas. Scaling every rl-bench pool with replicas > 0 to 0:
```
$ kubectl patch sandboxwarmpool pool-rlb-199723320acc -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-199723320acc patched
$ kubectl patch sandboxwarmpool pool-rlb-213f903d4d68 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-213f903d4d68 patched
$ kubectl patch sandboxwarmpool pool-rlb-2a8a92f5cea7 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-2a8a92f5cea7 patched
$ kubectl patch sandboxwarmpool pool-rlb-37daf1e8f145 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-37daf1e8f145 patched
$ kubectl patch sandboxwarmpool pool-rlb-4223b199c058 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-4223b199c058 patched
$ kubectl patch sandboxwarmpool pool-rlb-443d941acd83 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-443d941acd83 patched
$ kubectl patch sandboxwarmpool pool-rlb-44739ccefb9e -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-44739ccefb9e patched
$ kubectl patch sandboxwarmpool pool-rlb-44e0b4e321c6 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-44e0b4e321c6 patched
$ kubectl patch sandboxwarmpool pool-rlb-49f105f8659c -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-49f105f8659c patched
$ kubectl patch sandboxwarmpool pool-rlb-4e759facdb2d -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-4e759facdb2d patched
$ kubectl patch sandboxwarmpool pool-rlb-54dfaf3716b2 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-54dfaf3716b2 patched
$ kubectl patch sandboxwarmpool pool-rlb-587db59850f4 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-587db59850f4 patched
$ kubectl patch sandboxwarmpool pool-rlb-5bd6552ba387 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-5bd6552ba387 patched
$ kubectl patch sandboxwarmpool pool-rlb-641d068b8996 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-641d068b8996 patched
$ kubectl patch sandboxwarmpool pool-rlb-6f8d14a832a5 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-6f8d14a832a5 patched
$ kubectl patch sandboxwarmpool pool-rlb-77568a6192a6 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-77568a6192a6 patched
$ kubectl patch sandboxwarmpool pool-rlb-7b7058f5e53a -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-7b7058f5e53a patched
$ kubectl patch sandboxwarmpool pool-rlb-841b8c58c3b6 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-841b8c58c3b6 patched
$ kubectl patch sandboxwarmpool pool-rlb-8586efb1902c -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-8586efb1902c patched
$ kubectl patch sandboxwarmpool pool-rlb-865ed799f581 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-865ed799f581 patched
$ kubectl patch sandboxwarmpool pool-rlb-88392dd1c6bb -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-88392dd1c6bb patched
$ kubectl patch sandboxwarmpool pool-rlb-92ddad681063 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-92ddad681063 patched
$ kubectl patch sandboxwarmpool pool-rlb-99af955bf22d -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-99af955bf22d patched
$ kubectl patch sandboxwarmpool pool-rlb-9cfed26f9784 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-9cfed26f9784 patched
$ kubectl patch sandboxwarmpool pool-rlb-a78145c0b98d -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-a78145c0b98d patched
$ kubectl patch sandboxwarmpool pool-rlb-aa8b33fa5ab5 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-aa8b33fa5ab5 patched
$ kubectl patch sandboxwarmpool pool-rlb-ae91a2a24e86 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-ae91a2a24e86 patched
$ kubectl patch sandboxwarmpool pool-rlb-b06f112c5955 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-b06f112c5955 patched
$ kubectl patch sandboxwarmpool pool-rlb-b8647ba77ee3 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-b8647ba77ee3 patched
$ kubectl patch sandboxwarmpool pool-rlb-b8b148492fc8 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-b8b148492fc8 patched
$ kubectl patch sandboxwarmpool pool-rlb-bc8d7759fd8e -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-bc8d7759fd8e patched
$ kubectl patch sandboxwarmpool pool-rlb-bebeee498518 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-bebeee498518 patched
$ kubectl patch sandboxwarmpool pool-rlb-c9470e4793ae -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-c9470e4793ae patched
$ kubectl patch sandboxwarmpool pool-rlb-cc6096b6059f -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-cc6096b6059f patched
$ kubectl patch sandboxwarmpool pool-rlb-d538c1b2f217 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-d538c1b2f217 patched
$ kubectl patch sandboxwarmpool pool-rlb-dcb158053698 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-dcb158053698 patched
$ kubectl patch sandboxwarmpool pool-rlb-ee7404415de7 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-ee7404415de7 patched
$ kubectl patch sandboxwarmpool pool-rlb-f2eac1d266b9 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-f2eac1d266b9 patched
$ kubectl patch sandboxwarmpool pool-rlb-f997d86bb977 -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-f997d86bb977 patched
$ kubectl patch sandboxwarmpool pool-rlb-fcd39402680d -n rl-bench --type merge -p '{"spec":{"replicas":0}}'
sandboxwarmpool.extensions.agents.x-k8s.io/pool-rlb-fcd39402680d patched
```
```
$ kubectl get pods -n rl-bench --no-headers | wc -l
       1
$ kubectl get pods -A --field-selector spec.nodeName!= --no-headers | grep -v '^rl-native ' | wc -l
      11
```
```
$ kubectl get pods -n rl-bench --no-headers | wc -l
       0
$ kubectl get pods -A --field-selector spec.nodeName!= --no-headers | grep -v '^rl-native ' | wc -l
      11
```

The last rl-bench pod finished terminating seconds after the wait loop. Free pod slots: 400 - 11 = 389 >= 340.

## 2026-11-28 13:04 PST — Step 1

```
$ git -C /Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench tag --merged HEAD | grep -x v1.0.7
v1.0.7
```

v1.0.7 is already reachable, so no tag fetch was needed. Venv created with python3 (Python 3.14.3) and pip install -e SDK[async] -e agent-sandbox-rl[test,async] psutil.

```
$ /Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench/bin/native-bench-venv/bin/python --version
Python 3.14.3
```

```
$ /Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench/bin/native-bench-venv/bin/python -c "import k8s_agent_sandbox, agent_sandbox_rl, kubernetes_asyncio, psutil; print(k8s_agent_sandbox.__file__, agent_sandbox_rl.__file__)"
/Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench/clients/python/agentic-sandbox-client/k8s_agent_sandbox/__init__.py /Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench/examples/agent-sandbox-rl/agent_sandbox_rl/__init__.py
```

```
$ /Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench/bin/native-bench-venv/bin/python -c "import importlib.metadata as m; print(m.version('k8s-agent-sandbox'))"
1.0.11.dev89+g437e33c64
```

```
$ /Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench/bin/native-bench-venv/bin/python -m pytest -q tests/test_native_async_bench.py tests/test_async_fleet.py tests/test_batch_claims.py 2>&1 | tail -4
  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
........................................................................ [ 66%]
.....................................                                    [100%]
109 passed in 3.59s
```

```
$ cd /Users/brian/Desktop/comp_sci/google/agent-sandbox/.claude/worktrees/native-async-bench && git status --porcelain -- . ':(exclude)examples/agent-sandbox-rl/bench-results'
```

## 2026-11-28 13:04 PST — Step 2
```
$ PY tests/native_async_bench.py images
batch-bench-control-plane: tagged 40 images from docker.io/library/python:3.12-slim
$ PY tests/native_async_bench.py setup
node pod capacity 400, pods scheduled 11, a run needs 340 more
created namespace rl-native
created 40 warm pools in rl-native
$ kubectl get sandboxwarmpool -n rl-native --no-headers | wc -l
      40
$ kubectl get pods -n rl-native --no-headers | grep -c Running
160
```

## 2026-11-28 13:05 PST — Step 3 (smoke)
```
$ kubectl get sandboxclaim,lease -n rl-native --no-headers | wc -l
       0
```

Both smoke JSONs passed every Step 3 check: no exception, errors 0, path_ok true. native-run1 had async_claims 8, sync_claims 0 and async_exec_client true. threaded-run1 had sync_claims 8, async_claims 0 and async_exec_client false. burst.acquired was 6 on both. serial.floor_s was 0.0286 (native) and 0.0454 (threaded). exec levels 8 and 16 had completed > 0, errors 0 and stuck_workers 0. Leaks were all 0. provenance.head was 437e33c64653a14279765ea3063167e6d08528ee, dirty false. fd_limit was 1048576 on both.

smoke passed at 437e33c64653a14279765ea3063167e6d08528ee

## 2026-11-28 13:13 PST — Step 4/5
Suite ran 13:05:48–13:13 PST. All 6 runs finished with errors=0 and exception=None.
```
$ kubectl get sandboxclaim,lease -n rl-native --no-headers | wc -l
       0
```
