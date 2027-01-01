class_name BodyCpu
extends RefCounted
## surface.glsl again in plain GDScript, for runs without a graphics card (headless tests, the balance bot).
## Far too slow to work on a car with, so its maps are small. Same rules, same numbers within a percent or two.

const SHOW := 46.0 / 255.0
const FAINT := 8.0 / 255.0
const STEPS: Array[float] = [51.0, 15.0, 15.0, 15.0, 25.0, 15.0, 15.0, 10.0, 51.0, 51.0, 51.0, 1.0]     ## see PACK in surface.glsl
enum { RUST, FILLER, PRIMER, OLD, COAT, GLOSS, DIRT, SCRATCH, RED, GREEN, BLUE, WET }

var size := 64
var layout: BodyLayout
var maps: Array = []                       # nothing to show
var strokes := 0
var at := PackedVector3Array()             # one entry per texel that has metal on it, in the prototype's axes: x forward, y up, z right
var normal := PackedVector3Array()
var part := PackedInt32Array()
var area := PackedFloat32Array()
var cell := PackedInt32Array()             # which texel that is
var ch: Array[PackedFloat32Array] = []     # twelve channels
var look := {}
var score := PackedFloat32Array()
var hide := PackedFloat32Array()
var cut := [9.0, 9.0, 9.0, 9.0, 9.0]
var _done := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

static func axes(p: Vector3) -> Vector3:
	return Vector3(-p.z, p.y, p.x)

func _init(l: BodyLayout, across: int) -> void:
	layout = l
	size = across
	var known := StringName("cpu%d" % size)
	if l.has_meta(known):                    # finding the texels of a model is the slow part, and it is the same for every car
		var k: Array = l.get_meta(known)
		at = k[0]; normal = k[1]; part = k[2]; area = k[3]; cell = k[4]
		_empty()
		return
	var owner_ := PackedInt32Array()
	owner_.resize(size * size)
	owner_.fill(-1)
	for p in l.pieces:
		var P: PackedVector3Array = p.at
		var N: PackedVector3Array = p.normal
		var U: PackedVector2Array = p.uv2
		var rest: Transform3D = p.rest
		for t in range(0, P.size(), 3):
			var a := U[t] * size
			var b := U[t + 1] * size
			var c := U[t + 2] * size
			var flat := (b - a).cross(c - a)
			if absf(flat) < 1e-7:
				continue
			var texel := (P[t + 1] - P[t]).cross(P[t + 2] - P[t]).length() / absf(flat)
			for y in range(maxi(0, floori(minf(a.y, minf(b.y, c.y)))), mini(size, ceili(maxf(a.y, maxf(b.y, c.y))))):
				for x in range(maxi(0, floori(minf(a.x, minf(b.x, c.x)))), mini(size, ceili(maxf(a.x, maxf(b.x, c.x))))):
					var q := Vector2(x + 0.5, y + 0.5)
					var u := (b - q).cross(c - q) / flat
					var v := (c - q).cross(a - q) / flat
					var w := 1.0 - u - v
					if u < 0.0 or v < 0.0 or w < 0.0 or owner_[y * size + x] >= 0:
						continue
					owner_[y * size + x] = at.size()
					cell.append(y * size + x)
					at.append(axes(rest * (P[t] * u + P[t + 1] * v + P[t + 2] * w)))
					normal.append(axes((rest.basis * (N[t] * u + N[t + 1] * v + N[t + 2] * w)).normalized()))
					part.append(p.part)
					area.append(texel if p.open[t] > 0.5 else 0.0)
	l.set_meta(known, [at, normal, part, area, cell])
	_empty()

func _empty() -> void:
	for i in 12:
		var f := PackedFloat32Array()
		f.resize(at.size())
		ch.append(f)

func video_memory() -> int:
	return 0

# ---------------------------------------------------------------- noise, the same bits as the prototype and the shader
static func hash3(x: int, y: int, z: int, s: int) -> float:
	var h := ((x * 374761393) ^ (y * 668265263) ^ (z * 2147483647) ^ (s * 1274126177)) & 0xffffffff
	h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
	return ((h ^ (h >> 16)) >> 8) / 16777216.0

