# Thai and English: names, mod text, stash regex

For players on the **Thai client**: answer in Thai and give each game term in its **in-game Thai form with the
English name beside it**, e.g. "แผ่นหินพิธีกรรม (Ritual Tablet)". The www trade site searches English names; the th
trade site, the stash and in-game search use the Thai text. For English players, give the English names, and add the
Thai only if asked.

## Never translate game terms yourself

Self-made translations don't match the client, so the player can't search them. Get the exact strings from:

1. **Trade data, both languages, paired by id** (fastest, exact client text):
   - `python -I scripts/trade.py data stats "<English or Thai text>"` prints `id | English | Thai` for every mod.
   - `trade.py data items "<base or unique>"` gives base types and uniques. Items pair by position. One group
     (gems) differs in length between EN and TH, so its rows carry a warning: check those on poe2db.
   - `trade.py data static "<currency/omen/rune>"` covers currency, omens, runes, fragments, and pairs by id.
   - Data is cached 3 days in `%LOCALAPPDATA%\poe2-agent-skill`. Use `--refresh` after a patch.
2. **The th trade API** returns Thai property names and mod text on real listings: `trade.py search q.json --lang th`
   (the `type` must be the Thai base name, e.g. `ศิลานำทาง (ระดับ 16)`).
3. **poe2db**: `https://poe2db.tw/th/<Name_With_Underscores>` (Thai) and `/us/<Name>` (English).
   - The Thai name is in `.itemHeader .itemName .lc`, or in the page `<title>`.
   - Gem names are wrapped `<size:NN>{...}`. Strip it.
   - For mod text, pair the `new ModsView({...})` JSON of `/us/<Class>` and `/th/<Class>` by array index
     within each category, and check that `ModFamilyList` matches.
   - Generic class pages (`Boots`) have no ModsView. Use `Boots_str_dex`, `Gloves_str` and so on.
   - Tablet mod texts are only in the raw HTML JSON of `/th/Abyss_Tablet`, `/th/Ritual_Tablet` and similar,
     not in innerText.
   - Expedition island rumours appear on area pages after "ข่าวลือจากเกาะ:".
   - Atlas passive names stay English on poe2db th.

What stays English in the Thai client: unique names, base types of gear, most support gems, Vaal Orb,
Orb of Annulment, Gemcutter's Prism, Artificer's Orb, Divine Orb. Thai names exist for active skill gems,
runes, soul cores, omens, alloys, waystones and tablets.

Known bad poe2db Thai: "increased Spirit Reservation Efficiency" shows as "ลดประสิทธิภาพการสำรองพลังวิญญาณ"
(reads as "reduced"). Flag such cases to the player.

## Verified pairs (2026-12-22/23)

| English | Thai (client) | Source |
|---|---|---|
| Waystone (Tier 16) | ศิลานำทาง (ระดับ 16) | trade items |
| Ritual Tablet | แผ่นหินพิธีกรรม | trade items |
| Abyssal Depths | เบื้องลึกอะบิส | trade stats |
| Omen of Light | ลางบอกเหตุแสง | trade static |
| Omen of Abyssal Echoes | ลางบอกเหตุเสียงสะท้อนอะบิส | trade static |
| Expedition Logbook | สมุดปูมเดินทางกองสำรวจ | trade static |
| Precursor Beacon (Expedition) | สัญญาณไฟกลุ่มชนก่อนกาล | poe2db th |
| Rerolling Favours ... costs #% increased Tribute | การสุ่มของสนองบรรณาการที่ แท่นพิธีกรรม ในแผนที่มี ค่าบรรณาการ เพิ่มขึ้น #% | trade stats |

## Waystone header labels (th trade API)

| Thai label | English | Format |
|---|---|---|
| ระดับความหายากของไอเทม | Item Rarity | `+30%` |
| ขนาดกองมอนสเตอร์ | Pack Size | `+15%` |
| ระดับความหายากของมอนสเตอร์ | Monster Rarity | `+18%` |
| ประสิทธิภาพของมอนสเตอร์ | Monster Effectiveness | `+16%` |
| โอกาสดรอปศิลานำทาง | Waystone Drop Chance | `+95%` |
| จำนวนสิทธิ์คืนชีพ | Revives | `0` (no plus) |
| เลเวลมอนสเตอร์ | Monster Level | `78` |

## Stash / in-game search regex (Thai client)

Syntax: space-separated quoted groups are AND. `|` inside a group is OR. `!` negates (`"!a|b"` or `!"a"`).
Regex is case-insensitive. Assume a 250-character limit.

- A number at least N, with no end anchor: 30 gives `([3-9]\d|\d{3})`, 35 gives `(3[5-9]|[4-9]\d|\d{3})`,
  100 gives `\d{3}`. Keep regexes short; the box is small.
- Short tails (enough to be unique on a waystone): `ไอเทม` (Item Rarity), `กของมอนสเตอร์` (Monster Rarity), `ภาพของมอนสเตอร์`
  (Effectiveness), `กองมอนสเตอร์` (Pack Size), `ศิลานำทาง` (Drop Chance), `คืนชีพ` (Revives).
- Item Rarity 30%+: `"ไอเทม: \+[3-9]\d"`. With Monster Rarity 30%+: `"ไอเทม: \+[3-9]\d" "กของมอนสเตอร์: \+[3-9]\d"`.
- Tier 15-16: `"ระดับ 1[56]"`.
- No dangerous waystone mods: `"!ชีวิตและโล่|ฟื้นฟูคูลดาวน์|ของผู้เล่น"`. Add `|ถูกสาปด้วย|ยากในการติด` to also drop
  player curses and the ailment threshold.
- Abyss tablets for the Depths rush (6+ uses):
  `"เบื้องลึกอะบิส ?เพิ่มขึ้น ?(1[6-9]|20)%" "ความหายากของ ?มอนสเตอร์|แรร์ ?เพิ่มขึ้น" "การใช้งานอีก ?([6-9]|10) ครั้ง"` (untested in game).
- If a combined regex matches nothing, usually no single item meets every group at once. Loosen one group.
- More regexes: `notes/poe2-1.0/abyss-depths-1.0.md`, `notes/poe2-1.0/expedition-1.0.md`.

## Writing style for Thai answers

Keep sentences short. Numbers and units stay exact. Write prices as `3c`, `220c`,
`5 div`, `1 ex`. Seller format: `acc#1234 (ชื่อตัวละคร)`.
