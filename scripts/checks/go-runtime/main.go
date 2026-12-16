// Small load for the Go resize check. Not one of the study's test apps.
//
// It can keep CPUs busy, and it can keep a fixed amount of data alive while creating garbage at a fixed rate. Both are
// changed while it runs, over HTTP, and so are Go's own settings:
//
//	/set?cpu=8          goroutines that only compute (0 = none)
//	/set?live=300       MiB kept alive
//	/set?rate=200       MiB of garbage per second
//	/set?maxprocs=2     runtime.GOMAXPROCS(2); "default" gives the choice back to Go
//	/set?memlimit=N     debug.SetMemoryLimit(N bytes); "off" = no limit. The same as GOMEMLIMIT, but while running.
//	/set?gogc=100       debug.SetGCPercent(100); "off" = collect only because of the memory limit
//
// It prints one "row" line per second and one "change" line (time in ms) when a limit or setting changes.
package main

import (
	"fmt"
	"log"
	"math"
	"net/http"
	"os"
	"runtime"
	"runtime/debug"
	"runtime/metrics"
	"strconv"
	"strings"
	"sync/atomic"
	"time"
)

const (
	mib        = 1 << 20
	block      = 8 << 10
	maxWorkers = 16
)

var (
	cpuWorkers, liveMiB, rateMiB atomic.Int64
	work                         atomic.Int64 // units of CPU work done
	heapPeak, totalPeak          atomic.Int64
	sink                         atomic.Uint64
)

func main() {
	for i := range maxWorkers {
		go compute(int64(i))
	}
	go allocate()
	go watch()
	go printRows()
	http.HandleFunc("/set", set)
	log.Fatal(http.ListenAndServe(":8080", nil))
}

func set(w http.ResponseWriter, r *http.Request) {
	for key, values := range r.URL.Query() {
		word := values[0]
		n, err := strconv.ParseInt(word, 10, 64)
		switch {
		case key == "maxprocs" && word == "default":
			runtime.SetDefaultGOMAXPROCS()
		case key == "memlimit" && word == "off":
			debug.SetMemoryLimit(math.MaxInt64)
		case key == "gogc" && word == "off":
			debug.SetGCPercent(-1)
		case err != nil || n < 0:
			http.Error(w, "bad value for "+key, http.StatusBadRequest)
			return
		case key == "maxprocs":
			runtime.GOMAXPROCS(int(n))
		case key == "memlimit":
			debug.SetMemoryLimit(n)
		case key == "gogc":
			debug.SetGCPercent(int(n))
		case key == "cpu":
			cpuWorkers.Store(min(n, maxWorkers))
		case key == "live":
			liveMiB.Store(n)
		case key == "rate":
			rateMiB.Store(n)
		default:
			http.Error(w, "unknown setting "+key, http.StatusBadRequest)
			return
		}
	}
	s := read()
	fmt.Fprintf(w, "GOMAXPROCS=%d GOMEMLIMIT=%s GOGC=%s\n", s.maxprocs, orOff(s.memlimit/mib, s.memlimit == math.MaxInt64), orOff(s.gogc, s.gogcOff))
}

// compute does small units of pure CPU work while its number is below the wanted worker count.
func compute(id int64) {
	for {
		if id >= cpuWorkers.Load() {
			time.Sleep(20 * time.Millisecond)
			continue
		}
		x := uint64(id)
		for i := range uint64(200_000) {
			x = x*31 + i
		}
		sink.Store(x)
		work.Add(1)
	}
}

// allocate replaces the oldest blocks with new ones every 10 ms; the old ones become garbage.
func allocate() {
	var live [][]byte
	next := 0
	for range time.Tick(10 * time.Millisecond) {
		if want := int(liveMiB.Load()) * mib / block; want != len(live) {
			live, next = make([][]byte, want), 0
			for i := range live {
				live[i] = newBlock()
			}
		}
		if len(live) == 0 {
			continue
		}
		for range int(rateMiB.Load()) * mib / block / 100 {
			live[next] = newBlock()
			next = (next + 1) % len(live)
		}
	}
}

// newBlock writes to every 4 KiB page: Linux only counts memory that has been touched.
func newBlock() []byte {
	b := make([]byte, block)
	b[0], b[4096] = 1, 1
	return b
}

type state struct {
	maxprocs, memlimit, gogc, heap, total, gcCycles int64
	gogcOff                                         bool
	gcCPU                                           float64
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
		{Name: "/gc/cycles/total:gc-cycles"},
		{Name: "/cpu/classes/gc/total:cpu-seconds"},
	}
	metrics.Read(s)
	u := func(i int) int64 { return int64(min(s[i].Value.Uint64(), math.MaxInt64)) }
	return state{
		maxprocs: u(0), memlimit: u(1), gogc: u(2), gogcOff: s[2].Value.Uint64() == math.MaxUint64,
		heap: u(3), total: u(4) - u(5), // total minus released is what GOMEMLIMIT counts
		gcCycles: u(6), gcCPU: s[7].Value.Float64(),
	}
}

// watch looks every 20 ms, so the time between a new pod limit and Go's reaction can be measured.
func watch() {
	old := map[string]string{}
	for range time.Tick(20 * time.Millisecond) {
		s := read()
		heapPeak.Store(max(heapPeak.Load(), s.heap))
		totalPeak.Store(max(totalPeak.Load(), s.total))
		for name, value := range map[string]string{
			"cpu.max":    cgroupFile("cpu.max"),
			"memory.max": cgroupFile("memory.max"),
			"GOMAXPROCS": fmt.Sprint(s.maxprocs),
			"GOMEMLIMIT": orOff(s.memlimit/mib, s.memlimit == math.MaxInt64),
		} {
			if old[name] != value {
				fmt.Printf("change,%d,%s,%s,%s\n", time.Now().UnixMilli(), name, old[name], value)
				old[name] = value
			}
		}
	}
}

func printRows() {
	fmt.Println("row,time,num_cpu,gomaxprocs,gomemlimit_mib,gogc,heap_peak_mib,go_memory_peak_mib,gc_cycles,gc_cpu_s,work")
	for now := range time.Tick(time.Second) {
		s := read()
		fmt.Printf("row,%d,%d,%d,%s,%s,%d,%d,%d,%.3f,%d\n", now.Unix(), runtime.NumCPU(), s.maxprocs,
			orOff(s.memlimit/mib, s.memlimit == math.MaxInt64), orOff(s.gogc, s.gogcOff),
			heapPeak.Swap(0)/mib, totalPeak.Swap(0)/mib, s.gcCycles, s.gcCPU, work.Load())
	}
}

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
