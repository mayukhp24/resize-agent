#!/usr/bin/env python3
"""Run driver: one whole run from one config file (docs/CHECKLIST.md phase 3). Run WITHOUT sudo:

    python3 scripts/run/run.py CONFIG.toml            a measured run, into experiments/results/<date>_<name>/
    python3 scripts/run/run.py CONFIG.toml --try      a quick try of the scripts, into ~/resize-agent-logs/tries/

Before a measured run: sudo bash scripts/cluster/08-measured-runs.sh once after each boot (speed limit 65, cores set aside, updates paused;
D-018, D-023), close the browser and other apps, leave the laptop alone. A measured run refuses to start unless the run hygiene of D-023 holds:
speed limit 65, power profile "performance", on the charger, the app's cores and their twin threads free of everything else, no browser,
no software update running or due, no automatic suspend, no other pods in the default namespace. --try allows all of it, and its meta.md
says it is not a measured run.

What one run does:
  1. checks the laptop, deploys the app from its pod template, and waits until it answers
  2. starts the samplers (cgroup files, laptop clock and temperature, and per runtime: Java GC CPU or Gunicorn workers)
  3. starts wrk2 at a constant rate for warmup_s + duration_s; t = 0 is the end of the warmup
  4. at each [[event]]'s time: resizes the pod in place and/or sets the runtime's knob, in the safe order (below)
  5. collects the app's log (and Java's GC log), the pod's final state and events, then removes the app, also after a failure
  6. merges everything into run.csv, one row per second, checks the run, and writes meta.md (merge.py)
The config's fields, the knob of each runtime and every column of run.csv are explained in scripts/run/README.md.

Safe order (CHECKLIST phase 7): when the memory limit goes down, the runtime shrinks first, then the pod; otherwise the pod changes first, and the
knob is set only once the kernel's cpu.max and memory.max really show the new limits.
"""
import argparse
import csv
import datetime
import gzip
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import tomllib
from pathlib import Path
from urllib.request import urlopen

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts/monitoring"))
from cgroup_sampler import find_cgroup  # noqa: E402
import merge  # noqa: E402  (scripts/run/merge.py)

MIB = 1 << 20
CPU = Path("/sys/devices/system/cpu")
SPEED_LIMIT = CPU / "intel_pstate/max_perf_pct"
WRK2 = Path.home() / ".local/bin/wrk2"
APPLY_TIMEOUT_S = 90        # Kubernetes took up to 23 s to apply a memory decrease (LOG 2026-12-16)
KNOBS = {"java": ("SoftMaxHeapSize", "knob_softmax_mib"), "python": ("Gunicorn workers", "knob_workers"), "go": ("GOMEMLIMIT", "knob_gomemlimit_mib")}
FIELDS = {
    "": {"name", "runtime", "warmup_s", "duration_s", "notes", "app", "pod", "start", "load", "event"},
    "app": {"pod", "files", "port", "path", "vars", "setup"},
    "pod": {"cpu", "memory", "cores"},
    "start": {"java": {"xmx", "softmax"}, "python": {"workers"}, "go": {"gomemlimit", "gogc"}},
    "load": {"rate", "connections", "step"},
    "step": {"at_s", "for_s", "rate", "connections"},
    "event": {"at_s", "cpu", "memory", "knob", "knob_share"},
}


class RunFailed(Exception):
    pass


# ---------- quantities, written the Kubernetes way ("1500m" or "1.5" CPUs, "2Gi" or "512Mi" memory) ----------

def cpu_cores(q):
    q = str(q)
    return int(q[:-1]) / 1000 if q.endswith("m") else float(q)


def mem_bytes(q):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(Ki|Mi|Gi|k|M|G)?", str(q))
    if not m:
        raise ValueError(f"not a memory amount: {q!r} (write it like 512Mi or 2Gi)")
    return int(float(m[1]) * {"Ki": 1 << 10, "Mi": MIB, "Gi": 1 << 30, "k": 10**3, "M": 10**6, "G": 10**9}.get(m[2], 1))


def core_list(text):
    out = []
    for part in str(text).split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


# ---------- config ----------

