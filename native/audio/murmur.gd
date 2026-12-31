extends Node
## People murmur while their words are on screen: a mouth that stays nearly shut, with the melody and the pauses of the sentence. No words, no
## language. Every line is worked out on another thread the moment somebody says it, so it is exactly as long as the mouth moves and always the
## voice of that person (voices.json, made from the same sex, years and build as the body). Sfx makes this node:
##   Sfx.speak(person, 2.4, "Want to hear it run?")      Sfx.chant(auctioneer, true)     # the second one every frame, it stops when nobody calls
## Only one person speaks at a time. Whoever starts takes the word.
##
## plan(), sing() and level() are art/audio/voice.py, sample for sample. Change both or neither: tests/audio/test_murmur.gd compares them.

const Ears := preload("res://audio/ears.gd")
const VOICES := "res://audio/voices.json"
const DB := -18.0        ## the mix. Lines are made at -23 dB (K-weighted): this keeps them about 4 dB under a ratchet
const NEAR := 2.5        ## meters. Somebody farther off speaks up, but not all the way
const FAR := 40.0
const SHORT := 0.12      ## seconds. Less than this is no sentence

const RATE := 11025
const HOP := 32
const VOWELS: Array[Vector2] = [Vector2(470, 1300), Vector2(400, 1020), Vector2(380, 1820), Vector2(480, 900), Vector2(540, 1650), Vector2(620, 1200)]
const LOCUS: Array[float] = [1050.0, 1450.0, 1750.0]
const SHUT: Array[float] = [0.30, 0.0, 0.55, 0.12]          ## how much voice a consonant lets through: m, a stop, l, a breathy one
const HOLD: Array[float] = [0.030, 0.034, 0.020, 0.042]
const BREATH: Array[float] = [0.05, 0.16, 0.03, 0.34]
const PAUSE := {",": 0.13, ".": 0.22, "!": 0.20, "?": 0.24}
## mood: pitch, range, tempo, how much of a syllable is voiced, attack in seconds, roughness, brightness
const MOODS := {"": [1.0, 1.0, 1.0, 0.90, 0.030, 0.0, 0.0], "happy": [1.05, 1.30, 1.04, 0.90, 0.026, 0.0, 0.10], "annoyed": [0.97, 0.70, 0.95, 0.84, 0.018, 0.12, 0.05],
	"angry": [1.10, 1.50, 1.16, 0.66, 0.008, 0.35, 0.30], "shocked": [1.16, 1.35, 1.06, 0.84, 0.016, 0.0, 0.10]}

class Dice:
	var x := 0
	func _init(seed_: int) -> void:
		x = seed_ & 0x7fffffff
	func one() -> float:
		x = (x * 1103515245 + 12345) & 0x7fffffff
		return (x >> 8) / 8388607.0
	func span(a: float, b: float) -> float:
		return a + (b - a) * one()

## A line made of points in time, read from left to right.
class Track:
	var t := PackedFloat64Array()
	var v := PackedFloat64Array()
	var i := 0
	func add(at: float, value: float) -> void:
		t.append(at)
		v.append(value)
	func at(s: float) -> float:
		var last := t.size() - 1
		while i < last and t[i + 1] <= s:
			i += 1
		if i == last or s <= t[i]:
			return v[i]
		return v[i] + (v[i + 1] - v[i]) * (s - t[i]) / (t[i + 1] - t[i])

## One line of somebody, from the moment it is said.
class Line:
	var who: Node3D
	var sec := 0.0
	var task := -1
	var stream: AudioStreamWAV
	var dropped := false

static var _voices := {}

var line: Line                  ## who has the word now, or null
var _sfx: Node
var _player := AudioStreamPlayer3D.new()
var _old := AudioStreamPlayer3D.new()  ## the one who was interrupted fades out here
var _making: Array[Line] = []
var _look := 0.0
var _chant := 0
var _chant_ago := 9.0

