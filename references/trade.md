# Trade: queries, links, stat ids, rules

## Rules (binding)

- **Instant buyout only**: `query.status.option = "securable"`. `trade.py` forces it on every query.
- **Slow**: 12-15 s between searches (`trade.py` waits 13 s), fetch at most 10 ids per call.
- **Quota guard**: GGG's hidden logged-out limit hit a 429 with `Retry-After: 600` after ~30 calls in 8 min
  (2026-12-19). `trade.py` keeps at most 20 calls per 10 min, 10 while the game or Overwolf runs (Overlay II
  shares the IP quota), and refuses calls while a Retry-After is active. Never run two trade jobs at once
  (no parallel agents on trade).
- **Report seller account and character** for every listing (`trade.py` prints `acc#1234 (CharName)`).
- Avoid bulk trade work while the player is in game with a trade overlay open: the overlay needs the same quota.
- A request for prices is consent to spend a few calls. A request for links is not: use `trade.py link`.

## Links without quota

A long trade id (`H4sI...`) is the query itself: compact JSON of the `query` object, gzip level 6 with
mtime 0 and OS byte 3, base64url without padding. `trade.py link` rebuilds GGG's ids byte for byte
(13 of 13 saved links matched on 2026-12-23), so links cost nothing. `trade.py decode <url>` shows the query
inside any link. Short ids are stored server-side and cannot be decoded. `sort` is not part of the id.

## Query file

One query or a list. `label` names the block in the output.

```json
[
  {"label": "Ritual: 2 of 4 reroll mods, 6+ uses",
   "query": {"type": "Ritual Tablet",
             "stats": [{"type": "and", "filters": [{"id": "implicit.stat_3166002380", "value": {"min": 6}}]},
                       {"type": "count", "value": {"min": 2}, "filters": [
                         {"id": "explicit.stat_120737942"}, {"id": "explicit.stat_2282052746"},
                         {"id": "explicit.stat_937291386"}, {"id": "explicit.stat_159726667"}]}]}},
  {"label": "Waystone T16 rare, IIR 25+, 1+ revive, no dangerous mods",
   "query": {"type": "Waystone (Tier 16)",
             "stats": [{"type": "not", "filters": [{"id": "explicit.stat_4181072906"}, {"id": "explicit.stat_3376488707"}, {"id": "explicit.stat_941368244"}]}],
             "filters": {"type_filters": {"filters": {"rarity": {"option": "rare"}}},
                         "map_filters": {"filters": {"map_iir": {"min": 25}, "map_revives": {"min": 1}}}}}}
]
```

Query pieces:
- `type` = base type. www knows only English names and th only Thai ones (`ศิลานำทาง (ระดับ 16)`, `แผ่นหินพิธีกรรม`).
  Write it in either language: `trade.py link/search` swap it to the site's language (`--lang en|th`) from the
  cached trade data. Gems can't be swapped (their EN and TH lists don't line up), so give the site's own name.
  `name` = unique name, which stays English on both. Look either up with `trade.py data items "<text>"`.
- `stats` groups: `and`, `not`, `count` (`value.min` = how many must match), `weight` (each filter has
  `value.weight`; group `value.min` = summed weight). Filter value `{min, max}`. Option stats
  (`Grants ...`, `Allocates X`) use the id `explicit.stat_<n>|<option>` with no value.