static func noise3(p: Vector3, s: int) -> float:
	var i := floori(p.x)
	var j := floori(p.y)
	var k := floori(p.z)
	var u := smoothstep(0.0, 1.0, p.x - i)
	var v := smoothstep(0.0, 1.0, p.y - j)
	var w := smoothstep(0.0, 1.0, p.z - k)
	var a := lerpf(lerpf(hash3(i, j, k, s), hash3(i + 1, j, k, s), u), lerpf(hash3(i, j + 1, k, s), hash3(i + 1, j + 1, k, s), u), v)
	var b := lerpf(lerpf(hash3(i, j, k + 1, s), hash3(i + 1, j, k + 1, s), u), lerpf(hash3(i, j + 1, k + 1, s), hash3(i + 1, j + 1, k + 1, s), u), v)
	return lerpf(a, b, w)

static func bump(d: float, w: float) -> float:
	return exp(-(d * d) / (w * w))

# ---------------------------------------------------------------- what a texel counts as
func painted(i: int) -> bool: return ch[OLD][i] > 0.5 or ch[COAT][i] > 0.5
func covered(i: int) -> bool: return painted(i) or ch[FILLER][i] > 0.5
func is_primer(i: int) -> bool: return not painted(i) and ch[PRIMER][i] > 0.5
func is_bare(i: int) -> bool: return not painted(i) and ch[PRIMER][i] <= 0.5
func unsealed(i: int) -> bool: return ch[COAT][i] > 0.5 and ch[OLD][i] <= 0.5 and ch[PRIMER][i] <= 0.5
func color(i: int) -> Color: return Color(ch[RED][i], ch[GREEN][i], ch[BLUE][i])
func paint_over(i: int, c: Color, keep: float) -> void:
	ch[RED][i] = lerpf(c.r, ch[RED][i], keep); ch[GREEN][i] = lerpf(c.g, ch[GREEN][i], keep); ch[BLUE][i] = lerpf(c.b, ch[BLUE][i], keep)
static func apart(a: Color, b: Color) -> float:
	return clampf(Vector3(a.r - b.r, a.g - b.g, a.b - b.b).length() * 6.0, 0.0, 1.0)
func is_fresh(i: int) -> bool: return ch[COAT][i] > 0.5 and apart(color(i), look.paint) < 0.5
func _give(i: int, d: Dictionary) -> void:
	for k: int in d:
		ch[k][i] = d[k]

# ---------------------------------------------------------------- what BodySurface calls
func describe(c: Dictionary) -> void:
	look = c

func _cuts(values: PackedFloat32Array, weights: PackedFloat32Array, shares: Array) -> Array:
	var order := range(values.size())
	order.sort_custom(func(a: int, b: int) -> bool: return values[a] > values[b])
	var all := 0.0
	for w in weights:
		all += w
	var out := []
	var goal := 0.0
	var seen := 0.0
	var k := 0
	for s: float in shares:
		goal += s * all
		if goal <= 0.0:
			out.append(9.0)
			continue
		while k < order.size() and seen + weights[order[k]] < goal:
			seen += weights[order[k]]
			k += 1
		out.append(values[order[mini(k, order.size() - 1)]] if not order.is_empty() else 9.0)
	return out

## The last few cars as they were found, because saving and loading need them again.
func generate(c: Dictionary) -> void:
	look = c
	var known := StringName("made%d" % size)
	var made: Dictionary = layout.get_meta(known, {})
	var id := var_to_str(c)
	if not made.has(id):
		_generate(c)
		if made.size() > 12:
			made.erase(made.keys()[0])
		made[id] = [score.duplicate(), hide.duplicate(), cut.duplicate(), ch.map(func(f: PackedFloat32Array) -> PackedFloat32Array: return f.duplicate())]
		layout.set_meta(known, made)
		return
	var m: Array = made[id]
	score = m[0].duplicate()
	hide = m[1].duplicate()
	cut = m[2].duplicate()
	for i in 12:
		ch[i] = (m[3][i] as PackedFloat32Array).duplicate()

