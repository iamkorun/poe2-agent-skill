-- Headless PoB (PoE2) calculator for the pw-poe2 skill. Run through luahost.py with cwd = the PoB copy.
-- Env: POB_FILES "a.xml;b.xml", POB_MAIN gem name of the main skill group, POB_SETS "spec,itemset;..."
--      POB_KEYS "Life,TotalEHP,..." (default list below), POB_ALL=1 also dumps every output value.
package.path = "lua/?.lua;lua/?/init.lua;" .. package.path
package.cpath = "./?.dll;" .. package.cpath

local files = os.getenv("POB_FILES") or ""
local mainName = os.getenv("POB_MAIN") or ""
local combos = os.getenv("POB_SETS") or ""
local keysEnv = os.getenv("POB_KEYS") or ""
local dumpAll = os.getenv("POB_ALL") == "1"

dofile("HeadlessWrapper.lua")

local keys = {}
if keysEnv ~= "" then
  for k in keysEnv:gmatch("[^,]+") do keys[#keys + 1] = k end
else
  keys = { "FullDPS", "CombinedDPS", "TotalDPS", "IgniteDPS", "TotalDotDPS", "AverageHit", "Speed",
    "TotalEHP", "Life", "EnergyShield", "Mana", "Armour", "Evasion", "EvadeChance",
    "PhysicalMaximumHitTaken", "FireMaximumHitTaken", "ColdMaximumHitTaken", "LightningMaximumHitTaken", "ChaosMaximumHitTaken",
    "FireResist", "ColdResist", "LightningResist", "ChaosResist", "Spirit", "SpiritUnreserved",
    "NetLifeRegen", "MovementSpeedMod", "Str", "ReqStr", "Dex", "ReqDex", "Int", "ReqInt" }
end

local function fmt(v)
  if type(v) == "number" then
    if v ~= v then return "nan" end
    if math.abs(v) < 10 then return string.format("%.3f", v) end
    return tostring(math.floor(v + 0.5))
  end
  return tostring(v)
end

local function setMain()
  if mainName == "" then return end
  for i, g in ipairs(build.skillsTab.socketGroupList) do
    local gem = g.gemList[1]
    if gem and gem.nameSpec == mainName then build.mainSocketGroup = i return end
  end
  print("WARN\tmain skill not found: " .. mainName)
end

local function report(label)
  build.buildFlag = true
  runCallback("OnFrame")
  local out = build.calcsTab.mainOutput
  local g = build.skillsTab.socketGroupList[build.mainSocketGroup]
  local main = g and g.gemList[1] and g.gemList[1].nameSpec or "?"
  local parts = { "RES", label, "main=" .. main }
  for _, k in ipairs(keys) do parts[#parts + 1] = k .. "=" .. fmt(out[k]) end
  print(table.concat(parts, "\t"))
  for _, e in ipairs(out.SkillDPS or {}) do
    print("SKILL\t" .. label .. "\t" .. tostring(e.name) .. "=" .. fmt((e.dps or 0) * (e.count or 1)))
  end
  if dumpAll then
    local names = {}
    for k, v in pairs(out) do
      if type(v) == "number" or type(v) == "boolean" or type(v) == "string" then names[#names + 1] = k end
    end
    table.sort(names)
    for _, k in ipairs(names) do print("ALL\t" .. label .. "\t" .. k .. "=" .. fmt(out[k])) end
  end
end

for path in files:gmatch("[^;]+") do
  local name = path:match("([^/\\]+)%.xml$") or path
  local ok, err = pcall(function()
    local f = assert(io.open(path, "rb"))
    local xml = f:read("*a")
    f:close()
    loadBuildFromXML(xml, name)
    if combos == "" then
      setMain()
      report(name)
    else
      for combo in combos:gmatch("[^;]+") do
        local spec, iset = combo:match("(%d+),(%d+)")
        build.treeTab:SetActiveSpec(tonumber(spec))
        build.itemsTab:SetActiveItemSet(tonumber(iset))
        setMain()
        report(name .. " spec" .. spec .. " set" .. iset)
      end
    end
  end)
  if not ok then print("ERR\t" .. name .. "\t" .. tostring(err)) end
end
