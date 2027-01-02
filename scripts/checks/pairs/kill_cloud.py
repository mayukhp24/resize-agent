"""Does a traffic jump kill the Java pod in the cloud container too, and what stops it (D-029)? One JVM in a memory group of 2 GiB and a CPU group of 2 CPUs, like the pod
of the pair runs. The rate R is set so that the keyword finder uses 1.25 CPUs, as on the laptop; 15 s later it doubles for 29 s. Needs root, cgroup v1 (the cloud container), and
in WORK: jdk25 (conda-forge openjdk 25.0.5.1), app.jar (apps/java) and load, a small open-loop sender (url, rate, seconds).

    python3 kill_cloud.py NAME JVM_FLAGS...        for example: python3 kill_cloud.py hard1600 -Xmx1600m
"""
import subprocess as sp, sys, time, os
WORK = os.environ.get("WORK", "/tmp/w")
name,flags=sys.argv[1],sys.argv[2:]; port=18080
M,C="/sys/fs/cgroup/memory/jtest/","/sys/fs/cgroup/cpu/jtest/"
w=lambda p,v: open(p,"w").write(str(v)); r=lambda p: open(p).read()
for d in (M, C): os.makedirs(d, exist_ok=True)
w(M+"memory.limit_in_bytes",2<<30); w(C+"cpu.cfs_period_us",100000); w(C+"cpu.cfs_quota_us",200000)
env={k:v for k,v in os.environ.items() if k not in("JAVA_TOOL_OPTIONS","_JAVA_OPTIONS") and "proxy" not in k.lower()}|{"APP_ARGS":"app=keywords docs=1000 words=10000 vocab=50000"}
log=f"{WORK}/kill-{name}.log"
java=f"{WORK}/jdk25/lib/jvm/bin/java -XX:+UseZGC -XX:SoftMaxHeapSize=1g -XX:ZUncommitDelay=10 {' '.join(flags)} -Xlog:gc*:file={log}:uptime:filecount=0 -jar {WORK}/javaapp/target/app.jar --server.port={port}"
p=sp.Popen(["sh","-c",f"echo $$ > {M}cgroup.procs; echo $$ > {C}cgroup.procs; exec {java}"],env=env,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
url=f"http://127.0.0.1:{port}/keywords"
for _ in range(80):
    time.sleep(.5)
    if sp.run(["curl","-s","--noproxy","127.0.0.1","-o","/dev/null",url]).returncode==0: break
ld=lambda rate,s: sp.Popen([f"{WORK}/load/load",url,str(int(rate)),str(s)],stdout=sp.PIPE,text=True,env=env)
cpu=lambda: int(r(C+"cpuacct.usage"))/1e9 if os.path.exists(C+"cpuacct.usage") else sum(int(x) for x in r(f"/proc/{p.pid}/stat").rsplit(")",1)[1].split()[11:13])/100
ld(100,12).communicate(); a=cpu(); n=ld(100,8).communicate()[0].split(); per=(cpu()-a)/int(n[0]); R=1.25/per
base=ld(R,45); t0=time.time(); rows=[]; jump=None
while time.time()-t0<45:
    time.sleep(.5); t=time.time()-t0
    if t>15 and not jump: jump=ld(R,29)
    if p.poll() is not None: break
    rows.append((round(t-15,1),int(r(M+"memory.usage_in_bytes"))>>20,cpu()))
dead=p.poll(); x=[b.communicate()[0].split() if b else None for b in (base,jump)]
print(f"== {name} {' '.join(flags)}: {per*1000:.1f} ms CPU a request, R = {R:.0f}/s; ended: {dead}; answered/failed base {x[0]}, jump {x[1]}; most memory {max(q[1] for q in rows)} MiB")
print("   s after the jump: MiB", {q[0]:q[1] for q in rows if q[0]>-1.1}, flush=True)
if dead is None: p.terminate(); p.wait()
