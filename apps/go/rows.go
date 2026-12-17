package main

import (
	"fmt"
	"math"
	"os"
	"runtime"
	"runtime/metrics"
	"strconv"
	"strings"
	"sync/atomic"
	"time"
)

// One CSV row a second from inside the Go runtime, printed just after the full second it describes (the run driver
// merges it into run.csv as app_* columns; scripts/run/README.md). Memory in MiB.
//   gomaxprocs, gomemlimit_mib, gogc   Go's settings in force ("off" for no limit)
//   heap_peak_mib                      highest heap use (objects) seen in the second, looked at every 20 ms
//   go_memory_peak_mib                 highest memory Go holds from the system minus what it gave back (what GOMEMLIMIT counts)
//   heap_live_mib                      heap still in use after the last cleanup (Go's own "data in use")
//   heap_goal_mib                      heap size at which the next cleanup starts
//   gc_cycles, gc_cpu_s                cleanups and their CPU time since the start
//   goroutines, requests               live goroutines, requests answered since the start
// It also prints "change,<Unix ms>,<what>,<old>,<new>" when the pod's limits (cpu.max, memory.max) or GOMAXPROCS or
// GOMEMLIMIT change, looked at every 20 ms, so the time Go takes to follow a resize can be measured (D-015).

var (
	requests            atomic.Int64
	heapPeak, totalPeak atomic.Int64
)

type state struct {
	maxprocs, memlimit, gogc, heap, total, live, goal, gcCycles, goroutines int64
	gogcOff                                                                 bool
	gcCPU                                                                   float64
}

// read takes everything from runtime/metrics, which doesn't stop the program.
func read() state {
	s := []metrics.Sample{
		{Name: "/sched/gomaxprocs:threads"},
		{Name: "/gc/gomemlimit:bytes"},
		{Name: "/gc/gogc:percent"},
		{Name: "/memory/classes/heap/objects:bytes"},
		{Name: "/memory/classes/total:bytes"},
		{Name: "/memory/classes/heap/released:bytes"},
		{Name: "/gc/heap/live:bytes"},
		{Name: "/gc/heap/goal:bytes"},
		{Name: "/gc/cycles/total:gc-cycles"},
		{Name: "/sched/goroutines:goroutines"},
		{Name: "/cpu/classes/gc/total:cpu-seconds"},
	}
	metrics.Read(s)
	u := func(i int) int64 { return int64(min(s[i].Value.Uint64(), math.MaxInt64)) }
	return state{
		maxprocs: u(0), memlimit: u(1), gogc: u(2), gogcOff: s[2].Value.Uint64() == math.MaxUint64,
		heap: u(3), total: u(4) - u(5), // total minus released is what GOMEMLIMIT counts
		live: u(6), goal: u(7), gcCycles: u(8), goroutines: u(9), gcCPU: s[10].Value.Float64(),
	}
}

// watch looks every 20 ms: heap peaks, and changes of the limits and of Go's settings.
func watch() {
	old := map[string]string{}
	for range time.Tick(20 * time.Millisecond) {
		s := read()
		heapPeak.Store(max(heapPeak.Load(), s.heap))
		totalPeak.Store(max(totalPeak.Load(), s.total))
		for _, c := range [][2]string{
			{"cpu.max", cgroupFile("cpu.max")},
			{"memory.max", cgroupFile("memory.max")},
			{"GOMAXPROCS", fmt.Sprint(s.maxprocs)},
			{"GOMEMLIMIT", orOff(s.memlimit/mib, s.memlimit == math.MaxInt64)},
		} {
			if old[c[0]] != c[1] {
				fmt.Printf("change,%d,%s,%s,%s\n", time.Now().UnixMilli(), c[0], old[c[0]], c[1])
				old[c[0]] = c[1]
			}
		}
	}
}

// printRows prints one row just after each full second (a ticker would drift away from the full second).
func printRows() {
	fmt.Println("row,time,num_cpu,gomaxprocs,gomemlimit_mib,gogc,heap_peak_mib,go_memory_peak_mib,heap_live_mib,heap_goal_mib," +
		"gc_cycles,gc_cpu_s,goroutines,requests")
	for {
		time.Sleep(time.Until(time.Now().Truncate(time.Second).Add(time.Second)))
		now := time.Now().Unix()
		s := read()
		fmt.Printf("row,%d,%d,%d,%s,%s,%.1f,%.1f,%.1f,%.1f,%d,%.3f,%d,%d\n", now, runtime.NumCPU(), s.maxprocs,
			orOff(s.memlimit/mib, s.memlimit == math.MaxInt64), orOff(s.gogc, s.gogcOff),
			inMiB(max(heapPeak.Swap(0), s.heap)), inMiB(max(totalPeak.Swap(0), s.total)), inMiB(s.live), inMiB(s.goal),
			s.gcCycles, s.gcCPU, s.goroutines, requests.Load())
	}
}

func inMiB(b int64) float64 { return float64(b) / mib }

func orOff(n int64, off bool) string {
	if off {
		return "off"
	}
	return strconv.FormatInt(n, 10)
}

func cgroupFile(name string) string {
	b, err := os.ReadFile("/sys/fs/cgroup/" + name)
	if err != nil {
		return "unreadable"
	}
	return strings.TrimSpace(string(b))
}
