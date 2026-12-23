# poe2-agent-skill: Path of Exile 2 skill for Claude Code (ไทย / English)

ผู้ช่วย PoE2 สำหรับ Claude Code ใช้ได้ทั้งภาษาไทยและอังกฤษ ทำได้ทั้งเช็คราคา หาลิงก์ trade วิเคราะห์บิ้วด้วย
Path of Building จริง หาชื่อไอเทมและม็อดภาษาไทยให้ตรงกับในเกม และเก็บโน้ตการฟาร์ม
สกิลตรวจลีคปัจจุบันเอง เมื่อเปิดลีคใหม่ก็ใช้ต่อได้ทันที

A Path of Exile 2 assistant skill for Claude Code, for Thai and English players. It checks live prices, builds
trade links, runs real Path of Building calculations, gives exact Thai/English game names and keeps farming notes.
It detects the current league by itself, so it keeps working when a new league starts.

## ทำอะไรได้ / Features

| | |
|---|---|
| ราคา / Prices | poe.ninja: currency, omens, runes, uniques in div / ex / chaos (`scripts/ninja.py`) |
| Trade | Builds trade links locally with no API quota (byte-identical to GGG's own ids). Instant-buyout-only searches print seller account and character. Built-in quota guard: 13 s between searches, max 20 calls per 10 min, 10 while the game or Overwolf runs (`scripts/trade.py`) |
| ไทย ↔ English | Stat ids, base types and currency names paired by id from GGG's English and Thai trade data. Searching the www or th site swaps the base type to that site's language automatically |
| Builds | Decodes and encodes PoB codes, runs headless Path of Building (same numbers as poe.ninja), dumps poe.ninja characters, and ranks passive chains to see which points are worth the least |
| Notes | Dated farming notes per game version (`notes/poe2-1.0/`): Abyssal Depths, Expedition, Ritual rerolls, Redviles' strategies, tier list |
| New league | `doctor.py` checks everything; `trade.py verify` finds stat ids that changed; checklist in `references/new-league.md` |

## ติดตั้ง / Install

Requirements: [Claude Code](https://claude.com/claude-code), Python 3.9+, [bun](https://bun.sh) or Node.js.
Optional: Path of Building Community (PoE2) on Windows for headless calculations, and the Playwright MCP plugin
for fetching poe.ninja characters.

```bash
git clone https://github.com/iamkorun/poe2-agent-skill.git ~/.claude/skills/poe2-agent-skill
python -I ~/.claude/skills/poe2-agent-skill/scripts/doctor.py
```

ตั้งค่าส่วนตัว (ไม่บังคับ) / Personal setup (optional):

```bash
cp -r ~/.claude/skills/poe2-agent-skill/local.example ~/.claude/skills/poe2-agent-skill/local
# edit local/profile.md (your character, reply language, paths) and local/config.json
```

`local/` is git-ignored, so your character name and paths never leave your PC.

Update: `git -C ~/.claude/skills/poe2-agent-skill pull`

## ใช้งาน / Usage

Ask Claude Code in Thai or English, and the skill loads by itself (or type `/poe2-agent-skill`):

- "ขอลิงก์ trade แผ่นหินพิธีกรรม สาย reroll" / "trade link for Ritual tablets with reroll mods"
- "Omen of Light ราคาเท่าไหร่ตอนนี้" / "price of Omen of Light"
- "regex หา waystone ไอเทมหายาก 30+ ภาษาไทย"
- "วิเคราะห์บิ้วนี้ให้หน่อย <PoB code>" / "what should I upgrade first?"
- "ลีคใหม่มาแล้ว เช็คให้หน่อย" / "new league started, update the skill"

The scripts also work by themselves:

```bash
S=~/.claude/skills/poe2-agent-skill/scripts
python -I $S/ninja.py ex Ritual "omen" --th
python -I $S/trade.py data stats "reroll"
python -I $S/trade.py link my-query.json --lang th
python -I $S/pob/pobcalc.py build.xml --main "Oil Grenade" --runs 3
```

## Fair use

- Instant-buyout listings only, and slow on purpose: the skill never automates buying or whispers, and it stops
  before GGG's rate limits. Two trade jobs at once from one IP will still share one quota.
- poe.ninja and poe2db are community sites; requests are cached (15 min for prices, 3 days for trade data).
- Not affiliated with or endorsed by Grinding Gear Games.

## Credits / License

- Code and notes: MIT (see `LICENSE`).
- `scripts/pob/HeadlessWrapper.lua` comes from [Path of Building Community (PoE2)](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2),
  MIT, license in `third_party/PathOfBuilding-LICENSE.md`.
- Data: [poe.ninja](https://poe.ninja), [poe2db](https://poe2db.tw), the official trade API. Strategy summaries credit
  [Redviles' strategy sheet](https://docs.google.com/spreadsheets/d/e/2PACX-1vSyu1v9Q_YJn6Jg0fpsD0iH1oqu2RjxHT5GEZK4hC_ERnvCLO4eAIAz3Eq6Cai63AuEokPwwxpK3QLj/pubhtml)
  and [ConquestCapped](https://conquestcapped.com).