func _ready() -> void:
	_sfx = get_parent()
	process_mode = Node.PROCESS_MODE_PAUSABLE
	for p: AudioStreamPlayer3D in [_player, _old]:
		p.max_distance = FAR
		p.max_db = 0.0
		p.attenuation_filter_cutoff_hz = 7000.0
		p.attenuation_filter_db = -16.0
		p.panning_strength = 0.9
		add_child(p)

func _exit_tree() -> void:
	for l in _making:
		WorkerThreadPool.wait_for_task_completion(l.task)
	_making.clear()

# ---------- who has a voice ----------

## The same person always has the same voice. Somebody the list does not know gets one that belongs to the name alone.
static func voice_of(id: String) -> Dictionary:
	if _voices.is_empty():
		_voices = JSON.parse_string(FileAccess.get_file_as_string(VOICES))
	if _voices.has(id):
		return _voices[id]
	var ids := _voices.keys()
	return _voices[ids[absi(hash(id)) % ids.size()]]

# ---------- saying something ----------

func speak(who: Node3D, sec: float, text := "") -> void:
	hush(0.06)
	if sec < SHORT or not who.is_inside_tree():
		return
	var l := Line.new()
	l.who = who
	l.sec = sec
	var id: String = who.get("id") if who.get("id") else String(who.name)
	var body: Variant = who.get("body")
	var mood: String = body.mood_now if body is Actor else ""
	l.task = WorkerThreadPool.add_task(_make.bind(l, voice_of(id), text, mood, hash(id + "|" + text)), true, "murmur")
	_making.append(l)
	line = l

## Whoever speaks stops.
func hush(fade := 0.06) -> void:
	if line == null:
		return
	line.dropped = true
	line = null
	if _player.playing:
		var p := _player
		_player = _old
		_old = p
		_player.stop()
		create_tween().tween_property(p, "volume_db", -60.0, fade).finished.connect(p.stop)

func talking() -> bool:
	return line != null

static func _make(l: Line, v: Dictionary, text: String, mood: String, seed_: int) -> void:
	var x := murmur(v, text, l.sec, mood, seed_)
	var b := PackedByteArray()
	b.resize(x.size() * 2)
	for i in x.size():
		b.encode_s16(i * 2, int(x[i] * 32767.0))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = RATE
	s.data = b
	l.stream = s

func _process(dt: float) -> void:
	for i in range(_making.size() - 1, -1, -1):
		var l := _making[i]
		if WorkerThreadPool.is_task_completed(l.task):
			WorkerThreadPool.wait_for_task_completion(l.task)
			_making.remove_at(i)
			if not l.dropped and is_instance_valid(l.who) and l.who.is_inside_tree():
				_begin(l)
	if line and line.stream:
		if not _player.playing or not is_instance_valid(line.who) or not line.who.is_inside_tree():
			hush(0.05)
		else:
			_place(dt)
	_chant_ago += dt
	if _chant and (_chant_ago > 0.25 or line):
		_sfx.stop(_chant, 0.06)
		_chant = 0

func _begin(l: Line) -> void:
	_player.stream = l.stream
	_player.volume_db = DB
	_look = 0.0
	_place(0.0)
	var cam := get_viewport().get_camera_3d()
	var away := cam.global_position.distance_to(_player.global_position) if cam else 0.0
	_player.unit_size = clampf(away * 0.7, NEAR, 9.0)
	_player.play()

func _place(dt: float) -> void:
	_player.global_position = head(line.who)
	_look -= dt
	if _look <= 0.0:
		_look = Ears.LOOK
		var b := Ears.bus("Voices", Ears.side_of(_player.global_position))
		if _player.bus != b:
			_player.bus = b

static func head(who: Node3D) -> Vector3:
	return who.call("head_point") if who.has_method("head_point") else who.global_position + Vector3.UP * 1.6

