package main

// splitMix64 makes the random numbers of every test app, the same in Java, Python and Go (SplitMix64, Steele et al.,
// 2014). With the same seed, all three make the same documents and sessions, so the same request gets the same answer.
type splitMix64 struct{ state uint64 }

func (s *splitMix64) next() uint64 {
	s.state += 0x9E3779B97F4A7C15
	z := s.state
	z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9
	z = (z ^ (z >> 27)) * 0x94D049BB133111EB
	return z ^ (z >> 31)
}

// below gives a number from 0 to n - 1: the remainder of the next number.
func (s *splitMix64) below(n int) int { return int(s.next() % uint64(n)) }
