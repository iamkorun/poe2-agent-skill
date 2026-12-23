# Sources: links, endpoints and how to reach each one

League: auto-detected by the scripts (`python -I scripts/doctor.py --league` prints it and its URL forms). For
PoE2 1.0 (from 2026-12-11) it was **Conquerors of Wraeclast**: `Conquerors%20of%20Wraeclast` (GGG),
`conquerorsofwraeclast` (poe.ninja economy/profile), `conquerors-of-wraeclast` (poe.ninja builds pages).
Below, `<L>` = the GGG form, `<econ>` and `<builds>` = the poe.ninja forms.

Access legend: **curl** = plain HTTP works (Python urllib or curl, browser User-Agent). **PW** = open in the
Playwright browser and fetch from inside the page. **blocked** = WebFetch returns 403 or a challenge.

## Prices and market

| What | Where | Access |
|---|---|---|
| Exchange-type prices (currency, omens, runes, ...) | `https://poe.ninja/poe2/api/economy/exchange/current/overview?league=<L>&type=<T>` | curl (`scripts/ninja.py`) |
| Unique prices | `https://poe.ninja/poe2/api/economy/stash/current/item/overview?league=<L>&type=<UniqueX>` | curl (`scripts/ninja.py`) |
| Price history of one item | `.../stash/current/item/history`, `.../exchange/current/details` | curl |
| Official trade search/fetch | `https://www.pathofexile.com/api/trade2/search/poe2/<L>`, `/api/trade2/fetch/<ids>?query=<id>&realm=poe2` | curl (`scripts/trade.py`) |
| Official trade, Thai text | same paths on `https://th.pathofexile.com` | curl (`--lang th`) |
| Trade static data (stat ids, base types, currency ids, filters) | `/api/trade2/data/stats`, `/items`, `/static`, `/filters` on www or th | curl (`trade.py data`) |
| Trade website UI | `https://www.pathofexile.com/trade2/search/poe2/<L>/<id>` | needs a login since 1.0; Cloudflare. Give links to the player, do not browse it |
| Currency Exchange hourly dumps (VWAP, no quota) | `https://web.poecdn.com/api/currency-exchange/poe2/<unix hour>` | curl. Newest hour lags ~1 h; the next returns 404 |
| League list | GGG `https://www.pathofexile.com/api/trade2/data/leagues`; poe.ninja `https://poe.ninja/poe2/api/data/index-state` | curl |

poe.ninja exchange types that returned data (checked 2026-12-23; a new league can add types): Currency, Abyss, Ritual, Essences, Verisium,
Runes, SoulCores, Idols, LineageSupportGems, UncutGems, Expedition, Delirium, Fragments, Breach.
Empty: Omens, Distillates, Emotions (omens are under Ritual). Unique types: UniqueWeapons, UniqueArmours,
UniqueAccessories, UniqueJewels, UniqueFlasks, UniqueCharms, UniqueTablets. Values are in divines;
`core.rates` gives exalted and chaos per divine.

## Builds and characters

| What | Where | Access |
|---|---|---|
| Builds overview page | `https://poe.ninja/poe2/builds/<builds>` (filters: `?class=Gemling+Legionnaire&skills=Oil+Grenade`) | PW |
| Build search API | `https://poe.ninja/api/protected/poe2/builds/<hash>/search?overview=<builds>&class=...&skills=...` | PW only (Cloudflare 403 to curl) |
| One character (items, PoB export) | `https://poe.ninja/api/protected/characters/poe2/builds/<hash>/character?account=<acc>&name=<char>&overview=<builds>&timeMachine=` | PW only |
| Character snapshot by profile | `https://poe.ninja/api/protected/characters/poe2/profile/characters/<acc>/<econ>/<char>/model/<n>` (highest n = newest) | PW only |
| Character page | `https://poe.ninja/poe2/builds/<builds>/character/<acc>/<char>` | PW |
| Path of Building (installed) | found by `doctor.py` (`%APPDATA%`, Program Files, any drive root), or `POB_INSTALL` | local, `scripts/pob/pobcalc.py` |
| PoB PoE2 source | `https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2` (`src/HeadlessWrapper.lua`) | curl (raw.githubusercontent.com) |
| Passive tree data | `<PoB>\TreeData\<x_y>\tree.lua`, newest folder = current tree (node ids, names, stats, connections) | local |
| RePoE (game data JSON) | `https://repoe-fork.github.io/poe2/` (skills.min.json, skill_gems.min.json, characters.min.json, keywords.min.json) | curl |

`<hash>` changes per page load: open the page in Playwright, then read it from `browser_network_requests`.

## Game data, names, mods

| What | Where | Access |
|---|---|---|
| poe2db English | `https://poe2db.tw/us/<Name_With_Underscores>` | curl works (2026-12-23); PW also fine |
| poe2db Thai | `https://poe2db.tw/th/<Name>`; Thai name in `.itemHeader .itemName .lc`, page `<title>` | curl / PW |
| Mod pools per item class | `new ModsView({...})` JSON in the HTML of class pages (`/us/Staves`, `/th/Staves`, `/th/Abyss_Tablet`) | curl / PW |
| poe2wiki | `https://www.poe2wiki.net/wiki/<Page>` | blocked (Anubis) for WebFetch; PW works |

## Guides and strategy

| What | Where | Access |
|---|---|---|
| Redviles Strats sheet (profit/map, tablets) | pubhtml `https://docs.google.com/spreadsheets/d/e/2PACX-1vSyu1v9Q_YJn6Jg0fpsD0iH1oqu2RjxHT5GEZK4hC_ERnvCLO4eAIAz3Eq6Cai63AuEokPwwxpK3QLj/pubhtml`; CSV per tab: `.../pub?gid=<gid>&single=true&output=csv` (PoE2 1.0 = 490903713, 0.5.5 = 356088763) | curl (CSV) |
| ConquestCapped guides and tier list | `https://conquestcapped.com/...` | blocked; PW, read `document.body.innerText`, click tabs by exact leaf text |
| dving.net | | blocked; PW |
| GGG patch notes / forum | `https://www.pathofexile.com/forum/view-forum/2212` (PoE2 patch notes) | PW if blocked |

## Local notes (read before going online)

- `notes/poe2-<version>/` in this skill: dated farming and mapping notes with trade links and regexes.
- `local/profile.md`: this player's paths (personal notes, PoB builds, Playwright workspace) and memory folder.

## Playwright tips

- Wait 6-8 s after opening a Cloudflare-protected page. Never click a "Verify you are human" checkbox for
  the player; switch to plain HTTP or ask.
- `fetch()` from inside the page with `credentials: 'omit'` for GGG APIs.
- To save JSON without loading it into context: `browser_evaluate` with `filename` (and `format: "json"`). Playwright
  can only write inside its workspace folder (e.g. `<workspace>/.playwright-mcp/`).
