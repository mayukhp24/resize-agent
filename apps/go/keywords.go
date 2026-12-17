package main

import (
	"fmt"
	"slices"
	"strings"
	"sync/atomic"
)

// The CPU-heavy app: a keyword finder (apps/README.md). The same as Keywords.java and keywords.py.
// At start it makes `docs` documents of `words` words each and a weight for every word (how rare it is across the
// documents). They stay in memory the whole run: the app's steady data in use. Each request takes the next document,
// splits it into words, counts them, scores each word as count x weight, and answers with the 10 best.

const (
	streamWords = 200_000 // words in the text that every document is cut from
	topWords    = 10
)

type keywords struct {
	docs   []string
	weight map[string]float64
	next   atomic.Uint64
}

type keywordsAnswer struct {
	Doc    int     `json:"doc"`
	Words  int     `json:"words"`
	Unique int     `json:"unique"`
	Top    [][]any `json:"top"`
}

func newKeywords(docs, words, vocab int) (*keywords, error) {
	if words > streamWords {
		return nil, fmt.Errorf("words must be at most %d", streamWords)
	}
	// The vocabulary: words of 3 to 10 letters
	letters := &splitMix64{1}
	vocabulary := make([]string, vocab)
	for i := range vocabulary {
		w := make([]byte, 3+letters.below(8))
		for j := range w {
			w[j] = byte('a' + letters.below(26))
		}
		vocabulary[i] = string(w)
	}
	// One long text; the smaller of two draws makes some words much more common than others, as in real text
	text := &splitMix64{2}
	stream := make([]string, streamWords)
	for i := range stream {
		a, b := text.below(vocab), text.below(vocab)
		stream[i] = vocabulary[min(a, b)]
	}
	// Each document is `words` words of that text from a random start, wrapping round at the end
	starts := &splitMix64{3}
	k := &keywords{docs: make([]string, docs), weight: map[string]float64{}}
	for d := range k.docs {
		start := starts.below(streamWords)
		var doc strings.Builder
		for i := range words {
			if i > 0 {
				doc.WriteByte(' ')
			}
			doc.WriteString(stream[(start+i)%streamWords])
		}
		k.docs[d] = doc.String()
	}
	// Weight of a word = documents / (1 + documents that contain it): rare words weigh more
	containing := map[string]int{}
	for _, doc := range k.docs {
		seen := map[string]bool{}
		for _, w := range strings.Split(doc, " ") {
			if !seen[w] {
				seen[w] = true
				containing[w]++
			}
		}
	}
	for w, n := range containing {
		k.weight[w] = float64(docs) / float64(1+n)
	}
	return k, nil
}

// answer is one request: document doc, or the next one in turn if doc < 0.
func (k *keywords) answer(doc int) keywordsAnswer {
	if doc < 0 {
		doc = int((k.next.Add(1) - 1) % uint64(len(k.docs)))
	}
	words := strings.Split(k.docs[doc], " ")
	counts := map[string]int{}
	for _, w := range words {
		counts[w]++
	}
	type scored struct {
		word  string
		score float64
	}
	list := make([]scored, 0, len(counts))
	for w, n := range counts {
		list = append(list, scored{w, float64(n) * k.weight[w]})
	}
	slices.SortFunc(list, func(a, b scored) int { // best first, then by word
		if a.score != b.score {
			if a.score > b.score {
				return -1
			}
			return 1
		}
		return strings.Compare(a.word, b.word)
	})
	top := make([][]any, 0, topWords)
	for _, s := range list[:min(topWords, len(list))] {
		top = append(top, []any{s.word, s.score})
	}
	return keywordsAnswer{Doc: doc, Words: len(words), Unique: len(counts), Top: top}
}
