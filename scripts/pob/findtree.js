// Locate PoB's passive tree data (TreeData/<x_y>/tree.lua): $POB_TREE, else the newest tree in the
// skill's PoB copy, else in the installed PoB ($POB_INSTALL, local/config.json, or the usual folders).
const fs = require("fs"), path = require("path");
function newestTree(root) {
  const td = path.join(root, "TreeData");
  if (!fs.existsSync(td)) return null;
  const vs = fs.readdirSync(td).filter(v => /^\d+_\d+$/.test(v) && fs.existsSync(path.join(td, v, "tree.lua")))
    .sort((a, b) => { const [a1, a2] = a.split("_").map(Number), [b1, b2] = b.split("_").map(Number); return b1 - a1 || b2 - a2; });
  return vs.length ? path.join(td, vs[0], "tree.lua") : null;
}
function findTree() {
  if (process.env.POB_TREE) return process.env.POB_TREE;
  const env = process.env, name = "Path of Building Community (PoE2)";
  let cfg = {};
  try { cfg = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "..", "local", "config.json"), "utf8")); } catch {}
  const roots = [path.join(env.LOCALAPPDATA || "", "poe2-agent-skill", "pob"), env.POB_INSTALL, cfg.pob_install,
    ...["APPDATA", "LOCALAPPDATA", "ProgramFiles"].map(v => env[v] && path.join(env[v], name)),
    env.LOCALAPPDATA && path.join(env.LOCALAPPDATA, "Programs", name), ..."CDEFG".split("").map(d => `${d}:/${name}`)].filter(Boolean);
  for (const r of roots) { const t = newestTree(r); if (t) return t; }
  throw new Error("PoB tree.lua not found; set POB_TREE or POB_INSTALL");
}
module.exports = { findTree };
