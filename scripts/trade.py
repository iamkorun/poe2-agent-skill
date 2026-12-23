"""PoE2 trade2 helper for the pw-poe2 skill.

Every search is forced to instant buyout (status "securable"), searches are spaced 13 s apart,
and a local call log stops the run before GGG's hidden limit (at most 20 calls per 10 minutes,
10 while the game or Overwolf runs, because they share the IP quota).

  trade.py link  Q.json [--lang en|th]         build the trade URL locally: no API call, no quota
  trade.py search Q.json [--n 10] [--lang th]  run the search, print link, total and the cheapest listings
  trade.py decode URL_OR_ID                    print the query inside a trade link
  trade.py data stats|items|static|filters TEXT [--lang en|th|both]
                                               look up stat ids / base types / currency ids, English and Thai
  trade.py quota                               show the local call log
  trade.py verify FILE.md ...                  check that every stat id named in notes still exists (new league)

Q.json is one query or a list of {"label": ..., "query": ...}. A query may be the bare query object
({"type": ..., "stats": [...], "filters": {...}}) or a full body ({"query": {...}, "sort": {...}}).
"""
import argparse
import base64
import gzip
import json
import re
import struct
import subprocess
import sys
import time
import urllib.parse
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CACHE, cached_json, current_league, die, http  # noqa: E402

HOSTS = {"en": "https://www.pathofexile.com", "th": "https://th.pathofexile.com"}
SEARCH_GAP = 13
FETCH_GAP = 4
WINDOW, CAP, CAP_PLAYING = 600, 20, 10
LOG = CACHE / "trade-calls.json"


# ---------- quota guard ----------

def _log():
    if LOG.exists():
        return json.loads(LOG.read_text(encoding="utf-8"))
    return {"calls": [], "last_search": 0, "blocked_until": 0, "cool_until": 0}


def _save(log):
    LOG.write_text(json.dumps(log), encoding="utf-8")


_playing = None


def playing():
    """True while the game or Overwolf (PoE Overlay II) runs: they share this IP's trade quota."""
    global _playing
    if _playing is None:
        try:
            out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=10).stdout
        except (OSError, subprocess.SubprocessError):
            out = ""
        _playing = bool(re.search(r'"(PathOfExile[^"]*|Overwolf)\.exe"', out, re.I))
        if _playing:
            print("warning: game or Overwolf is running and shares this IP's trade quota; cap lowered to "
                  f"{CAP_PLAYING} calls per 10 min", file=sys.stderr)
    return _playing


def gate(kind):
    log = _log()
    now = time.time()
    if log.get("blocked_until", 0) > now:
        die(f"trade API blocked by GGG for {int(log['blocked_until'] - now)} more s (Retry-After). Stop and wait.", 3)
    log["calls"] = [t for t in log["calls"] if now - t < WINDOW]
    cap = CAP_PLAYING if kind != "data" and playing() else CAP
    if len(log["calls"]) >= cap:
        wait = log["calls"][0] + WINDOW - now
        if wait > 90:
            die(f"quota guard: {len(log['calls'])} calls in the last 10 min; next call allowed in {int(wait)} s.", 3)
        time.sleep(wait)
    wait = log.get("cool_until", 0) - time.time()
    if kind == "search":
        wait = max(wait, log.get("last_search", 0) + SEARCH_GAP - time.time())
    elif log["calls"]:
        wait = max(wait, log["calls"][-1] + FETCH_GAP - time.time())
    if wait > 0:
        time.sleep(wait)
    now = time.time()
    log["calls"].append(now)
    if kind == "search":
        log["last_search"] = now
    _save(log)


