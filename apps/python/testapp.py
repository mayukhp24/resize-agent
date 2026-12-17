"""The study's Python test apps (apps/README.md), on Flask, served by Gunicorn's sync workers (D-014).

APP_ARGS picks the app and its settings; only that app is built and answers.
  GET /keywords[?doc=N]   the CPU-heavy app
  GET /sessions           the memory-heavy app
  GET /search[?q=N]       the held-out mixed app (final evaluation only, D-005)
  GET /                   "ok"
Started as `python -m gunicorn ... testapp:app` as process 1, so the run driver's TTIN / TTOU reach Gunicorn's main process.
No --preload: each worker builds its app for itself when it starts, also a worker added by TTIN.
"""
import os
import sys
import time

from flask import Flask, abort, request

from common import settings

APP, SETTINGS = settings(os.environ.get("APP_ARGS"))

started = time.monotonic()
keywords = sessions = search = None
if APP == "keywords":
    from keywords import Keywords
    keywords = Keywords(**SETTINGS)
elif APP == "sessions":
    from sessions import Sessions
    sessions = Sessions(**SETTINGS)
else:
    from search import Search
    search = Search(**SETTINGS)
print(f"worker {os.getpid()}: settings app={APP} {SETTINGS}, ready in {time.monotonic() - started:.1f} s", file=sys.stderr, flush=True)

app = Flask(__name__)
app.json.sort_keys = False


@app.get("/")
def ok():
    return "ok"


@app.get("/keywords")
def get_keywords():
    if keywords is None:
        abort(404, f"this pod runs {APP}")
    doc = request.args.get("doc", type=int)
    if doc is not None and not 0 <= doc < len(keywords.docs):
        abort(400, f"doc must be 0 to {len(keywords.docs) - 1}")
    return keywords.answer(doc)


@app.get("/sessions")
def get_sessions():
    if sessions is None:
        abort(404, f"this pod runs {APP}")
    return sessions.answer()


@app.get("/search")
def get_search():
    if search is None:
        abort(404, f"this pod runs {APP}")
    q = request.args.get("q", type=int)
    if q is not None and not 0 <= q < search.queries:
        abort(400, f"q must be 0 to {search.queries - 1}")
    return search.answer(q)