func _generate(c: Dictionary) -> void:
	var s: int = c.seed
	var n := at.size()
	score.resize(n)
	hide.resize(n)
	for i in n:
		var p := at[i]
		var arch := maxf(bump(Vector2(p.x - c.front_axle, p.y - c.wheel).length() - c.arch, 0.1), bump(Vector2(p.x - c.rear_axle, p.y - c.wheel).length() - c.arch, 0.13) * 1.1)
		var place := maxf(maxf(maxf(arch, bump(p.y - c.sill, 0.13)), maxf(bump(p.x - c.nose, 0.14) * 0.45, bump(p.x - c.tail, 0.16) * 0.7)), bump(absf(p.z) - c.width * 0.36, 0.05) * 0.35 if p.y > c.height - 0.09 else 0.0)
		var fine := noise3(p * 21.0, s + 2)
		score[i] = place * 0.75 + noise3(p * 2.6, s) * 0.7 + noise3(p * 7.0, s + 1) * 0.45 + fine * 0.28 + (noise3(p * 70.0, s + 4) - 0.5) * 0.10
		hide[i] = noise3(p * 1.3 + Vector3(40, 0, 0), s + 3) + fine * 0.05
	cut = _cuts(score, area, c.share)
	var v2 := PackedFloat32Array()
	var w2 := PackedFloat32Array()
	for i in n:
		if score[i] > cut[0]:
			v2.append(hide[i])
			w2.append(area[i])
	cut.append(_cuts(v2, w2, [c.cover])[0])
	for i in n:
		var p := at[i]
		var over: float = score[i] - cut[0]
		var up := maxf(0.0, normal[i].y)
		var fine := noise3(p * 21.0, s + 2)
		var chalk := clampf(c.age * (0.35 + 0.75 * up) + (noise3(p * 3.1, s + 11) * 0.6 + noise3(p * 9.0, s + 12) * 0.4 - 0.5) * 0.5 * c.age, 0.0, 1.0)
		var odd: bool = part[i] == c.odd_part
		var col: Color = c.odd if odd else c.color
		_give(i, {RUST: 1.0 - 0.765 * exp(-over * 4.0) if over > 0.0 else (over + 0.05) * 700.0 / 255.0 if over > -0.05 else 0.0,
			FILLER: 0.0, PRIMER: clampf(0.58 - over * 10.0, 0.0, 1.0), OLD: clampf(0.5 - over * 10.0, 0.0, 1.0), COAT: 0.0,
			GLOSS: clampf(0.97 - chalk * 0.9, 0.04, 1.0), SCRATCH: clampf(c.age * 0.35 * noise3(p * 2.2, s + 13), 0.0, 0.3), WET: 0.0, RED: col.r, GREEN: col.g, BLUE: col.b})
		if over > -0.045 and hide[i] > cut[4]:
			_give(i, {OLD: 1.0, PRIMER: 0.0, FILLER: 200.0 / 255.0, SCRATCH: 0.12, RED: c.color.r, GREEN: c.color.g, BLUE: c.color.b})
		if score[i] <= cut[0] and score[i] > cut[3] and cut[3] < 8.0:
			_give(i, {RUST: 0.0, FILLER: 0.0, OLD: 0.0, PRIMER: 0.0, SCRATCH: 0.2, GLOSS: 0.35})
			if score[i] <= cut[1]:
				ch[PRIMER][i] = 1.0
				if score[i] <= cut[2]:
					_give(i, {COAT: 0.75, RED: c.paint.r, GREEN: c.paint.g, BLUE: c.paint.b})
		var grime := noise3(p * 4.0, s + 7) * 0.7 + noise3(Vector3(p.x * 15.0, p.y * 9.0, p.z * 15.0), s + 8) * 0.4 + bump(p.y - c.sill, 0.35) * 0.7 + up * 0.15
		ch[DIRT][i] = clampf((grime * (0.35 + c.dirt) - 0.42) * 260.0 / 255.0 * (0.4 + c.dirt), 0.0, 1.0)

