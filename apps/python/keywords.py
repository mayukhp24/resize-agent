"""The CPU-heavy app: a keyword finder (apps/README.md). The same as Keywords.java and keywords.go.

At start it makes `docs` documents of `words` words each and a weight for every word (how rare it is across the
documents). They stay in memory the whole run: the app's steady data in use. Each request takes the next document,
splits it into words, counts them, scores each word as count x weight, and answers with the 10 best.
Each Gunicorn worker makes its own copy at start (no --preload), so every worker holds the documents.
"""
from collections import Counter

from common import SplitMix64

STREAM = 200_000   # words in the text that every document is cut from
TOP = 10


class Keywords:
    def __init__(self, docs, words, vocab):
        if words > STREAM:
            raise SystemExit(f"words must be at most {STREAM}")
        # The vocabulary: words of 3 to 10 letters
        letters = SplitMix64(1)
        below = letters.below
        vocabulary = []
        for _ in range(vocab):
            length = 3 + below(8)
            vocabulary.append("".join([chr(97 + below(26)) for _ in range(length)]))
        # One long text; the smaller of two draws makes some words much more common than others, as in real text
        text = SplitMix64(2)
        below = text.below
        stream = [vocabulary[min(below(vocab), below(vocab))] for _ in range(STREAM)]
        # Each document is `words` words of that text from a random start, wrapping round at the end
        starts = SplitMix64(3)
        twice = stream + stream
        self.docs = []
        for _ in range(docs):
            start = starts.below(STREAM)
            self.docs.append(" ".join(twice[start:start + words]))
        # Weight of a word = documents / (1 + documents that contain it): rare words weigh more
        containing = Counter()
        for doc in self.docs:
            containing.update(set(doc.split(" ")))
        self.weight = {w: docs / (1 + n) for w, n in containing.items()}
        self.next = 0

    def answer(self, doc=None):
        """One request: the given document, or the next one in turn (each worker counts for itself)."""
        if doc is None:
            doc = self.next % len(self.docs)
            self.next += 1
        words = self.docs[doc].split(" ")
        counts = Counter(words)
        weight = self.weight
        scored = sorted([(w, n * weight[w]) for w, n in counts.items()], key=lambda ws: (-ws[1], ws[0]))
        return {"doc": doc, "words": len(words), "unique": len(counts), "top": [[w, s] for w, s in scored[:TOP]]}
