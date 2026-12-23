const fs = require("fs");
const zlib = require("zlib");
const path = require("path");
// Dump a poe.ninja character JSON: PoB stats, items, jewels (with notables in radius), skill groups,
// ascendancy, keystones, notables and per-weapon-set notables.
// usage: bun chardump.js char.json [name-filter ...]   (file = one character, or an object keyed "acc/char")
// Tree: newest TreeData/<x_y>/tree.lua (see pob/findtree.js).
const [file, ...wanted] = process.argv.slice(2);
let all = JSON.parse(fs.readFileSync(file, "utf8"));
while (typeof all === "string") all = JSON.parse(all);
if (all.pathOfBuildingExport || all.items) all = { [`${all.account}/${all.name}`]: all };
const clean = s => (s || "").replace(/\[([^\]|]*)\|([^\]]*)\]/g, "$2").replace(/[\[\]]/g, "").replace(/\n/g, " ");

const treeFile = require("./pob/findtree.js").findTree();
const t = fs.readFileSync(treeFile, "utf8");
const nodes = new Map();
const nodesStart = t.indexOf("\n\tnodes={");
for (const m of t.slice(nodesStart).matchAll(/\n\t\t\[(\d+)\]=\{([\s\S]*?)\n\t\t\}/g)) {
  const b = m[2];
  const st = (b.match(/\n\t\t\tstats=\{([\s\S]*?)\n\t\t\t\}/) || [])[1];
  nodes.set(+m[1], {
    id: +m[1],
    name: (b.match(/\n\t\t\tname="([^"]*)"/) || [])[1],
    asc: (b.match(/\n\t\t\tascendancyName="([^"]*)"/) || [])[1],
    notable: /\n\t\t\tisNotable=true/.test(b),
    keystone: /\n\t\t\tisKeystone=true/.test(b),
    jewel: /\n\t\t\tisJewelSocket=true/.test(b),
    group: +((b.match(/\n\t\t\tgroup=(\d+)/) || [])[1]),
    orbit: +((b.match(/\n\t\t\torbit=(\d+)/) || [])[1] || 0),
    orbitIndex: +((b.match(/\n\t\t\torbitIndex=(\d+)/) || [])[1] || 0),
    stats: st ? [...st.matchAll(/="((?:[^"\\]|\\.)*)"/g)].map(x => x[1]) : [],
  });
}
const groups = new Map();
const gs = t.indexOf("\n\tgroups={"), ge = nodesStart;
for (const m of t.slice(gs, ge).matchAll(/\n\t\t\[(\d+)\]=\{([\s\S]*?)\n\t\t\}/g)) {
  groups.set(+m[1], { x: +((m[2].match(/\n\t\t\tx=(-?[\d.]+)/) || [])[1]), y: +((m[2].match(/\n\t\t\ty=(-?[\d.]+)/) || [])[1]) });
}
const radii = (t.match(/orbitRadii=\{([\s\S]*?)\}/) || [])[1].match(/-?[\d.]+/g).map(Number);
const spo = (t.match(/skillsPerOrbit=\{([\s\S]*?)\}/) || [])[1].match(/-?[\d.]+/g).map(Number);
const A16 = [0, 30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330];
const A40 = [0, 10, 20, 30, 40, 45, 50, 60, 70, 80, 90, 100, 110, 120, 130, 135, 140, 150, 160, 170, 180, 190, 200, 210, 220, 225, 230, 240, 250, 260, 270, 280, 290, 300, 310, 315, 320, 330, 340, 350];
function pos(n) {
  const g = groups.get(n.group);
  if (!g) return null;
  const r = radii[n.orbit] || 0, cnt = spo[n.orbit] || 1;
  let ang = cnt === 16 ? A16[n.orbitIndex] : cnt === 40 ? A40[n.orbitIndex] : 360 * n.orbitIndex / cnt;
  ang = ang * Math.PI / 180;
  return { x: g.x + r * Math.sin(ang), y: g.y - r * Math.cos(ang) };
}
const RADIUS = { Small: 1000, Medium: 1150, Large: 1300, "Very Large": 1500 };

