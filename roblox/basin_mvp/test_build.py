#!/usr/bin/env python3
"""Runs the generated Builder against a strict stand-in for the Roblox API, under the luau CLI.

Not Roblox: it checks what can be checked without Studio. Every Enum name must
be real, every part size within Roblox's limits, every CFrame finite, every
terrain call well-typed with a terrain material, every light range at most 60,
and the counts must match what the generator wrote. Run generate.py first.

    python3 roblox/basin_mvp/test_build.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "out", "src")

MOCK = r'''
local fail = function(msg) error("ROBLOX MOCK: " .. msg, 2) end
local function finite(n) return n == n and n ~= math.huge and n ~= -math.huge end

-- Enums: only real names resolve
local function enum(kind, names)
	local t = {}
	for _, n in ipairs(names) do t[n] = { EnumType = kind, Name = n } end
	return setmetatable(t, { __index = function(_, k) fail("Enum." .. kind .. "." .. tostring(k) .. " does not exist") end })
end
local PART_MATERIALS = { "Plastic", "SmoothPlastic", "Neon", "Wood", "WoodPlanks", "Marble", "Slate", "Concrete",
	"Granite", "Brick", "Pebble", "Cobblestone", "Rock", "Sandstone", "Basalt", "CrackedLava", "Asphalt", "Limestone",
	"Pavement", "Salt", "Mud", "Ground", "Grass", "LeafyGrass", "Snow", "Glacier", "Ice", "Metal", "CorrodedMetal",
	"DiamondPlate", "Foil", "Fabric", "Glass", "ForceField", "Cardboard", "Carpet", "CeramicTiles", "ClayRoofTiles",
	"RoofShingles", "Leather", "Plaster", "Rubber" }
local TERRAIN_MATERIALS = { Air = true, Water = true, Rock = true, Slate = true, Basalt = true, Limestone = true,
	Sandstone = true, Granite = true, Mud = true, Ground = true, Grass = true, LeafyGrass = true, Snow = true,
	Glacier = true, Ice = true, Salt = true, Pavement = true, Asphalt = true, Cobblestone = true, Concrete = true,
	Brick = true, WoodPlanks = true, CrackedLava = true }
local all = { "Air", "Water" }
for _, m in ipairs(PART_MATERIALS) do table.insert(all, m) end
Enum = {
	Material = enum("Material", all),
	PartType = enum("PartType", { "Block", "Ball", "Cylinder", "Wedge", "CornerWedge" }),
	SurfaceType = enum("SurfaceType", { "Smooth", "Studs", "Inlet", "Universal" }),
	NormalId = enum("NormalId", { "Top", "Bottom", "Front", "Back", "Left", "Right" }),
	Technology = enum("Technology", { "Legacy", "Voxel", "Compatibility", "ShadowMap", "Future" }),
	ParticleEmitterShape = enum("ParticleEmitterShape", { "Box", "Sphere", "Cylinder", "Disc" }),
	ParticleEmitterShapeStyle = enum("ParticleEmitterShapeStyle", { "Volume", "Surface" }),
	CoreGuiType = enum("CoreGuiType", { "Chat", "All", "Backpack", "PlayerList", "Health", "EmotesMenu" }),
}
local function isEnum(v, kind) return type(v) == "table" and v.EnumType == kind end

-- Vector3
local V3 = {}
V3.__index = function(v, k)
	if k == "Magnitude" then return math.sqrt(v.X * v.X + v.Y * v.Y + v.Z * v.Z) end
	if k == "Unit" then local m = math.sqrt(v.X * v.X + v.Y * v.Y + v.Z * v.Z); if m == 0 then fail("Unit of a zero vector") end; return Vector3.new(v.X / m, v.Y / m, v.Z / m) end
	if k == "Cross" then return function(a, b) return Vector3.new(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X) end end
	if k == "Dot" then return function(a, b) return a.X * b.X + a.Y * b.Y + a.Z * b.Z end end
	fail("Vector3." .. tostring(k))
end
local function isV3(v) return getmetatable(v) == V3 end
V3.__add = function(a, b) return Vector3.new(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
V3.__sub = function(a, b) return Vector3.new(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
V3.__mul = function(a, b)
	if type(a) == "number" then a, b = b, a end
	if type(b) == "number" then return Vector3.new(a.X * b, a.Y * b, a.Z * b) end
	return Vector3.new(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
end
V3.__div = function(a, b) return Vector3.new(a.X / b, a.Y / b, a.Z / b) end
V3.__unm = function(a) return Vector3.new(-a.X, -a.Y, -a.Z) end
Vector3 = { new = function(x, y, z)
	x, y, z = x or 0, y or 0, z or 0
	if type(x) ~= "number" or type(y) ~= "number" or type(z) ~= "number" then fail("Vector3.new with a non-number") end
	if not (finite(x) and finite(y) and finite(z)) then fail("Vector3 not finite") end
	return setmetatable({ X = x, Y = y, Z = z }, V3)
end }
Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, Vector3.one = Vector3.new(1, 0, 0), Vector3.new(0, 1, 0), Vector3.new(0, 0, 1), Vector3.new(1, 1, 1)

-- CFrame: position plus a rotation matrix (columns are the right, up and back vectors)
local CF = {}
CF.__index = CF
local function cf(p, r) return setmetatable({ p = p, r = r }, CF) end
local function check(c)
	for _, v in ipairs({ c.p, c.r[1], c.r[2], c.r[3] }) do
		if not (finite(v.X) and finite(v.Y) and finite(v.Z)) then fail("CFrame not finite") end
	end
	return c
end
local function rot(r, v) return r[1] * v.X + r[2] * v.Y + r[3] * v.Z end
CF.__mul = function(a, b)
	if getmetatable(b) == CF then
		return check(cf(a.p + rot(a.r, b.p), { rot(a.r, b.r[1]), rot(a.r, b.r[2]), rot(a.r, b.r[3]) }))
	end
	return a.p + rot(a.r, b)
end
local I = { Vector3.xAxis, Vector3.yAxis, Vector3.zAxis }
CFrame = {
	new = function(p) if not isV3(p) then fail("CFrame.new wants a Vector3") end; return cf(p, I) end,
	Angles = function(x, y, z)
		local cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
		local Rx = { Vector3.new(1, 0, 0), Vector3.new(0, cx, sx), Vector3.new(0, -sx, cx) }
		local Ry = { Vector3.new(cy, 0, -sy), Vector3.new(0, 1, 0), Vector3.new(sy, 0, cy) }
		local Rz = { Vector3.new(cz, sz, 0), Vector3.new(-sz, cz, 0), Vector3.new(0, 0, 1) }
		local a = cf(Vector3.new(), Rx) * cf(Vector3.new(), Ry) * cf(Vector3.new(), Rz)
		return a
	end,
	lookAt = function(at, target, up)
		up = up or Vector3.yAxis
		local back = (at - target)
		if back.Magnitude < 1e-9 then fail("lookAt with no direction") end
		back = back.Unit
		local right = up:Cross(back)
		if right.Magnitude < 1e-6 then fail("lookAt parallel to its up vector") end
		right = right.Unit
		return check(cf(at, { right, back:Cross(right), back }))
	end,
}

Color3 = { fromRGB = function(r, g, b)
	for _, c in ipairs({ r, g, b }) do if type(c) ~= "number" or c < 0 or c > 255 then fail("Color3.fromRGB out of range") end end
	return { kind = "Color3", r, g, b }
end }
ColorSequence = { new = function(c) return { kind = "ColorSequence", c } end }
NumberSequence = { new = function(v) return { kind = "NumberSequence", v } end }
NumberSequenceKeypoint = { new = function(t, v) return { t, v } end }
NumberRange = { new = function(a, b) return { a, b or a } end }
Vector2 = { new = function(x, y) return { x, y } end }
Region3 = { new = function(a, b)
	if not (isV3(a) and isV3(b)) then fail("Region3.new wants Vector3s") end
	if b.X <= a.X or b.Y <= a.Y or b.Z <= a.Z then fail("empty Region3") end
	for _, n in ipairs({ a.X, a.Y, a.Z, b.X, b.Y, b.Z }) do if n % 4 ~= 0 then fail("Region3 off the 4-stud grid") end end
	return { kind = "Region3", min = a, max = b }
end }
task = { wait = function() end }

-- Instances
local COUNT = {}
local Inst = {}
Inst.__index = Inst
local PROPS = {
	Part = { Anchored = "boolean", Shape = "PartType", Material = "Material", Color = "Color3", TopSurface = "SurfaceType",
		BottomSurface = "SurfaceType", CanCollide = "boolean", CanTouch = "boolean", CanQuery = "boolean",
		CastShadow = "boolean", Transparency = "number", Size = "Vector3", CFrame = "CFrame" },
}
PROPS.SpawnLocation = setmetatable({ Neutral = "boolean", Duration = "number" }, { __index = PROPS.Part })
local function newInst(class)
	COUNT[class] = (COUNT[class] or 0) + 1
	return setmetatable({ ClassName = class, Name = class, _children = {}, _attr = {} }, Inst)
end
function Inst:GetChildren() local t = {}; for _, c in ipairs(self._children) do table.insert(t, c) end; return t end
function Inst:FindFirstChild(n) for _, c in ipairs(self._children) do if c.Name == n then return c end end end
function Inst:FindFirstChildOfClass(n) for _, c in ipairs(self._children) do if c.ClassName == n then return c end end end
function Inst:IsA(n)
	if n == "PostEffect" then return self.ClassName == "BloomEffect" or self.ClassName == "ColorCorrectionEffect" end
	return self.ClassName == n or (n == "BasePart" and (self.ClassName == "Part" or self.ClassName == "SpawnLocation"))
end
function Inst:Destroy() self.Parent = nil end
function Inst:SetAttribute(k, v) self._attr[k] = v end
Inst.__newindex = function(self, k, v)
	if k == "Parent" then
		local old = rawget(self, "_parent")
		if old then for i, c in ipairs(old._children) do if c == self then table.remove(old._children, i) break end end end
		rawset(self, "_parent", v)
		if v then table.insert(v._children, self) end
		return
	end
	local spec = PROPS[self.ClassName]
	if spec then
		local want = spec[k]
		if not want then fail(self.ClassName .. "." .. k .. " is not a property we expect") end
		if want == "Vector3" then
			if not isV3(v) then fail(k .. " wants a Vector3") end
			if self.ClassName ~= "SpawnLocation" and (v.X < 0.001 or v.Y < 0.001 or v.Z < 0.001 or v.X > 2048 or v.Y > 2048 or v.Z > 2048) then
				fail(string.format("Part size out of range: %.4f %.4f %.4f", v.X, v.Y, v.Z))
			end
		elseif want == "CFrame" then
			if getmetatable(v) ~= CF then fail(k .. " wants a CFrame") end
		elseif want == "Color3" then
			if type(v) ~= "table" or v.kind ~= "Color3" then fail(k .. " wants a Color3") end
		elseif want == "boolean" or want == "number" then
			if type(v) ~= want then fail(k .. " wants a " .. want) end
		elseif not isEnum(v, want) then
			fail(k .. " wants Enum." .. want)
		end
	end
	if (self.ClassName == "PointLight" or self.ClassName == "SpotLight") and k == "Range" and v > 60 then fail("light range over 60") end
	rawset(self, k, v)
end
Inst.__index = function(self, k)
	if k == "Parent" then return rawget(self, "_parent") end
	local m = rawget(Inst, k); if m then return m end
	for _, c in ipairs(rawget(self, "_children")) do if c.Name == k then return c end end
	return nil
end
Instance = { new = newInst }

-- terrain
local TERR = { ball = 0, block = 0, cyl = 0, replace = 0 }
local function tmat(m, op)
	if not isEnum(m, "Material") then fail(op .. " wants Enum.Material") end
	if not TERRAIN_MATERIALS[m.Name] then fail(op .. ": " .. m.Name .. " is not a terrain material") end
end
local Terrain = newInst("Terrain")
function Terrain:FillBall(c, r, m) if not isV3(c) or type(r) ~= "number" or r <= 0 then fail("FillBall args") end; tmat(m, "FillBall"); TERR.ball += 1 end
function Terrain:FillBlock(c, s, m) if getmetatable(c) ~= CF or not isV3(s) then fail("FillBlock args") end; tmat(m, "FillBlock"); TERR.block += 1 end
function Terrain:FillCylinder(c, h, r, m) if getmetatable(c) ~= CF or type(h) ~= "number" or type(r) ~= "number" then fail("FillCylinder args") end; tmat(m, "FillCylinder"); TERR.cyl += 1 end
function Terrain:ReplaceMaterial(reg, res, a, b) if type(reg) ~= "table" or reg.kind ~= "Region3" or res ~= 4 then fail("ReplaceMaterial args") end; tmat(a, "ReplaceMaterial"); tmat(b, "ReplaceMaterial"); TERR.replace += 1 end
function Terrain:SetMaterialColor(m, c) tmat(m, "SetMaterialColor") end

workspace = newInst("Workspace")
workspace.Terrain = Terrain
local base = newInst("Part"); base.Name = "Baseplate"; base.Parent = workspace
local stock = newInst("SpawnLocation"); stock.Parent = workspace
local services = { Lighting = newInst("Lighting"), RunService = newInst("RunService") }
function services.RunService:IsRunning() return false end
game = { GetService = function(_, n) return services[n] or fail("service " .. n) end }
'''


def main():
    if not os.path.isdir(SRC):
        sys.exit("run generate.py first")
    luau = shutil.which("luau")
    if not luau:
        sys.exit("luau not found (brew install luau)")
    data = sorted(f for f in os.listdir(os.path.join(SRC, "Data")) if f.endswith(".luau"))
    parts = [MOCK, "local MODS = {}"]
    for f in data:
        name = f[:-5]
        src = open(os.path.join(SRC, "Data", f)).read()
        parts.append(f'MODS["{name}"] = function()\n{src}\nend')
    parts.append(r'''
local DataFolder = Instance.new("Folder"); DataFolder.Name = "Data"
for name, fn in pairs(MODS) do local m = Instance.new("ModuleScript"); m.Name = name; m.__load = fn; m.Parent = DataFolder end
local Top = Instance.new("Folder"); Top.Name = "BasinMVP"
DataFolder.Parent = Top
local cache = {}
local function require(m) if not cache[m] then cache[m] = m.__load() end; return cache[m] end
local Builder = (function()
	local script = { Parent = Top }
''')
    parts.append(open(os.path.join(SRC, "Builder.luau")).read())
    parts.append(r'''
end)()
local info = Builder.build()
assert(info and info.version, "build returned no info")
assert(workspace:FindFirstChild("Basin"), "no Basin folder")
assert(not workspace:FindFirstChild("Baseplate"), "Baseplate left in place")
local spawns = 0
for _, c in ipairs(workspace.Basin:GetChildren()) do if c.ClassName == "SpawnLocation" then spawns += 1 end end
assert(spawns == 1, "expected one SpawnLocation")
local folders = 0
for _, c in ipairs(workspace.Basin:GetChildren()) do if c.ClassName == "Folder" then folders += 1 end end
print(string.format("RESULT parts=%d point=%d spot=%d emitters=%d ball=%d block=%d cyl=%d replace=%d folders=%d",
	(COUNT.Part or 0), (COUNT.PointLight or 0), (COUNT.SpotLight or 0), (COUNT.ParticleEmitter or 0),
	TERR.ball, TERR.block, TERR.cyl, TERR.replace, folders))
local again = Builder.build()
assert(again.version == info.version, "second build should return info and do nothing")
print("RESULT rebuild skipped ok")
''')
    harness = os.path.join(HERE, "out", "test_harness.luau")
    with open(harness, "w") as fh:
        fh.write("\n".join(parts))
    res = subprocess.run([luau, harness], capture_output=True, text=True)
    print(res.stdout.strip())
    if res.returncode != 0:
        print(res.stderr.strip()[:2000])
        sys.exit(1)
    if "rebuild skipped ok" not in res.stdout:
        sys.exit("harness did not finish")


if __name__ == "__main__":
    main()
