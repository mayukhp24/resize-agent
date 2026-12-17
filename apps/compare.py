"""Check that the Java, Python and Go versions of a test app do the same work: the same requests must get the same
answers (apps/README.md). Run it against freshly started apps with the same APP_ARGS, before anything else asks them.

  python3 apps/compare.py keywords 50 http://JAVA:8080 http://PYTHON:8080 http://GO:8080
  python3 apps/compare.py sessions 200 http://JAVA:8080 http://PYTHON:8080 http://GO:8080
  python3 apps/compare.py search 1000 http://JAVA:8080 http://PYTHON:8080 http://GO:8080

keywords: documents 0 to N-1, asked by number (?doc=), must give the same counts and the same 10 words with the same
scores. sessions: the first N requests must give the same session numbers, live counts and check values. Their "read"
values must match too as long as no session has expired (N requests within ttl_s seconds). search: the first N requests
must give the same search, words, hit or miss, 10 best products with their scores, cache size and page check, as long as
no entry has expired. For Python, use one worker: each worker keeps its own sessions or cache.
"""
import json
import sys
from urllib.request import urlopen


def get(url):
    with urlopen(url, timeout=30) as r:
        return json.load(r)


def main():
    app, n, urls = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    if app not in ("keywords", "sessions", "search") or len(urls) < 2:
        raise SystemExit(__doc__)
    differences = 0
    for i in range(n):
        path = f"/keywords?doc={i}" if app == "keywords" else f"/{app}"
        answers = [get(u.rstrip("/") + path) for u in urls]
        if any(a != answers[0] for a in answers[1:]):   # JSON numbers: 25 and 25.0 are equal
            differences += 1
            if differences <= 3:
                print(f"request {i} differs:")
                for u, a in zip(urls, answers):
                    print(f"  {u}: {a}")
    print(f"{app}: {n - differences} of {n} requests gave the same answer from all {len(urls)} apps")
    sys.exit(1 if differences else 0)


if __name__ == "__main__":
    main()
