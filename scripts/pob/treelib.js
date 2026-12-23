const fs = require("fs");
// Passive tree helpers (PoE2 1.0 tree.lua from PoB): parse/write a build's first <Spec>, find leaf chains, paths.
const path = require("path");
const treeFile = require("./findtree.js").findTree();
const t = fs.readFileSync(treeFile, "utf8");
const nodes = new Map();
for (const m of t.slice(t.indexOf("\n\tnodes={")).matchAll(/\n\t\t\[(\d+)\]=\{([\s\S]*?)\n\t\t\}/g)) {
  const b = m[2]; const st = (b.match(/\n\t\t\tstats=\{([\s\S]*?)\n\t\t\t\}/) || [])[1];
  const conns = (b.match(/\n\t\t\tconnections=\{([\s\S]*?)\n\t\t\t\}/) || [])[1];
  nodes.set(+m[1], { id: +m[1], name: (b.match(/\n\t\t\tname="([^"]*)"/) || [])[1], asc: /ascendancyName=/.test(b), notable: /isNotable=true/.test(b), keystone: /isKeystone=true/.test(b), jewel: /isJewelSocket=true/.test(b), start: /classesStart=/.test(b), attr: /isAttribute=true/.test(b) || /^\+5 to any Attribute$/.test(st ? st.trim() : ""), stats: st ? [...st.matchAll(/="((?:[^"\\]|\\.)*)"/g)].map(x => x[1]).join(" / ") : "", conns: conns ? [...conns.matchAll(/id=(\d+)/g)].map(x => +x[1]) : [] });
}
const adj = new Map();
for (const n of nodes.values()) for (const c of n.conns) { if (!nodes.has(c)) continue; (adj.get(n.id) || adj.set(n.id, new Set()).get(n.id)).add(c); (adj.get(c) || adj.set(c, new Set()).get(c)).add(n.id); }
const getSpec = xml => xml.match(/<Spec [\s\S]*?<\/Spec>/)[0];
const parse = xml => { const spec = getSpec(xml); return { alloc: new Set(spec.match(/ nodes="([^"]*)"/)[1].split(",").map(Number)), ws: Object.fromEntries([...spec.matchAll(/<WeaponSet(\d) nodes="([^"]*)"/g)].map(m => [m[1], new Set(m[2].split(",").filter(Boolean).map(Number))])), sockets: new Set([...spec.matchAll(/nodeId="(\d+)"/g)].map(m => +m[1])) }; };
const write = (xml, alloc, ws) => xml.replace(/<Spec [\s\S]*?<\/Spec>/, spec => spec.replace(/ nodes="[^"]*"/, ` nodes="${[...alloc].join(",")}"`).replace(/<WeaponSet(\d) nodes="[^"]*"/g, (m, n) => `<WeaponSet${n} nodes="${[...ws[n]].join(",")}"`).replace(/(strNodes|dexNodes|intNodes)="([^"]*)"/g, (m, k, v) => `${k}="${v.split(",").filter(x => x && alloc.has(+x)).join(",")}"`));
const isMain = (p, id) => !Object.values(p.ws).some(s => s.has(id));
function leafChains(p) {
  const res = [];
  for (const id of p.alloc) {
    const n = nodes.get(id); if (!n || n.asc || n.start || !isMain(p, id) || p.sockets.has(id)) continue;
    const deg = [...(adj.get(id) || [])].filter(x => p.alloc.has(x)).length; if (deg !== 1) continue;
    const chain = [id]; let cur = id, prev = null;
    while (true) { const nb = [...adj.get(cur)].filter(x => p.alloc.has(x) && x !== prev); if (nb.length !== 1) break; const nx = nb[0]; const nn = nodes.get(nx); if ([...adj.get(nx)].filter(x => p.alloc.has(x)).length !== 2 || nn.notable || nn.keystone || nn.jewel || nn.asc || nn.start || !isMain(p, nx) || p.sockets.has(nx)) break; prev = cur; cur = nx; chain.push(nx); }
    res.push({ head: n.name, chain });
  }
  return res;
}
function pathTo(p, target, maxLen) {
  const prev = new Map([[target, null]]); let frontier = [target];
  for (let d = 0; d < maxLen && frontier.length; d++) {
    const next = [];
    for (const u of frontier) for (const v of adj.get(u) || []) {
      if (prev.has(v)) continue; const nv = nodes.get(v); if (!nv || nv.asc) continue;
      prev.set(v, u);
      if (p.alloc.has(v)) { const path = []; let c = u; while (c !== null) { path.push(c); c = prev.get(c); } return path; }
      if (nv.jewel || nv.keystone || nv.start) continue;
      next.push(v);
    }
    frontier = next;
  }
  return null;
}
module.exports = { nodes, adj, parse, write, leafChains, pathTo, isMain };
