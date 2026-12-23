"""Check that the skill can work on this machine, and show what it detected.

  doctor.py           tools, league, poe.ninja, GGG trade data (1 light call), Path of Building
  doctor.py --league  only print the detected league and its URL forms
Run it after installing, and again when a new league or PoB version arrives.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CACHE, LOCAL, config, current_league, http, ninja_slugs, pob_install, quote, tree_versions  # noqa: E402

ok_all = True


def report(ok, what, detail=""):
    global ok_all
    ok_all &= ok
    print(f"[{'ok' if ok else '!!'}] {what}{': ' + detail if detail else ''}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--league", action="store_true")
    a = ap.parse_args()
    league = current_league(refresh=True)
    econ, builds = ninja_slugs(league)
    if a.league:
        print(f"league: {league}\ntrade: {quote(league)}\npoe.ninja economy: {econ}\npoe.ninja builds: {builds}")
        return

    report(sys.version_info >= (3, 9), "python", sys.version.split()[0])
    js = shutil.which("bun") or shutil.which("node")
    report(bool(js), "bun or node (chardump.js, treescan.js)", js or "missing: install bun (https://bun.sh) or node")
    report(True, "cache", str(CACHE))
    report(True, "personal layer", f"{LOCAL} ({'found' if (LOCAL / 'profile.md').exists() else 'none: copy local.example to local'})")
    cfg = config()
    report(True, "league", f"{league}{' (forced by config/env)' if cfg.get('league') else ' (auto)'}; ninja {econ} / {builds}")

    status, _, data = http(f"https://poe.ninja/poe2/api/economy/exchange/current/overview?league={quote(league)}&type=Currency")
    lines = len(data.get("lines", [])) if isinstance(data, dict) else 0
    report(status == 200 and lines > 0, "poe.ninja prices", f"HTTP {status}, {lines} currency lines")

    status, _, data = http("https://www.pathofexile.com/api/trade2/data/static")
    report(status == 200, "GGG trade data (www)", f"HTTP {status}")

    install = pob_install()
    if install:
        trees = tree_versions(install)
        ver = (install / "manifest.xml").read_text(encoding="utf-8", errors="replace")
        m = re.search(r'<Version [^>]*number="([^"]+)"', ver)
        report(True, "Path of Building (PoE2)", f"{install}, version {m.group(1) if m else '?'}, newest tree {trees[0] if trees else '?'}")
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).parent / "pob" / "pobcalc.py"), "--versions"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        report(r.returncode == 0, "headless PoB copies", " | ".join(r.stdout.split("\n")[:4]).strip() or r.stderr.strip()[-300:])
    else:
        report(False, "Path of Building (PoE2)", "not found: install it, or set POB_INSTALL / local/config.json pob_install")
    print("all good" if ok_all else "some checks failed (see !! lines)")


if __name__ == "__main__":
    main()
