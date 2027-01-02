package main

import ("fmt";"io";"net/http";"os";"strconv";"sync/atomic";"time")

func main() { // url rate seconds
	rate, _ := strconv.Atoi(os.Args[2]); secs, _ := strconv.Atoi(os.Args[3])
	tr := &http.Transport{MaxIdleConnsPerHost: 64, MaxConnsPerHost: 64}
	c := &http.Client{Transport: tr}
	jobs := make(chan int, 100000); var ok, bad atomic.Int64
	for i := 0; i < 48; i++ { go func() { for range jobs { r, err := c.Get(os.Args[1]); if err != nil { bad.Add(1); continue }; io.Copy(io.Discard, r.Body); r.Body.Close(); if r.StatusCode == 200 { ok.Add(1) } else { bad.Add(1) } } }() }
	start := time.Now(); sent := 0
	for time.Since(start) < time.Duration(secs)*time.Second { want := int(time.Since(start).Seconds() * float64(rate)); for ; sent < want; sent++ { jobs <- 1 }; time.Sleep(2 * time.Millisecond) }
	time.Sleep(200 * time.Millisecond); fmt.Println(ok.Load(), bad.Load())
}
