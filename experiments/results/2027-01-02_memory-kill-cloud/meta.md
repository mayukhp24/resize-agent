# What stops the memory kill of Java's keyword finder? Tries in the cloud (2027-01-02)

Made after the pair runs (D-029), to prepare the agent's design. Quick tries, not measured runs: another processor, no Kubernetes, the load sender on the same machine.

- **Setup:** `scripts/checks/pairs/kill_cloud.py` in the cloud container. JDK 25.0.5.1 (conda-forge build, the laptop uses Temurin's), ZGC, 2 CPUs and 2 GiB by cgroup v1, `docs=1000 words=10000 vocab=50000`,
  soft heap limit 1 GiB unless noted. R makes the app use 1.25 CPUs; 15 s later the traffic doubles for 29 s.
- **Output:** `output.txt`, memory every half second.

| Settings | Tries | Pod after the jump | Most memory |
|---|---|---|---|
| `-Xmx` 3 GiB, as in the pair runs | 2 | killed after about 2.5 s | 1978, 2000 MiB |
| the same with a soft limit of 600 MiB | 1 | killed after about 2 s | 1984 MiB |
| the same with 2 cleanup threads (`ConcGCThreads=2`), not 1 | 1 | killed after about 2 s | 2045 MiB |
| `-Xmx` 1.6 GiB | 2 | survived, no failed request | 1838, 1870 MiB |

- **Reading:** only a hard limit stops it. Java then lets the requests wait for the cleanups (allocation stalls) and doesn't take more memory.
- **Not tested here:** `memory.high` (cgroup v2), the limit that can change while the pod runs. The cloud container has cgroup v1 for memory, so that needs the laptop.
