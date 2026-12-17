package main

import (
	"cmp"
	"slices"
	"sync"
	"time"
)

// The held-out mixed app: a product search with a result cache (apps/README.md, D-005, D-022). The same as Search.java
// and search.py. Only for the final evaluation: no data, tuning or feature choices are taken from it.
// At start it makes a catalogue of `items` products, each a title of `words` words, and a weight for every word (how
// rare it is across the catalogue). Each request searches for one of `queries` possible searches, popular ones much
// more often. An answer still in the cache costs almost nothing. Otherwise the app scans the whole catalogue (CPU),
// keeps the 10 best products and stores the answer, with a page of `result_kib` KiB, for `ttl_s` seconds (memory).
// More load fills the cache (more memory) and makes hits more likely (less CPU per request).

type cacheEntry struct {
	expires time.Time
	top     [][]any
	page    []byte
}

type queued struct {
	expires time.Time
	query   int
}

type search struct {
	vocab    []string
	items    [][]string
	weight   map[string]float64
	queries  int
	pageSize int
	ttl      time.Duration

	mu    sync.Mutex // guards the fields below; the scan of a missed search runs outside it
	cache map[int]*cacheEntry
	order []queued // oldest first: an entry is stored once, when its search missed, and removed when it expires
	picks splitMix64
}

type searchAnswer struct {
	Query  int      `json:"query"`
	Words  []string `json:"words"`
	Hit    bool     `json:"hit"`
	Top    [][]any  `json:"top"`
	Cached int      `json:"cached"`
	Check  uint64   `json:"check"`
}

func newSearch(items, words, vocabSize, queries, resultKiB, ttlSeconds int) *search {
	s := &search{queries: queries, pageSize: resultKiB * 1024, ttl: time.Duration(ttlSeconds) * time.Second,
		weight: map[string]float64{}, cache: map[int]*cacheEntry{}, picks: splitMix64{14}}
	// The vocabulary: words of 3 to 10 letters
	letters := splitMix64{11}
	s.vocab = make([]string, vocabSize)
	for i := range s.vocab {
		w := make([]byte, 3+letters.below(8))
		for j := range w {
			w[j] = byte('a' + letters.below(26))
		}
		s.vocab[i] = string(w)
	}
	// The catalogue; the smaller of two draws makes some words much more common than others
	titles := splitMix64{12}
	s.items = make([][]string, items)
	for i := range s.items {
		item := make([]string, words)
		for k := range item {
			item[k] = s.vocab[min(titles.below(vocabSize), titles.below(vocabSize))]
		}
		s.items[i] = item
	}
	// Weight of a word = products / (1 + products whose title has it): rare words weigh more
	containing := map[string]int{}
	for _, item := range s.items {
		seen := map[string]bool{}
		for _, w := range item {
			if !seen[w] {
				seen[w] = true
				containing[w]++
			}
		}
	}
	for w, n := range containing {
		s.weight[w] = float64(items) / float64(1+n)
	}
	return s
}

// answer is one request: search number query, or the next one in turn if query < 0.
func (s *search) answer(query int) searchAnswer {
	s.mu.Lock()
	now := time.Now()
	for len(s.order) > 0 && !s.order[0].expires.After(now) {
		delete(s.cache, s.order[0].query)
		s.order = s.order[1:]
	}
	if query < 0 {
		query = min(s.picks.below(s.queries), s.picks.below(s.queries))
	}
	e := s.cache[query]
	cached := len(s.cache)
	s.mu.Unlock()
	hit := e != nil
	words := s.words(query)
	if !hit {
		top := s.best(words)
		page := content(uint64(query), s.pageSize)
		s.mu.Lock()
		if e = s.cache[query]; e == nil { // another request may have stored the same search meanwhile
			e = &cacheEntry{time.Now().Add(s.ttl), top, page}
			s.cache[query] = e
			s.order = append(s.order, queued{e.expires, query})
		}
		cached = len(s.cache)
		s.mu.Unlock()
	}
	return searchAnswer{Query: query, Words: words, Hit: hit, Top: e.top, Cached: cached, Check: check(e.page)}
}

// words gives the 2 or 3 words of search number q.
func (s *search) words(q int) []string {
	g := splitMix64{uint64(q)}
	n := len(s.vocab)
	w := make([]string, 2+g.below(2))
	for i := range w {
		w[i] = s.vocab[min(g.below(n), g.below(n))]
	}
	return w
}

// best scans the whole catalogue: a product's score is the weight of every title word that is searched for, added up
// in title order. The 10 best, ties by product number.
func (s *search) best(words []string) [][]any {
	wanted := map[string]bool{}
	for _, w := range words {
		wanted[w] = true
	}
	type found struct {
		item  int
		score float64
	}
	var all []found
	for i, item := range s.items {
		score := 0.0
		for _, w := range item {
			if wanted[w] {
				score += s.weight[w]
			}
		}
		if score > 0 {
			all = append(all, found{i, score})
		}
	}
	slices.SortFunc(all, func(a, b found) int {
		if c := cmp.Compare(b.score, a.score); c != 0 {
			return c
		}
		return cmp.Compare(a.item, b.item)
	})
	top := make([][]any, 0, topWords)
	for _, f := range all[:min(topWords, len(all))] {
		top = append(top, []any{f.item, f.score})
	}
	return top
}