const keys = wanted.length ? Object.keys(all).filter(k => wanted.some(w => k.includes(w))) : Object.keys(all);
for (const key of keys) {
  const j = all[key];
  if (j.error) { console.log("##", key, "ERROR", j.error); continue; }
  console.log("\n##", j.account, "/", j.name, j.class, "lvl", j.level, "updated", j.updatedUtc);
  const xml = zlib.inflateSync(Buffer.from(j.pathOfBuildingExport.replace(/-/g, "+").replace(/_/g, "/"), "base64")).toString("utf8");
  const stat = k => { const v = (xml.match(new RegExp(`<PlayerStat stat="${k}" value="([^"]*)"`)) || [])[1]; return v === undefined ? "-" : (isNaN(+v) ? v : Math.round(+v)); };
  console.log("POB", ["CombinedDPS", "TotalDPS", "IgniteDPS", "TotalDotDPS", "PoisonDPS", "BleedDPS", "AverageDamage", "Speed", "TotalEHP", "Life", "EnergyShield", "Armour", "Evasion", "PhysicalMaximumHitTaken", "FireMaximumHitTaken", "ChaosMaximumHitTaken", "FireResist", "ColdResist", "LightningResist", "ChaosResist", "Spirit", "SpiritUnreserved"].map(k => k + "=" + stat(k)).join(" "));
  const d = j.defensiveStats || {};
  console.log("NINJA ehp", d.effectiveHealthPool, "life", d.life, "es", d.energyShield, "armour", d.armour, "eva", d.evasionRating, "spirit", d.spirit, "ms", d.movementSpeed);
  const mainGroup = +(xml.match(/mainSocketGroup="(\d+)"/) || [])[1];
  console.log("== ITEMS");
  for (const it of j.items) {
    const dd = it.itemData;
    console.log(`- [${dd.inventoryId}] ${dd.name ? dd.name + " / " : ""}${dd.typeLine} (${dd.frameTypeId}, ilvl ${dd.ilvl}${dd.corrupted ? ", corrupted" : ""})${dd.socketedItems?.length ? " runes: " + dd.socketedItems.map(s => s.typeLine).join(", ") : ""}`);
    for (const k of ["enchantMods", "implicitMods", "fracturedMods", "explicitMods", "desecratedMods", "craftedMods"]) if (dd[k]?.length) console.log("    " + k.replace("Mods", "") + ": " + dd[k].map(clean).join(" ; "));
  }
  console.log("== FLASKS/CHARMS", (j.flasks || []).map(f => { const x = f.itemData || f; return (x.name ? x.name + " " : "") + x.typeLine; }).join(" | "));
  console.log("== JEWELS");
  const sockets = [...xml.matchAll(/<Socket itemId="(\d+)" nodeId="(\d+)"\/>/g)].map(m => +m[2]);
  for (const jw of j.jewels || []) {
    const x = jw.itemData || jw;
    const radiusProp = (x.properties || []).find(p => p.name === "Radius");
    const rName = radiusProp ? radiusProp.values[0][0] : null;
    console.log(`- ${x.name ? x.name + " / " : ""}${x.typeLine} (${x.frameTypeId}${x.corrupted ? ", corrupted" : ""}) x=${x.x}${rName ? " radius=" + rName : ""} | ${(x.explicitMods || []).map(clean).join(" ; ")}${x.implicitMods?.length ? " | impl: " + x.implicitMods.map(clean).join(" ; ") : ""}`);
  }
  // socket nodes and radius notables
  const alloc = new Set(j.passiveSelection || []);
  for (const sid of sockets) {
    const sn = nodes.get(sid); const sp = sn && pos(sn);
    if (!sp) continue;
    const near = [];
    for (const n of nodes.values()) {
      if (!alloc.has(n.id) || n.asc) continue;
      const p = pos(n); if (!p) continue;
      const dist = Math.hypot(p.x - sp.x, p.y - sp.y);
      if (dist <= 1500 && (n.notable || n.keystone)) near.push(`${n.name}@${Math.round(dist)}`);
    }
    console.log(`  socket ${sid}: allocated notables within 1500: ${near.join(", ")}`);
  }
  console.log("== SKILLS (PoB groups; * = main group)");
  let gi = 0;
  for (const m of xml.matchAll(/<Skill ([^>]*)>([\s\S]*?)<\/Skill>/g)) {
    gi++;
    const a = m[1];
    const f = k => (a.match(new RegExp(k + '="([^"]*)"')) || [])[1];
    const gems = [...m[2].matchAll(/<Gem ([^>]*)\/?>/g)].map(g => { const h = g[1]; const v = k => (h.match(new RegExp(k + '="([^"]*)"')) || [])[1]; return `${v("nameSpec")}(${v("level")}/${v("quality")}${v("corrupted") === "true" ? ",c" : ""}${v("enabled") === "false" ? ",off" : ""})`; });
    console.log(`${gi === mainGroup ? "*" : " "}${gi}. s1=${f("set1")} s2=${f("set2")} ${f("slot") || ""} ${f("source") || ""} ${f("enabled") === "false" ? "[OFF]" : ""} | ${gems.join(", ").replace(/&apos;/g, "'")}`);
  }
  const list = ids => (ids || []).map(id => nodes.get(id)).filter(Boolean);
  console.log("== ASCENDANCY", list(j.passiveSelection).filter(n => n.asc).filter(n => n.notable).map(n => n.name).join(", "));
  console.log("== KEYSTONES", list(j.passiveSelection).filter(n => n.keystone).map(n => n.name).join(", "));
  console.log("== NOTABLES", list(j.passiveSelection).filter(n => !n.asc && n.notable).map(n => n.name).join(", "));
  const s1 = list(j.passiveSelectionSet1).filter(n => n.notable).map(n => n.name), s2 = list(j.passiveSelectionSet2).filter(n => n.notable).map(n => n.name);
  if (s1.length || s2.length) console.log("== SET1 notables", s1.join(", "), "| SET2", s2.join(", "));
  console.log("== passiveCounts", JSON.stringify(j.passiveCounts));
}
