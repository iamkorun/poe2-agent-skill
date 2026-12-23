# Expedition farming (PoE2 1.0)

Researched on 2026-12-22. Sources: ConquestCapped's Expedition farming page (updated 13 Dec 2026) and its farming tier list, which ranks Grand Expedition at the top of S tier. Prices are from poe.ninja on 2026-12-22.

## Prices that matter
| Item | Price | Note |
|---|---|---|
| Perfect Flux | 17.8 div (high volume) | Expedition currency, area level 75+. It drops from Verisium Remnant rewards, or is made by Runesmithing an 8-slot Remnant: Wisdom + Opulent + Oath + Life + Power + Time + Celestial + Lightning runes |
| Expedition Logbook | 0.11 div | The fuel for Grand Expeditions |
| Other fluxes | 0.06-0.13 div | Not worth chasing |

## 1. Grand Expedition chest run (recommended for this build)
- **What it is:** Logbooks reveal Grand Expedition regions on the ocean tiles. You blast the yellow currency chests and skip almost every Remnant fight.
- **Reported result:** Fubgun estimated 20+ raw Divine Orbs from 3-4 hours on day two of 1.0. This is his estimate, not a tracked session. Players report about 1 Divine per 10 yellow currency chests.
- **Waystone:**
  - Tier 15 or Tier 16 with an Orb of Alchemy. Add Exalted Orbs for more **item rarity**, which raises what the currency chests drop.
  - Greater and Perfect orbs do not drop in low tiers.
  - Early on, stop at 4-5 mods. Revives equal the mod count, and a death late in the chain loses the whole region.
- **Tablets:** none in ConquestCapped's setup.
  - Pack size and monster rarity only add monster loot, which a chest run skips.
  - Item rarity also raises chest loot. Tablets with 8-12% "increased Rarity of Items found in Map" cost 1-2 ex for 10 uses (sellers (seller), (seller), (seller) on 2026-12-22), so adding one is nearly free.
  - Their juiced-chain setup does use tablets in Grand Expeditions, but whether a tablet slot is offered for a Grand is unconfirmed. Check the map device.
- **In the map:**
  - Blast every yellow currency chest.
  - Fight only the one or two Remnants per map whose reward is worth about 1 div or more.
  - Skip anything offering a few Chaos or Exalted Orbs, and never chain Remnants.
- **Expedition atlas tree:**
  - Steady Development: the extra Remnant.
  - Strategic Advantage: Impact (Runic Monsters spawn with 20% more life missing).
  - Double or Nothing: Nothing.
  - Cultivate the Sea: Water or Mountain, so your core-tree biome nodes apply on the ocean.
  - Also Expanding Territory (Expeditions), Sown Seeds and the Logbook Chance nodes.
- **Core atlas tree:**
  - No finished tree is needed.
  - Take generic item rarity nodes such as Matriarch's Power (12% increased Rarity of Items found) and the biome nodes.
  - Wisp, Strongbox, Essence and Rogue Exile nodes do nothing in a Grand Expedition.
- **Master:** Doryani's Stitch the Flesh gives one extra revive. In 1.0 Jado lost his Remnant reroll, so no master is built around Expedition.
- **Unlock:** finish Act 6, talk to the Expedition NPC in the Ziggurat Refuge, and travel to the revealed ruins. Five boss kills give all the Expedition atlas points.

### Waystone search (chest runs)
- **Stash regex for the Thai client** (spaces between quoted groups mean AND):
  - Tier 15-16 and none of the three dangerous mods: `"ระดับ 1[56]" "!ชีวิตและโล่|ฟื้นฟูคูลดาวน์|ของผู้เล่น"`
  - Item Rarity 30%+: `"ไอเทม: \+([3-9]\d|1\d\d)%"`. Verified: the Thai header is "ระดับความหายากของไอเทม: +NN%".
