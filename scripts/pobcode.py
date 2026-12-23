"""Path of Building (PoE2) codes for the pw-poe2 skill.

  pobcode.py decode CODE|FILE [-o build.xml]   PoB import code, a file holding one, or a poe.ninja
                                               character JSON (its pathOfBuildingExport) -> XML
  pobcode.py encode build.xml                  XML -> PoB import code (base64url of zlib)
  pobcode.py stats  build.xml|CODE|FILE        the PlayerStat lines PoB saved, plus class, skills and sets
"""
import argparse
import base64
import json
import re
import sys
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402,F401  (utf-8 console)

KEY_STATS = ["CombinedDPS", "FullDPS", "TotalDPS", "IgniteDPS", "TotalDotDPS", "PoisonDPS", "BleedDPS", "AverageHit",
             "Speed", "TotalEHP", "Life", "EnergyShield", "Mana", "Armour", "Evasion", "EvadeChance",
             "PhysicalMaximumHitTaken", "FireMaximumHitTaken", "ColdMaximumHitTaken", "LightningMaximumHitTaken",
             "ChaosMaximumHitTaken", "FireResist", "ColdResist", "LightningResist", "ChaosResist", "Spirit",
             "SpiritUnreserved", "MovementSpeedMod", "Str", "Dex", "Int"]


def find_export(obj):
    if isinstance(obj, dict):
        if isinstance(obj.get("pathOfBuildingExport"), str):
            return obj["pathOfBuildingExport"]
        for v in obj.values():
            r = find_export(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_export(v)
            if r:
                return r
    elif isinstance(obj, str) and obj.startswith(("{", "[")):
        try:
            return find_export(json.loads(obj))
        except ValueError:
            return None
    return None


def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def to_xml(arg):
    p = Path(arg)
    text = read(p).strip() if len(arg) < 400 and p.exists() else arg.strip()
    if text.startswith("<"):
        return text
    if text.startswith(("{", "[", '"')):
        code = find_export(json.loads(text))
        if not code:
            sys.exit("no pathOfBuildingExport in that JSON")
        text = code
    text = re.sub(r"\s+", "", text)
    raw = base64.b64decode(text.replace("-", "+").replace("_", "/") + "=" * (-len(text) % 4))
    return zlib.decompress(raw).decode("utf-8")


def to_code(xml):
    return base64.urlsafe_b64encode(zlib.compress(xml.encode("utf-8"), 9)).decode()


def stats(xml):
    build = re.search(r"<Build ([^>]*)>", xml)
    attrs = dict(re.findall(r'(\w+)="([^"]*)"', build.group(1))) if build else {}
    print(f"{attrs.get('className')} / {attrs.get('ascendClassName')} level {attrs.get('level')}, main group {attrs.get('mainSocketGroup')}")
    saved = dict(re.findall(r'<PlayerStat stat="([^"]+)" value="([^"]*)"', xml))
    print(" ".join(f"{k}={round(float(saved[k]), 2) if re.fullmatch(r'-?[\d.]+', saved[k]) else saved[k]}" for k in KEY_STATS if k in saved))
    specs = re.findall(r'<Spec [^>]*title="([^"]*)"', xml)
    sets = re.findall(r'<ItemSet [^>]*title="([^"]*)"', xml)
    if specs or sets:
        print(f"tree specs: {specs or ['(untitled)']} | item sets: {sets or ['(untitled)']}")
    for i, m in enumerate(re.finditer(r"<Skill ([^>]*)>([\s\S]*?)</Skill>", xml), 1):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        gems = [dict(re.findall(r'(\w+)="([^"]*)"', g)) for g in re.findall(r"<Gem ([^>]*)/?>", m.group(2))]
        names = ", ".join(f"{g.get('nameSpec')}({g.get('level')}/{g.get('quality')}{',off' if g.get('enabled') == 'false' else ''})" for g in gems)
        print(f"{i}. set1={a.get('set1')} set2={a.get('set2')} {a.get('slot', '')} {'[off] ' if a.get('enabled') == 'false' else ''}| {names}".replace("&apos;", "'"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["decode", "encode", "stats"])
    ap.add_argument("src")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    if a.cmd == "encode":
        print(to_code(read(Path(a.src))))
        return
    xml = to_xml(a.src)
    if a.cmd == "stats":
        stats(xml)
    elif a.out:
        Path(a.out).write_text(xml, encoding="utf-8", newline="")
        print(f"wrote {a.out} ({len(xml)} chars)")
    else:
        print(xml)


if __name__ == "__main__":
    main()