def note_headers(status, headers):
    """Read X-Rate-Limit-* and Retry-After; slow down near a limit, stop on a penalty."""
    log = _log()
    h = {k.lower(): v for k, v in headers.items()}
    parts = []
    for rule in (h.get("x-rate-limit-rules") or "").split(","):
        rule = rule.strip().lower()
        limits, states = h.get(f"x-rate-limit-{rule}"), h.get(f"x-rate-limit-{rule}-state")
        if not limits or not states:
            continue
        for lim, st in zip(limits.split(","), states.split(",")):
            mx, period, _ = (int(x) for x in lim.split(":"))
            hits, _, active = (int(x) for x in st.split(":"))
            parts.append(f"{rule} {hits}/{mx} per {period}s")
            if active > 0:
                log["blocked_until"] = time.time() + active
            elif hits >= mx - 1:
                log["cool_until"] = max(log.get("cool_until", 0), time.time() + period)
    if status == 429:
        log["blocked_until"] = time.time() + int(h.get("retry-after", "600"))
    _save(log)
    if parts:
        print("quota: " + ", ".join(parts), file=sys.stderr)
    if status == 429:
        die(f"429 rate limited, Retry-After {h.get('retry-after')} s. Stop all trade calls until then.", 3)


def call(url, body=None, kind="fetch"):
    gate(kind)
    status, headers, data = http(url, body)
    note_headers(status, headers)
    if status != 200:
        die(f"HTTP {status} from {url}\n{str(data)[:600]}", 2)
    return data


# ---------- query, link, decode ----------

def load_queries(path):
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    data = json.loads(text)
    entries = data if isinstance(data, list) else [data]
    out = []
    for e in entries:
        label, q = (e.get("label", ""), e["query"]) if "label" in e else ("", e)
        out.append((label, body_of(q)))
    return out


def body_of(q):
    if isinstance(q.get("query"), dict):
        body = {"query": dict(q["query"]), "sort": q.get("sort") or {"price": "asc"}}
    else:
        body = {"query": dict(q), "sort": {"price": "asc"}}
    body["query"]["status"] = {"option": "securable"}
    return body


def type_map(src, dst):
    """Base type in one language -> the same base type in the other (aligned item groups only)."""
    out = {}
    for ga, gb in zip(data_set("items", src, False), data_set("items", dst, False)):
        ea, eb = ga.get("entries", []), gb.get("entries", [])
        if ga["id"] != gb["id"] or len(ea) != len(eb):
            continue
        for x, y in zip(ea, eb):
            if x.get("type") and y.get("type") and not x.get("name"):
                out.setdefault(x["type"], y["type"])
    return out


def localize(body, lang):
    """The th site only knows Thai base types and www only English ones: swap `type` to the site's language."""
    t = body["query"].get("type")
    if not isinstance(t, str):
        return body
    src = "th" if re.search(r"[\u0e00-\u0e7f]", t) else "en"
    if src == lang:
        return body
    m = type_map(src, lang)
    if t in m:
        body["query"]["type"] = m[t]
        print(f"type: {t} -> {m[t]}", file=sys.stderr)
    else:
        print(f"warning: no {lang} name for type '{t}'; that site may find nothing", file=sys.stderr)
    return body


