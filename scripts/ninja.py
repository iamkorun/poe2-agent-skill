"""poe.ninja PoE2 prices for the pw-poe2 skill (plain HTTP, no GGG quota, cached 15 min).

  ninja.py rates                       divine / exalted / chaos rates
  ninja.py ex TYPE [FILTER]            exchange items of one type, e.g. ex Ritual omen
  ninja.py unique FILTER [--type T]    unique items (all unique types unless --type)
  ninja.py find FILTER                 search every exchange type and every unique type
  add --th to append Thai names (from the cached trade data, see trade.py data)

Exchange TYPE: Currency Abyss Ritual Essences Verisium Runes SoulCores Idols LineageSupportGems
               UncutGems Expedition Delirium Fragments Breach
Unique types:  UniqueWeapons UniqueArmours UniqueAccessories UniqueJewels UniqueFlasks UniqueCharms UniqueTablets
Values are poe.ninja estimates in divines; the in-game Currency Exchange (Ange) can differ.
"""
import argparse
import json
import re
import sys
import urllib.parse
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CACHE, cached_json, current_league, die, http  # noqa: E402

EX_TYPES = ["Currency", "Abyss", "Ritual", "Essences", "Verisium", "Runes", "SoulCores", "Idols",
            "LineageSupportGems", "UncutGems", "Expedition", "Delirium", "Fragments", "Breach"]
UNIQUE_TYPES = ["UniqueWeapons", "UniqueArmours", "UniqueAccessories", "UniqueJewels", "UniqueFlasks",
                "UniqueCharms", "UniqueTablets"]
BASE = "https://poe.ninja/poe2/api/economy"


def get(kind, t, league):
    path = "exchange/current/overview" if kind == "ex" else "stash/current/item/overview"
    url = f"{BASE}/{path}?league={urllib.parse.quote(league)}&type={t}"

    def fetch():
        status, _, data = http(url)
        if status != 200 or not isinstance(data, dict):
            die(f"poe.ninja HTTP {status} for {t}")
        return data
    slug = re.sub(r"[^a-z0-9]", "", league.lower())
    return cached_json(f"ninja-{slug}-{kind}-{t}.json", 900, fetch)


def rates(league):
    core = get("ex", "Currency", league)["core"]
    return {"divine": 1.0, **core["rates"]}


def thai_names():
    """English name -> Thai name, from trade data cached by trade.py (empty if not cached yet)."""
    out = {}
    for kind in ("static", "items"):
        en, th = CACHE / f"trade-data-{kind}-en.json", CACHE / f"trade-data-{kind}-th.json"
        if not (en.exists() and th.exists()):
            continue
        a, b = json.loads(en.read_text(encoding="utf-8")), json.loads(th.read_text(encoding="utf-8"))
        for ga, gb in zip(a, b):
            if len(ga.get("entries", [])) != len(gb.get("entries", [])):
                continue
            for ea, eb in zip(ga["entries"], gb["entries"]):
                for k in ("text", "type", "name"):
                    if ea.get(k) and eb.get(k) and ea[k] != eb[k]:
                        out.setdefault(ea[k], re.sub(r"<size:\d+>\{(.*?)\}", r"\1", eb[k]))
    return out


def fmt(div, r):
    return f"{div:.3g} div = {div * r['exalted']:.4g} ex = {div * r['chaos']:.4g} c"


def ex_rows(t, flt, league):
    d = get("ex", t, league)
    names = {i["id"]: i["name"] for i in d.get("items", [])}
    for line in d.get("lines", []):
        name = names.get(line["id"], line["id"])
        if flt.search(name):
            ch = (line.get("sparkline") or {}).get("totalChange")
            yield name, line.get("primaryValue") or 0, f"{t}, volume {line.get('volumePrimaryValue', 0):.0f}, 7d {ch:+.0f}%" if ch is not None else t


def unique_rows(types, flt, league):
    for t in types:
        for line in get("unique", t, league).get("lines", []):
            name = f"{line.get('name')} ({line.get('baseType')})"
            if flt.search(name):
                extra = [t.replace("Unique", ""), f"{line.get('listingCount', 0)} listed"]
                if line.get("corrupted"):
                    extra.append("corrupted")
                if line.get("links"):
                    extra.append(f"links {line['links']}")
                yield name, line.get("primaryValue") or 0, ", ".join(extra)


def show(rows, args, r):
    th = thai_names() if args.th else {}
    rows = sorted(rows, key=lambda x: -x[1])[: args.limit]
    if not rows:
        print("no match")
    for name, div, extra in rows:
        base = name.split(" (")[0]
        tn = f" [{th[base]}]" if base in th else ""
        print(f"{name}{tn} | {fmt(div, r)} | {extra}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["rates", "ex", "unique", "find"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--type")
    ap.add_argument("--league", help="default: current league (auto)")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--th", action="store_true")
    a = ap.parse_args()
    a.league = a.league or current_league()
    r = rates(a.league)
    if a.cmd == "rates":
        print(f"1 div = {r['exalted']} ex = {r['chaos']} chaos; 1 chaos = {r['exalted'] / r['chaos']:.2f} ex")
        return
    if a.cmd == "ex":
        if not a.args:
            die("ex needs a TYPE: " + " ".join(EX_TYPES))
        t = next((x for x in EX_TYPES if x.lower() == a.args[0].lower()), a.args[0])
        flt = re.compile(" ".join(a.args[1:]) or ".", re.I)
        show(list(ex_rows(t, flt, a.league)), a, r)
    elif a.cmd == "unique":
        flt = re.compile(" ".join(a.args) or ".", re.I)
        show(list(unique_rows([a.type] if a.type else UNIQUE_TYPES, flt, a.league)), a, r)
    else:
        flt = re.compile(" ".join(a.args), re.I)
        rows = [x for t in EX_TYPES for x in ex_rows(t, flt, a.league)] + list(unique_rows(UNIQUE_TYPES, flt, a.league))
        show(rows, a, r)


if __name__ == "__main__":
    main()
