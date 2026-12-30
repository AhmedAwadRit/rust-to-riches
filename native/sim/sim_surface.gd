class_name SimSurface
extends RefCounted
## The body of a car as texels. Each one is about 2 cm of metal and remembers four things, one byte each:
##   0  rust depth        1  what is on top (a kind, see below, times STEP)      2  dirt      3  filler thickness
## This is the browser game's own surface, texel for texel. It is where the numbers in car.body.metrics come from: whatever
## paints cars in the native game has to end up with the same numbers, and measure() says how they are counted.

const W := 256
const H := 384
const STEP := 40 # kinds are stored this far apart so they survive any texture filtering
const SHOW := 46 # rust deeper than this is visible
const BARE := 0
const PRIMER := 1
const PAINT := 2
const ODD := 3         # a panel in another color
const FRESH := 4       # your paint, on sound metal
const FRESH_DIRTY := 5 # your paint, over rust or bare metal: it will come back
const COVER := 6       # somebody else's filler and paint, over rust
const NOWHERE := 255

var data := PackedByteArray()
var version := 0
var pos := PackedFloat32Array()
var nrm := PackedFloat32Array()
var part := PackedByteArray()
var part_names := []
var valid := PackedInt32Array()
var open := PackedByteArray() # 1 where somebody can reach. Empty when all of it can be reached.
var total := 0                # how many texels count

## `layout` is from build_layout(). It may also carry `open` and `openCount`.
func _init(layout: Dictionary) -> void:
	pos = layout.pos
	nrm = layout.nrm
	part = layout.part
	part_names = layout.partNames
	valid = layout.valid
	open = layout.get("open", PackedByteArray())
	total = layout.get("openCount", valid.size())
	data.resize(W * H * 4)

# ---------- layout: where each texel sits on the car ----------

