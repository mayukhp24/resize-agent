# Testbed setup

The laptop is the only testbed. Record **exact** versions here as they are installed, so results can be reproduced.
Fill in every _TBD_ before the pilot sweep.

## Hardware
| Item | Value |
|---|---|
| CPU | Intel i7-14650HX |
| RAM | 24 GB DDR5 |
| GPU | RTX 5060 mobile (not needed for training; models are CPU tree models) |
| Power / thermal | Plugged in, other apps closed, log CPU frequency during runs |

## Software
| Item | Version | Notes |
|---|---|---|
| OS | _TBD_ | Ubuntu 24.04 planned (native or WSL2); must use cgroup v2 |
| Docker | _TBD_ | |
| kind | _TBD_ | |
| Kubernetes | _TBD_ (≥ 1.35) | in-place pod resize is stable from 1.35 |
| kubectl | _TBD_ | |
| JDK image | _TBD_ | must be a JDK (not JRE) so `jcmd` is available; ZGC |
| Python / Gunicorn | _TBD_ | |
| Go | _TBD_ | |
| k6 | _TBD_ | constant-arrival-rate load |
| Python ML env | _TBD_ | LightGBM / XGBoost, pandas |

## Checks
```bash
stat -fc %T /sys/fs/cgroup/        # expect: cgroup2fs
kubectl version                    # server ≥ v1.35
```

## Steps
_To be written as the week-1 proof of concept is done._

1. Create cluster: `kind create cluster --config manifests/kind-config.yaml` (_TBD_)
2. Deploy test app: _TBD_
3. Resize in place: `kubectl patch pod <pod> --subresource resize --patch '...'`
4. Start sampler: _TBD_

## Known quirks
- ZGC uncommits memory slowly by default; consider a small `-XX:ZUncommitDelay` for experiments.
