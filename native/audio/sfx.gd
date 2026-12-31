extends Node
## The autoload `Sfx`: every sound except engines (see engine_voice.gd). Ids live in sounds.json.
##
##   Sfx.play("bolt_crack", bolt.global_position)          one shot, in the world
##   Sfx.play("ui_select")                                 one shot, flat
##   var h := Sfx.loop("grinder_free", tool.global_position); Sfx.swap(h, "grinder_loop"); Sfx.stop(h)
##   Sfx.footstep("wood", 0.6)      Sfx.ambience("garage_night")      Sfx.space("garage")
##   Sfx.building(garage, room)     Sfx.sit_in(car)                   walls, shutters and car doors then muffle by themselves, see ears.gd
##   Sfx.speak(person, 2.4, "How much?")                              a murmur from that head, as long as the mouth moves, see murmur.gd
##   Sfx.weather(node)                                                rain on the road, the roof and the car, see rain_sounds.gd

const Ears := preload("res://audio/ears.gd")
const Rain := preload("res://audio/rain_sounds.gd")
const Murmur := preload("res://audio/murmur.gd")
const WORLD_VOICES := 28
const FLAT_VOICES := 12
const PER_ID := 5          ## one id never takes more than this many voices
const RETRIGGER := 0.018   ## seconds. Two of the same in one frame would only be louder.
const SURFACES := {"oil": "oily", "oily_concrete": "oily", "grate": "metal", "steel": "metal", "plank": "wood", "planks": "wood", "carpet": "wood", "road": "asphalt",
	"tarmac": "asphalt", "gravel": "asphalt", "dirt": "grass", "soil": "grass", "sand": "grass", "tile": "concrete", "stone": "concrete", "brick": "concrete"}

var _world: Node ## stops with the game when it is paused
var _flat: Node  ## goes on: menus make sounds
var _pool := {}  ## player -> {"id", "since", "loop"}
var _loops := {} ## handle -> {"id", "player", "db", "gain", "goal", "speed", "node", "at"}
var _handle := 0
var _when := {}  ## id -> [seconds, frame] of the last time
var _place := {"id": "", "player": null, "events": []}
var _leaving: Array[Dictionary] = []
var _room := {}     ## what the garage sounds like by itself, while the street is shut out
var _look := 0.0
var _rain: Node      ## what the weather sounds like, once there is any
var _talk: Node      ## who is murmuring
var _music := 0
var _warm := false
var _space := "outside"

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	AudioBuses.ensure()
	Ears.ensure()
	_world = Node.new()
	_world.name = "World"
	_world.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(_world)
	_flat = Node.new()
	_flat.name = "Flat"
	add_child(_flat)
	_talk = Murmur.new()
	_talk.name = "Talk"
	add_child(_talk)
	var s := get_node_or_null("/root/Settings")
	if s and s.has_signal("changed"):
		s.connect("changed", _on_setting)
	_apply_settings()

# ---------- one shots ----------

## Plays a variation of id. Returns how long it lasts, 0 if nothing plays.
func play(id: String, at := Vector3.INF, volume_db := 0.0, pitch := 1.0) -> float:
	return _play(id, at, volume_db, pitch)

func _play(id: String, at: Vector3, volume_db: float, pitch := 1.0, side := "") -> float:
	var e := SoundBank.entry(id)
	var last: Array = _when.get(id, [-9.0, -1])
	# The frame counts too: a slow one lasts longer than RETRIGGER.
	if e.is_empty() or last[1] == Engine.get_process_frames() or Time.get_ticks_msec() / 1000.0 - last[0] < RETRIGGER:
		return 0.0
	var s := SoundBank.pick(id)
	if s == null:
		return 0.0
	_when[id] = [Time.get_ticks_msec() / 1000.0, Engine.get_process_frames()] # after pick(), which may have waited for the disk
	var p := _voice(id, e, at.is_finite())
	_dress(p, e, at, side)
	var spread: float = e.get("pitch", 0.0)
	p.stream = s
	p.volume_db = e.db + volume_db
	p.pitch_scale = maxf(0.05, pitch * (1.0 + randf_range(-spread, spread)))
	p.play()
	return s.get_length() / p.pitch_scale

## surface: concrete, oily, metal, wood, asphalt, grass, or a word that means one of them. pace: 0.3 crouch, 0.6 walk, 1 run, or those words.
func footstep(surface: String, pace: Variant = 0.6, at := Vector3.INF) -> void:
	surface = SURFACES.get(surface, surface)
	var gait := str(pace) if pace is String else "crouch" if pace < 0.45 else "walk" if pace < 0.8 else "run"
	var id := "step_%s_%s" % [surface, gait]
	if not SoundBank.table().has(id):
		SoundBank.entry(id) # says so once
		id = "step_concrete_walk"
	play(id, at, randf_range(-1.5, 1.0))