func brush(b: Dictionary) -> void:
	strokes += 1
	var from := axes(b.from)
	var line := axes(b.to) - from
	var out := axes(b.normal)
	var r2: float = b.radius * b.radius
	var power: float = b.power
	var parts: PackedInt32Array = b.parts
	for i in at.size():
		var q := at[i] - from
		q -= line * clampf(q.dot(line) / maxf(line.length_squared(), 1e-9), 0.0, 1.0)
		var dist := q.length_squared()
		if dist > r2 or normal[i].dot(out) < -0.35 or (parts[mini(part[i] >> 5, 2)] & (1 << (part[i] & 31))) == 0:
			continue
		var fall := 1.0 - dist / r2
		var grit := hash3(cell[i] % size, cell[i] / size, 0, 77 + strokes)
		var changed := 0.0
		var rust := ch[RUST][i]
		var was_rusty := rust > SHOW and not covered(i)
		var was_bare := is_bare(i)
		var was_primer := is_primer(i)
		var was_filler := ch[FILLER][i]
		var was_dirt := ch[DIRT][i]
		match int(b.tool):
			0:
				ch[DIRT][i] = maxf(0.0, was_dirt - power * (0.4 + fall))
				changed = was_dirt - ch[DIRT][i]
				ch[WET][i] = 1.0
			1:
				var bite := power * (0.35 + fall)
				var strip := (covered(i) or fall > 0.25) if rust > FAINT else fall > 0.55
				if rust > FAINT:
					var left := maxf(0.0, rust - bite * 300.0 / 255.0)
					ch[RUST][i] = 0.0 if left <= FAINT else left
					changed += rust - ch[RUST][i]
				if strip:
					var film := maxf(maxf(ch[COAT][i], ch[OLD][i]), maxf(ch[PRIMER][i], ch[FILLER][i]))
					var take := power * 3.2 * (0.5 + fall)
					for k: int in [COAT, OLD, PRIMER]:
						var t := minf(ch[k][i], take)
						ch[k][i] -= t
						take -= t
					ch[FILLER][i] -= minf(ch[FILLER][i], take * 0.6)
					changed += (0.25 if rust > FAINT else 0.5) * (film - maxf(maxf(ch[COAT][i], ch[OLD][i]), maxf(ch[PRIMER][i], ch[FILLER][i])))
				if rust > FAINT or strip:
					_give(i, {DIRT: maxf(0.0, was_dirt - bite * 6.0), SCRATCH: lerpf(ch[SCRATCH][i], 1.0, minf(1.0, bite * 5.0)), GLOSS: lerpf(ch[GLOSS][i], 0.3, minf(1.0, bite * 5.0))})
			2:
				var bite := power * (0.3 + fall)
				if rust > 0.0 and not covered(i):
					ch[RUST][i] = maxf(0.0, rust - bite * (0.10 if rust > SHOW else 0.5))
				if ch[COAT][i] > 0.8:
					ch[COAT][i] = maxf(0.8, ch[COAT][i] - bite * 0.8)
				ch[COAT][i] -= minf(ch[COAT][i], bite * 0.10)
				if ch[COAT][i] < 0.02:
					ch[OLD][i] -= minf(ch[OLD][i], bite * 0.10)
					if ch[OLD][i] < 0.02:
						ch[PRIMER][i] -= minf(ch[PRIMER][i], bite * 0.06)
						if ch[PRIMER][i] < 0.02:
							ch[FILLER][i] = maxf(0.0, ch[FILLER][i] - bite * 0.12)
				var m := minf(1.0, bite * 2.5)
				changed = absf(0.35 - ch[SCRATCH][i]) * m + absf(0.5 - ch[GLOSS][i]) * m
				_give(i, {SCRATCH: lerpf(ch[SCRATCH][i], 0.35, m), GLOSS: lerpf(ch[GLOSS][i], 0.5, m), DIRT: maxf(0.0, was_dirt - bite * 2.0)})
			3:
				if (not painted(i) or ch[SCRATCH][i] > 0.25) and fall > 0.05:
					ch[FILLER][i] = minf(1.0, was_filler + power * 1.6 * fall * (0.7 + 0.6 * grit))
					var bare := 1.0 - clampf(ch[FILLER][i] * 4.0, 0.0, 1.0)
					for k: int in [COAT, OLD, PRIMER]:
						ch[k][i] = minf(ch[k][i], bare)
					_give(i, {SCRATCH: lerpf(ch[SCRATCH][i], 1.0, minf(1.0, power * 5.0)), GLOSS: lerpf(ch[GLOSS][i], 0.15, minf(1.0, power * 5.0)), DIRT: maxf(0.0, was_dirt - power * 5.0)})
					changed = clampf(ch[FILLER][i] * 2.0, 0.0, 1.0) - clampf(was_filler * 2.0, 0.0, 1.0)
			4:
				var keyed := painted(i) and ch[SCRATCH][i] > 0.25
				if (keyed or (not painted(i) and (rust <= SHOW or was_filler > 0.5))) and fall > 0.15:
					var add := power * 3.0 * fall * (0.55 + 0.9 * grit)
					if keyed:
						if ch[PRIMER][i] > 0.95 and ch[OLD][i] > 0.5:
							ch[PRIMER][i] = 0.0
						ch[PRIMER][i] = minf(0.5, ch[PRIMER][i] + add)
						if ch[PRIMER][i] >= 0.5:
							_give(i, {OLD: 0.0, COAT: 0.0, PRIMER: 0.55})
					else:
						ch[PRIMER][i] = minf(1.0, ch[PRIMER][i] + add)
						ch[OLD][i] = minf(ch[OLD][i], 0.4)
					if ch[PRIMER][i] > 0.5 and was_filler <= 0.5:
						ch[RUST][i] = 0.0
					_give(i, {DIRT: maxf(0.0, was_dirt - add * 3.0), SCRATCH: ch[SCRATCH][i] * (1.0 - minf(0.8, add * 0.5)), GLOSS: lerpf(ch[GLOSS][i], 0.35, minf(1.0, add * 3.0))})
					changed = 1.0 if is_primer(i) and not was_primer else 0.0
			5:
				var add := power * 3.0 * pow(fall, 1.3) * (0.45 + 1.1 * grit)
				var then := ch[COAT][i] > 0.5 and apart(color(i), b.color) < 0.5
				var clear := 1.0 - clampf(ch[COAT][i] * 2.0, 0.0, 1.0)
				var best := clampf(b.gloss - ch[SCRATCH][i] * 0.55 - was_dirt * 0.8 - (0.35 if was_rusty else 0.0), 0.05, 1.0)
				ch[COAT][i] = minf(1.0, ch[COAT][i] + add)
				var over := 1.0 - minf(1.0, add * 2.0)
				paint_over(i, b.color, minf((1.0 - clampf(ch[COAT][i] * 2.0, 0.0, 1.0)) / clear, over) if clear > 0.01 else over)
				_give(i, {GLOSS: lerpf(ch[GLOSS][i], best, minf(1.0, add * 2.5)), SCRATCH: ch[SCRATCH][i] * (1.0 - minf(0.9, add * 0.7)), DIRT: maxf(0.0, was_dirt - add * 3.0)})
				changed = 1.0 if not then and ch[COAT][i] > 0.5 and apart(color(i), b.color) < 0.5 else 0.0
			6:
				if painted(i):
					var rub := power * (0.3 + fall)
					var gloss := ch[GLOSS][i]
					_give(i, {SCRATCH: clampf(ch[SCRATCH][i] + rub * (was_dirt * 0.8 if was_dirt > 0.15 else -0.9), 0.0, 1.0), GLOSS: minf(1.0, gloss + rub * 0.8 * (1.02 - gloss) * (0.1 if was_dirt > 0.15 else 1.0)), DIRT: maxf(0.0, was_dirt - rub * 0.4)})
					changed = maxf(0.0, ch[GLOSS][i] - gloss)
		var a := area[i] * 1e8
		_done[0] += changed * a
		_done[2] += a
		_done[5] += was_dirt * a
		_done[1 if was_rusty else (6 if was_filler > 0.5 else 3) if was_bare else 7 if was_primer else 4] += a