## The auctioneer's chant, in between the lines. Call it every frame while the bidding is open.
func chant(who: Node3D, on: bool) -> void:
	if not on or not is_instance_valid(who):
		_chant_ago = 9.0
		return
	_chant_ago = 0.0
	if _chant == 0 and line == null:
		_chant = _sfx.loop("auction_chant", head(who))

# ---------- the arithmetic: art/audio/voice.py ----------

static func murmur(v: Dictionary, text: String, sec: float, mood := "", seed_ := 1) -> PackedFloat32Array:
	var d := Dice.new(seed_)
	var c := plan(text, sec, v, mood, d)
	return level(sing(c, sec, v, mood, d))

## [[syllables, how it ends], ...]. A comma inside a number is no pause.
static func clauses(text: String) -> Array:
	var out := []
	var n := 0
	var vowel := false
	var low := text.to_lower()
	for i in low.length():
		var c := low[i]
		var after := low[i + 1] if i + 1 < low.length() else " "
		var v := c in "aeiouy"
		if v and not vowel or c >= "0" and c <= "9":
			n += 1
		vowel = v
		var end := "," if c in ",;:" else c if c in ".!?" else ""
		if end and not (after >= "0" and after <= "9"):
			if n:
				out.append([n, end])
				n = 0
			elif out and end in "!?":
				out[-1][1] = end
	if n:
		out.append([n, "."])
	return out if out else [[3, "."]]

## Fewer pauses if there is no time for them: the two shortest neighbors become one.
static func fit(cl: Array, sec: float) -> Array:
	while cl.size() > 1 and (sec - _rests(cl)) / cl.size() < 0.42:
		var k := 0
		for i in cl.size() - 1:
			if cl[i][0] + cl[i + 1][0] < cl[k][0] + cl[k + 1][0]:
				k = i
		cl[k] = [cl[k][0] + cl[k + 1][0], cl[k + 1][1]]
		cl.remove_at(k + 1)
	return cl

static func _rests(cl: Array) -> float:
	var out := 0.0
	for i in cl.size() - 1:
		out += PAUSE[cl[i][1]]
	return out