- `filters`:
  - `type_filters.filters.category.option`: weapon.crossbow, weapon.bow, weapon.staff, weapon.warstaff, weapon.spear,
    armour.helmet/chest/gloves/boots/shield/focus/buckler, accessory.amulet/belt/ring, jewel, flask.charm,
    map.waystone, map.tablet, map.logbook, map.fragment, map.breachstone, map.bosskey, gem.activegem,
    gem.supportgem, currency.omen, currency.rune, currency.soulcore, currency.idol (all: `trade.py data filters category`).
  - `type_filters.filters.rarity.option`: normal, magic, rare, unique, nonunique. Also `type_filters.filters.ilvl`
    and `quality` (`{min,max}`).
  - `equipment_filters`: dps, pdps, edps, aps, crit, ar, ev, es, block, spirit, rune_sockets.
  - `req_filters`: lvl, str, dex, int. `misc_filters`: gem_level, corrupted, identified, fractured_item,
    desecrated, sanctified, twice_corrupted, mirrored, stack_size, area_level (booleans take `{"option": "true"}`).
  - `map_filters`: map_tier, map_iir, map_packsize, map_rare_monsters (Monster Rarity), map_magic_monsters
    (Monster Effectiveness), map_revives, map_bonus (Waystone Drop Chance).
  - `trade_filters`: price `{min,max,option:"divine"|"exalted"|"chaos"|"exalted_divine"}`,
    `account.input = "acc#1234"` (pinpoint link for one seller), indexed option `1hour`, `3hours`, `12hours`,
    `1day`, `3days`, `1week`, `2weeks`, `1month`.
- Logged out, queries with many filters fail with "Query is too complex": keep about 4 filters per `and`
  group.
- The stat ids in the repo's `public/craft/mods.json` (`tradeStatId`) can be wrong. Check with `trade.py data stats`.
  Some mods have several ids ("#% more Spell Damage" has 3).

## Reading results

- `item.explicitMods` (1.0) are objects: `description`, `domain` (explicit / fractured / desecrated / crafted),
  `mods[{name, tier, level, magnitudes}]`. `trade.py` prints `[P1]`/`[S2]` tiers and `{domain}` tags.
- `{crafted}` marks essence-added mods. `desecratedMods` holds Well of Souls / Heart of the Well mods.
- Decay mods (allowed by the Katla's Gloom rune) are named "of Decay" and use normal `explicit.stat_*` ids.
- Waystone header values come as `properties` (Thai labels on th, see `thai.md`).
- Prices are what sellers ask; convert with `ninja.py rates`. Exchange-type items (currency, omens, runes)
  are priced better from poe.ninja or the in-game Currency Exchange than from item listings.

## Known stat ids

Waystones (exclude): recovery 4181072906, max player res 3376488707, cooldown 941368244, Elemental Weakness
curse 554690751, Temporal Chains curse 1629357380, Enfeeble curse 2029171424, ailment threshold 1994551050,
monster elemental res 1054098949.

Tablet "uses remaining" implicits (min 6 for many uses left): Abyss `implicit.stat_2369421690`,
Irradiated 4041853756, Breach 2219129443, Delirium 3879011313, Expedition 1714888636, Ritual 3166002380,
Overseer 3376302538.

Tablet explicits: Rogue Exile 3550168289, Monster Rarity 4142653832, Rare Monsters 3793155082, Item Rarity
2306002879, Abyssal Depths chance 2722831300, Buried Strongbox 181823691, Unforeseen abysses 3490187949.
Abyss-only: four additional Abysses 2890355696, +1 Abyss 1070816711, extra rares from Abysses 243380454,
Abyssal Modifiers 2789248444, more monsters 944630113, per-pit effectiveness 664606484 (not 360553763),
Desecrated Currency 1710200734, Pit rewards 4256531808.

Ritual reroll: extra rerolls 120737942, rerolls cost (20-30)% less Tribute 2282052746, free reroll chance
937291386, sacrificed monsters give more Tribute 159726667, Omen chance 4219853180. Unique tablet
Freedom of Faith: "twice as many rerolls" 2500154144 (favours cost 11-15% more Tribute).

Heart of the Well "Gain as Extra" (`desecrated.stat_`): fire 3015669065, cold 2505884597, lightning
3278136794, chaos 3398787959. Katla's Gloom rune: `rune.stat_2547063279`.

## Saved links

Ready links live in `notes/poe2-<version>/*.md` (1.0: Ritual, Abyss Depths, Expedition). Reuse them; to refresh
prices put their decoded queries in a list file and run `trade.py search` (it searches the current league).