def encode_id(query):
    """Same bytes GGG issues: compact JSON, gzip level 6, mtime 0, OS byte 3, base64url without padding."""
    raw = json.dumps(query, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    c = zlib.compressobj(6, zlib.DEFLATED, -15)
    deflated = c.compress(raw) + c.flush()
    blob = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\x03" + deflated + struct.pack("<II", zlib.crc32(raw) & 0xFFFFFFFF, len(raw) & 0xFFFFFFFF)
    return base64.urlsafe_b64encode(blob).decode().rstrip("=")


def decode_id(s):
    m = re.search(r"(H4sI[A-Za-z0-9_\-]+)", s)
    if not m:
        die("not a long trade id (H4sI...). Short ids are stored server-side and cannot be decoded.")
    i = m.group(1)
    return json.loads(gzip.decompress(base64.urlsafe_b64decode(i + "=" * (-len(i) % 4))).decode("utf-8"))


def url_for(search_id, lang, league):
    return f"{HOSTS[lang]}/trade2/search/poe2/{urllib.parse.quote(league)}/{search_id}"


# ---------- listing output ----------

def clean(t):
    t = re.sub(r"\[([^\]|]+)\|([^\]]+)\]", r"\2", t or "")
    return re.sub(r"\[([^\]]+)\]", r"\1", t).replace("\n", " ")


def mod_line(m, kind):
    if isinstance(m, str):
        text, tag = clean(m), ""
    else:
        text = clean(m.get("description", ""))
        tiers = [str(x["tier"]) for x in m.get("mods", []) if x.get("tier")]
        dom = m.get("domain", "")
        tag = ("{" + dom + "} " if dom and dom not in ("explicit", kind) else "") + (f"[{'/'.join(tiers)}] " if tiers else "")
    prefix = "" if kind == "explicit" else f"({kind}) "
    return prefix + tag + text


def prop_text(p):
    vals = ", ".join(clean(str(v[0])) for v in p.get("values", []) if v)
    name = clean(p.get("name", ""))
    if not vals:
        return name
    if "{0}" in name:
        return name.replace("{0}", vals)
    return f"{name}: {vals}"


def print_listing(n, r):
    it, l = r["item"], r["listing"]
    price = l.get("price") or {}
    acc = l.get("account", {})
    title = " ".join(x for x in (clean(it.get("name", "")), clean(it.get("typeLine", ""))) if x)
    flags = [f"ilvl {it['ilvl']}" if it.get("ilvl") else "", "corrupted" if it.get("corrupted") else "",
             f"x{it['stackSize']}" if it.get("stackSize", 1) > 1 else ""]
    print(f"{n}. {price.get('amount')} {price.get('currency')} | {acc.get('name')} ({acc.get('lastCharacterName', '?')}) | "
          f"{title} {' '.join(f for f in flags if f)}".rstrip())
    props = [prop_text(p) for p in it.get("properties", []) if p.get("values")]
    if props:
        print("   " + " ; ".join(props))
    for key in ("enchantMods", "implicitMods", "runeMods", "fracturedMods", "explicitMods", "desecratedMods", "craftedMods"):
        for m in it.get(key, []) or []:
            print("   - " + mod_line(m, key.replace("Mods", "")))


def run_search(label, body, args):
    base = f"{HOSTS[args.lang]}/api/trade2"
    league = urllib.parse.quote(args.league)
    s = call(f"{base}/search/poe2/{league}", body, kind="search")
    link = url_for(s["id"], args.lang, args.league)
    head = f"## {label}\n" if label else ""
    print(f"{head}total {s.get('total')} | {link}")
    ids = s.get("result", [])[: args.n]
    results = []
    for i in range(0, len(ids), 10):
        f = call(f"{base}/fetch/{','.join(ids[i:i + 10])}?query={s['id']}&realm=poe2", kind="fetch")
        results += [r for r in f.get("result", []) if r]
    for n, r in enumerate(results, 1):
        print_listing(n, r)
    return {"label": label, "link": link, "total": s.get("total"), "results": results}


# ---------- data lookup (bilingual) ----------

def data_set(kind, lang, refresh):
    def fetch():
        return call(f"{HOSTS[lang]}/api/trade2/data/{kind}", kind="data")["result"]
    return cached_json(f"trade-data-{kind}-{lang}.json", 3 * 86400, fetch, refresh)


def flatten(kind, groups):
    """Yield (key, label, text) rows. Stats/static/filters pair by id; items pair by position in their group."""
    for g in groups:
        if kind == "filters":
            for f in g.get("filters", []):
                yield f"{g['id']}.{f['id']}", g.get("title", g["id"]), f.get("text", "")
                for o in (f.get("option") or {}).get("options", []):
                    if o.get("id") is not None:
                        yield f"{g['id']}.{f['id']}={o['id']}", f.get("text", ""), o.get("text", "")
            continue
        for i, e in enumerate(g.get("entries", [])):
            if kind == "items":
                text = " / ".join(re.sub(r"<size:\d+>\{(.*?)\}", r"\1", x) for x in (e.get("name"), e.get("type")) if x)
                yield f"{g['id']}#{i}", g.get("label", g["id"]), text
            else:
                yield e["id"], g.get("label", g["id"]), e.get("text", "")
                for o in (e.get("option") or {}).get("options", []):
                    yield f"{e['id']}|{o['id']}", e.get("text", ""), o.get("text", "")


def data_lookup(args):
    langs = ["en", "th"] if args.lang == "both" else [args.lang]
    tables = {lg: {k: (lab, t) for k, lab, t in flatten(args.kind, data_set(args.kind, lg, args.refresh))} for lg in langs}
    pat = re.compile(args.text if args.regex else re.escape(args.text), re.I)
    first = tables[langs[0]]
    unaligned = set()
    if args.kind == "items" and len(langs) == 2:
        sizes = [{}, {}]
        for side, lg in enumerate(langs):
            for key in tables[lg]:
                gid = key.split("#")[0]
                sizes[side][gid] = sizes[side].get(gid, 0) + 1
        unaligned = {g for g in sizes[0] if sizes[0][g] != sizes[1].get(g)}
    hits = 0
    for key, (lab, text) in first.items():
        row = [text] + [tables[lg].get(key, ("", ""))[1] for lg in langs[1:]]
        if not any(pat.search(x or "") for x in row + [key]):
            continue
        shown_key = key if args.kind != "items" else lab
        warn = " | (EN/TH lists differ in length here: the Thai name may be off by one, check poe2db)" if key.split("#")[0] in unaligned else ""
        print(" | ".join([shown_key] + row) + warn)
        hits += 1
        if hits >= args.limit:
            print(f"... more; raise --limit (now {args.limit})")
            break
    if not hits:
        print("no match")


def verify(args):
    """Every `<kind>.stat_<n>` and bare 6-10 digit stat number in the files must exist in today's stat list."""
    known = {k for k, _, _ in flatten("stats", data_set("stats", "en", args.refresh))}
    numbers = {k.split("stat_")[1].split("|")[0] for k in known if "stat_" in k}
    bad = 0
    for f in args.files:
        text = Path(f).read_text(encoding="utf-8")
        full = set(re.findall(r"\b[a-z]+\.stat_\d+(?:\|\w+)?", text))
        bare = set(re.findall(r"(?<![\w.#/=])\d{6,10}(?![\w%])", text)) - {x.split("stat_")[1].split("|")[0] for x in full}
        miss = sorted(x for x in full if x not in known) + sorted(x for x in bare if x not in numbers)
        bad += len(miss)
        print(f"{f}: {len(full) + len(bare)} ids, {len(miss)} missing{': ' + ', '.join(miss) if miss else ''}")
    if bad:
        print("missing ids changed or were removed: find the new ones with `trade.py data stats \"<mod text>\"`")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("link", "search"):
        p = sub.add_parser(name)
        p.add_argument("file")
        p.add_argument("--lang", choices=["en", "th"], default="en")
        p.add_argument("--league", help="default: current league (auto, or POE2_LEAGUE / local/config.json)")
        p.add_argument("--n", type=int, default=10)
        p.add_argument("--out")
    p = sub.add_parser("decode")
    p.add_argument("id")
    p = sub.add_parser("data")
    p.add_argument("kind", choices=["stats", "items", "static", "filters"])
    p.add_argument("text")
    p.add_argument("--lang", choices=["en", "th", "both"], default="both")
    p.add_argument("--regex", action="store_true")
    p.add_argument("--limit", type=int, default=40)
    p.add_argument("--refresh", action="store_true")
    sub.add_parser("quota")
    p = sub.add_parser("verify")
    p.add_argument("files", nargs="+")
    p.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    if getattr(args, "league", "x") is None:
        args.league = current_league()

    if args.cmd == "decode":
        print(json.dumps(decode_id(args.id), ensure_ascii=False, indent=1))
    elif args.cmd == "link":
        for label, body in load_queries(args.file):
            body = localize(body, args.lang)
            print(f"{label + ': ' if label else ''}{url_for(encode_id(body['query']), args.lang, args.league)}")
    elif args.cmd == "search":
        out = [run_search(label, localize(body, args.lang), args) for label, body in load_queries(args.file)]
        if args.out:
            Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    elif args.cmd == "data":
        data_lookup(args)
    elif args.cmd == "verify":
        verify(args)
    elif args.cmd == "quota":
        log, now = _log(), time.time()
        recent = [t for t in log["calls"] if now - t < WINDOW]
        last = f"{int(now - log['last_search'])} s ago" if log.get("last_search") else "never"
        print(f"{len(recent)}/{CAP} calls in the last 10 min ({CAP_PLAYING} while the game or Overwolf runs); last search {last}")
        if log.get("blocked_until", 0) > now:
            print(f"BLOCKED for {int(log['blocked_until'] - now)} s more")


if __name__ == "__main__":
    main()