## Pitch, first and second formant, voice and breath over time, and where the syllables are.
static func plan(text: String, sec: float, v: Dictionary, mood: String, d: Dice) -> Dictionary:
	var m: Array = MOODS.get(mood, MOODS[""])
	var cl := fit(clauses(text), sec)
	var rests := _rests(cl)
	var count := 0
	for c: Array in cl:
		count += c[0]
	var hz := Track.new()
	var f1 := Track.new()
	var f2 := Track.new()
	var av := Track.new()
	var an := Track.new()
	var syl := []
	av.add(0.0, 0.0)
	an.add(0.0, 0.0)
	var t := 0.0
	var base: float = v.pitch * m[0]
	var wide: float = m[1]
	for ci in cl.size():
		var end: String = cl[ci][1]
		var room: float = (sec - rests) * cl[ci][0] / count
		var k := maxi(1, roundi(room * v.tempo * m[2]))
		var w := PackedFloat64Array()
		var beat := 1 if d.one() < 0.5 else 0
		var loud: Array[bool] = []
		for j in k:
			var hit := (j + beat) % 2 == 0 and d.one() < 0.85
			loud.append(hit)
			w.append(d.span(0.78, 1.12) * (1.18 if hit else 1.0) * (1.30 if j == k - 1 else 1.0))
		for again in 4:
			var s := 0.0
			for x in w:
				s += x
			s = room / s
			for j in k:
				w[j] = minf(maxf(w[j] * s, 0.09), 0.22)
		var whole := 0.0
		for x in w:
			whole += x
		var drop := 1.04 - 0.06 * ci / maxi(1, cl.size() - 1)
		for j in k:
			var u := (j + 0.5) / k
			var q := w[j]
			var on: float = q * m[3]
			var p := base * drop * (1.0 + wide * (0.13 - 0.25 * u + (0.15 if loud[j] else -0.05))) * d.span(0.975, 1.025)
			var much := (1.0 if loud[j] else 0.72) * d.span(0.9, 1.05) * (1.0 - 0.22 * u)
			var kind := int(d.one() * 4)
			kind = mini(kind, 3)
			var vo := VOWELS[int(d.one() * 5.999)]
			var lo := LOCUS[int(d.one() * 2.999)]
			var rise := minf(m[4], on * 0.3)
			var last := j == k - 1
			var a := 1.0
			var b := 1.0
			if last:
				match end:
					".": b = 0.78
					"!": a = 1.10; b = 0.82
					",": a = 0.97; b = 1.09
					"?": b = 1.18 + 0.42 * maxf(wide, 0.8)
			hz.add(t, p * (a if last else 0.98))
			hz.add(t + on * 0.45, p * ((a + b) * 0.5 if last else 1.02))
			hz.add(t + on * 0.80, p * b)
			var hold := minf(HOLD[kind], on * 0.3)
			f1.add(t, 260.0)
			f1.add(t + hold, 300.0)
			f1.add(t + on * 0.5, vo.x)
			f1.add(t + on, 330.0)
			f2.add(t, lo)
			f2.add(t + hold, lo)
			f2.add(t + on * 0.5, vo.y)
			f2.add(t + on, (vo.y + 1300.0) * 0.5)
			av.add(t, 0.0 if j == 0 else SHUT[kind] * much * 0.8)
			av.add(t + hold, SHUT[kind] * much)
			av.add(t + hold + rise, much)
			av.add(t + on * 0.72, much * 0.86)
			av.add(t + on, much * (0.0 if last or m[3] < 0.8 else 0.25))
			an.add(t, 0.02)
			an.add(t + hold * 0.7, BREATH[kind])
			an.add(t + hold + rise, 0.05)
			an.add(t + on, 0.03)
			if m[3] < 0.8 and not last:
				av.add(t + q - 0.001, 0.0)
			syl.append(Vector2(t, q))
			t += q
		t += room - whole
		if ci < cl.size() - 1:
			av.add(t, 0.0)
			an.add(t + 0.01, 0.0)
			t += PAUSE[end]
			av.add(t - 0.001, 0.0)
			an.add(t - 0.02, 0.0)
	av.add(sec, 0.0)
	an.add(sec, 0.0)
	return {"hz": hz, "f1": f1, "f2": f2, "av": av, "an": an, "syllables": syl, "clauses": cl}

## One turn of the vocal folds: harmonics that fall off, all in step.
static func pulse(bright: float) -> PackedFloat64Array:
	var e := 1.02 - 0.30 * bright
	var out := PackedFloat64Array()
	out.resize(257)
	for k in range(1, 15):
		var a := pow(k, -e)
		for i in 256:
			out[i] += cos(TAU * k * i / 256.0) * a
	out[256] = out[0]
	return out

