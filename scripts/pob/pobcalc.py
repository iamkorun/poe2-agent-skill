"""Run Path of Building (PoE2) headless and print its numbers. Matches poe.ninja's PoB numbers.

  pobcalc.py BUILD [BUILD ...] [--main "Oil Grenade"] [--sets 1,1 2,2] [--runs 3]
             [--keys Life,TotalEHP] [--all] [--skills] [--json] [--use VERSION]
  pobcalc.py --setup            (re)make the headless copy of the installed PoB
  pobcalc.py --versions         list kept PoB copies
  pobcalc.py --update-wrapper   download the newest HeadlessWrapper.lua from the PoB-PoE2 repo

BUILD: a .xml, a PoB import code (or a file holding one), or a poe.ninja character JSON.
--sets "spec,itemset" pairs switch tree spec and item set (1-based) before calculating.
--runs N runs N separate processes: FullDPS can differ ~20% between processes for one file,
so report the min..max range. EHP and max hits stay stable.
The first run copies the installed PoB (found automatically, or POB_INSTALL / local/config.json
"pob_install") to the cache folder. When PoB updates, the previous copy is kept as pob-<version>, and
--use <version> calculates with it. Files saved under an older PoB can calculate differently in a newer
one (PoB 0.27 moved quest rewards onto tree nodes: pre-0.27 files lose ~100 Spirit and some resistance).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from common import CACHE, UA, die, pob_install, tree_versions  # noqa: E402
from pobcode import to_xml  # noqa: E402

COPY = CACHE / "pob"
TMP = CACHE / "pob-tmp"
WRAP = CACHE / "wrapper"
WRAPPER_URL = "https://raw.githubusercontent.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/dev/src/HeadlessWrapper.lua"


def version(root):
    m = re.search(r'<Version [^>]*number="([^"]+)"', (Path(root) / "manifest.xml").read_text(encoding="utf-8", errors="replace"))
    return m.group(1) if m else "?"


def kept():
    out = {}
    for p in CACHE.glob("pob*"):
        stamp = p / ".skill-version"
        if p.is_dir() and stamp.exists():
            out[stamp.read_text().strip()] = p
    return out


def setup(force=False):
    install = pob_install()
    if not install:
        die("Path of Building (PoE2) not found; set POB_INSTALL or local/config.json {\"pob_install\": \"...\"}")
    want = version(install)
    stamp = COPY / ".skill-version"
    have = stamp.read_text().strip() if stamp.exists() else None
    if not force and have == want:
        return
    if COPY.exists():
        old = CACHE / f"pob-{have}"
        if have and have != want and not old.exists():
            COPY.rename(old)
            print(f"kept PoB {have} as {old} (use it with --use {have})", file=sys.stderr)
        else:
            shutil.rmtree(COPY)
    newest = (tree_versions(install) or [None])[0]
    print(f"copying PoB {want} (tree {newest}) from {install} to {COPY} ...", file=sys.stderr)

    def ignore(d, names):
        rel = Path(d).relative_to(install).as_posix()
        skip = {"Update", "Uninstall.exe", "Update.exe", "Path of Building-PoE2.exe", "imgui.ini"}
        if rel == "TreeData":
            skip |= {n for n in names if n not in (newest, "legion")}
        if rel.startswith("TreeData/"):
            skip |= {n for n in names if n.endswith(".dds.zst")}
        return [n for n in names if n in skip]
    shutil.copytree(install, COPY, ignore=ignore)
    shutil.copy2(HERE / "HeadlessWrapper.lua", COPY / "HeadlessWrapper.lua")
    if WRAP.exists():
        for f in WRAP.iterdir():
            shutil.copy2(f, COPY / f.name)
    (COPY / "UpdateCheck.lua").write_text("", encoding="utf-8")
    stamp.write_text(want)


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
        return r.read()


def update_wrapper():
    """Newest HeadlessWrapper.lua plus the files it dofile()s, into CACHE/wrapper (used by the next setup)."""
    base = WRAPPER_URL.rsplit("/", 1)[0]
    text = fetch(WRAPPER_URL)
    if b"function runCallback" not in text:
        die("downloaded file does not look like HeadlessWrapper.lua")
    files = {"HeadlessWrapper.lua": text}
    install = pob_install()
    for name in re.findall(rb'dofile\("([^"]+)"\)', text):
        name = name.decode()
        if name not in files and not (install and (install / name).exists()):
            files[name] = fetch(f"{base}/{name}")
    WRAP.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (WRAP / name).write_bytes(data)
        if COPY.exists():
            (COPY / name).write_bytes(data)
    print(f"updated {', '.join(files)} in {WRAP} and the current copy. Delete {WRAP} to go back to the bundled wrapper.")


def prepare(builds):
    TMP.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, b in enumerate(builds):
        stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", Path(b).stem if len(b) < 400 and Path(b).exists() else f"code{i}")[:40] or f"b{i}"
        p = TMP / f"{i:02d}_{stem}.xml"
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(to_xml(b))
        paths.append(p)
    return paths


def run_once(paths, a):
    env = dict(os.environ, POB_FILES=";".join(str(p) for p in paths), POB_MAIN=a.main or "",
               POB_SETS=";".join(a.sets or []), POB_KEYS=a.keys or "", POB_ALL="1" if a.all else "")
    pob = COPY
    if a.use:
        pob = kept().get(a.use) or die(f"no kept PoB {a.use}; have: {', '.join(kept()) or 'none'}")
    r = subprocess.run([sys.executable, "-I", "-u", str(HERE / "luahost.py"), str(pob), str(HERE / "calc.lua")],
                       env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = r.stdout.splitlines()
    if r.returncode != 0 or not any(l.startswith(("RES", "ERR")) for l in lines):
        die("PoB run failed:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-25:]))
    return lines


def num(v):
    try:
        return float(v)
    except ValueError:
        return v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("builds", nargs="*")
    ap.add_argument("--main")
    ap.add_argument("--sets", nargs="*")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--keys")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--skills", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--use", metavar="VERSION")
    ap.add_argument("--old", action="store_const", const="0.26.0", dest="use", help="same as --use 0.26.0")
    ap.add_argument("--versions", action="store_true")
    ap.add_argument("--update-wrapper", action="store_true")
    a = ap.parse_args()
    if a.update_wrapper:
        update_wrapper()
        return
    if not a.use:
        setup(force=a.setup)
    if a.versions:
        for v, p in sorted(kept().items()):
            print(f"{v}\t{p}{'  (current)' if p == COPY else ''}")
        return
    if not a.builds:
        if not a.setup:
            ap.print_help()
        return
    paths = prepare(a.builds)
    res, extra = {}, {}
    for _ in range(a.runs):
        for line in run_once(paths, a):
            parts = line.split("\t")
            if parts[0] == "RES":
                row = res.setdefault(parts[1], {})
                for kv in parts[2:]:
                    k, _, v = kv.partition("=")
                    row.setdefault(k, []).append(num(v))
            elif parts[0] in ("SKILL", "ALL") and (a.skills or parts[0] == "ALL"):
                extra.setdefault(parts[1], {}).setdefault(parts[0], {})[parts[2].rsplit("=", 1)[0]] = parts[2].rsplit("=", 1)[1]
            elif parts[0] in ("ERR", "WARN"):
                print(line, file=sys.stderr)
    if a.json:
        print(json.dumps({"results": res, "extra": extra}, ensure_ascii=False, indent=1))
        return
    for label, row in res.items():
        cells = []
        for k, vals in row.items():
            if all(isinstance(v, float) for v in vals):
                lo, hi = min(vals), max(vals)
                show = (lambda x: f"{x:.3g}" if abs(x) < 10 else f"{x:.0f}")
                cells.append(f"{k}={show(lo)}" if lo == hi else f"{k}={show(lo)}..{show(hi)}")
            else:
                cells.append(f"{k}={vals[0]}")
        print(f"## {label}\n" + " ".join(cells))
        for kind, kv in extra.get(label, {}).items():
            print(f"{kind}: " + " ".join(f"{k}={v}" for k, v in kv.items()))


if __name__ == "__main__":
    main()
