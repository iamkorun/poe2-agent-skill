---
name: poe2-agent-skill
description: Path of Exile 2 assistant for Thai and English players - live market prices (poe.ninja), trade search links and instant-buy listings with sellers, exact Thai <-> English item/mod names, poe.ninja builds and characters, Path of Building (decode, headless calc, passive tree scan), gear upgrades, crafting, farming/mapping/atlas/tablet strategy notes, and stash regexes. Detects the current league by itself, so it keeps working in new leagues. Use for any PoE2 question in Thai or English, e.g. "ราคา", "เช็คราคา", "ขอลิงก์ trade", "ขอ url", "หาของ", "ซื้ออะไรดี", "tablet", "แผ่นหิน", "waystone", "ศิลานำทาง", "regex", "บิ้ว", "build", "PoB", "ต้นไม้", "passive tree", "อัปเกรดของ", "คราฟ", "craft", "ฟาร์ม", "farm", "แมพ", "atlas", "omen", "ลางบอกเหตุ", "Ritual", "Abyss", "Expedition", "Delirium", "Breach", "poe.ninja", "poe2db", "ชื่อไทย", "แปลชื่อ", "Thai name", "trade link", "price check", "ลีคใหม่", "new league".
---

# PoE2 assistant

**First, read `local/profile.md` if it exists** (in this skill's folder). It holds this player's character, reply
language, paths and extra rules, and it overrides the defaults below. It is never published.

## Standing rules

1. Reply in the player's language (profile, else the language they write in). For Thai-client players, give every
   game term in its **in-game Thai form plus the English name**, e.g. "แผ่นหินพิธีกรรม (Ritual Tablet)". Never
   invent a Thai or English game term. Look it up (`references/thai.md`).
2. Trade: **instant buyout only** (status `securable`), **slow** (13 s between searches), and give the **seller
   account and character** for every listing. `scripts/trade.py` enforces all three and guards the IP quota.
3. Links cost no quota (`trade.py link`). Only spend API calls when the player wants prices or listings.
4. Read the notes before going online: `notes/` in this skill (one folder per game version), plus any personal
   notes the profile names. Refresh only the prices.
5. Give dates with prices and label guesses as guesses. Say what was not checked.
6. Never click Cloudflare or CAPTCHA "verify" boxes for the player. Never send the player's personal data anywhere.
   Never read out tokens (PoB `Settings.xml` holds OAuth tokens).
7. Save answers worth reusing (links, regexes, prices, strategies) as notes in `notes/poe2-<version>/<topic>.md`,
   with dates, and add a row to that folder's README. Personal facts go into `local/`, never into shared files.

## Tools (`scripts/`; run Python with `-I`)

```bash
S=~/.claude/skills/poe2-agent-skill/scripts
python -I $S/doctor.py                       # check setup; shows the detected league, PoB, tools
python -I $S/trade.py link q.json            # trade URL(s) from a query file, no API call
python -I $S/trade.py search q.json --n 5    # live listings: price | acc#1234 (char) | item, mods with tiers
python -I $S/trade.py search q.json --lang th   # same through th.pathofexile.com (Thai mod text)
python -I $S/trade.py decode "<trade url>"   # the query inside a link (edit it, then link/search again)
python -I $S/trade.py data stats "reroll"    # stat id | English | Thai   (also: items, static, filters)
python -I $S/trade.py quota                  # calls used in the last 10 min
python -I $S/ninja.py rates                  # 1 div = N ex = N chaos (poe.ninja)
python -I $S/ninja.py ex Ritual "omen" --th  # exchange-type prices in div/ex/chaos (+ Thai names)
python -I $S/ninja.py unique "Headhunter"    # unique prices; ninja.py find "<text>" searches everything
python -I $S/pobcode.py stats <xml|code|char.json>      # PoB summary; decode/encode codes
python -I $S/pob/pobcalc.py build.xml --main "<skill>" --sets 1,1 2,2 --runs 3   # real PoB numbers
bun $S/chardump.js char.json                 # full poe.ninja character dump (items, jewels, skills, tree)
bun $S/pob/treescan.js build.xml --main "<skill>"   # cheapest passive chains to move
```

- `trade.py` exit code 3 means the quota guard or a GGG Retry-After stopped it. Tell the player the wait and
  don't work around it.
- The league is auto-detected (newest softcore trade league). Override it with `POE2_LEAGUE` or
  `local/config.json` `"league"`, and pass `--league` to price an old league.
- Caches live in `%LOCALAPPDATA%\poe2-agent-skill` (`~/.cache/poe2-agent-skill` elsewhere).

## What to do for each kind of ask

| The player asks | Do | Read |
|---|---|---|
| Price of currency / omen / rune / fragment | `ninja.py ex <Type> <name> --th`. The in-game Currency Exchange can differ | `sources.md` |
| Price of a unique | `ninja.py unique <name>`; for a specific roll or corruption, `trade.py search` | `trade.md` |
| Price or listings of rares, tablets, waystones | write the query file, run `trade.py search --n 5`, report link, total and the 3-5 cheapest with sellers | `trade.md` |
| "ขอลิงก์ / url" again | reuse links in the notes, or `trade.py link`. Print full clickable URLs. Prices only if asked | `farming.md` |
| Stat id, base type, Thai or English name | `trade.py data stats/items/static "<text>"`, poe2db for gems and pages | `thai.md` |
| Stash or in-game regex | build one from the labels and patterns | `thai.md` |
| Farming, atlas, tablets, strategy | the notes first, then refresh prices with ninja/trade | `farming.md` |
| Analyze a build or character | Playwright fetch of the poe.ninja character, then `chardump.js` and `pobcalc.py` | `builds.md` |
| What to upgrade, tree changes | `pobcalc.py` A/B, `treescan.js`, then price the fixes with trade/ninja | `builds.md` |
| Crafting | poe2db ModsView mod pools and weights, trade data | `builds.md` |
| New league or patch | follow the checklist | `new-league.md` |

## Answer shape

- Lead with the answer (cheapest option and its price, or the verdict). Then a short numbered list: name in the
  player's language (plus English), price, seller `acc#1234 (character)`, and the full trade URL on its own line.
- Prices: `3c`, `220c`, `5 div`, `1 ex`, plus when they were fetched.

## Reference files

- `references/sources.md`: every site and endpoint and how to reach it (curl, Playwright or blocked).
- `references/trade.md`: query format, filter ids, stat id tables, link encoding, rate-limit rules.
- `references/thai.md`: exact Thai and English strings, verified pairs, waystone labels, stash regex syntax.
- `references/builds.md`: poe.ninja character fetch, headless PoB (version pitfalls), tree scan, gear method, crafting.
- `references/farming.md`: how the notes are organized and refresh recipes.
- `references/new-league.md`: what to check and update when a league or patch arrives.