def load_config(path):
    """Read and check the config; every mistake found is reported at once, before anything starts."""
    cfg = tomllib.loads(Path(path).read_text())
    errors = []

    def unknown(section, keys, allowed):
        errors.extend(f"unknown field {section + '.' if section else ''}{k}" for k in sorted(set(keys) - allowed))

    unknown("", cfg, FIELDS[""])
    for key in ("name", "runtime", "warmup_s", "duration_s", "app", "pod", "start", "load"):
        if key not in cfg:
            errors.append(f"missing field {key}")
    if errors:
        raise SystemExit("config: " + "; ".join(errors))
    rt = cfg["runtime"]
    if rt not in KNOBS:
        raise SystemExit(f"config: runtime must be java, python or go, not {rt!r}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", cfg["name"]):
        errors.append("name: use lowercase letters, digits and -")
    unknown("app", cfg["app"], FIELDS["app"])
    unknown("pod", cfg["pod"], FIELDS["pod"])
    unknown("start", cfg["start"], FIELDS["start"][rt])
    unknown("load", cfg["load"], FIELDS["load"])
    app, pod, start, load = cfg["app"], cfg["pod"], cfg["start"], cfg["load"]
    for section, keys in (("app", ("pod", "files", "port", "path")), ("pod", ("cpu", "memory")), ("start", sorted(FIELDS["start"][rt])),
                          ("load", ("rate", "connections"))):
        errors.extend(f"missing field {section}.{k}" for k in keys if k not in cfg[section])
    if errors:
        raise SystemExit("config: " + "; ".join(errors))
    for f in [app["pod"], *app["files"]]:
        if not (REPO / f).is_file():
            errors.append(f"file not found: {f}")
    if load["connections"] > load["rate"]:
        errors.append("load.connections: use at most as many connections as requests per second (D-017)")
    # changing loads (CHECKLIST phase 8): each step is one more wrk2 at a steady rate, on top of the base load, for for_s seconds
    steps = sorted(load.get("step", []), key=lambda x: x.get("at_s", 0))
    for i, x in enumerate(steps, 1):
        unknown(f"load.step {i}", x, FIELDS["step"])
        missing = [k for k in sorted(FIELDS["step"]) if not isinstance(x.get(k), int)]
        if missing:
            errors.append(f"load.step {i}: {', '.join(missing)} must be whole numbers")
            continue
        if not (-cfg["warmup_s"] <= x["at_s"] and x["for_s"] >= 1 and x["at_s"] + x["for_s"] <= cfg["duration_s"]):
            errors.append(f"load.step {i}: it must start at -warmup_s or later and end by duration_s")
        if not 1 <= x["connections"] <= x["rate"]:
            errors.append(f"load.step {i}: connections must be 1 or more and at most the rate (D-017)")
    load["step"] = steps
    if not (cfg["duration_s"] > 0 and cfg["warmup_s"] >= 0):
        errors.append("duration_s must be above 0 and warmup_s at least 0")

    try:
        cpu, mem = cpu_cores(pod["cpu"]), mem_bytes(pod["memory"])
        max_cpu, xmx = cpu, mem_bytes(start["xmx"]) if rt == "java" else None
        if rt == "java" and mem_bytes(start["softmax"]) > xmx:
            errors.append("start.softmax is above start.xmx")
        events = sorted(cfg.get("event", []), key=lambda e: e.get("at_s", -1))
        for i, ev in enumerate(events, 1):
            unknown(f"event {i}", ev, FIELDS["event"])
            if not 0 < ev.get("at_s", -1) < cfg["duration_s"]:
                errors.append(f"event {i}: at_s must be between 0 and duration_s")
            if not set(ev) & {"cpu", "memory", "knob", "knob_share"}:
                errors.append(f"event {i}: nothing to do (give cpu, memory, knob or knob_share)")
            if "knob" in ev and "knob_share" in ev:
                errors.append(f"event {i}: give knob or knob_share, not both")
            if "knob_share" in ev and (rt == "python" or not 0 < ev["knob_share"] <= 1):
                errors.append(f"event {i}: knob_share must be above 0 and at most 1, and only for java and go")
            if "knob" in ev and rt == "python" and not (isinstance(ev["knob"], int) and ev["knob"] >= 1):
                errors.append(f"event {i}: the Python knob is a worker count, 1 or more")
            if "knob" in ev and rt == "java" and mem_bytes(ev["knob"]) > xmx:
                errors.append(f"event {i}: knob above start.xmx; SoftMaxHeapSize can't be above -Xmx")
            if "knob" in ev and rt == "go" and ev["knob"] != "off":
                mem_bytes(ev["knob"])
            if "cpu" in ev:
                max_cpu = max(max_cpu, cpu_cores(ev["cpu"]))
            if "memory" in ev:
                mem_bytes(ev["memory"])
        cfg["event"] = events
        if "cores" in pod and len(core_list(pod["cores"])) < math.ceil(max_cpu):
            # The runtimes count the CPUs they may use from both the CPU limit and the cores they are held on (Go: D-015), so
            # fewer cores than the largest CPU limit would hide a resize from them.
            errors.append(f"pod.cores: {pod['cores']} are fewer cores than the largest CPU limit of the run ({max_cpu})")
    except (ValueError, TypeError) as e:
        errors.append(str(e))
    if errors:
        raise SystemExit("config: " + "; ".join(errors))
    return cfg


def render(cfg, pod_name):
    """The pod template with every @PLACEHOLDER@ filled in."""
    rt, pod, start = cfg["runtime"], cfg["pod"], cfg["start"]
    values = {"POD": pod_name, "CPU": pod["cpu"], "MEMORY": pod["memory"], "PORT": cfg["app"]["port"],
              "PIN": f"taskset -c {pod['cores']}" if "cores" in pod else ""}
    if rt == "java":
        values |= {"XMX": mem_bytes(start["xmx"]), "SOFTMAX": mem_bytes(start["softmax"])}
    elif rt == "python":
        values |= {"WORKERS": start["workers"]}
    else:
        values |= {"GOMEMLIMIT": "off" if start["gomemlimit"] == "off" else mem_bytes(start["gomemlimit"]), "GOGC": start["gogc"]}
    values |= cfg["app"].get("vars", {})
    text = (REPO / cfg["app"]["pod"]).read_text()
    for k, v in values.items():
        text = text.replace(f"@{k}@", str(v))
    left = sorted({p for line in text.splitlines() if not line.lstrip().startswith("#") for p in re.findall(r"@[A-Z0-9_]+@", line)})
    if left:
        raise SystemExit(f"config: the pod template still has {', '.join(left)}; add them to [app] vars")
    return text