## tris: x,y,z,nx,ny,nz,u,v for every vertex, three to a triangle, in car space. parts: one byte per triangle.
static func build_layout(tris: PackedFloat32Array, parts: PackedByteArray, names: Array) -> Dictionary:
	var n := W * H
	var at := PackedFloat32Array()
	var facing := PackedFloat32Array()
	var owner := PackedByteArray()
	var best := PackedFloat32Array()
	at.resize(n * 3)
	facing.resize(n * 3)
	owner.resize(n)
	owner.fill(NOWHERE)
	best.resize(n)
	best.fill(1e9)
	for t in parts.size():
		var p := [t * 24, t * 24 + 8, t * 24 + 16]
		var ax := tris[p[0] + 6] * W
		var bx := tris[p[1] + 6] * W
		var cx := tris[p[2] + 6] * W
		var ay := tris[p[0] + 7] * H
		var by := tris[p[1] + 7] * H
		var cy := tris[p[2] + 7] * H
		var area := (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
		if absf(area) < 1e-6:
			continue
		for j in range(maxi(0, floori(minf(ay, minf(by, cy)) - 1)), mini(H - 1, ceili(maxf(ay, maxf(by, cy)) + 1)) + 1):
			for i in range(maxi(0, floori(minf(ax, minf(bx, cx)) - 1)), mini(W - 1, ceili(maxf(ax, maxf(bx, cx)) + 1)) + 1):
				var px := i + 0.5
				var py := j + 0.5
				var a := ((bx - px) * (cy - py) - (cx - px) * (by - py)) / area
				var b := ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / area
				var c := 1.0 - a - b
				var out := maxf(0.0, maxf(-a, maxf(-b, -c)))
				# Texels just outside a triangle still get touched by its edge, so claim them loosely.
				if out > 0:
					a = maxf(0.0, a)
					b = maxf(0.0, b)
					c = maxf(0.0, c)
					var s := a + b + c
					a /= s
					b /= s
					c /= s
					var dx := a * ax + b * bx + c * cx - px
					var dy := a * ay + b * by + c * cy - py
					if dx * dx + dy * dy > 0.9:
						continue
				var k := j * W + i
				if out >= best[k]:
					continue
				best[k] = out
				owner[k] = parts[t]
				for q in 3:
					at[k * 3 + q] = a * tris[p[0] + q] + b * tris[p[1] + q] + c * tris[p[2] + q]
					facing[k * 3 + q] = a * tris[p[0] + 3 + q] + b * tris[p[1] + 3 + q] + c * tris[p[2] + 3 + q]
	var used := PackedInt32Array()
	for k in n:
		if owner[k] != NOWHERE:
			used.append(k)
	return {"pos": at, "nrm": facing, "part": owner, "partNames": names, "valid": used}

# ---------- noise ----------

const BITS := 0xffffffff

## Four whole numbers to one chance in 0..1. 32-bit sums, cut back by hand.
static func hash3(x: int, y: int, z: int, s: int) -> float:
	var h := (((x & BITS) * 374761393) ^ ((y & BITS) * 668265263) ^ ((z & BITS) * 2147483647) ^ ((s & BITS) * 1274126177)) & BITS
	h = ((h ^ (h >> 13)) * 1274126177) & BITS
	return (h ^ (h >> 16)) / 4294967296.0

static func noise3(x: float, y: float, z: float, s: int) -> float:
	var i := floori(x)
	var j := floori(y)
	var k := floori(z)
	var u := x - i
	var v := y - j
	var w := z - k
	u = u * u * (3.0 - 2.0 * u)
	v = v * v * (3.0 - 2.0 * v)
	w = w * w * (3.0 - 2.0 * w)
	var near := lerpf(lerpf(hash3(i, j, k, s), hash3(i + 1, j, k, s), u), lerpf(hash3(i, j + 1, k, s), hash3(i + 1, j + 1, k, s), u), v)
	var far := lerpf(lerpf(hash3(i, j, k + 1, s), hash3(i + 1, j, k + 1, s), u), lerpf(hash3(i, j + 1, k + 1, s), hash3(i + 1, j + 1, k + 1, s), u), v)
	return lerpf(near, far, w)

static func _bump(d: float, w: float) -> float:
	return exp(-(d * d) / (w * w))

# ---------- the surface ----------

## Rust starts where water sits: arches, sills, seams. Then noise decides which of those lost.
## info: {axF, axR: where the axles are, r: wheel radius, arch, sill, front, rear, height, width}, in meters.
func generate(car: Dictionary, info: Dictionary) -> void:
	var s: int = car.seed
	var b: Dictionary = car.body
	var r := SimRng.make(s)
	var n := valid.size()
	var score := PackedFloat32Array()
	var cov := PackedFloat32Array()
	data.fill(0)
	score.resize(n)
	cov.resize(n)
	for q in n:
		var k := valid[q] * 3
		var x := pos[k]
		var y := pos[k + 1]
		var z := pos[k + 2]
		var from_axle := y - float(info.r)
		var arch := maxf(_bump(sqrt((x - info.axF) ** 2 + from_axle ** 2) - info.arch, 0.1), _bump(sqrt((x - info.axR) ** 2 + from_axle ** 2) - info.arch, 0.13) * 1.1)
		var sill := _bump(y - info.sill, 0.13)
		var nose := _bump(x - info.front, 0.14) * 0.45
		var tail := _bump(x - info.rear, 0.16) * 0.7
		var roofline := _bump(absf(z) - info.width * 0.36, 0.05) * 0.35 if y > info.height - 0.09 else 0.0
		var fine := noise3(x * 21, y * 21, z * 21, s + 2)
		score[q] = maxf(arch, maxf(sill, maxf(nose, maxf(tail, roofline)))) * 0.75 + noise3(x * 2.6, y * 2.6, z * 2.6, s) * 0.7 + noise3(x * 7, y * 7, z * 7, s + 1) * 0.45 + fine * 0.28
		cov[q] = noise3(x * 1.3 + 40, y * 1.3, z * 1.3, s + 3) + fine * 0.05
	var over_this := _cut(score, 0.24 * pow(b.rustLevel, 1.3))
	var hide := 9.0
	if b.cover > 0:
		var rusty := PackedFloat32Array()
		for q in n:
			if score[q] > over_this:
				rusty.append(cov[q])
		hide = _cut(rusty, b.cover)
	var odd := -1
	if b.mismatch:
		odd = part_names.find(r.pick(["doorFL", "doorFR", "hood", "trunk", "doorRL"].filter(func(p: String) -> bool: return part_names.has(p))))
	var dirty: float = b.dirt
	var count := 0
	for q in n:
		var v := valid[q]
		var k := v * 4
		var p := v * 3
		var over := score[q] - over_this
		data[k] = int(minf(255.0, 60.0 + over * 620.0)) if over > 0 else int((over + 0.05) * 700.0) if over > -0.05 else 0
		var kind := ODD if part[v] == odd else PAINT
		if over > -0.045 and cov[q] > hide:
			kind = COVER
			data[k + 3] = 200
		data[k + 1] = kind * STEP
		var y := pos[p + 1]
		var grime := noise3(pos[p] * 4, y * 4, pos[p + 2] * 4, s + 7) * 0.7 + noise3(pos[p] * 15, y * 9, pos[p + 2] * 15, s + 8) * 0.4 + _bump(y - info.sill, 0.35) * 0.7 + maxf(0.0, nrm[p + 1]) * 0.15
		data[k + 2] = int(clampf((grime * (0.35 + dirty) - 0.42) * 260.0 * (0.4 + dirty), 0.0, 255.0))
		if part[v] == odd and counts(v):
			count += 1
	b.oddCount = count
	version += 1

## The value that this share of the list is above.
static func _cut(list: PackedFloat32Array, share: float) -> float:
	if list.is_empty():
		return 9.0
	var a := list.duplicate()
	a.sort()
	return a[a.size() - 1 - mini(a.size() - 1, floori(share * a.size()))]

## Paint tucked behind bumpers and trim still rusts, but only paint someone can reach is counted.
func counts(v: int) -> bool:
	return open.is_empty() or open[v] == 1

static func _kind(byte: int) -> int:
	return (byte + STEP / 2) / STEP

## Work every texel within reach of a point on the car: {pct: share of the body changed, in percent, rust: rusty texels ground}.
## `power` is strength times seconds: 4.2 for the grinder, 3.6 for the washer, 1 for the spray cans.
func brush(tool: String, point: Vector3, normal: Vector3, radius: float, power: float) -> Dictionary:
	var r2 := radius * radius
	var x := point.x
	var y := point.y
	var z := point.z
	var changed := 0.0
	var rust := 0
	var touched := false
	for v in valid:
		var p := v * 3
		var dx := pos[p] - x
		if dx > radius or dx < -radius: # most of the car is nowhere near
			continue
		var dy := pos[p + 1] - y
		var dz := pos[p + 2] - z
		var dist := dx * dx + dy * dy + dz * dz
		if dist > r2 or nrm[p] * normal.x + nrm[p + 1] * normal.y + nrm[p + 2] * normal.z < 0.1:
			continue
		var k := v * 4
		var kind := _kind(data[k + 1])
		var fall := 1.0 - dist / r2
		var was := data[k]
		var before := changed
		match tool:
			"washer":
				var dirt := data[k + 2]
				if dirt:
					data[k + 2] = int(maxf(0.0, dirt - power * (0.4 + fall) * 255.0))
					changed += (dirt - data[k + 2]) / 255.0
			"grinder":
				if was > 8:
					data[k] = int(maxf(0.0, was - power * (0.35 + fall) * 300.0))
					data[k + 2] = 0
					if kind != BARE and (kind >= FRESH or fall > 0.25):
						data[k + 1] = BARE
						data[k + 3] = 0
						changed += 0.25
					changed += (was - data[k]) / 255.0
					if was > SHOW:
						rust += 1
					if data[k] <= 8:
						data[k] = 0
						data[k + 1] = BARE
				elif kind != BARE and kind != PRIMER and fall > 0.55:
					data[k + 1] = BARE
					data[k + 2] = 0
					data[k + 3] = 0
					changed += 0.5
			"primer":
				if kind == BARE and was <= SHOW and fall > 0.15:
					data[k + 1] = PRIMER * STEP
					data[k] = 0
					data[k + 2] = 0
					changed += 1.0
			"paint":
				# The edge of the spray is speckled.
				if kind != FRESH and kind != FRESH_DIRTY and (fall > 0.45 or hash3(v, version, 0, 5) < fall * 1.6):
					data[k + 1] = (FRESH_DIRTY if was > SHOW or kind == BARE or kind == COVER else FRESH) * STEP
					data[k + 2] = 0
					changed += 1.0
		if changed != before:
			touched = true
			if not counts(v):
				changed = before
	if touched:
		version += 1
	return {"pct": changed / total * 100.0, "rust": rust}

## What is left to do with a tool, as a percentage of the body. `all` is for a respray: every texel, not just the bad ones.
func left(tool: String, all := false) -> float:
	var n := 0.0
	for v in valid:
		if not counts(v):
			continue
		var k := v * 4
		if tool == "washer":
			n += data[k + 2] / 255.0
		elif needs(tool, data[k], _kind(data[k + 1]), all):
			n += 0.25 + data[k] / 255.0 if tool == "grinder" else 1.0
	return n / total * 100.0

static func needs(tool: String, rust: int, kind: int, all := false) -> bool:
	if all and tool == "paint":
		return kind != FRESH and kind != FRESH_DIRTY
	match tool:
		"grinder":
			return rust > SHOW and kind < FRESH
		"primer":
			return kind == BARE and rust <= SHOW
		"paint":
			return (rust > SHOW and kind < FRESH) or kind in [BARE, PRIMER, ODD]
	return false

## Do the whole job, or as much of it as `pct` allows. Works from the front of the car to the back. Returns the percent done.
func finish(tool: String, pct: float, all := false) -> float:
	var cap := pct / 100.0 * total
	var n := 0.0
	var touched := false
	for v in _front_first():
		var pay := 1.0 if counts(v) else 0.0
		if pct < 100 and n >= cap:
			break
		var k := v * 4
		var kind := _kind(data[k + 1])
		if tool == "washer":
			n += pay * data[k + 2] / 255.0
			touched = true
			data[k + 2] = 0
			continue
		if not needs(tool, data[k], kind, all):
			continue
		touched = true
		match tool:
			"grinder":
				n += pay * (0.25 + data[k] / 255.0)
				data[k] = 0
				data[k + 1] = BARE
				data[k + 3] = 0
			"primer":
				n += pay
				data[k] = 0
				data[k + 1] = PRIMER * STEP
			_:
				n += pay
				data[k + 1] = (FRESH_DIRTY if data[k] > SHOW or kind == BARE else FRESH) * STEP
		data[k + 2] = 0
	if touched:
		version += 1
	return n / total * 100.0

## The texels from the front of the car to the back, equal ones in their own order. The bits of a float sort like the float itself,
## so each one goes into a whole number with its place behind it, and Godot sorts those fast.
func _front_first() -> PackedInt32Array:
	var xs := PackedFloat32Array()
	xs.resize(valid.size())
	for q in valid.size():
		xs[q] = pos[valid[q] * 3]
	var bits := xs.to_byte_array().to_int32_array()
	var keys := PackedInt64Array()
	keys.resize(valid.size())
	for q in valid.size():
		keys[q] = ((-bits[q] if bits[q] >= 0 else bits[q] & 0x7fffffff) << 20) | q
	keys.sort()
	var out := PackedInt32Array()
	out.resize(valid.size())
	for q in valid.size():
		out[q] = valid[keys[q] & 0xfffff]
	return out

## Painting in a second color has to start from every painted texel, not just the bad ones.
func repaintable() -> void:
	for v in valid:
		if _kind(data[v * 4 + 1]) == FRESH:
			data[v * 4 + 1] = PAINT * STEP

## The texel nearest to a point: {index, rust, type, dirt, filler}.
func at(point: Vector3) -> Dictionary:
	var best := 1e9
	var hit := -1
	for v in valid:
		var p := v * 3
		var e := (pos[p] - point.x) ** 2 + (pos[p + 1] - point.y) ** 2 + (pos[p + 2] - point.z) ** 2
		if e < best:
			best = e
			hit = v
	var k := hit * 4
	return {"index": hit, "rust": data[k], "type": _kind(data[k + 1]), "dirt": data[k + 2], "filler": data[k + 3]}

## The numbers for car.body.metrics, each a share of the body: rust you can see, rust under paint, bare metal, primer, your paint, dirt,
## panels in another color, paint from before you. `patchy` is how badly two colors show. Also notices when the odd panel is gone.
func measure(car := {}) -> Dictionary:
	var c := {"rust": 0.0, "hidden": 0.0, "bare": 0.0, "primer": 0.0, "fresh": 0.0, "dirt": 0.0, "odd": 0.0, "old": 0.0}
	for v in valid:
		if not counts(v):
			continue
		var k := v * 4
		var kind := _kind(data[k + 1])
		if data[k] > SHOW:
			c["hidden" if kind >= FRESH else "rust"] += 1.0
		elif kind == BARE:
			c.bare += 1.0
		if kind == PRIMER:
			c.primer += 1.0
		if kind == FRESH or kind == FRESH_DIRTY:
			c.fresh += 1.0
		elif kind != BARE and kind != PRIMER:
			c.old += 1.0
		if kind == ODD:
			c.odd += 1.0
		c.dirt += data[k + 2] / 255.0
	for k: String in c:
		c[k] /= total
	if car:
		var b: Dictionary = car.body
		if b.mismatch and b.get("oddCount") and c.odd * total < b.oddCount * 0.15:
			b.mismatch = null
		c.patchy = minf(c.fresh, c.old) if b.get("paint") and b.paint != car.color else 0.0
	return c

## Overnight. Paint over rust fails in clusters, and unprimed metal quietly starts again. Returns how many texels came through.
func bubble(r: SimRng) -> int:
	var s := r.whole(1, 1000000000)
	var n := 0
	for v in valid:
		var k := v * 4
		var kind := _kind(data[k + 1])
		if kind == FRESH_DIRTY and data[k] <= SHOW:
			data[k] = mini(255, data[k] + 5)
			continue
		if kind < FRESH_DIRTY or data[k] <= SHOW:
			continue
		var p := v * 3
		if noise3(pos[p] * 9, pos[p + 1] * 9, pos[p + 2] * 9, s) > (0.86 if kind == COVER else 0.74):
			data[k + 1] = BARE
			data[k + 3] = 0
			n += 1
	if n:
		version += 1
	return n

## Two bytes per texel, as base64. About 90 KB a car.
func encode() -> String:
	var out := PackedByteArray()
	out.resize(valid.size() * 2)
	var i := 0
	for v in valid:
		var k := v * 4
		out[i] = (data[k] & 0xf0) | (_kind(data[k + 1]) << 1) | (1 if data[k + 3] > 0 else 0)
		out[i + 1] = data[k + 2]
		i += 2
	return Marshalls.raw_to_base64(out)

## False, and nothing changed, when the text is for another layout.
func decode(text: String) -> bool:
	var s := Marshalls.base64_to_raw(text)
	if s.size() != valid.size() * 2:
		return false
	data.fill(0)
	var i := 0
	for v in valid:
		var k := v * 4
		data[k] = s[i] & 0xf0
		data[k + 1] = ((s[i] >> 1) & 7) * STEP
		data[k + 3] = 200 if s[i] & 1 else 0
		data[k + 2] = s[i + 1]
		i += 2
	version += 1
	return true
