"""The memory-heavy app: a session store (apps/README.md). The same as Sessions.java and sessions.go.

Each request saves a new session of `size_kib` KiB and reads `reads` saved ones picked at random. A session expires
`ttl_s` seconds after it was saved, so the data in use is about request rate x ttl_s x size_kib. Little CPU per request.
Each Gunicorn worker keeps its own sessions, as an in-process cache does: with more workers, each holds a smaller share.
"""
import time

from common import SplitMix64

STRIDE = 64   # a read touches one byte in every 64, one per cache line


def content(session, size):
    """The bytes of session number `session`: one 8-byte number, written again and again (every page really used)."""
    return SplitMix64(session).next().to_bytes(8, "little") * (size // 8)


def check(data):
    """Reads one byte in every 64 and adds them up."""
    return sum(data[::STRIDE])


class Sessions:
    def __init__(self, size_kib, ttl_s, reads):
        self.size = size_kib * 1024
        self.ttl = ttl_s
        self.reads = reads
        self.store = {}   # number -> (expires, bytes); numbers are saved in order, so the oldest expires first
        self.oldest = 0
        self.next_id = 0
        self.picks = SplitMix64(4)

    def answer(self):
        now = time.monotonic()
        store = self.store
        while self.oldest < self.next_id and store[self.oldest][0] <= now:
            del store[self.oldest]
            self.oldest += 1
        session = self.next_id
        self.next_id += 1
        data = content(session, self.size)
        store[session] = (now + self.ttl, data)
        live = self.next_id - self.oldest
        read = sum(check(store[self.oldest + self.picks.below(live)][1]) for _ in range(self.reads))
        return {"id": session, "live": live, "check": check(data), "read": read}
