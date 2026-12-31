class_name EngineVoice
extends Node3D
## An engine you can diagnose by ear. Add it to a car, set `layout` and `faults`, call start().
##
## Loops of whole engine cycles, recorded at several speeds, play together with their mix rate set so that pitch 1.0 is 1000 rpm. So one number
## moves everything, speeds crossfade in phase, and a knock stays on its cylinder. Godot's mixer does the work, nothing is generated in script.
## Each group of sounds has a place in the car: walk around it and the exhaust, the belt and the sump are where they should be.

signal caught   ## it fired up
signal stopped  ## it is still again, for whatever reason

enum State {OFF, CRANKING, CATCHING, RUNNING, DYING}

const TABLE := "res://audio/engines.json"
const FILE_RATE := 44100
const SILENT := -70.0
const Ears := preload("res://audio/ears.gd")
const UNDER_HOOD: Array[String] = ["bay", "top", "belt", "starter"] ## the sump, the pipes and the wheels are heard from below, hood or not

## Which fault you hear, and through which symptom. "sure" faults always make the noise. The others only when the car shows the symptom.
const CAUSES := {
	"knock": {"bigEnd": true, "heatShield": true}, "tick": {"tappets": true, "manifold": true}, "squeal": {"belt": true, "waterPump": false},
	"roughIdle": {"plugs": true, "burntValve": true, "vacuumLeak": true}, "slowCrank": {"battery": true, "starter": true, "alternator": false},
	"blowing": {"exhaust": true, "manifold": false}, "crunch": {"synchro": true, "clutchCable": true}, "hum": {"bearing": true, "tires": false},
	"judder": {"discs": true}, "clonk": {"bushes": true, "exhaust": false}, "bouncy": {"shocks": true}}

@export_enum("i2", "i4", "i6", "v8") var layout := "i4": set = set_layout
## Fault ids from the simulation. Symptom ids (knock, tick, squeal...) may be in the list too: they say which "sometimes" noises this car makes,
## and on their own they pick the usual cause.
@export var faults: Array[String] = []: set = set_faults
## 1 sound, 0 rusted through. The fault "exhaust" already counts as 0.15.
@export_range(0.0, 1.0) var exhaust_condition := 1.0
@export var volume_db := 0.0
## Where things are, in the car's own space. Front is -Z.
@export var places := {"exhaust": Vector3(0.45, 0.28, 2.0), "bay": Vector3(0, 0.75, -1.45), "top": Vector3(0, 0.85, -1.4), "bottom": Vector3(0, 0.30, -1.4),
	"belt": Vector3(0, 0.6, -1.85), "under": Vector3(0.25, 0.22, 0.2), "starter": Vector3(0.2, 0.4, -1.2), "wheel": Vector3(-0.72, 0.3, 1.25), "brake": Vector3(-0.72, 0.3, -1.3)}

## What the engine should turn at. 0: it idles. The voice follows with the weight of a flywheel.
var rpm := 0.0
## How hard it works, 0 closed throttle, 1 floored.
@warning_ignore("shadowed_global_identifier")
var load := 0.0
var wheel_speed := 0.0 ## m/s, for tires, bearings and brakes
var brake := 0.0       ## 0..1
var lid := Callable()  ## () -> float: how far the lid over the engine is open, 0..1. Without one it counts as open
var state := State.OFF

static var wet := 0.0 ## the road, 0 to 1. The weather sets it
static var _info := {}
static var _cycles := {}

var _on := {}          ## noise -> strength
var _groups := {}      ## place -> {"player", "sync", "layers": [{"name", "first", "at", "trim", "now"}]}
var _steady := {}      ## id -> AudioStreamPlayer3D
var _now := 0.0
var _load := 0.0
var _clock := 0.0
var _until := 0.0
var _overrun := 0.0
var _turn := 0.0
var _drag := 0.0       ## how fast the revs are rising, 0..1: belts slip then
var _cold := 0.0
var _will := true
var _blip := {}
var _solo := ""
var _rolling := false
var _ways := {}        ## the buses that muffle this engine, see ears.gd
var _look := 0.0
var _noise := FastNoiseLite.new()

static func info() -> Dictionary:
	if _info.is_empty():
		_info = JSON.parse_string(FileAccess.get_file_as_string(TABLE))
	return _info

func _ready() -> void:
	AudioBuses.ensure()
	_noise.frequency = 1.0
	_noise.seed = randi()
	_build()