func _voice(id: String, e: Dictionary, world: bool) -> Node:
	var parent := _world if world else _flat
	var same: Array[Node] = []
	var oldest: Node = null
	var free: Node = null
	var count := 0
	for p: Node in _pool:
		if p.get_parent() != parent:
			continue
		count += 1
		var v: Dictionary = _pool[p]
		if v.loop:
			continue
		if not p.playing and not p.stream_paused:
			free = p
			continue
		if v.id == id:
			same.append(p)
		if oldest == null or v.since < _pool[oldest].since:
			oldest = p
	var out: Node
	if same.size() >= PER_ID:
		same.sort_custom(func(a: Node, b: Node) -> bool: return _pool[a].since < _pool[b].since)
		out = same[0]
	elif free:
		out = free
	elif count < (WORLD_VOICES if world else FLAT_VOICES) or oldest == null:
		out = AudioStreamPlayer3D.new() if world else AudioStreamPlayer.new()
		parent.add_child(out)
	else:
		out = oldest
	out.stop()
	_pool[out] = {"id": id, "since": Time.get_ticks_usec(), "loop": e.get("loop", false)}
	return out

## What the driver operates ("cabin" in the table) is in the car with you, also on the far side of a wide one.
func _side(e: Dictionary, at: Vector3) -> String:
	return "" if e.get("cabin", false) or not at.is_finite() else Ears.side_of(at)

## side: "street" or "hall", or nothing: then the place says it. Sounds without a place are in your head and meet no wall.
func _dress(p: Node, e: Dictionary, at: Vector3, side := "") -> void:
	p.bus = Ears.bus(e.get("bus", "Master"), side if side else _side(e, at))
	if p is AudioStreamPlayer3D:
		p.unit_size = maxf(e.get("near", 2.0), 0.1)
		p.max_distance = e.get("far", 30.0)
		p.max_db = 0.0
		p.attenuation_filter_cutoff_hz = 7000.0
		p.attenuation_filter_db = -16.0
		p.panning_strength = 0.9
		p.global_position = at

# ---------- loops ----------

## Starts a loop, with its start-up sound if it has one. Keep the handle, stop() needs it. 0 means nothing plays.
func loop(id: String, at := Vector3.INF, volume_db := 0.0) -> int:
	var e := SoundBank.entry(id)
	var s := SoundBank.pick(id) if not e.is_empty() else null
	if s == null:
		return 0
	var wait := 0.05
	if e.has("start"):
		wait = play(e.start, at, volume_db) * 0.8
	_handle += 1
	_loops[_handle] = _loop_voice(id, e, s, at, volume_db, 0.0, 1.0 / maxf(wait, 0.05))
	return _handle

func _loop_voice(id: String, e: Dictionary, s: AudioStream, at: Vector3, volume_db: float, gain: float, speed: float, from := -1.0, side := "") -> Dictionary:
	var p := _voice(id, e, at.is_finite())
	_pool[p].loop = true
	_dress(p, e, at, side)
	p.stream = s
	p.pitch_scale = 1.0
	p.volume_db = -80.0 if gain <= 0.0 else e.db + volume_db
	p.play(from if from >= 0.0 else randf() * s.get_length() * 0.9)
	return {"id": id, "player": p, "db": volume_db, "gain": gain, "goal": 1.0, "speed": speed, "node": null, "at": at}

## Ends a loop. Its run-down sound plays if it has one, unless you say no.
func stop(handle: int, fade := 0.12, run_down := true) -> void:
	var l: Dictionary = _loops.get(handle, {})
	if l.is_empty():
		return
	_loops.erase(handle)
	l.goal = 0.0
	l.speed = 1.0 / maxf(fade, 0.02)
	_leaving.append(l)
	var e := SoundBank.entry(l.id)
	if run_down and e.has("stop") and l.gain > 0.25:
		play(e.stop, l.at, l.db)

## Fades one shots that are still sounding, like the start of a machine that was switched off again at once.
func cut(ids: Array, fade := 0.12) -> void:
	for p: Node in _pool:
		var v: Dictionary = _pool[p]
		if p.playing and not v.loop and v.id in ids:
			v.loop = true # nobody takes this voice until it is silent
			_leaving.append({"id": v.id, "player": p, "db": p.volume_db - SoundBank.table()[v.id].db, "gain": 1.0, "goal": 0.0, "speed": 1.0 / maxf(fade, 0.02), "node": null, "at": Vector3.INF})

