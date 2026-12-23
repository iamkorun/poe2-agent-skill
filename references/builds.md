# Builds: characters, PoB, tree, gear

The player's own character, gear preferences and PoB folder are in `local/profile.md`.
`<league>`, `<econ-slug>` and `<builds-slug>` below come from `python -I scripts/doctor.py --league`. For
example: `Conquerors of Wraeclast`, `conquerorsofwraeclast`, `conquerors-of-wraeclast`.

## Fetch a character from poe.ninja (Playwright only)

curl gets a Cloudflare 403 on `/api/protected/*`. In Playwright:
1. `browser_navigate` to `https://poe.ninja/poe2/builds/<builds-slug>/character/<acc>/<char>`, with the
   account written as `name-1234` instead of `name#1234` and the character URL-encoded. Wait about 6 s.
2. Run `browser_network_requests` and take the `/api/protected/characters/poe2/builds/<hash>/character?...` URL.
3. Save it without pulling it into context:
   `browser_evaluate` with `function: async () => (await fetch("<that URL>")).json()`, `format: "json"`,
   `filename: ".playwright-mcp/char-<short>-<date>.json"`. The path is relative to the Playwright workspace,
   which is the only place it can write.
4. For top builds of a skill or class, open `https://poe.ninja/poe2/builds/<builds-slug>?class=...&skills=...` and
   read the table with `browser_snapshot` or `document.body.innerText`. Then fetch each character as in step 3.
   The profile endpoint `/api/protected/characters/poe2/profile/characters/<acc>/<econ-slug>/<char>/model/<n>`
   gives older snapshots (highest n = newest).

## Read a character or a PoB code

- `bun scripts/chardump.js char.json` prints:
  - the PoB stats poe.ninja computed
  - every item, with mods by type (implicit, fractured, explicit, desecrated, crafted, runes)
  - flasks and charms
  - jewels, with the allocated notables in their radius
  - skill groups with weapon-set flags (`*` = main group)
  - ascendancy, keystones, notables, and per-weapon-set notables
- `python -I scripts/pobcode.py stats <xml|code|char.json>`: class, level, saved PlayerStats, tree specs, item sets,
  skill groups.
- `pobcode.py decode CODE -o build.xml` and `pobcode.py encode build.xml`. An import code is `base64url(zlib(xml))`.
  pobb.in and poe.ninja codes decode the same way.

## Calculate with real PoB (headless)

`python -I scripts/pob/pobcalc.py build.xml [more.xml ...] --main "<first gem of the main group>" --sets 1,1 2,2 --runs 3 --skills`
- A run takes about 4-5 s per process. Windows only: PoB ships a Windows `lua51.dll`, which `luahost.py` loads with ctypes.
- The first run copies the installed PoB to the cache. `doctor.py` shows which install it found. Override it with
  `POB_INSTALL` or `local/config.json` `"pob_install"`.
- It copies again when PoB updates, and keeps the previous copy. `--versions` lists the copies; `--use 0.26.0`
  calculates with an older one.
- Files saved under an older PoB can calculate differently. PoB 0.27.0 (2026-12-20) moved quest rewards from Config onto
  tree quest nodes, so pre-0.27 files show ~100 less Spirit and lower resistances. The PoB that saved a file reproduces
  it exactly: a 2026-12-19 poe.ninja export gave the same IgniteDPS, EHP and Spirit in 0.26.0.
- `--sets spec,itemset` switches tree spec and item set (1-based). `--main` picks the main skill group by its first
  gem. Other flags: `--keys` picks outputs, `--all` dumps every output, `--json` is for scripts.
- FullDPS can differ by about 20% between processes for the same file. Use `--runs 3` and report the range. EHP and
  max hits stay stable.
- If PoB updates and the bundled `HeadlessWrapper.lua` breaks, run `pobcalc.py --update-wrapper`. It fetches the
  newest one, plus the files it loads, from the PoB-PoE2 repo. Delete the cache's `wrapper/` folder to go back.
- Config `<Input>` lines must be inside `<ConfigSet id="1">`. The first `misc_buffMode` input belongs to `<Calcs>`.
- PoB misreads Blood of Rage ("Gain 8 Rage when you use a Life Flask"), so rage stays 0. To count rage, add "Gain 1 Rage
  on Melee Hit" to the config set's `CustomModifierBlock`, plus `multiplierRage=100`.
- Stock LuaJIT cannot run PoB, because PoB's fork adds `+=`, `?.`, `continue` and `|x| -> expr`. The file list goes
  in env vars, because PoB clobbers `arg`.

## Tree work

- `bun scripts/pob/treescan.js build.xml --main "<skill>" --keys FullDPS,TotalEHP,PhysicalMaximumHitTaken`:
  - Removes each leaf chain of the first tree spec and recalculates every variant in one PoB process.
  - Sorts the chains from least to most costly.
  - `ATTR-REQ-FAIL` means removing that chain breaks a Str/Dex/Int requirement.
  - `--lock "Name,Name"` keeps chosen chains.
- `scripts/pob/treelib.js` (require it from node or bun):
  - Functions: `parse`, `write`, `leafChains`, and `pathTo(p, nodeId, maxLen)`.
  - Data: the node map, with names, stats and connections, from the newest `TreeData/<x_y>/tree.lua`.
  - Weapon-set nodes live in `<WeaponSet1/2 nodes=...>`. Attribute choices for +5 nodes live in `<AttributeOverride>`.
  - `write` drops override entries that are no longer allocated.
- Jewel radius: chardump lists allocated notables within 1500 of each socket (Very Large radius).

## Gear and upgrade method

1. Find the gap. Compare the player's dump with 2-3 top characters of the same skill: gem levels and quality,
   uniques, notables, and the Spirit budget per weapon set.
2. Price the fix. Use `ninja.py unique <name>` for uniques. For rares, use `trade.py search` with the stats the player
   needs (resistance totals, life, armour). Use `count` or `weight` groups for "any 3 of these".
3. Check the item in PoB before recommending it. Add it to a copy of the build XML's item set (PoB item text format),
   then compare with `pobcalc.py old.xml new.xml`.
4. Write a shopping list in the player's language, with English names, prices and sellers (account + character).

## Crafting

- poe2db item-class pages give the mod pool with weights (the `new ModsView({...})` JSON). Use the attribute-specific
  page (`Boots_str_dex`, `Gloves_str`), not the generic one. Pair `/us/` and `/th/` pages by index for Thai mod text.
- `trade.py data stats "<mod text>"` gives the stat id for searching crafted bases or finished items.
- Price the crafting currency (`ninja.py ex Currency`, `ninja.py ex Ritual` for omens) against buying the finished item.
