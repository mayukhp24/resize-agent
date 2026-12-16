// Tiny web server to check the load generator (wrk2) against. Not one of the study's test apps.
//
//	/                answers "ok" at once, and notes when the request arrived
//	/freeze?ms=1000  answers nothing for that long, then everything that has waited; prints the exact start and end
//	/arrivals        every arrival since the last time this was asked, one Unix time in microseconds per line
//	/stats           CPU time used and requests seen so far
package main

import (
	"bufio"
	"fmt"
	"log"
	"net/http"
	"strconv"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

var (
	frozen   sync.RWMutex // locked while the server is frozen
	arrivals [4_000_000]int64
	count    atomic.Int64
)

func main() {
	for i := range arrivals {
		arrivals[i] = 1 // touch the memory now, so that no request has to wait for it later
	}
	ok := []byte("ok\n")
	http.HandleFunc("/{$}", func(w http.ResponseWriter, r *http.Request) {
		now := time.Now().UnixMicro()
		if i := count.Add(1) - 1; i < int64(len(arrivals)) {
			arrivals[i] = now
		}
		frozen.RLock()
		frozen.RUnlock()
		w.Write(ok)
	})
	http.HandleFunc("/freeze", func(w http.ResponseWriter, r *http.Request) {
		ms, err := strconv.Atoi(r.URL.Query().Get("ms"))
		if err != nil || ms < 1 {
			http.Error(w, "ms must be a number above 0", http.StatusBadRequest)
			return
		}
		frozen.Lock()
		start := time.Now()
		time.Sleep(time.Duration(ms) * time.Millisecond)
		end := time.Now()
		frozen.Unlock()
		fmt.Fprintf(w, "%d,%d\n", start.UnixMicro(), end.UnixMicro())
	})
	http.HandleFunc("/arrivals", func(w http.ResponseWriter, r *http.Request) { // ask only while no load is running
		n := count.Swap(0)
		if n > int64(len(arrivals)) {
			http.Error(w, "too many arrivals, the list is incomplete", http.StatusInternalServerError)
			return
		}
		b := bufio.NewWriter(w)
		for _, t := range arrivals[:n] {
			fmt.Fprintln(b, t)
		}
		b.Flush()
	})
	http.HandleFunc("/stats", func(w http.ResponseWriter, r *http.Request) {
		var u syscall.Rusage
		syscall.Getrusage(syscall.RUSAGE_SELF, &u)
		fmt.Fprintf(w, "cpu_s=%.3f requests=%d\n", time.Duration(u.Utime.Nano()+u.Stime.Nano()).Seconds(), count.Load())
	})
	log.Fatal(http.ListenAndServe(":8080", nil))
}
