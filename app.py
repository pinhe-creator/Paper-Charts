"""Paper Charts — FastAPI backend.

Endpoints
  GET  /api/charts            list of available charts (id, name, category, …)
  GET  /api/charts/{id}       schema + default example for one chart
  POST /api/render            {chart_id, params}  -> {code, image_b64} (PNG preview)
  POST /api/download          {chart_id, params, format} -> figure file (png/svg/pdf/eps)
  GET  /                      the single-page UI (static/index.html)
"""

import base64
import json
import os
import threading
import urllib.request

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from charts import REGISTRY, ORDER, base

app = FastAPI(title="Paper Charts")

# ---------------------------------------------------------------- usage counter
# Two counters shared by every visitor:
#   access — page visits (one per page load)
#   usage  — cumulative uses (each online generate OR code copy counts)
#
# Primary backend: Upstash Redis via its REST API (stdlib urllib, no extra deps).
# Set these env vars locally AND on the host so both share ONE persistent count:
#   UPSTASH_REDIS_REST_URL, UPSTASH_REDIS_REST_TOKEN
# If absent, it falls back to a local JSON file (per-instance, resets on redeploy)
# so the app still runs in development.
_UPSTASH_URL = os.environ.get("UPSTASH_REDIS_REST_URL", "").rstrip("/")
_UPSTASH_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN", "")
_USE_UPSTASH = bool(_UPSTASH_URL and _UPSTASH_TOKEN)
_PREFIX = os.environ.get("COUNTER_PREFIX", "paper_charts")
_K_ACCESS, _K_USAGE = _PREFIX + ":access", _PREFIX + ":usage"

_LAST = {"access": 0, "usage": 0}            # last known good values (anti-flicker)
_counter_lock = threading.Lock()
_COUNTER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "counter.json")


def _to_int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def _upstash(commands):
    """Run a pipeline of Redis commands through the Upstash REST API."""
    req = urllib.request.Request(
        _UPSTASH_URL + "/pipeline",
        data=json.dumps(commands).encode("utf-8"),
        headers={"Authorization": "Bearer " + _UPSTASH_TOKEN,
                 "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    results = []
    for item in payload:
        if isinstance(item, dict) and item.get("error"):
            raise RuntimeError("Upstash: " + str(item["error"]))
        results.append(item.get("result") if isinstance(item, dict) else item)
    return results


def _file_read():
    try:
        with open(_COUNTER_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        return {"access": _to_int(d.get("access")), "usage": _to_int(d.get("usage"))}
    except (FileNotFoundError, ValueError, OSError):
        return {"access": 0, "usage": 0}


def _file_write(d):
    tmp = _COUNTER_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f)
    os.replace(tmp, _COUNTER_PATH)  # atomic on the same filesystem


def _read_counter():
    global _LAST
    try:
        if _USE_UPSTASH:
            a, u = _upstash([["GET", _K_ACCESS], ["GET", _K_USAGE]])
            _LAST = {"access": _to_int(a), "usage": _to_int(u)}
        else:
            with _counter_lock:
                _LAST = _file_read()
    except Exception:
        pass  # serve last known values if the store is briefly unreachable
    return dict(_LAST)


def _bump(which):
    global _LAST
    try:
        if _USE_UPSTASH:
            if which == "access":
                inc, oth = _upstash([["INCR", _K_ACCESS], ["GET", _K_USAGE]])
                _LAST = {"access": _to_int(inc), "usage": _to_int(oth)}
            else:
                inc, oth = _upstash([["INCR", _K_USAGE], ["GET", _K_ACCESS]])
                _LAST = {"access": _to_int(oth), "usage": _to_int(inc)}
        else:
            with _counter_lock:
                d = _file_read()
                d[which] = d.get(which, 0) + 1
                _file_write(d)
                _LAST = d
    except Exception:
        pass
    return dict(_LAST)


@app.middleware("http")
async def add_no_cache_headers(request, call_next):
    """Stop the browser caching style.css / app.js so edits always show on refresh."""
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

_MIME = {
    "png": "image/png",
    "svg": "image/svg+xml",
    "pdf": "application/pdf",
    "eps": "application/postscript",
}


class RenderReq(BaseModel):
    chart_id: str
    params: dict
    lang: str = "en"


class DownloadReq(BaseModel):
    chart_id: str
    params: dict
    format: str = "pdf"
    lang: str = "en"


def _module(chart_id):
    mod = REGISTRY.get(chart_id)
    if mod is None:
        raise HTTPException(status_code=404, detail=f"unknown chart '{chart_id}'")
    return mod


@app.get("/api/charts")
def list_charts():
    return [
        {k: REGISTRY[cid].META[k] for k in ("id", "name", "category", "description")}
        for cid in ORDER if cid in REGISTRY
    ]


@app.get("/api/charts/{chart_id}")
def get_chart(chart_id: str):
    mod = _module(chart_id)
    return {"meta": mod.META, "schema": mod.SCHEMA, "defaults": mod.DEFAULTS}


@app.post("/api/render")
def render(req: RenderReq):
    mod = _module(req.chart_id)
    try:
        body = mod.build_code(req.params, req.lang)
        png = base.render_code(body, "png", dpi=150)
    except Exception as e:  # surface a clean message to the UI
        raise HTTPException(status_code=400, detail=f"render error: {e}")
    return {
        "code": base.make_script(body, req.lang),
        "image_b64": base64.b64encode(png).decode("ascii"),
    }


@app.post("/api/download")
def download(req: DownloadReq):
    mod = _module(req.chart_id)
    fmt = req.format.lower()
    if fmt not in _MIME:
        raise HTTPException(status_code=400, detail=f"unsupported format '{fmt}'")
    try:
        body = mod.build_code(req.params, req.lang)
        data = base.render_code(body, fmt, dpi=300)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"render error: {e}")
    return Response(
        content=data,
        media_type=_MIME[fmt],
        headers={"Content-Disposition": f'attachment; filename="{req.chart_id}.{fmt}"'},
    )


@app.get("/api/stats")
def get_stats():
    return _read_counter()


@app.post("/api/visit")
def post_visit():
    return _bump("access")


@app.post("/api/used")
def post_used():
    return _bump("usage")


# Static single-page UI, mounted last so /api/* takes precedence.
app.mount("/", StaticFiles(directory="static", html=True), name="static")
