"""Shared helpers for the skill's scripts: config, league detection, PoB discovery, HTTP, caching."""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

SKILL = Path(__file__).resolve().parent.parent
LOCAL = SKILL / "local"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
CACHE = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".cache") / "poe2-agent-skill"
CACHE.mkdir(parents=True, exist_ok=True)


def config():
    """local/config.json (not shared): league, pob_install, personal_notes, ..."""
    p = LOCAL / "config.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def http(url, body=None, headers=None, timeout=30):
    """Return (status, headers, parsed JSON or text). Never sends cookies."""
    h = {"User-Agent": UA, "Accept": "application/json"}
    if body is not None:
        h["Content-Type"] = "application/json"
        body = json.dumps(body, ensure_ascii=False).encode("utf-8")
    h.update(headers or {})
    req = urllib.request.Request(url, data=body, headers=h, method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), _parse(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), _parse(e.read().decode("utf-8", "replace"))


def _parse(raw):
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def cached_json(name, max_age_s, fetch, refresh=False):
    """Read CACHE/name if younger than max_age_s, else call fetch() and store its result."""
    path = CACHE / name
    if not refresh and path.exists() and time.time() - path.stat().st_mtime < max_age_s:
        return json.loads(path.read_text(encoding="utf-8"))
    data = fetch()
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


# ---------- league ----------

_SKIP = re.compile(r"standard|hardcore|\bhc\b|ssf|solo|ruthless", re.I)


def _trade_leagues():
    status, _, data = http("https://www.pathofexile.com/api/trade2/data/leagues")
    if status != 200 or not isinstance(data, dict):
        raise RuntimeError(f"trade leagues HTTP {status}")
    return [x["id"] for x in data.get("result", []) if x.get("realm", "poe2") == "poe2"]


def _ninja_index():
    status, _, data = http("https://poe.ninja/poe2/api/data/index-state")
    if status != 200 or not isinstance(data, dict):
        raise RuntimeError(f"poe.ninja index-state HTTP {status}")
    return data


def current_league(refresh=False):
    """$POE2_LEAGUE, else local/config.json "league", else the newest softcore trade league (cached 6 h)."""
    forced = os.environ.get("POE2_LEAGUE") or config().get("league")
    if forced:
        return forced
    try:
        ids = cached_json("leagues.json", 6 * 3600, _trade_leagues, refresh)
        live = [i for i in ids if not _SKIP.search(i)]
        if live:
            return live[0]
    except (RuntimeError, OSError, ValueError):
        pass
    try:
        idx = cached_json("ninja-index.json", 6 * 3600, _ninja_index, refresh)
        live = [x["name"] for x in idx.get("economyLeagues", []) if x.get("indexed") and not _SKIP.search(x["name"])]
        if live:
            return live[0]
    except (RuntimeError, OSError, ValueError):
        pass
    die("cannot detect the league; set POE2_LEAGUE or local/config.json {\"league\": \"...\"}")


def ninja_slugs(league):
    """poe.ninja slugs: economy/profile form ("conquerorsofwraeclast") and builds-page form ("conquerors-of-wraeclast")."""
    econ = re.sub(r"[^a-z0-9]", "", league.lower())
    try:
        idx = cached_json("ninja-index.json", 6 * 3600, _ninja_index)
        for x in idx.get("economyLeagues", []) + idx.get("buildLeagues", []):
            if x.get("name") == league and x.get("url"):
                econ = x["url"]
                break
    except (RuntimeError, OSError, ValueError):
        pass
    return econ, re.sub(r"[^a-z0-9]+", "-", league.lower()).strip("-")


def quote(league):
    return urllib.parse.quote(league)


# ---------- Path of Building ----------

def pob_install():
    """The installed Path of Building (PoE2) folder, or None."""
    env = [os.environ.get("POB_INSTALL"), config().get("pob_install")]
    name = "Path of Building Community (PoE2)"
    guesses = [Path(os.environ.get(v, "")) / name for v in ("APPDATA", "LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)")]
    guesses += [Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / name] + [Path(f"{d}:/") / name for d in "CDEFG"]
    for c in [Path(e) for e in env if e] + guesses:
        if (c / "lua51.dll").exists() and (c / "Launch.lua").exists():
            return c
    return None


def tree_versions(root):
    """Tree data folders ("1_0", "0_5", ...) under root/TreeData, newest first."""
    td = Path(root) / "TreeData"
    if not td.exists():
        return []
    vs = [p.name for p in td.iterdir() if re.fullmatch(r"\d+_\d+", p.name) and (p / "tree.lua").exists()]
    return sorted(vs, key=lambda v: tuple(int(x) for x in v.split("_")), reverse=True)
