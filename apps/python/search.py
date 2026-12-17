"""The held-out mixed app: a product search with a result cache (apps/README.md, D-005, D-022). The same as Search.java
and search.go. Only for the final evaluation: no data, tuning or feature choices are taken from it.

At start it makes a catalogue of `items` products, each a title of `words` words, and a weight for every word (how rare
it is across the catalogue). Each request searches for one of `queries` possible searches, popular ones much more often.
An answer still in the cache costs almost nothing. Otherwise the app scans the whole catalogue (CPU), keeps the 10 best
products and stores the answer, with a page of `result_kib` KiB, for `ttl_s` seconds (memory). More load fills the cache
(more memory) and makes hits more likely (less CPU per request): CPU and memory move together.
Each Gunicorn worker keeps its own catalogue and cache, as an in-process cache does.
"""
import time
from collections import Counter, deque

from common import SplitMix64
from sessions import check, content

TOP = 10


class Search:
    def __init__(self, items, words, vocab, queries, result_kib, ttl_s):
        # The vocabulary: words of 3 to 10 letters
        letters = SplitMix64(11)
        below = letters.below
        self.vocab = []
        for _ in range(vocab):
            length = 3 + below(8)
            self.vocab.append("".join([chr(97 + below(26)) for _ in range(length)]))
        # The catalogue; the smaller of two draws makes some words much more common than others
        titles = SplitMix64(12)
        below = titles.below
        self.items = [tuple(self.vocab[min(below(vocab), below(vocab))] for _ in range(words)) for _ in range(items)]
        # Weight of a word = products / (1 + products whose title has it): rare words weigh more
        containing = Counter()
        for item in self.items:
            containing.update(set(item))
        self.weight = {w: items / (1 + n) for w, n in containing.items()}
        self.queries = queries
        self.page_size = result_kib * 1024
        self.ttl = ttl_s
        self.cache = {}         # search -> (top, page)
        self.order = deque()    # (expires, search), oldest first: an entry is stored once, when its search missed
        self.picks = SplitMix64(14)

    def answer(self, query=None):
        """One request: the given search, or the next one in turn (each worker draws for itself)."""
        now = time.monotonic()
        cache, order = self.cache, self.order
        while order and order[0][0] <= now:
            del cache[order.popleft()[1]]
        if query is None:
            below = self.picks.below
            query = min(below(self.queries), below(self.queries))
        words = self.words(query)
        entry = cache.get(query)
        hit = entry is not None
        if not hit:
            entry = (self.best(words), content(query, self.page_size))
            cache[query] = entry
            order.append((time.monotonic() + self.ttl, query))
        return {"query": query, "words": words, "hit": hit, "top": entry[0], "cached": len(cache), "check": check(entry[1])}

    def words(self, query):
        """The 2 or 3 words of search number `query`."""
        g = SplitMix64(query)
        n = len(self.vocab)
        return [self.vocab[min(g.below(n), g.below(n))] for _ in range(2 + g.below(2))]

    def best(self, words):
        """Scans the whole catalogue: a product's score is the weight of every title word that is searched for, added up
        in title order. The 10 best, ties by product number."""
        wanted = set(words)
        weight = self.weight
        found = []
        for i, item in enumerate(self.items):
            if wanted.isdisjoint(item):
                continue
            score = 0.0
            for w in item:
                if w in wanted:
                    score += weight[w]
            found.append((i, score))
        found.sort(key=lambda f: (-f[1], f[0]))
        return [[i, s] for i, s in found[:TOP]]
