# New league or patch checklist

The scripts detect the current league by themselves, so prices and links follow a new league with no change.
Run this checklist once when a league or patch lands, then save what changed.

1. **League**: `python -I scripts/doctor.py`. It shows the detected league and its poe.ninja forms, and checks
   poe.ninja, GGG trade data and PoB.
   - Detection takes the first softcore entry of GGG's trade league list.
   - Early in a league, poe.ninja can lag a few hours. If prices are empty, wait, or use
     `--league "<old league>"` to compare.
   - To pin a league: `POE2_LEAGUE="..."` or `local/config.json` `"league"`. Clear it again afterwards.
2. **Trade data**: `python -I scripts/trade.py data stats x --refresh`, then the same for `items`, `static` and
   `filters`. New mechanics bring new stat ids, base types and filter ids.
3. **Saved stat ids**: `python -I scripts/trade.py verify references/trade.md notes/poe2-*/*.md`. Find the
   replacement for each missing id with `trade.py data stats "<mod text>"`, fix the file, and note the date.
4. **poe.ninja types**: try new mechanics with `ninja.py ex <Type>`. Add the types that return lines to
   `EX_TYPES`/`UNIQUE_TYPES` in `scripts/ninja.py` and to `references/sources.md`.
5. **Path of Building**:
   - Let the PoB app update itself, then run `python -I scripts/pob/pobcalc.py --setup`. The previous copy is kept
     (`--versions`, `--use <ver>`).
   - If calculations error out, run `pobcalc.py --update-wrapper`.
   - PoB can change how old files calculate; 0.27 moved quest rewards onto the tree. Check one known build in both
     versions and write the difference into `references/builds.md`.
6. **Thai names**: re-check the "Verified pairs" table in `references/thai.md` with `trade.py data ... --lang both`.
   Also fetch one waystone through `trade.py search --lang th` and confirm the header labels.
7. **Notes**: make `notes/poe2-<version>/` with a README. Then:
   - Find the new tab of the Redviles sheet: open pubhtml in Playwright and read the tab list for its gid.
   - Read the new tier lists (ConquestCapped).
   - Re-test old strategies before copying them over.
8. **Mechanics that often move**:
   - waystone header properties and `map_*` filters
   - tablet "uses remaining" implicits
   - the currency exchange rates in `ninja.py rates`
   - which omens and tablets are in which poe.ninja type