- **English client:** `"tier 1[56]" "!of life and|cooldown rec|maximum player" "item rarity: \+([3-9]\d|1\d\d)%"`
- **Trade, 2026-12-22** (rare, Item Rarity 25+, Revives 1+, none of the three dangerous mods):
  - T15 costs 1-2 ex. (seller) sells one with 54% Item Rarity for 1 ex: https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3WPzQrCMBCEX0X2pCDStOmPPofgQUqJdYWF2pZkFUvJu7u1KhVsTpuZ-TaZHhwbvjnY9dC0TE0NO3BY3qw5VQh-Ddy1KNrBdI6bGhfLPaFdqHgF6xcr6LH_pOqGRb5QxWhHg84i46OtqCTeDEChVaaCNNwGiez_m4iiNNFZlgbpXGKrVZRkodbgc59Pnhy_Ukzuk9EaS9z9dBVJanopejXtDDY4RPY1kkBh_I5bvNMd3ddQfjhPsiAf81QBAAA
  - T16 costs about 5 chaos: https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3WP3QqCQBCFX0XmqiDC1U2t5wi6CJGtJhgwld1REtl3b-wPg9yr2XPON7tnAMeGWwe7AeqGqa5gBw7PrTWnEsGvgPsGRTuY3nFdYbDYE9pAJUtYPVlBj8MnVdUs8pVKRvsy6CIy3puSzsTrESi0ylSYRtswkf1_E3GcJjrL0jCdS2y1ipMs0hp87vPJk6-vFJP7ZLTGEvc_XUWSml6K3kwzg40OkX2OJFC0ecctdtSh-xrKj-cBXZupiVQBAAA

### Expedition atlas order for chest runs
Expedition points come from Expedition boss kills; five kills give them all.

| Order | Notable | Pick | Why |
|---|---|---|---|
| 1 | Sown Seeds | take | Logbooks +50% per runic modifier; Logbooks are the bottleneck |
| 1 | Logbook Chance (small nodes) | take on the way | 5-10% more Logbooks each |
| 2 | Expanding Territory | Expeditions | +25% Expedition encounters in normal maps, so more Logbooks |
| 3 | Steady Development | Verisium Remnant | One more Remnant per Grand, so more chances at a 1 div+ reward |
| 4 | Strategic Advantage | Impact | Runic Monsters spawn with 20% more life missing, so explosions kill them faster |
| 5 | Face the Past | take | Styrn always drops a Logbook and can drop every Crest |
| 6 | Feeling Lucky? | take | Farrow sells Liquid Verisium to reroll bad Remnants |
| 7 | The Quest Continues | take | Grands get up to 3 region modifiers and +1 area level |
| 8 | Cultivate the Sea | Water or Mountain, whichever biome your core tree buffs | Lets your core-tree biome nodes work on ocean tiles |
| 9 | Double or Nothing | Nothing | No inherited runic modifiers; safer, and chest runs don't chain |
| 10 | Calculated Investment | Power | Quantity only pays on long chains |
| later | Gaining Traction | skip for chest runs | Only pays when chaining Remnants |
| last | Buried Ambition | optional | Verisium Sentries; easy to ignore |