## The tool bites or comes free: same handle, other loop, no start or stop sound.
func swap(handle: int, id: String, fade := 0.07) -> void:
	var l: Dictionary = _loops.get(handle, {})
	if l.is_empty() or l.id == id:
		return
	var e := SoundBank.entry(id)
	var s := SoundBank.pick(id) if not e.is_empty() else null
	if s == null:
		return
	var n := _loop_voice(id, e, s, l.at, l.db, 0.0, 1.0 / fade)
	n.node = l.node
	_loops[handle] = n
	l.goal = 0.0
	l.speed = 1.0 / fade
	_leaving.append(l)

func move(handle: int, at: Vector3) -> void:
	if _loops.has(handle):
		_loops[handle].at = at
		if _loops[handle].player is AudioStreamPlayer3D:
			_loops[handle].player.global_position = at

## The loop stays with a node until it is stopped or the node is gone.
func follow(handle: int, node: Node3D) -> void:
	if _loops.has(handle):
		_loops[handle].node = node

func tune(handle: int, volume_db: float, pitch := 1.0) -> void:
	if _loops.has(handle):
		_loops[handle].db = volume_db
		_loops[handle].player.pitch_scale = maxf(pitch, 0.05)

func playing(handle: int) -> bool:
	return _loops.has(handle)

func stop_all(fade := 0.3) -> void:
	for h: int in _loops.keys():
		_loops[h].gain = minf(_loops[h].gain, 0.2) # no run-down sounds
		stop(h, fade)
	_talk.hush(fade)

# ---------- people ----------

## Somebody talks for `sec` seconds: a murmur with the melody and the pauses of `line`, in the voice that belongs to this person.
## Who spoke before falls silent.
func speak(who: Node3D, sec: float, line := "") -> void:
	_talk.speak(who, sec, line)

## The auctioneer between two bids. Call it every frame; it stops at once when `on` is false or nobody calls any more.
func chant(who: Node3D, on := true) -> void:
	_talk.chant(who, on)

# ---------- places and music ----------

## The air of a place: its bed, and what happens there now and then. Crossfades. "" for silence.
func ambience(id: String, fade := 2.5) -> void:
	if id == _place.id:
		return
	if _place.player:
		_leaving.append({"id": _place.id, "player": _place.player, "db": 0.0, "gain": _place.gain, "goal": 0.0, "speed": 1.0 / maxf(fade, 0.05), "node": null, "at": Vector3.INF})
	_drop_room(fade)
	_place = {"id": id, "player": null, "events": []}
	if id == "":
		return
	var e := SoundBank.entry(id)
	var s := SoundBank.pick(id) if not e.is_empty() else null
	if s == null:
		return
	_place.merge(_loop_voice(id, e, s, Vector3.INF, 0.0, 0.0, 1.0 / maxf(fade, 0.05), -1.0, e.get("side", "street")), true)
	_place.events = []
	for v: Dictionary in e.get("events", []):
		_place.events.append({"id": v.id, "every": v.every, "db": v.db, "wait": randf_range(v.every[0] * 0.3, v.every[1])})

## With the street shut out you hear the building itself. The day in the garage was made with the door up, so with the shutters down the "room" of
## its entry comes in: [id, dB]. As much of it as there is less of the street, and only while you are inside.
func _hear_room() -> void:
	var of: Array = SoundBank.table().get(_place.id, {}).get("room", [])
	var share := 1.0 - Ears.gap() if of and Ears.inside and _place.player else 0.0
	if share <= 0.0:
		_drop_room(0.4)
		return
	if _room.is_empty():
		var s := SoundBank.pick(of[0])
		if s == null:
			return
		_room = _loop_voice(of[0], SoundBank.entry(of[0]), s, Vector3.INF, of[1], 0.0, 2.0, -1.0, "hall")
	_room.goal = asin(sqrt(share)) * 2.0 / PI # _fade() turns this back into power

func _drop_room(fade: float) -> void:
	if not _room.is_empty():
		_room.goal = 0.0
		_room.speed = 1.0 / maxf(fade, 0.05)
		_leaving.append(_room)
		_room = {}

## Background music, the title for example. The radio in the shop is a loop at a place: loop("radio_1", radio.global_position).
func music(id: String, fade := 1.5) -> void:
	if _music and _loops.has(_music) and _loops[_music].id == id:
		return
	stop(_music, fade)
	_music = 0
	if id != "":
		var e := SoundBank.entry(id)
		var s := SoundBank.pick(id) if not e.is_empty() else null
		if s:
			_handle += 1
			_music = _handle
			_loops[_music] = _loop_voice(id, e, s, Vector3.INF, 0.0, 0.0, 1.0 / maxf(fade, 0.05), 0.0)