# ---------- the run ----------

class Run:
    def __init__(self, cfg, out, trial):
        self.cfg, self.out, self.trial = cfg, out, trial
        self.rt = cfg["runtime"]
        self.pod = f"run-{self.rt}"
        self.raw = out / "raw"
        self.cpu, self.memory = cfg["pod"]["cpu"], cfg["pod"]["memory"]
        self.procs, self.problems = {}, []
        self.lock = threading.Lock()        # the load steps start from their own thread
        self.halt = threading.Event()       # set when the run stops early: no new load step starts after it
        self.info = {"run_id": out.name, "runtime": self.rt, "knob": KNOBS[self.rt][0], "knob_column": KNOBS[self.rt][1],
                     "warmup_s": cfg["warmup_s"], "duration_s": cfg["duration_s"], "trial": trial}
        self.log = open(out / "run.log", "a", buffering=1)
        self.events_file = open(out / "events.csv", "w", buffering=1, newline="")
        self.events = csv.writer(self.events_file)
        self.events.writerow(["time", "event", "knob"])

    # -- small helpers --
    def say(self, text):
        line = f"{time.strftime('%T')} {text}"
        with self.lock:
            self.log.write(line + "\n")
        try:
            print(line, flush=True)
        except OSError:
            pass  # the terminal has gone (closed window, broken pipe); run.log still gets every line

    def event(self, text, knob=""):
        with self.lock:
            self.events.writerow([f"{time.time():.3f}", text, knob])
        self.say(f"[event] {text}{f': {knob}' if knob != '' else ''}")

    def kubectl(self, *args, stdin=None, check=True):
        r = subprocess.run(["kubectl", *args], input=stdin, capture_output=True, text=True)
        if check and r.returncode:
            raise RunFailed(f"kubectl {' '.join(args[:3])}: {r.stderr.strip()}")
        return r.stdout

    def in_pod(self, *cmd):
        return self.kubectl("exec", self.pod, "-c", "app", "--", *cmd)

    def get(self, path):
        with urlopen(f"http://{self.ip}:{self.cfg['app']['port']}{path}", timeout=10) as r:
            return r.read().decode()

    # -- 1. deploy --
    def deploy(self):
        self.say(f"Deploying {self.pod} ({self.cpu} CPUs / {self.memory})")
        self.remove()
        files = [a for f in self.cfg["app"]["files"] for a in ("--from-file", str(REPO / f))]
        self.kubectl("create", "configmap", f"{self.pod}-src", *files)
        manifest = render(self.cfg, self.pod)
        (self.raw / "pod.yaml").write_text(manifest)
        self.kubectl("apply", "-f", "-", stdin=manifest)
        # up to 10 minutes: the init container builds the app first (D-021), slowly in a small pod or with nothing cached yet
        self.kubectl("wait", "--for=condition=Ready", f"pod/{self.pod}", "--timeout=600s")
        self.ip = self.kubectl("get", "pod", self.pod, "-o", "jsonpath={.status.podIP}")
        for _ in range(300):  # the app compiles or installs itself first
            try:
                self.get(self.cfg["app"]["path"])
                break
            except OSError:
                time.sleep(1)
        else:
            raise RunFailed("the app did not answer within 300 s")
        for path in self.cfg["app"].get("setup", []):
            self.say(f"Setup {path}: {self.get(path).strip()}")
        (self.raw / "pod_start.yaml").write_text(self.kubectl("get", "pod", self.pod, "-o", "yaml"))
        self.cid = self.kubectl("get", "pod", self.pod, "-o", "jsonpath={.status.containerStatuses[0].containerID}")
        self.cg = find_cgroup("default", self.pod, "app")
        self.main_pid = next(p for p in (self.cg / "cgroup.procs").read_text().split()
                             if next(x for x in Path(f"/proc/{p}/status").read_text().splitlines() if x.startswith("NSpid:")).split()[-1] == "1")
        self.event("knob at start", self.read_knob())

    # -- the knob of each runtime --
    def read_knob(self):
        """The value in force: MiB for Java and Go ("off" for no Go limit), the worker count for Python."""
        if self.rt == "java":
            for line in self.in_pod("jcmd", "1", "VM.flags", "-all").splitlines():
                parts = line.split()
                if len(parts) >= 4 and parts[1] == "SoftMaxHeapSize":
                    return int(parts[3]) // MIB
            raise RunFailed("SoftMaxHeapSize not found in jcmd's answer")
        if self.rt == "python":
            return self.workers()
        m = re.search(r"GOMEMLIMIT=(\S+)", self.get("/set"))
        return m[1]

    def workers(self):
        return len(Path(f"/proc/{self.main_pid}/task/{self.main_pid}/children").read_text().split())

    def set_knob(self, value):
        """value: bytes (Java, Go; "off" for Go) or a worker count (Python). Returns the value read back."""
        if self.rt == "java":
            # plain bytes, and read back, because jcmd takes "384m" as 384 bytes without complaining (LOG 2026-12-16)
            self.in_pod("jcmd", "1", "VM.set_flag", "SoftMaxHeapSize", str(value))
            got = self.read_knob()
            if got != value // MIB:
                raise RunFailed(f"SoftMaxHeapSize is {got} MiB after setting {value // MIB} MiB")
            return got
        if self.rt == "python":
            # one signal at a time, waiting for each to take effect, because signals sent together get lost (LOG 2026-12-16)
            while (before := self.workers()) != value:
                sig = "TTIN" if before < value else "TTOU"
                self.in_pod("sh", "-c", f"kill -{sig} 1")
                for _ in range(100):
                    if self.workers() != before:
                        break
                    time.sleep(0.1)
                else:
                    raise RunFailed(f"no change in the worker count 10 s after {sig}")
            return self.workers()
        got = re.search(r"GOMEMLIMIT=(\S+)", self.get(f"/set?memlimit={value}"))[1]   # the app's debug.SetMemoryLimit hook
        if got != ("off" if value == "off" else str(value // MIB)):
            raise RunFailed(f"GOMEMLIMIT is {got} after setting {value}")
        return got

    # -- resize --
    def limits_now(self):
        quota, period = (self.cg / "cpu.max").read_text().split()
        memory = (self.cg / "memory.max").read_text().strip()
        return (None if quota == "max" else int(quota) / int(period)), (None if memory == "max" else int(memory))

    def resize(self, cpu, memory):
        """Ask for new limits, then wait until the kernel shows them. Returns True if both were applied in time."""
        res = {"cpu": str(cpu), "memory": str(memory)}
        patch = {"spec": {"containers": [{"name": "app", "resources": {"requests": res, "limits": res}}]}}
        self.kubectl("patch", "pod", self.pod, "--subresource", "resize", "--patch", json.dumps(patch))
        self.event(f"resize asked: {cpu} CPUs / {memory}")
        want_cpu, want_mem = cpu_cores(cpu), mem_bytes(memory)
        cpu_ok = mem_ok = False
        deadline = time.time() + APPLY_TIMEOUT_S
        while time.time() < deadline and not (cpu_ok and mem_ok):
            have_cpu, have_mem = self.limits_now()
            if not cpu_ok and have_cpu is not None and abs(have_cpu - want_cpu) < 0.001:
                cpu_ok = True
                self.event(f"cpu limit applied: {have_cpu:g} CPUs")
            if not mem_ok and have_mem is not None and abs(have_mem - want_mem) <= 4096:
                mem_ok = True
                self.event(f"memory limit applied: {have_mem / MIB:g} MiB")
            time.sleep(0.1)
        self.cpu, self.memory = cpu, memory
        if not (cpu_ok and mem_ok):
            why = self.kubectl("get", "pod", self.pod, "-o", 'jsonpath={.status.conditions[?(@.type=="PodResizePending")].message}'
                               '{.status.conditions[?(@.type=="PodResizeInProgress")].message}', check=False).strip()
            self.event(f"resize not applied after {APPLY_TIMEOUT_S} s: {why or 'no reason given'}")
            self.problems.append(f"a resize was not applied within {APPLY_TIMEOUT_S} s")
        return cpu_ok and mem_ok

    def apply(self, ev):
        """One [[event]]: resize and/or knob, in the safe order."""
        cpu, memory = ev.get("cpu", self.cpu), ev.get("memory", self.memory)
        resizing = "cpu" in ev or "memory" in ev
        value = None
        if "knob" in ev:
            value = ev["knob"] if self.rt == "python" or ev["knob"] == "off" else mem_bytes(ev["knob"])
        elif "knob_share" in ev:
            value = int(ev["knob_share"] * mem_bytes(memory)) // MIB * MIB
            if self.rt == "java" and value > mem_bytes(self.cfg["start"]["xmx"]):
                value = mem_bytes(self.cfg["start"]["xmx"]) // MIB * MIB
                self.say("knob_share gives more than -Xmx; using -Xmx")
        shrink = resizing and mem_bytes(memory) < mem_bytes(self.memory)
        if value is not None and (shrink or not resizing):
            self.event(f"knob asked: {self.shown(value)}")
            self.event("knob set", self.set_knob(value))
            value = None
        if resizing and not self.resize(cpu, memory) and value is not None:
            self.event("knob skipped: the new limits were not applied")
            value = None
        if value is not None:
            self.event(f"knob asked: {self.shown(value)}")
            self.event("knob set", self.set_knob(value))

    def shown(self, value):
        """A knob value as events.csv shows it: MiB for Java and Go, workers for Python."""
        return value if self.rt == "python" or value == "off" else f"{value // MIB} MiB"

    # -- 2. to 4. samplers, load, events --
    def start(self, name, *cmd):
        with self.lock:
            if not self.halt.is_set():
                self.procs[name] = subprocess.Popen([str(c) for c in cmd], stdout=self.log, stderr=self.log)

    def load_steps(self, url, t0):
        """Start each load step at its time, from a thread of its own, so that a slow resize can't hold it up. Its events say when it
        starts and when it is due to stop; the rate really sent is in run.csv (req_due)."""
        plan = sorted([(t0 + x["at_s"], "on", n, x) for n, x in enumerate(self.cfg["load"]["step"], 1)]
                      + [(t0 + x["at_s"] + x["for_s"], "off", n, x) for n, x in enumerate(self.cfg["load"]["step"], 1)], key=lambda p: (p[0], p[1] == "on"))
        for when, what, n, x in plan:
            while time.time() < when:
                if self.halt.wait(max(0.0, min(0.02, when - time.time()))):
                    return
            if what == "on":
                self.start(f"load_step{n:02d}", "bash", REPO / "scripts/loadgen/load.sh", url, str(x["rate"]), str(x["for_s"]),
                           str(x["connections"]), self.raw / f"load_step{n:02d}")
                self.event(f"load step on: +{x['rate']} requests/s")
            else:
                self.event(f"load step off: -{x['rate']} requests/s")

    def stop(self, *names):
        for n in names:
            p = self.procs.pop(n, None)
            if p and p.poll() is None:
                p.send_signal(signal.SIGTERM)
                try:
                    p.wait(10)
                except subprocess.TimeoutExpired:
                    p.kill()

    def measure(self):
        mon, cores = REPO / "scripts/monitoring", self.cfg["pod"].get("cores")
        self.start("cgroup", sys.executable, mon / "cgroup_sampler.py", "--pod", self.pod, "--container", "app", "--out", self.raw / "cgroup.csv")
        self.start("host", sys.executable, mon / "host_sampler.py", "--out", self.raw / "host.csv", *(["--cores", cores] if cores else []))
        if self.rt == "java":
            self.start("gc_cpu", sys.executable, mon / "gc_cpu.py", self.pod, self.raw / "gc_cpu.csv")
        if self.rt == "python":
            self.start("workers", sys.executable, mon / "worker_sampler.py", "--pod", self.pod, "--container", "app", "--out", self.raw / "workers.csv")
        time.sleep(2)  # the samplers' first rows come before the load's first second

        warmup, duration, load = self.cfg["warmup_s"], self.cfg["duration_s"], self.cfg["load"]
        url = f"http://{self.ip}:{self.cfg['app']['port']}{self.cfg['app']['path']}"
        self.info["load_start"] = time.time()
        self.info["t0"] = t0 = math.ceil(self.info["load_start"]) + warmup
        self.say(f"Load: {load['rate']} requests/s, {load['connections']} connections, {warmup} s warmup + {duration} s measured; t = 0 at {time.strftime('%T', time.localtime(t0))}")
        self.start("load", "bash", REPO / "scripts/loadgen/load.sh", url, str(load["rate"]), str(warmup + duration + 2),
                   str(load["connections"]), self.raw / "load")
        steps = threading.Thread(target=self.load_steps, args=(url, t0), daemon=True)
        if load["step"]:
            self.say(f"Load steps: {len(load['step'])} more wrk2 runs on top of the base load, from {min(x['rate'] for x in load['step'])} to "
                     f"{max(x['rate'] for x in load['step'])} requests/s each")
            steps.start()
        for ev in self.cfg["event"]:
            while time.time() < t0 + ev["at_s"]:
                if self.procs["load"].poll() is not None:
                    raise RunFailed("the load stopped early")
                # never negative: the event's time can pass between the check above and this line (run keywords-python-r1b crashed on it)
                time.sleep(max(0.0, min(0.05, t0 + ev["at_s"] - time.time())))
            late = time.time() - (t0 + ev["at_s"])
            self.say(f"Event at t = {ev['at_s']} s{f' ({late:.1f} s late)' if late > 1 else ''}: {', '.join(f'{k} {v}' for k, v in ev.items() if k != 'at_s')}")
            self.apply(ev)
        if self.procs["load"].wait() != 0:
            raise RunFailed("wrk2 failed (see run.log)")
        self.procs.pop("load")
        if load["step"]:
            steps.join(30)
            for n in range(1, len(load["step"]) + 1):
                p = self.procs.pop(f"load_step{n:02d}", None)
                if p is None or p.wait(60) != 0:
                    raise RunFailed(f"load step {n} (wrk2) did not run or failed (see run.log)")
            # one row per second from every wrk2 together; the base load's own rows are kept as load_base_1s.csv
            (self.raw / "load_1s.csv").rename(self.raw / "load_base_1s.csv")
            logs = [self.raw / "load_requests.csv.gz"] + [self.raw / f"load_step{n:02d}_requests.csv.gz" for n in range(1, len(load["step"]) + 1)]
            subprocess.run([sys.executable, REPO / "scripts/loadgen/per_second.py", *logs, self.raw / "load_1s.csv"], check=True)
        self.stop("cgroup", "host", "gc_cpu", "workers")

    # -- 5. collect and remove --
    def collect(self):
        self.say("Collecting the app's log and the pod's state")
        (self.raw / "app.log").write_text(self.kubectl("logs", self.pod, "-c", "app", check=False))
        if self.rt == "java":
            log = subprocess.run(["kubectl", "exec", self.pod, "-c", "app", "--", "cat", "/tmp/gc.log"], capture_output=True)
            if log.returncode == 0:
                with gzip.open(self.raw / "gc.log.gz", "wb") as f:
                    f.write(log.stdout)
            else:
                self.problems.append("Java's GC log could not be read (the pod has ended?)")
        status = json.loads(self.kubectl("get", "pod", self.pod, "-o", "json", check=False) or "{}")
        (self.raw / "pod_end.json").write_text(json.dumps(status, indent=1))
        for c in status.get("spec", {}).get("initContainers", []):   # the build's output: versions and the program's SHA-256 (D-021)
            (self.raw / f"{c['name']}.log").write_text(self.kubectl("logs", self.pod, "-c", c["name"], check=False))
        uid = status.get("metadata", {}).get("uid", "")
        # by id: the name would also match pods of earlier runs. The kubelet's resize events (started, refused, completed) go into run.csv.
        selector = ["get", "events", "--field-selector", f"involvedObject.uid={uid}"]
        (self.raw / "pod_events.txt").write_text(self.kubectl(*selector, "--sort-by=.lastTimestamp",
            "-o", "custom-columns=TIME:.lastTimestamp,REASON:.reason,COUNT:.count,MESSAGE:.message", check=False))
        (self.raw / "pod_events.json").write_text(self.kubectl(*selector, "-o", "json", check=False))
        cs = (status.get("status", {}).get("containerStatuses") or [{}])[0]
        self.info["pod_end"] = state = f"{status.get('status', {}).get('phase')}, {cs.get('restartCount')} restarts" + (
            f", ended: {cs['state']['terminated'].get('reason')}" if "terminated" in cs.get("state", {}) else "")
        if not state.startswith("Running, 0 restarts") or cs.get("containerID") != getattr(self, "cid", None):
            self.problems.append(f"the app did not survive the run: {state}")

    def remove(self):
        self.kubectl("delete", "pod", self.pod, "--ignore-not-found", "--wait=true", check=False)
        self.kubectl("delete", "configmap", f"{self.pod}-src", "--ignore-not-found", check=False)


# ---------- run hygiene (D-023): the laptop as a measured run needs it ----------

# Where everything except the test pods runs: these cgroups must leave the app's cores and their twin threads free (D-023).
# Guaranteed pods (the test pods) sit directly under kubepods.slice and are not limited; the app holds itself on its cores with taskset.
OTHERS = {"system services": "system.slice", "desktop and our own programs": "user.slice", "init": "init.scope",
          "burstable pods (monitoring, Kubernetes)": "kubepods.slice/kubepods-burstable.slice",
          "best-effort pods": "kubepods.slice/kubepods-besteffort.slice"}
BROWSERS = {"firefox", "firefox-bin", "Web Content", "Isolated Web Co", "chrome", "chromium", "chromium-browse"}
UPDATERS = {"apt", "apt-get", "dpkg", "unattended-upgr", "packagekitd"}


def keep_free(cores):
    """The app's cores and their twin threads (hyper-threading siblings)."""
    out = set()
    for c in core_list(cores):
        out |= set(core_list((CPU / f"cpu{c}/topology/thread_siblings_list").read_text().strip()))
    return out


def hygiene(cfg):
    """Returns (reasons to refuse, notes, one line for meta.md). Speed limit, power profile and other pods are checked in main()."""
    refuse, notes, shown = [], [], []
    # on the charger
    mains = [p for p in Path("/sys/class/power_supply").glob("*") if (p / "type").exists() and (p / "type").read_text().strip() == "Mains"]
    if not mains:
        notes.append("no charger found in /sys/class/power_supply")
    elif not any((p / "online").read_text().strip() == "1" for p in mains):
        refuse.append("the charger is not plugged in")
    shown.append("charger " + ("plugged in" if any((p / "online").read_text().strip() == "1" for p in mains) else "not plugged in"))
    # the app's cores and their twins free of everything else
    if "cores" in cfg["pod"]:
        free = keep_free(cfg["pod"]["cores"])
        busy = []
        for what, cg in OTHERS.items():
            f = Path("/sys/fs/cgroup") / cg / "cpuset.cpus.effective"
            if not f.parent.exists():
                continue
            allowed = set(core_list(f.read_text().strip())) if f.exists() and f.read_text().strip() else set(range(os.cpu_count()))
            if allowed & free:
                busy.append(what)
        if busy:
            refuse.append(f"CPUs {','.join(map(str, sorted(free)))} are not set aside: {', '.join(busy)} may still run there "
                          "(D-023; sudo bash scripts/cluster/08-measured-runs.sh)")
        shown.append(f"CPUs {','.join(map(str, sorted(free)))} " + ("shared with " + ", ".join(busy) if busy else "set aside for the app"))
    # browser and updates
    names = set()
    for p in Path("/proc").glob("[0-9]*/comm"):
        try:
            name = p.read_text().strip()
            # Ubuntu's unattended-upgrade-shutdown waits from boot to shutdown and has the same short name as a real update; it isn't one
            if name == "unattended-upgr" and b"unattended-upgrade-shutdown" in (p.parent / "cmdline").read_bytes():
                continue
            names.add(name)
        except OSError:
            pass
    if names & BROWSERS:
        refuse.append(f"a browser is open ({', '.join(sorted(names & BROWSERS))}); close it for measured runs")
    if names & UPDATERS:
        refuse.append(f"software is being updated ({', '.join(sorted(names & UPDATERS))}); wait until it ends")
    timers = sh("systemctl", "is-active", "apt-daily.timer", "apt-daily-upgrade.timer").split()
    if "active" in timers:
        refuse.append("Ubuntu's automatic updates are on (apt-daily timers; sudo bash scripts/cluster/08-measured-runs.sh)")
    if shutil.which("snap"):
        if "hold:" not in sh("snap", "refresh", "--time"):
            refuse.append("snap updates are not held (sudo bash scripts/cluster/08-measured-runs.sh)")
    shown.append("browser closed" if not names & BROWSERS else "browser open")
    shown.append("updates paused" if "active" not in timers else "updates on")
    # automatic suspend while on the charger
    r = subprocess.run(["gsettings", "get", "org.gnome.settings-daemon.plugins.power", "sleep-inactive-ac-type"], capture_output=True, text=True) \
        if shutil.which("gsettings") else None
    if r is None or r.returncode:
        notes.append("could not read the automatic suspend setting")
    elif r.stdout.strip() != "'nothing'":
        refuse.append("automatic suspend on the charger is on (gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type 'nothing')")
    else:
        shown.append("automatic suspend off")
    return refuse, notes, "; ".join(shown)


# ---------- meta.md ----------

def sh(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    return (r.stdout or r.stderr).strip()


def meta(run, status, checks):
    cfg, info = run.cfg, run.info
    ev = lambda e: ", ".join(f"{k} {v}" for k, v in e.items() if k != "at_s")
    local = lambda t: time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(t)) if t else "-"
    images = sorted(set(re.findall(r"image: (\S+)", (run.raw / "pod.yaml").read_text()))) if (run.raw / "pod.yaml").exists() else []
    lines = [
        f"- Commit: {sh('git', 'describe', '--always', '--dirty', '--abbrev=12')}",
        "- Who / where: laptop",
        f"- Status: {status}",
        f"- Runtime + app: {run.rt}, {', '.join(cfg['app']['files'])}; pod template {cfg['app']['pod']}"
        + (f"; vars {', '.join(f'{k}={v}' for k, v in cfg['app'].get('vars', {}).items())}" if cfg['app'].get('vars') else ""),
        f"- Pod at start: {cfg['pod']['cpu']} CPUs / {cfg['pod']['memory']}, " + (f"held on cores {cfg['pod']['cores']}" if "cores" in cfg["pod"] else "not held on chosen cores"),
        f"- Start settings: {', '.join(f'{k} {v}' for k, v in cfg['start'].items())}",
        "- Resize: " + ("; ".join(f"at {e['at_s']} s: {ev(e)}" for e in cfg["event"] if {"cpu", "memory"} & set(e)) or "none") + " (in place)",
        f"- Load: {(re.search(r'wrk \d\S*', sh(str(WRK2), '-v')) or [str(WRK2)])[0]}, {cfg['load']['rate']} requests/s, {cfg['load']['connections']} connections, path {cfg['app']['path']}; "
        f"{cfg['warmup_s']} s warmup, then {cfg['duration_s']} s measured"
        + (f"; changing load: {len(cfg['load']['step'])} steps on top of the base rate, each its own wrk2 (at s +requests/s for s): "
           + ", ".join(f"{x['at_s']} +{x['rate']} {x['for_s']}" for x in cfg["load"]["step"]) if cfg["load"]["step"] else ""),
        f"- Knob setting / policy: {KNOBS[run.rt][0]}; " + ("; ".join(f"at {e['at_s']} s: {ev({k: v for k, v in e.items() if k.startswith('knob')})}"
                                                             for e in cfg["event"] if {"knob", "knob_share"} & set(e)) or "no change during the run"),
        f"- Clock: governor {(CPU / 'cpu0/cpufreq/scaling_governor').read_text().strip()}, power profile {info.get('profile')}, "
        f"max_perf_pct {info.get('speed_start')} at the start and {SPEED_LIMIT.read_text().strip()} at the end",
        f"- Versions: {', '.join(images)}; Kubernetes {info.get('k8s')}; kernel {os.uname().release}",
        f"- Monitoring pods running: {info.get('monitoring') or 'none'}",
        f"- Run hygiene at the start (D-023): {info.get('hygiene', '-')}",
        f"- Times: load started {local(info.get('load_start'))}, t = 0 at {local(info.get('t0'))} (Unix {info.get('t0')}), pod at the end: {info.get('pod_end', '-')}",
        "- Files: run.csv (one row per second, columns in scripts/run/README.md), events.csv, checks.md, config.toml, run.log, raw/",
        f"- Notes: {cfg.get('notes', '')}",
    ]
    (run.out / "meta.md").write_text("\n".join(lines) + "\n" + (f"\n## Checks\n\n{checks}\n" if checks else ""))


# ---------- main ----------

def stopped(*_):
    raise KeyboardInterrupt  # SIGTERM or a closed terminal (SIGHUP) end the run like Ctrl-C: collect, remove the app, mark the run failed


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("config")
    p.add_argument("--try", dest="trial", action="store_true", help="quick try: any speed limit and other pods allowed; not a measured run")
    p.add_argument("--out", help="run folder (default: experiments/results/<date>_<name>, or ~/resize-agent-logs/tries/... with --try)")
    a = p.parse_args()
    if os.geteuid() == 0:
        raise SystemExit("run this without sudo")
    cfg = load_config(a.config)
    day = datetime.date.today().isoformat()
    out = Path(a.out) if a.out else (Path.home() / f"resize-agent-logs/tries/{day}_{time.strftime('%H%M%S')}_{cfg['name']}" if a.trial
                                     else REPO / f"experiments/results/{day}_{cfg['name']}")
    if out.exists():
        raise SystemExit(f"{out} already exists; pass another name or --out")

    # the laptop must be as D-018 and the run hygiene want it
    speed, profile = SPEED_LIMIT.read_text().strip(), sh("powerprofilesctl", "get")
    others = [n for n in subprocess.run(["kubectl", "get", "pods", "-n", "default", "-o", "name"], capture_output=True, text=True, check=True)
              .stdout.split() if n != f"pod/run-{cfg['runtime']}"]
    refuse = [why for bad, why in ((speed != "65", f"the processor speed limit is {speed}, not 65 (D-018, docs/SETUP.md)"),
                                   (profile != "performance", f"the power profile is {profile}, not performance (D-018)"),
                                   (bool(others), f"other pods run in the default namespace: {' '.join(others)}"),
                                   (not WRK2.exists(), f"{WRK2} is missing; run scripts/loadgen/build.sh")) if bad]
    more, notes, hygiene_line = hygiene(cfg)
    refuse += more
    if not WRK2.exists() or (refuse and not a.trial):
        raise SystemExit("Not starting: " + "; ".join(refuse))

    (out / "raw").mkdir(parents=True)
    shutil.copy(a.config, out / "config.toml")
    run = Run(cfg, out, a.trial)
    for why in refuse:
        run.say(f"Note (allowed with --try): {why}")
    for why in notes:
        run.say(f"Note: {why}")
    run.info |= {"speed_start": speed, "profile": profile, "hygiene": hygiene_line,
                 "k8s": json.loads(sh("kubectl", "version", "-o", "json")).get("serverVersion", {}).get("gitVersion"),
                 "monitoring": " ".join(sorted(sh("kubectl", "get", "pods", "-n", "monitoring", "--field-selector=status.phase=Running",
                                                  "-o", "jsonpath={.items[*].metadata.labels.app}").split()))}
    run.say(f"Run {out.name}: {cfg['runtime']}, {cfg['warmup_s']} s warmup + {cfg['duration_s']} s, {len(cfg['event'])} events. Folder: {out}")
    meta(run, "running", "")
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, stopped)
    failed = None
    try:
        run.deploy()
        run.measure()
        run.collect()
    except BaseException as e:  # noqa: BLE001  (any failure or stop: the app must still be removed below)
        failed = "stopped by hand" if isinstance(e, KeyboardInterrupt) else f"{e}" or type(e).__name__
    # From here on a second Ctrl-C or signal is ignored, so it can't cut the clean-up short (a few seconds).
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, signal.SIG_IGN)
    if failed:
        run.say(f"FAILED: {failed}. Cleaning up, please wait.")
        run.halt.set()
        run.stop(*list(run.procs))
        if not (run.raw / "app.log").exists():
            try:
                run.collect()
            except Exception as e:  # noqa: BLE001
                run.say(f"could not collect everything: {e}")
    run.halt.set()
    run.stop(*list(run.procs))
    run.say("Removing the app")
    run.remove()
    (out / "raw/run.json").write_text(json.dumps(run.info, indent=1))
    try:
        checks, check_problems = merge.build(out)
    except Exception as e:  # noqa: BLE001
        checks, check_problems = f"run.csv could not be made: {e}", [f"merge failed: {e}"]
    problems = ([failed] if failed else []) + run.problems + check_problems
    status = ("failed: " + "; ".join(problems) if problems else "ok") + (" (try run, not a measured run)" if a.trial else "")
    meta(run, status, checks)
    run.say(f"Done. Status: {status}")
    run.say(f"Folder: {out}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