## Folds, throat and a mouth that hardly opens. Runs on another thread and touches nothing outside.
static func sing(c: Dictionary, sec: float, v: Dictionary, mood: String, d: Dice) -> PackedFloat32Array:
	var m: Array = MOODS.get(mood, MOODS[""])
	var n := int(sec * RATE)
	var out := PackedFloat32Array()
	out.resize(n)
	var bright := minf(v.bright + m[6], 1.0)
	var rough := minf(v.rough + m[5], 1.0)
	var size: float = v.size
	var airy: float = v.breath
	var tab := pulse(bright)
	var hz: Track = c.hz
	var cf1: Track = c.f1
	var cf2: Track = c.f2
	var cav: Track = c.av
	var can: Track = c.an
	var ph := 0.0
	var cyc := 1.0
	var per := 1.0
	var odd := false
	var wob := 0.0
	var wob2 := 0.0
	var r1 := 0.0
	var r2 := 0.0
	var s1 := 0.0
	var s2 := 0.0
	var q1 := 0.0
	var q2 := 0.0
	var hum := 0.0
	var l1 := 0.0
	var l2 := 0.0
	var va := 0.0
	var na := 0.0
	var hx := 0.0
	var hy := 0.0
	var f := hz.at(0.0)
	var soft := 1.0 - exp(-TAU * (3300.0 + 700.0 * bright) / RATE)
	var low := 1.0 - exp(-TAU * 330.0 / RATE)
	var k3 := exp(-PI * 280.0 / RATE)
	var c1 := 2.0 * k3 * cos(TAU * minf(2550.0 * size, 4900.0) / RATE)
	var c2 := -k3 * k3
	var c0 := 1.0 - c1 - c2
	var k1 := exp(-PI * 120.0 / RATE)
	var k2 := exp(-PI * 190.0 / RATE)
	var a2 := -k1 * k1
	var b2 := -k2 * k2
	var rnd := d.x
	var i := 0
	while i < n:
		var t := float(i) / RATE
		d.x = rnd
		wob += (d.span(-1.0, 1.0) - wob) * 0.06
		wob2 += (wob - wob2) * 0.10
		f += (hz.at(t) - f) * 0.30
		var step := f * (1.0 + 0.035 * wob2) / RATE
		var dv := (cav.at(t) - va) / HOP
		var dn := (can.at(t) * airy - na) / HOP
		var a1 := 2.0 * k1 * cos(TAU * cf1.at(t) * size / RATE)
		var a0 := 1.0 - a1 - a2
		var b1 := 2.0 * k2 * cos(TAU * cf2.at(t) * size / RATE)
		var b0 := 1.0 - b1 - b2
		rnd = d.x
		for j in range(i, mini(i + HOP, n)):
			va += dv
			na += dn
			ph += step * per
			if ph >= 1.0: # the folds close: no two turns are quite alike
				ph -= 1.0
				odd = not odd
				d.x = rnd
				per = 1.0 + d.span(-0.030, 0.030) * (0.25 + rough)
				cyc = 1.0 + d.span(-0.16, 0.16) * (0.2 + rough) - (0.30 * rough if odd else 0.0)
				rnd = d.x
			var x := ph * 256.0
			var k := int(x)
			x -= k
			rnd = (rnd * 1103515245 + 12345) & 0x7fffffff
			var src := (tab[k] + (tab[k + 1] - tab[k]) * x) * va * cyc + (rnd / 1073741824.0 - 1.0) * na
			var y := a0 * src + a1 * r1 + a2 * r2
			r2 = r1
			r1 = y
			var z := b0 * y + b1 * s1 + b2 * s2
			s2 = s1
			s1 = z
			var o := c0 * z + c1 * q1 + c2 * q2
			q2 = q1
			q1 = o
			hum += (src - hum) * low
			o = o * 0.90 + hum * 0.20
			l1 += (o - l1) * soft
			l2 += (l1 - l2) * soft
			hy = l2 - hx + 0.985 * hy
			hx = l2
			out[j] = hy
		i += HOP
	d.x = rnd
	return out

## The same loudness for everybody, measured where there is voice; the few tall peaks are rounded.
static func level(x: PackedFloat32Array, rms := 0.10) -> PackedFloat32Array:
	var e := PackedFloat64Array()
	var top := 0.0
	for i in range(0, x.size() - 255, 256):
		var sum := 0.0
		for j in range(i, i + 256):
			sum += x[j] * x[j]
		e.append(sum / 256.0)
		top = maxf(top, sum / 256.0)
	var all := 0.0
	var on := 0
	for q in e:
		if q > top * 0.03:
			all += q
			on += 1
	if on == 0 or top <= 0.0:
		return x
	var g := rms / sqrt(all / on)
	for i in x.size():
		var y := x[i] * g
		x[i] = y if absf(y) <= 0.5 else signf(y) * (0.5 + 0.35 * tanh((absf(y) - 0.5) / 0.35))
	return x
