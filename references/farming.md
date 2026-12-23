# Farming, mapping, atlas

Keep farming answers as notes so repeat questions are fast. **Read the notes first and refresh only the prices.**
Write each new answer into the notes: append a section with the fetch date, and add a row to the folder's README.

## Layout

- `notes/poe2-<version>/` holds one folder per game version. The folder for 1.0 (league Conquerors of Wraeclast,
  from 2026-12-11) is `notes/poe2-1.0/`.
- When a new version or league starts, make a new folder. Old notes stay as history: mechanics often survive a
  patch, but prices and best strategies do not. Re-check before reusing them.
- Personal notes (about one character, or private plans) go where `local/profile.md` says, not here.

## `notes/poe2-1.0/`

| File | Use it for |
|---|---|
| `README.md` | Index. Add a row for every new file |
| `abyss-depths-1.0.md` | The Abyssal Depths rush: tablet stat table (Depths + abyss mods, per-pit scaling), waystone regexes, trade links |
| `expedition-1.0.md` | Grand Expedition chest runs (atlas order, Thai rumour names), Logbook farm, juiced chains, Perfect Flux, Precursor Beacon |
| `ritual-1.0.md` | Ritual reroll tablets: mods with Thai text and stat ids, 5 trade links with prices (2026-12-23) |
| `farming-tier-list-1.0.md` | ConquestCapped's 1.0 tier list with prices of key drops |

Account names of sellers are replaced with `(seller)` in shared notes. Fetch fresh listings to get current sellers.

## Refresh recipes

- **Drop prices**: `ninja.py ex Ritual`, `ex Abyss`, `ex Expedition`, `ex Delirium`, `ex Breach`, `ex Fragments`, or
  `ninja.py find "<name>"`.
- **Tablet and waystone prices**: decode the saved links (`trade.py decode`), put the queries in a list file, then run
  `trade.py search list.json --n 5`. Each link costs 2 calls. The league in the saved link is ignored: the scripts
  use the current league.
- **ConquestCapped**: use Playwright and read `document.body.innerText`. Strategy tabs need a click on the leaf element
  whose text equals the tab name.

## Facts from 1.0 (re-check after patches)

- Normal tablets have up to 10 uses; Unforeseen Consequences has 1. Filter uses with the per-type implicit (`trade.md`).
- Omen of Light drops from rares in Abyssal Depths. Its chance scales with Item Quantity, not Rarity.
- No tablet re-runs a map in 1.0.
- Freedom of Faith (unique Ritual Tablet) doubles the reroll count, but favours cost 11-15% more Tribute.
- Waystone header numbers (IIR, Monster Rarity, Effectiveness, Pack Size, Drop Chance, Revives) are what the `map_*`
  trade filters and the stash regexes in `thai.md` work on.
