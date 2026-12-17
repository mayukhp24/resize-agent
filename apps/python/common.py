"""What all Python test apps share: the random numbers and the settings (apps/README.md). The same as in Java and Go."""

M64 = (1 << 64) - 1

KEYS = {"keywords": {"docs", "words", "vocab"}, "sessions": {"size_kib", "ttl_s", "reads"},
        "search": {"items", "words", "vocab", "queries", "result_kib", "ttl_s"}}


class SplitMix64:
    """SplitMix64 (Steele et al., 2014). With the same seed, Java, Python and Go make the same numbers."""

    def __init__(self, seed):
        self.state = seed & M64

    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & M64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M64
        return z ^ (z >> 31)

    def below(self, n):
        """A number from 0 to n - 1: the remainder of the next number."""
        return self.next() % n


def settings(text):
    """APP_ARGS, for example "app=keywords docs=1000 words=10000 vocab=50000". Every setting must be given and no
    other (D-011), all whole numbers above 0. Returns (app, {key: number})."""
    if not text or not text.strip():
        raise SystemExit("APP_ARGS is empty")
    values = {}
    for pair in text.split():
        key, eq, value = pair.partition("=")
        if not key or not eq:
            raise SystemExit(f"APP_ARGS: '{pair}' is not key=value")
        values[key] = value
    app = values.pop("app", None)
    if app not in KEYS:
        raise SystemExit(f"APP_ARGS: app must be keywords, sessions or search, not {app}")
    if set(values) != KEYS[app]:
        raise SystemExit(f"APP_ARGS: {app} needs exactly {sorted(KEYS[app])}, got {sorted(values)}")
    numbers = {k: int(v) for k, v in values.items()}
    if any(n <= 0 for n in numbers.values()):
        raise SystemExit("APP_ARGS: every number must be above 0")
    return app, numbers