func take_strokes() -> PackedInt64Array:
	var out := PackedInt64Array(_done)
	_done.fill(0.0)
	return out

func take_strokes_later(done: Callable) -> void:
	done.call(take_strokes())

func measure(odd_part: int) -> PackedFloat32Array:
	var m := PackedFloat32Array()
	m.resize(16)
	for i in at.size():
		var w := area[i]
		var rust := ch[RUST][i]
		var rusty := rust > SHOW and not covered(i)
		var bare := is_bare(i) and not rusty
		var primer := is_primer(i)
		var fresh := is_fresh(i)
		var odd := part[i] == odd_part and ch[OLD][i] > 0.5 and ch[COAT][i] <= 0.5
		m[0] += w
		if rusty: m[1] += w
		elif rust > SHOW: m[2] += w
		if bare: m[3] += w
		if primer: m[4] += w
		if fresh: m[5] += w
		elif painted(i): m[6] += w
		if odd: m[7] += w
		m[8] += ch[DIRT][i] * w
		if ch[FILLER][i] > 0.2: m[9] += w
		if rusty: m[10] += (0.25 + rust) * w
		if bare: m[11] += w
		if rusty or is_bare(i) or primer or odd: m[12] += w
		if not fresh: m[13] += w
		if painted(i): m[14] += ch[GLOSS][i] * w
		if ch[COAT][i] > 0.88: m[15] += w
	return m

