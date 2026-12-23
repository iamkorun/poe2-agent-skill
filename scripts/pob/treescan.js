// Rank a build's passive "leaf chains": remove each chain, recalculate in headless PoB, print what it cost.
// Chains whose removal costs little are the first points to move elsewhere.
// usage: bun treescan.js build.xml [--main "Oil Grenade"] [--keys FullDPS,TotalEHP,PhysicalMaximumHitTaken] [--lock "Name,Name"] [--old]
// Works on the build's first tree spec. Weapon-set-only nodes, jewel sockets and ascendancy nodes are never removed.
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
const L = require("./treelib.js");
const argv = process.argv.slice(2);
const opt = (name, dflt) => { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : dflt; };
const file = argv[0];
if (!file || file.startsWith("--")) { console.error("usage: bun treescan.js build.xml [--main NAME] [--keys K1,K2] [--lock A,B] [--old]"); process.exit(1); }
const keys = opt("--keys", "FullDPS,TotalEHP,PhysicalMaximumHitTaken,FireMaximumHitTaken,SpiritUnreserved,MovementSpeedMod");
const lock = opt("--lock", "").split(",").filter(Boolean);
const xml = fs.readFileSync(file, "utf8");
const p = L.parse(xml);
const chains = L.leafChains(p).filter(c => !lock.includes(c.head));
const dir = path.join(process.env.LOCALAPPDATA || ".", "poe2-agent-skill", "treescan");
fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
const files = [path.join(dir, "base.xml")];
fs.writeFileSync(files[0], xml);
chains.forEach((c, i) => {
  const a = new Set(p.alloc); c.chain.forEach(id => a.delete(id));
  const f = path.join(dir, `v${String(i).padStart(3, "0")}.xml`); fs.writeFileSync(f, L.write(xml, a, p.ws)); files.push(f);
});
const args = ["-I", path.join(__dirname, "pobcalc.py"), ...files, "--json", "--keys", keys + ",Str,ReqStr,Dex,ReqDex,Int,ReqInt"];
if (opt("--main")) args.push("--main", opt("--main"));
if (argv.includes("--old")) args.push("--old");
const out = JSON.parse(execFileSync("python", args, { maxBuffer: 1 << 26 }).toString());
const rows = Object.values(out.results).map(r => Object.fromEntries(Object.entries(r).map(([k, v]) => [k, v[0]])));
const base = rows[0], ks = keys.split(",");
console.log("base", ks.map(k => `${k}=${base[k]}`).join(" "));
const table = chains.map((c, i) => {
  const r = rows[i + 1];
  const req = r.Str >= r.ReqStr && r.Dex >= r.ReqDex && r.Int >= r.ReqInt;
  return { head: c.head, pts: c.chain.length, req, d: ks.map(k => (typeof r[k] === "number" && typeof base[k] === "number") ? r[k] - base[k] : NaN) };
});
const rel = (d, k) => { const b = Math.abs(base[k]) || 1; return d / b; };
table.sort((a, b) => ks.reduce((s, k, j) => s + rel(a.d[j], k), 0) / a.pts > ks.reduce((s, k, j) => s + rel(b.d[j], k), 0) / b.pts ? -1 : 1);
for (const t of table) console.log(`${t.head.padEnd(28)} pts ${t.pts} ${t.req ? "" : "ATTR-REQ-FAIL "}` + ks.map((k, j) => `${k} ${t.d[j] >= 0 ? "+" : ""}${Number.isFinite(t.d[j]) ? +t.d[j].toFixed(3) : "?"}`).join(" | "));