func set_layout(v: String) -> void:
	if v == layout and not _groups.is_empty():
		return
	layout = v if info().kinds.has(v) else "i4"
	if is_node_ready():
		_build()

func set_faults(v: Array[String]) -> void:
	faults = v
	if is_node_ready():
		_build()

## The same from any array, for data that comes out of JSON. Changing `faults` in place does nothing on a running engine: set it, or call this.
func set_faults_from(list: Array) -> void:
	var v: Array[String] = []
	v.assign(list)
	faults = v

func idle_rpm() -> float:
	return info().idle[layout]

## What it turns at right now, wobble included.
func current_rpm() -> float:
	return _now

func running() -> bool:
	return state == State.RUNNING or state == State.CATCHING

# ---------- what is wrong with it ----------

func _listed(symptom: String) -> Array[String]:
	var out: Array[String] = []
	var told := false # the list names symptoms, so a "sometimes" noise has to be named
	for f in faults:
		told = told or CAUSES.has(f)
	for f: String in CAUSES[symptom]:
		if f in faults and (CAUSES[symptom][f] or not told or symptom in faults):
			out.append(f)
	if out.is_empty() and symptom in faults:
		out.append(CAUSES[symptom].keys()[0])
	return out

func _diagnose() -> void:
	_on = {}
	for s: String in CAUSES:
		for f in _listed(s):
			match f:
				"bigEnd": _on.knock = 1.0
				"heatShield": _on.shield = 1.0
				"tappets": _on.tick = 1.0
				"manifold":
					_on.leak = 1.0
					if s == "blowing":
						_on.blow = maxf(_on.get("blow", 0.0), 0.45)
				"belt": _on.squeal = 1.0
				"waterPump":
					_on.squeal = maxf(_on.get("squeal", 0.0), 0.5)
				"plugs": _on.miss = 1.0
				"burntValve": _on.one = 1.0
				"vacuumLeak":
					_on.hiss = 1.0
					_on.hunt = 1.0
				"battery", "alternator", "starter":
					_on.slow = 1.0
					if f == "starter":
						_on.grind = 1.0
				"exhaust":
					if s == "blowing":
						_on.blow = 1.0
					else:
						_on.clonk = 1.0
				"bearing": _on.bearing = 1.0
				"tires": _on.howl = 1.0
				"discs": _on.judder = 1.0
				"bushes": _on.clonk = 1.0
				"shocks": _on.bounce = 1.0
				_: _on.crunch = 1.0
	if "waterPump" in faults:
		_on.pump = 1.0 # a dry bearing grumbles even when the belt keeps quiet

# ---------- building ----------

static func _cycle(id: String, at_rpm: int) -> AudioStream:
	if not _cycles.has(id):
		var s := SoundBank.stream("engine/%s.wav" % id) as AudioStreamWAV
		if s:
			s.mix_rate = roundi(FILE_RATE * 1000.0 / at_rpm)
			s.loop_mode = AudioStreamWAV.LOOP_FORWARD
			if s.loop_end <= 0:
				s.loop_end = roundi(s.get_length() * s.mix_rate)
		_cycles[id] = s
	return _cycles[id]

func _build() -> void:
	var was := state
	_diagnose()
	for g: Dictionary in _groups.values():
		if was == State.OFF:
			g.player.queue_free()
		else: # a repair with the engine on: the old sound goes when the new one is there
			get_tree().create_timer(0.06, false).timeout.connect(g.player.queue_free)
	_groups.clear()
	var want := {"exhaust": ["exh_lo", "exh_hi"], "bay": ["bay_lo", "bay_hi"], "top": [], "bottom": [], "belt": [], "under": ["blow"]}
	if _on.has("miss") or _on.has("hunt"):
		want.exhaust.append_array(["miss_lo", "miss_hi"])
	if _on.has("one"):
		want.exhaust.append_array(["one_lo", "one_hi"])
	for l: Array in [["tick", "top"], ["leak", "top"], ["knock", "bottom"], ["pump", "belt"], ["shield", "under"]]:
		if _on.has(l[0]):
			want[l[1]].append(l[0])
	for place: String in want:
		if not want[place].is_empty():
			_groups[place] = _group(place, want[place])
	if was != State.OFF:
		_run_groups(true)
	if was != State.CRANKING:
		_mix()

