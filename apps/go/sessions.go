package main

import (
	"encoding/binary"
	"sync"
	"time"
)

// The memory-heavy app: a session store (apps/README.md). The same as Sessions.java and sessions.py.
// Each request saves a new session of `size_kib` KiB and reads `reads` saved ones picked at random. A session expires
// `ttl_s` seconds after it was saved, so the data in use is about request rate x ttl_s x size_kib. Little CPU per request.

const stride = 64 // a read touches one byte in every 64, one per cache line

type session struct {
	expires time.Time
	data    []byte
}

type sessions struct {
	size, reads int
	ttl         time.Duration

	mu             sync.Mutex // guards the fields below; saving runs under it (a few microseconds), the reads don't
	store          map[uint64]session
	picks          splitMix64
	oldest, nextID uint64
}

type sessionsAnswer struct {
	ID    uint64 `json:"id"`
	Live  uint64 `json:"live"`
	Check uint64 `json:"check"`
	Read  uint64 `json:"read"`
}

func newSessions(sizeKiB, ttlSeconds, reads int) *sessions {
	return &sessions{size: sizeKiB * 1024, ttl: time.Duration(ttlSeconds) * time.Second, reads: reads,
		store: map[uint64]session{}, picks: splitMix64{4}}
}

func (s *sessions) answer() sessionsAnswer {
	found := make([][]byte, s.reads)
	s.mu.Lock()
	now := time.Now()
	for s.oldest < s.nextID && !s.store[s.oldest].expires.After(now) {
		delete(s.store, s.oldest)
		s.oldest++
	}
	id := s.nextID
	s.nextID++
	data := content(id, s.size)
	s.store[id] = session{now.Add(s.ttl), data}
	live := s.nextID - s.oldest
	for i := range found {
		found[i] = s.store[s.oldest+s.picks.next()%live].data
	}
	s.mu.Unlock()
	var read uint64
	for _, d := range found {
		read += check(d)
	}
	return sessionsAnswer{ID: id, Live: live, Check: check(data), Read: read}
}

// content gives the bytes of session number id: one 8-byte number, written again and again. Writing every byte also
// makes the memory real: Linux only counts pages that have been written to.
func content(id uint64, size int) []byte {
	g := splitMix64{id}
	p := g.next()
	data := make([]byte, size)
	for i := 0; i < size; i += 8 {
		binary.LittleEndian.PutUint64(data[i:], p)
	}
	return data
}

// check reads one byte in every 64 and adds them up.
func check(data []byte) uint64 {
	var sum uint64
	for i := 0; i < len(data); i += stride {
		sum += uint64(data[i])
	}
	return sum
}