## How the walls answer: outside, garage, hall, office, car. This is the echo only. What walls keep out is in ears.gd.
func space(id: String, seconds := 0.6) -> void:
	if id == _space or not AudioBuses.SPACES.has(id):
		return
	var from: Dictionary = AudioBuses.SPACES[_space]
	var to: Dictionary = AudioBuses.SPACES[id]
	_space = id
	create_tween().tween_method(func(k: float) -> void: AudioBuses.blend(from, to, k), 0.0, 1.0, maxf(seconds, 0.01))

# ---------- walls ----------

## The garage: `node` has `shutters` (0 to 1 each), `room` is its inside in its own space.
func building(node: Node3D, room: AABB) -> void:
	Ears.building(node, room)

## The car whose driver you are now, or null.
func sit_in(car: Node3D) -> void:
	Ears.sit_in(car)
	_look = 0.0

## The weather: `node` has `rain` and `wet`, 0 to 1 each. From then on the rain is heard by itself. See rain_sounds.gd.
func weather(node: Node) -> void:
	if _rain == null:
		_rain = Rain.new()
		_rain.name = "Rain"
		add_child(_rain)
	_rain.of = node

func _walls(dt: float) -> void:
	_look -= dt
	if _look <= 0.0:
		_look = Ears.LOOK
		Ears.look(get_viewport().get_camera_3d())
		_hear_room()
		for h: int in _loops: # a loop that was carried through the gate
			var l: Dictionary = _loops[h]
			if l.at.is_finite():
				var e: Dictionary = SoundBank.table()[l.id]
				var b := Ears.bus(e.get("bus", "Master"), _side(e, l.at))
				if l.player.bus != b:
					l.player.bus = b
	Ears.glide(dt)

func _process(dt: float) -> void:
	if not _warm:
		_warm = SoundBank.warm(1500)
	_walls(dt)
	if not _room.is_empty():
		_fade(_room, dt)
	for h: int in _loops.keys():
		_fade(_loops[h], dt)
	if _place.player:
		_fade(_place, dt)
		if not get_tree().paused:
			for v: Dictionary in _place.events:
				v.wait -= dt
				if v.wait <= 0.0:
					v.wait = randf_range(v.every[0], v.every[1])
					_somewhere(v.id, v.db)
	for i in range(_leaving.size() - 1, -1, -1):
		var l := _leaving[i]
		_fade(l, dt)
		if l.gain <= 0.0:
			l.player.stop()
			_pool[l.player].loop = false
			_leaving.remove_at(i)

func _fade(l: Dictionary, dt: float) -> void:
	l.gain = move_toward(l.gain, l.goal, l.speed * dt)
	if l.node != null:
		if is_instance_valid(l.node) and l.node.is_inside_tree():
			l.at = l.node.global_position
			if l.player is AudioStreamPlayer3D:
				l.player.global_position = l.at
		else:
			l.node = null
	l.player.volume_db = SoundBank.table()[l.id].db + l.db + linear_to_db(maxf(sin(l.gain * PI / 2.0), 0.0001))

## A gull or a car, some way off in a random direction.
func _somewhere(id: String, volume_db: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		_play(id, Vector3.INF, volume_db - 4.0, 1.0, "street")
		return
	var e := SoundBank.entry(id)
	var a := randf() * TAU
	_play(id, cam.global_position + Vector3(cos(a), 0.0, sin(a)) * e.get("near", 10.0) * randf_range(0.9, 1.8) + Vector3.UP * (randf_range(5, 14) if id == "gull" else 0.5), volume_db, 1.0, "street")

# ---------- volumes ----------

func set_bus_volume(bus: String, v: float) -> void:
	AudioBuses.set_volume(bus, v)

func get_bus_volume(bus: String) -> float:
	return AudioBuses.volume(bus)

func _on_setting(section: String, _key: String) -> void:
	if section == "audio":
		_apply_settings()

func _apply_settings() -> void:
	var s := get_node_or_null("/root/Settings")
	if s == null:
		return
	for bus: String in ["Master"] + AudioBuses.NAMES:
		var v: Variant = s.call("get_value", "audio", bus.to_lower(), 1.0)
		set_bus_volume(bus, float(v))

func _notification(what: int) -> void:
	if what != NOTIFICATION_APPLICATION_FOCUS_OUT and what != NOTIFICATION_APPLICATION_FOCUS_IN:
		return
	var s := get_node_or_null("/root/Settings") if is_inside_tree() else null
	if s and s.call("get_value", "audio", "mute_unfocused", true):
		if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
			AudioServer.set_bus_mute(0, true)
		else:
			set_bus_volume("Master", float(s.call("get_value", "audio", "master", 1.0)))