Core tree: generic item rarity nodes (Matriarch's Power, 12% increased Rarity of Items found) and the biome nodes. Skip wisp, Strongbox, Essence and Rogue Exile nodes, which do nothing in a Grand. Master: Doryani (Stitch the Flesh, +1 revive).

### How to run it (ConquestCapped "Logbooks and Grand Expeditions", 12 Dec 2026)
1. **Get Logbooks.** They drop from Runic Monsters and chests in normal Expeditions, and Styrn always drops one. They never drop inside a Grand, or you can buy them (0.11 div). The first ones are quest Logbooks that lead to the Expedition bosses.
2. **Open a region.** Keep a Logbook in your inventory and go to the Uncharted Waters: the boat icons along the ocean south-east of the Atlas start, beginning at the Ruins of Kingsmarch. You need a completed map next to that edge.
3. **Read the Rumours** (hover the icon, up to 3 hints). Thai text and the rumour-to-zone mapping come from poe2db game data; zone contents come from ConquestCapped.

   | Rumour (Thai client) | English | Zone (Thai) | Inside |
   |---|---|---|---|
   | หน้าผามากมาย... | Endless cliffs... | Craggy Peninsula (แหลมชะง่อน) | More item rarity, extra Rogue Exiles |
   | ซัลไฟต์! | Sulphite! | Scorched Cay (เกาะปริ่มน้ำร้อนระอุ) | More item rarity, hidden sulphite boss |
   | มีอะไรทะแม่งๆ... | Somethin' fishy... | Barren Atoll (เกาะวงแหวนแห้งแล้ง) | Extra Strongboxes |
   | ซากปรักหักพังปริศนา... | Unknown ruins... | Exhumed Ruins (ซากที่ถูกขุดค้น) | 3 leylines; a Precursor Tower reveals a free region |
   | ...ดวงดาราร่วงหล่น... | Fallen stars... | Moor of Fallen Skies (ทุ่งโล่งนภาร่วง) | Buffed Remnants, including a 10-rune one |
   | ช่างเมตตานัก | A good fellow... | Moment of Zen (ช่วงเวลาสงบเงียบ) | Nameless Seer gives a random unique |
   | เปล่าเปลี่ยวและเลวร้าย... | Bleak and awful... | Bleached Shoals | Clam chests with Pearlescent Amulets |

   Precursor Beacon (Thai: สัญญาณไฟกลุ่มชนก่อนกาล; Precursor Tower is หอคอยกลุ่มชนก่อนกาล). poe2db: "Completing a Precursor Tower requires you to activate the Precursor Beacon at the end of the Map, after defeating the Map Boss." Completion reveals a large area around the tower and gives 1 Tablet. The beacon has no Expedition buff of its own. Its Expedition value is the tower in Exhumed Ruins, which reveals a free region.

   ConquestCapped pairs "Bleak and awful" with Barren Atoll and "Somethin' fishy" with Bleached Shoals. poe2db game data has them the other way round, and the table follows poe2db.
4. **Click to reveal.** The Logbook is used up. The region has at least one Grand Expedition, ocean maps (each always has an Expedition, so more Logbooks), and sometimes a boss island or a unique map.
5. **Run the Grand** with a T15+ waystone (T6 minimum; Remnant count peaks at T15). Revives equal the waystone's mod count.
6. **Scout first:** open the minimap and look at the whole area. Click every Remnant and pick its reward before placing anything.

   | Icon | What it is |
   |---|---|
   | Rune pillar | Remnant |
   | Currency / unique / map / gear icon | Buried chest of that type |
   | Gold icon | Rare reward chest |
   | X | Zone mechanic (leyline, hidden boss, totem, wall) |
   | Underground marker | Side cave |
   | Red flag | Runic Monster |

7. **Place the 15 explosives** over the currency chests, gold chests, caves and the one or two Remnants worth 1 div+. Oil derricks widen every later blast. Sulphite stalagmites and Arohongui totems raise the loot of later monsters.
8. **Detonate.** A checkpoint takes you back to the Detonator. Kill everything unearthed; the map completes when they are all dead. If nothing is worth it, blow one explosive near the start and leave.
9. **Run the region's ocean maps** for more Logbooks, then open the next region.
10. **Sagas** (Omen-like scrolls): Olroth's Saga for Triskelion farming, Medved's if he pays. Usually sell Vorana's and Uhtred's.

**Region modifiers to look for:** "All Remnants have at least 5-8 rune slots" (best), "A Remnant has at least 7-9 slots", Remnants rolled twice, additional Remnants, and more or bigger explosives.

**Conflict to check:** this page (12 Dec) says map and tablet rarity/quantity only affect unearthed monsters, not chests or Remnant rewards. The farming page (13 Dec, newer) says item rarity does raise currency chest drops.

## 2. Logbook farm (fuel for #1)
- **Tablets:** 2-4 Expedition Tablets in normal maps. Each tablet has 10 uses.

  | Tablets in one map | Effect |
  |---|---|
  | 1 | Adds a Kalguuran Expedition |
  | 2 | Adds a Verisium Remnant and +35% density |
  | 3 | Adds another Expedition |
  | 4 | Adds another Remnant and +35% density |

- **Tablet mods:** increased Logbooks from Runic Monsters, more Runic Monster markers, more rare Expedition monsters. The unique tablet Forgotten By Time duplicates Runic Monsters.
- **Atlas:** the Logbook Chance nodes, Sown Seeds (Logbooks +50% per runic modifier), Face the Past (Styrn always drops a Logbook) and Expanding Territory (Expeditions).
- **In the map:** put an explosive on every red flag. Runic Monsters drop the Logbooks.
- Logbooks sell for only 0.11 div, so running them yourself is worth more than selling.

## 3. Juiced chains (finished builds only)
- Tablets and waystones with monster effectiveness plus monster rarity, or rarity plus extra map mods.
- Atlas: Double on Double or Nothing, Quantity on Calculated Investment, and Gaining Traction (+50% monster rarity per Remnant completed).
- Chain inherited Opulent and Power runes early and finish on a 7-9 slot Remnant. This is where Perfect Flux comes in (8-slot recipe).
- The monsters become very strong.

## Fit with the IS/ES Oil Ignite build
- The build is single-element fire. Remnant mods that give monsters fire, ignite or ailment immunity shut it off, so hover every Remnant and skip those.
- That makes the chest run (#1) the best match: it avoids most Remnant fights.
- Take every Boon a Remnant offers that the character does not have yet.

Sources: [ConquestCapped Expedition farming 1.0](https://conquestcapped.com/guides/path-of-exile-2/expedition-farming-atlas/), [ConquestCapped farming tier list 1.0](https://conquestcapped.com/guides/path-of-exile-2/farming-tier-list/), [poe2ref Perfect Flux](https://poe2ref.com/currency/perfect-flux), [Game8 Perfect Flux](https://game8.co/games/Path-of-Exile-2/archives/603240)
