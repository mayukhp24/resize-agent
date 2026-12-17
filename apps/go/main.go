// The study's Go test apps (apps/README.md), on Go's standard library (net/http). APP_ARGS picks the app and its
// settings, for example "app=keywords docs=1000 words=10000 vocab=50000"; only that app is built and answers.
//
//	GET /keywords[?doc=N]   the CPU-heavy app
//	GET /sessions           the memory-heavy app
//	GET /search[?q=N]       the held-out mixed app (final evaluation only, D-005)
//	GET /                   "ok"
//	GET /set                Go's settings; /set?memlimit=<bytes>|off and /set?gogc=<percent>|off change them while it
//	                        runs. The run driver and the agent set the memory limit through this hook (D-015), because
//	                        Go reads GOMEMLIMIT only at start and has no outside tool like Java's jcmd.
//
// Nothing here sets GOMAXPROCS: Go has to keep following the pod's CPU limit by itself (D-015).
package main

import (
	"encoding/json"
	"fmt"
	"log"
	"math"
	"net/http"
	"os"
	"runtime/debug"
	"slices"
	"strconv"
	"strings"
	"time"
)

const mib = 1 << 20

var appKeys = map[string][]string{"keywords": {"docs", "vocab", "words"}, "sessions": {"reads", "size_kib", "ttl_s"},
	"search": {"items", "queries", "result_kib", "ttl_s", "vocab", "words"}}

// settings reads APP_ARGS. Every setting must be given and no other (D-011), all whole numbers above 0.
func settings(text string) (string, map[string]int, error) {
	if strings.TrimSpace(text) == "" {
		return "", nil, fmt.Errorf("APP_ARGS is empty")
	}
	values := map[string]string{}
	for _, pair := range strings.Fields(text) {
		key, value, ok := strings.Cut(pair, "=")
		if !ok || key == "" {
			return "", nil, fmt.Errorf("APP_ARGS: '%s' is not key=value", pair)
		}
		values[key] = value
	}
	app := values["app"]
	delete(values, "app")
	want, ok := appKeys[app]
	if !ok {
		return "", nil, fmt.Errorf("APP_ARGS: app must be keywords, sessions or search, not %q", app)
	}
	got := make([]string, 0, len(values))
	for k := range values {
		got = append(got, k)
	}
	slices.Sort(got)
	if !slices.Equal(got, want) {
		return "", nil, fmt.Errorf("APP_ARGS: %s needs exactly %v, got %v", app, want, got)
	}
	numbers := map[string]int{}
	for k, v := range values {
		n, err := strconv.Atoi(v)
		if err != nil || n <= 0 {
			return "", nil, fmt.Errorf("APP_ARGS: %s must be a whole number above 0", k)
		}
		numbers[k] = n
	}
	return app, numbers, nil
}

func main() {
	app, s, err := settings(os.Getenv("APP_ARGS"))
	if err != nil {
		log.Fatal(err)
	}
	fmt.Printf("settings: app=%s %v\n", app, s)
	started := time.Now()
	var kw *keywords
	var ss *sessions
	var se *search
	switch app {
	case "keywords":
		if kw, err = newKeywords(s["docs"], s["words"], s["vocab"]); err != nil {
			log.Fatal(err)
		}
	case "sessions":
		ss = newSessions(s["size_kib"], s["ttl_s"], s["reads"])
	default:
		se = newSearch(s["items"], s["words"], s["vocab"], s["queries"], s["result_kib"], s["ttl_s"])
	}
	fmt.Printf("%s ready in %.1f s\n", app, time.Since(started).Seconds())

	http.HandleFunc("GET /{$}", func(w http.ResponseWriter, r *http.Request) { fmt.Fprint(w, "ok") })
	http.HandleFunc("GET /keywords", func(w http.ResponseWriter, r *http.Request) {
		if kw == nil {
			http.Error(w, "this pod runs "+app, http.StatusNotFound)
			return
		}
		doc := -1
		if text := r.URL.Query().Get("doc"); text != "" {
			if doc, err = strconv.Atoi(text); err != nil || doc < 0 || doc >= len(kw.docs) {
				http.Error(w, fmt.Sprintf("doc must be 0 to %d", len(kw.docs)-1), http.StatusBadRequest)
				return
			}
		}
		reply(w, kw.answer(doc))
	})
	http.HandleFunc("GET /sessions", func(w http.ResponseWriter, r *http.Request) {
		if ss == nil {
			http.Error(w, "this pod runs "+app, http.StatusNotFound)
			return
		}
		reply(w, ss.answer())
	})
	http.HandleFunc("GET /search", func(w http.ResponseWriter, r *http.Request) {
		if se == nil {
			http.Error(w, "this pod runs "+app, http.StatusNotFound)
			return
		}
		q := -1
		if text := r.URL.Query().Get("q"); text != "" {
			var err error
			if q, err = strconv.Atoi(text); err != nil || q < 0 || q >= se.queries {
				http.Error(w, fmt.Sprintf("q must be 0 to %d", se.queries-1), http.StatusBadRequest)
				return
			}
		}
		reply(w, se.answer(q))
	})
	http.HandleFunc("GET /set", set)

	go watch()
	go printRows()
	// Idle connections are closed after 20 s, as Tomcat does in the Java apps (application.properties)
	server := &http.Server{Addr: ":8080", IdleTimeout: 20 * time.Second}
	log.Fatal(server.ListenAndServe())
}

func reply(w http.ResponseWriter, body any) {
	w.Header().Set("Content-Type", "application/json")
	if err := json.NewEncoder(w).Encode(body); err != nil {
		log.Print(err)
		return
	}
	requests.Add(1)
}

// set is the hook for Go's memory settings: memlimit=<bytes>|off (debug.SetMemoryLimit), gogc=<percent>|off
// (debug.SetGCPercent). It always answers with the settings in force, in the form the run driver reads.
func set(w http.ResponseWriter, r *http.Request) {
	for key, values := range r.URL.Query() {
		word := values[0]
		n, err := strconv.ParseInt(word, 10, 64)
		switch {
		case key == "memlimit" && word == "off":
			debug.SetMemoryLimit(math.MaxInt64)
		case key == "gogc" && word == "off":
			debug.SetGCPercent(-1)
		case err != nil || n < 0:
			http.Error(w, "bad value for "+key, http.StatusBadRequest)
			return
		case key == "memlimit":
			debug.SetMemoryLimit(n)
		case key == "gogc":
			debug.SetGCPercent(int(n))
		default:
			http.Error(w, "unknown setting "+key, http.StatusBadRequest)
			return
		}
	}
	s := read()
	fmt.Fprintf(w, "GOMAXPROCS=%d GOMEMLIMIT=%s GOGC=%s\n", s.maxprocs, orOff(s.memlimit/mib, s.memlimit == math.MaxInt64), orOff(s.gogc, s.gogcOff))
}