func measure_later(odd_part: int, done: Callable) -> void:
	done.call(measure(odd_part))

func night(s: int) -> void:
	for i in at.size():
		if unsealed(i) and ch[RUST][i] <= SHOW:
			ch[RUST][i] += 5.0 / 255.0
		elif ch[RUST][i] > SHOW and covered(i):
			if noise3(at[i] * 9.0, s) + (noise3(at[i] * 60.0, s + 1) - 0.5) * 0.06 > (0.74 if unsealed(i) else 0.86):
				_give(i, {OLD: 0.0, COAT: 0.0, PRIMER: 0.0, FILLER: 0.0, GLOSS: 0.2})

func dry(amount: float) -> void:
	for i in at.size():
		ch[WET][i] = maxf(0.0, ch[WET][i] - amount)

func finish(tool_: int, share: float, everything: bool, odd_part: int) -> void:
	var need := PackedFloat32Array()
	var where := PackedFloat32Array()
	for i in at.size():
		var rusty := ch[RUST][i] > SHOW and not covered(i)
		var n := 0.0
		match tool_:
			0: n = ch[DIRT][i]
			1: n = 0.25 + ch[RUST][i] if rusty else 0.0
			2: n = 1.0 if is_bare(i) and (ch[RUST][i] <= SHOW or ch[FILLER][i] > 0.5) else 0.0
			3: n = (0.0 if is_fresh(i) else 1.0) if everything else (1.0 if rusty or is_bare(i) or is_primer(i) or (part[i] == odd_part and ch[OLD][i] > 0.5 and not is_fresh(i)) else 0.0)
		need.append(n)
		where.append(at[i].x)
	var weight := PackedFloat32Array()
	for i in at.size():
		weight.append(need[i] * area[i])
	var line: float = -1e9 if share >= 0.9999 else _cuts(where, weight, [share])[0]
	for i in at.size():
		if need[i] <= 0.0 or where[i] < line:
			continue
		match tool_:
			0: ch[DIRT][i] = 0.0
			1: _give(i, {RUST: 0.0, OLD: 0.0, COAT: 0.0, PRIMER: 0.0, FILLER: 0.0, DIRT: 0.0, SCRATCH: 0.8, GLOSS: 0.3})
			2:
				_give(i, {PRIMER: 1.0, OLD: 0.0, DIRT: 0.0, SCRATCH: 0.25, GLOSS: 0.35})
				if ch[FILLER][i] <= 0.5:
					ch[RUST][i] = 0.0
			3: _give(i, {GLOSS: clampf(look.gloss - 0.3 * ch[SCRATCH][i] - 0.3 * ch[DIRT][i], 0.1, 1.0), COAT: 0.72, RED: look.paint.r, GREEN: look.paint.g, BLUE: look.paint.b, DIRT: 0.0, SCRATCH: ch[SCRATCH][i] * 0.3})

func set_paint(c: Color, gloss: float) -> void:
	look.paint = c
	look.gloss = gloss

func read() -> Array[PackedByteArray]:
	var out: Array[PackedByteArray] = []
	for m in 3:
		var b := PackedByteArray()
		b.resize(size * size * 4)
		for i in at.size():
			for c in 4:
				b[cell[i] * 4 + c] = int(ch[m * 4 + c][i] * 255.0 + 0.5)
		out.append(b)
	return out

func read_later(done: Callable) -> void:
	done.call_deferred(read())

func pack(c: Dictionary) -> PackedByteArray:
	var found := BodyCpu.new(layout, size)
	found.generate(c)
	var out := PackedByteArray()
	out.resize(size * size * 12)
	for k in 12:
		if k == WET:
			continue
		for i in at.size():
			if absf(ch[k][i] - found.ch[k][i]) > 2.5 / 255.0:
				out[k * size * size + cell[i]] = 1 + int(roundf(ch[k][i] * STEPS[k]) * 254.0 / STEPS[k] + 0.5)
	return out

func unpack(data: PackedByteArray, across: int) -> void:
	for k in 12:
		for i in at.size():
			var x := int((cell[i] % size + 0.5) * across / size)
			var y := int((cell[i] / size + 0.5) * across / size)
			var b := data[k * across * across + y * across + x]
			if b > 0:
				ch[k][i] = (b - 1) / 254.0