func _group(place: String, names: Array) -> Dictionary:
	var sync := AudioStreamSynchronized.new()
	var layers: Array[Dictionary] = []
	var count := 0
	for layer: String in names:
		var kind := "any" if info().kinds.any.has(layer) else layout
		var l := {"name": layer, "first": count, "at": PackedFloat32Array(), "trim": PackedFloat32Array(), "now": PackedFloat32Array()}
		for r: float in info().kinds[kind][layer]:
			var id := "%s_%s_%d" % [kind, layer, r]
			l.at.append(log(r))
			l.trim.append(-20.0 - info().level.get(id, -20.0))
			l.now.append(SILENT)
			sync.stream_count = count + 1
			sync.set_sync_stream(count, _cycle(id, int(r)))
			sync.set_sync_stream_volume(count, SILENT)
			count += 1
		layers.append(l)
	assert(count <= AudioStreamSynchronized.MAX_STREAMS)
	var p := _player(place, 4.0 if place == "exhaust" else 2.6, 110.0 if place in ["exhaust", "under"] else 60.0)
	p.stream = sync
	return {"player": p, "sync": sync, "layers": layers}

func _player(place: String, near: float, far: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.set_meta("place", place)
	p.bus = _bus_of(place)
	p.position = places.get(place, Vector3.ZERO)
	p.unit_size = near
	p.max_distance = far
	p.max_db = 0.0
	p.attenuation_filter_cutoff_hz = 6000.0
	p.attenuation_filter_db = -14.0
	add_child(p)
	return p

func _bus_of(place: String) -> String:
	return "Engines" if _ways.is_empty() else _ways.hood_bus if place in UNDER_HOOD else _ways.bus

# ---------- what stands between it and you ----------

func _take_ways() -> void:
	var w: Dictionary = Ears.engine_ways(self)
	if w.is_empty() or w.bus == _ways.get("bus", ""):
		return
	_ways = w
	_hear()
	_ways.all.jump() # it was silent until now
	_ways.hood.jump()
	_rewire()

## Another engine needs the buses, and this one stands still.
func lose_ways() -> void:
	_ways = {}
	_rewire()

func _rewire() -> void:
	for p: Node in get_children():
		if p is AudioStreamPlayer3D:
			p.bus = _bus_of(p.get_meta("place", ""))

## Your own engine is carried into the cabin by the car itself, so your doors change nothing about it. A stethoscope hears through any hood.
func _hear() -> void:
	_ways.all.goal = Vector2.ZERO if Ears.seat() == get_parent() else Ears.loss(global_position)
	_ways.hood.goal = Vector2.ZERO if _solo != "" else Ears.through(Ears.HOOD, clampf(lid.call(), 0.0, 1.0) if lid.is_valid() else 1.0)

func _run_groups(on: bool) -> void:
	for g: Dictionary in _groups.values():
		if on and not g.player.playing:
			for l: Dictionary in g.layers:
				for i in l.now.size():
					l.now[i] = SILENT
					g.sync.set_sync_stream_volume(l.first + i, SILENT)
			g.player.pitch_scale = maxf(_now, 60.0) / 1000.0
			g.player.volume_db = volume_db
			g.player.play()
		elif not on:
			g.player.stop()

## A loop that is not tied to the engine's turning. db below SILENT + 1 stops it.
func _hold(id: String, place: String, db: float, pitch := 1.0) -> void:
	var p: AudioStreamPlayer3D = _steady.get(id)
	if db <= SILENT + 1.0:
		if p and p.playing:
			p.stop()
		return
	if p == null:
		var e := SoundBank.entry(id)
		p = _player(place, e.get("near", 3.0), e.get("far", 50.0))
		p.stream = SoundBank.pick(id)
		_steady[id] = p
	p.volume_db = db + SoundBank.entry(id).get("db", 0.0) + volume_db
	p.pitch_scale = clampf(pitch, 0.05, 4.0)
	if not p.playing:
		p.play(randf() * p.stream.get_length() * 0.9 if not id.begins_with("crank") else 0.0)

func _once(id: String, place: String, db := 0.0, pitch := 1.0) -> float:
	var s := SoundBank.pick(id)
	if s == null:
		return 0.0
	var e := SoundBank.entry(id)
	var p := _player(place, e.get("near", 3.0), e.get("far", 50.0))
	p.stream = s
	p.volume_db = e.get("db", -10.0) + db + volume_db
	p.pitch_scale = pitch * randf_range(0.97, 1.03)
	p.finished.connect(p.queue_free)
	p.play()
	return s.get_length() / p.pitch_scale

# ---------- the key ----------

## Turns the key. Returns the seconds until it fires. will_catch false: it cranks, gives up and goes quiet.
func start(will_catch := true) -> float:
	if state != State.OFF and state != State.DYING:
		return 0.0
	_run_groups(false)
	_take_ways()
	var slow := _on.has("slow")
	_will = will_catch
	state = State.CRANKING
	_clock = 0.0
	_until = (randf_range(2.3, 3.1) if slow else randf_range(0.75, 1.15)) * (1.0 if will_catch else 1.7)
	_now = 60.0
	_quit_crank()
	_run_groups(true) # silent until it fires. A player starts a frame or more after play(), and that would be a hole in the sound
	_once("starter_grind" if _on.has("grind") and randf() < 0.7 else "starter_engage", "starter")
	return _until

## Key off. It runs down over its last compressions.
func turn_off() -> void:
	_die("engine_stop", 0.0)

## Too little gas, too much clutch: it shudders and dies.
func stall() -> void:
	_die("engine_stall", 0.35)

## Only a click: a battery with nothing left.
func click() -> void:
	_once("starter_click", "starter")

func _die(sound: String, shudder: float) -> void:
	if state == State.CRANKING:
		_quit_crank()
		_run_groups(false)
		state = State.OFF
		_now = 0.0
		stopped.emit()
	elif running():
		state = State.DYING
		_clock = 0.0
		_until = 0.22 + shudder
		_blip = {}
		if shudder > 0.0:
			get_tree().create_timer(shudder * 0.7, false).timeout.connect(_once.bind(sound, "bay"))
		else:
			_once(sound, "bay")

## A stab of the throttle on the spot.
func rev(to := 3600.0, seconds := 0.7) -> void:
	if running():
		_blip = {"to": to, "left": seconds}

# ---------- on the road ----------

## Changing gear. Returns true if it crunched.
func shift(_gear := 2) -> bool:
	var bad := _on.has("crunch")
	_once("gear_crunch" if bad else "gear_shift", "under", 0.0)
	return bad

## A pothole. strength 0..1.
func bump(strength := 0.7) -> void:
	var db := linear_to_db(clampf(strength, 0.05, 1.0))
	_once("bump", "wheel", db)
	if _on.has("clonk"):
		_once("clonk", "brake", db)
	if _on.has("bounce"):
		_once("shock_bounce", "wheel", db)
	if _on.has("shield") and strength > 0.3:
		_once("bolt_drop_tray", "under", db - 14.0, 0.8)

## The stethoscope: one place loud, the rest far away. "" to listen normally. Places: exhaust, bay, top, bottom, belt, under.
func listen_to(place := "") -> void:
	_solo = place

# ---------- every frame ----------

func _process(dt: float) -> void:
	match state:
		State.OFF:
			pass
		State.CRANKING:
			_crank(dt)
		_:
			_run(dt)
	_road()
	if not _ways.is_empty():
		_look -= dt
		if _look <= 0.0:
			_look = Ears.LOOK
			_hear()
		_ways.all.glide(dt)
		_ways.hood.glide(dt)

func _crank(dt: float) -> void:
	_clock += dt
	var slow := _on.has("slow")
	var id := "%s_crank%s" % [layout, "_slow" if slow else ""]
	var p: AudioStreamPlayer3D = _steady.get(id)
	if p == null:
		p = _player("starter", 3.0, 60.0)
		p.stream = SoundBank.stream("engine/%s_%d.wav" % [id, 85 if slow else 220])
		_steady[id] = p
	var up := clampf(_clock / 0.10, 0.0, 1.0)
	var tired := clampf(_clock / _until, 0.0, 1.0)
	# A good starter spins up and holds. A tired one sinks a little further into every compression.
	var pitch := lerpf(0.55, 1.0, up) * (lerpf(1.08, 0.82 if _will else 0.45, tired) if slow else lerpf(1.0, 1.0 if _will else 0.9, tired))
	_now = (85.0 if slow else 220.0) * pitch
	p.pitch_scale = pitch
	p.volume_db = -5.0 + volume_db + linear_to_db(maxf(up, 0.01)) + (0.0 if _solo in ["", "starter"] else -24.0)
	if not p.playing:
		p.play()
	if _clock >= _until:
		if _will:
			state = State.CATCHING
			_clock = 0.0
			_cold = 1.0
			_now = 320.0
			_turn = 0.0
			_load = 0.8
			_overrun = 0.14 # the starter lets go only when the engine pulls away from it
			_mix()
			caught.emit()
		else:
			_quit_crank()
			_run_groups(false)
			state = State.OFF
			_now = 0.0
			stopped.emit()

func _quit_crank() -> void:
	_overrun = 0.0
	for id: String in _steady:
		if "_crank" in id and _steady[id].playing:
			_steady[id].stop()
			_once("starter_release", "starter")

func _run(dt: float) -> void:
	_clock += dt
	if _overrun > 0.0:
		_overrun -= dt
		if _overrun <= 0.0:
			_quit_crank()
	var base := idle_rpm()
	var goal := rpm if rpm > 0.0 else base
	var push := load
	var quick := 7.0
	if state == State.CATCHING:
		# First fires, a flare of the revs, then it settles.
		goal = base * (1.9 if _clock < 0.45 else 1.15)
		push = 0.8 if _clock < 0.35 else 0.15
		quick = 6.5 if _clock < 0.45 else 3.2
		if _clock > 1.3:
			state = State.RUNNING
	elif state == State.DYING:
		goal = 0.0
		push = 0.0
		quick = 5.0 if _until < 0.3 else 3.2
	elif not _blip.is_empty():
		_blip.left -= dt
		goal = _blip.to if _blip.left > 0.0 else base
		push = 1.0 if _blip.left > 0.0 else 0.0
		quick = 5.5 if _blip.left > 0.0 else 2.6
		if _blip.left < -1.2:
			_blip = {}
	var before := _now
	_now += (goal - _now) * (1.0 - exp(-quick * dt))
	_load += (push - _load) * (1.0 - exp(-14.0 * dt))
	_drag = lerpf(_drag, clampf((_now - before) / maxf(dt, 0.001) / 4000.0, 0.0, 1.0), 1.0 - exp(-(20.0 if _now > before else 3.0) * dt))
	_cold = maxf(0.0, _cold - dt / 6.0)
	_turn += _now / 120.0 * dt
	_mix()
	if state == State.DYING and _clock >= _until:
		_run_groups(false)
		for id in ["belt_squeal", "vacuum_hiss"]:
			_hold(id, "belt", -99.0)
		state = State.OFF
		_now = 0.0
		stopped.emit()

## An engine that misses does not turn evenly. Healthy ones drift by a percent.
func _wobble() -> float:
	var low := clampf((2600.0 - _now) / 1900.0, 0.0, 1.0)
	var w := _noise.get_noise_1d(_turn * 0.35) * 0.012
	if _on.has("miss"):
		w += (_noise.get_noise_1d(_turn * 0.9 + 100.0) * 0.11 - 0.025) * low
	if _on.has("one"):
		w -= pow(maxf(0.0, sin(_turn * TAU)), 3.0) * 0.045 * low
	if _on.has("hunt"):
		w += (sin(_clock * TAU * 0.42) * 0.13 + 0.05) * low * (1.0 - _load)
	return 1.0 + w

static func _near(x: float, at_rpm: float, width: float) -> float:
	return exp(-pow((x - at_rpm) / width, 2.0))

## Level of a layer in dB. n: 0 at idle, 1 at 6000. This table is the mix.
func _level(layer: String, r: float) -> float:
	var n := sqrt(clampf((r - 600.0) / 5400.0, 0.0, 1.0))
	var sick := 0.0
	if _on.has("miss") or _on.has("one"):
		sick = 1.0
	elif _on.has("hunt"):
		sick = 0.55 * clampf((2400.0 - r) / 1200.0, 0.0, 1.0)
	var lo := cos(_load * PI / 2.0)
	var hi := sin(_load * PI / 2.0)
	var worn := maxf(_on.get("blow", 0.0), clampf((0.75 - exhaust_condition) / 0.75, 0.0, 1.0))
	match layer:
		"exh_lo": return -8.5 + 4.5 * n + linear_to_db(maxf(lo * (1.0 - sick), 0.0001))
		"exh_hi": return -5.0 + 8.0 * n + linear_to_db(maxf(hi * (1.0 - sick), 0.0001))
		"miss_lo", "one_lo": return -7.5 + 4.5 * n + linear_to_db(maxf(lo * sick, 0.0001))
		"miss_hi", "one_hi": return -5.0 + 8.0 * n + linear_to_db(maxf(hi * sick, 0.0001))
		"bay_lo": return -14.0 + 7.0 * n + linear_to_db(maxf(lo, 0.0001))
		"bay_hi": return -12.0 + 9.0 * n + linear_to_db(maxf(hi, 0.0001))
		"knock": return -7.0 + 6.0 * _near(r, 2300.0, 1100.0) + 4.0 * _load # loaded and in the middle of the range it is at its worst
		"tick": return -11.0 + 4.0 * n
		"leak": return -9.5 + 3.0 * n + 6.0 * _load + 2.0 * _cold # hot iron closes the crack a little
		"blow": return -6.5 + 7.5 * n + 4.0 * _load + linear_to_db(maxf(worn, 0.0001))
		"shield": return -4.0 + linear_to_db(maxf(_near(r, 1020.0, 300.0) + 0.6 * _near(r, 2750.0, 260.0), 0.0001))
		"pump": return -13.0 + 4.0 * n
	return SILENT

func _mix() -> void:
	var r := maxf(_now * _wobble(), 40.0)
	var x := log(r)
	var fade := linear_to_db(clampf(1.0 - _clock / _until, 0.0001, 1.0)) if state == State.DYING else 0.0
	for place: String in _groups:
		var g: Dictionary = _groups[place]
		g.player.pitch_scale = r / 1000.0
		g.player.volume_db = volume_db + fade + (0.0 if _solo == "" else 6.0 if _solo == place else -24.0)
		var sync: AudioStreamSynchronized = g.sync
		for l: Dictionary in g.layers:
			var at: PackedFloat32Array = l.at
			var last := at.size() - 1
			# The two recorded speeds around this one share the work.
			var low := 0
			while low < last and x >= at[low + 1]:
				low += 1
			var k := clampf((x - at[low]) / (at[low + 1] - at[low]), 0.0, 1.0) if low < last else 0.0
			var level := _level(l.name, r)
			for i in at.size():
				var db := SILENT
				if level > SILENT and (i == low or i == low + 1):
					var share := 1.0 - k if i == low else k
					if share > 0.0001:
						db = maxf(level + l.trim[i] + linear_to_db(share) * 0.7, SILENT)
				# Most loops are silent most of the time. Only touch what changed.
				if absf(db - l.now[i]) > 0.04:
					l.now[i] = db
					sync.set_sync_stream_volume(l.first + i, db)
	var solo := func(place: String) -> float: return 0.0 if _solo == "" else 6.0 if _solo == place else -24.0
	if _on.has("squeal"):
		var slip: float = _on.squeal * (0.18 + 1.1 * _drag + 0.5 * _cold + 0.25 * _load)
		_hold("belt_squeal", "belt", linear_to_db(clampf(slip, 0.0001, 1.3)) + solo.call("belt"), pow(r / 900.0, 0.22))
	if _on.has("hiss"):
		_hold("vacuum_hiss", "top", -14.0 * _load - 7.0 * clampf((r - 900.0) / 2500.0, 0.0, 1.0) + solo.call("top"))

## Tires, bearings and brakes turn with the wheels, whether the engine runs or not.
func _road() -> void:
	var v := absf(wheel_speed)
	if v <= 0.4 and not _rolling:
		return
	_rolling = v > 0.4
	var k := v / 15.0 # the loops are made at 15 m/s
	var roll := linear_to_db(clampf(pow(k, 1.1), 0.0001, 2.0)) if v > 0.4 else -99.0
	_hold("road_loop", "under", roll, clampf(pow(k, 0.35), 0.5, 1.6))
	_hold("tire_wet", "under", 2.0 * roll + linear_to_db(sqrt(wet)) if v > 0.4 and wet > 0.02 else -99.0, clampf(pow(k, 0.2), 0.7, 1.2)) # water flies off faster than the tire rolls
	_hold("bearing_loop", "wheel", roll + 1.0 if _on.has("bearing") else -99.0, maxf(k, 0.08))
	_hold("tire_hum_loop", "wheel", roll if _on.has("howl") else -99.0, maxf(k, 0.08))
	var press := linear_to_db(clampf(brake, 0.0001, 1.0)) if brake > 0.03 and v > 0.4 else -99.0
	_hold("brake_loop", "brake", press + roll * 0.3 if press > -90.0 else -99.0, clampf(pow(k, 0.4), 0.5, 1.5))
	_hold("judder_loop", "brake", press + 1.0 if press > -90.0 and _on.has("judder") else -99.0, clampf(k, 0.15, 1.8))
