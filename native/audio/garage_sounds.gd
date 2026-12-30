extends Node
## What the garage sounds like when hands use it: shutters, radio, compressor, tap, fridge, office door, light switches. The garage makes this node.
## It decides nothing about the garage. It hears `thing_used` and looks how far shutters and doors really are, so a shutter that is stopped or
## turned round half way sounds like it. Everything goes through Sfx at the place of the thing: walls, car doors and the player's volumes apply.
## Loops out of earshot are stopped and come back when you do.

const SONGS: Array[String] = ["radio_1", "radio_2"]
const DOORS := {"fridge": ["office_things/fridge/hinge_fridge_door", "fridge_open", "", "fridge_shut"],
	"office_door": ["building/office/hinge_door_office", "office_door_open", "office_door_swing", "office_door_shut"]} ## path, opens, swings back, meets its frame
const ONCE: Array[String] = ["shutter_button", "shutter_start", "shutter_halt", "shutter_stop", "shutter_top", "radio_switch", "compressor_start", "compressor_stop", "tap_open", "tap_close",
	"fridge_open", "fridge_shut", "fridge_start", "fridge_stop", "office_door_open", "office_door_swing", "office_door_shut", "lamp_tick"]
const FILL := 0.026     ## of the compressor's tank in a second: 28 s the first time, 13 s after that
const LEAK := 0.0032    ## old fittings: about a minute and a half until it starts again
const SPRAY := 0.045    ## what an air tool takes
const CUT_IN := 0.7     ## the pressure switch

var awake := false      ## a career is open. Behind the menu the fridge and the bad tube keep quiet
var _sfx: Node
var _garage: Node3D
var _hushing := false
var _loops := {}        ## what -> handle
var _rolls := {}        ## shutter -> {"loop", "to"}
var _swings := {}       ## door -> it was open since its last sound
var _song := 0
var _song_left := 0.0
var _tank := 0.35
var _leak := LEAK
var _pumping := false
var _hum := true
var _hum_left := 60.0
var _glow := 1.0
var _look := 0.0

func _ready() -> void:
	_garage = get_parent()
	_sfx = get_node_or_null("/root/Sfx")
	set_process(_sfx != null)
	if _sfx:
		_garage.connect("thing_used", _used)

## A career ends or begins. What was running stops without a sound, and the garage's own switches go back to off.
func hush(title: bool) -> void:
	if _sfx == null:
		return
	_hushing = true
	for i: int in _garage._roll:
		if _moving(i):
			_garage._roll[i].kill()
			_garage.set_shutter(i, _garage._goal[i])
	for what: String in ["radio", "compressor", "sink"]:
		if _garage.is_on(what):
			_garage.use(_thing(what))
	_hushing = false
	for r: Dictionary in _rolls.values():
		_sfx.stop(r.loop, 0.15, false)
	for h: int in _loops.values():
		_sfx.stop(h, 0.15, false)
	_sfx.cut(ONCE, 0.15)
	_rolls.clear()
	_loops.clear()
	_swings.clear()
	_tank = 0.35
	_pumping = false
	_hum = true
	_hum_left = randf_range(40.0, 150.0)
	awake = not title

# ---------- hands ----------

func _used(what: String, on: bool) -> void:
	if _hushing:
		return
	var at := _place(what)
	match what:
		"light_switch":
			_sfx.play("switch", at)
			if on:
				_sfx.play("lamp_tick", _garage.get_node("lamps/" + _garage.failing_tube).global_position)
		"shutter":
			_sfx.play("shutter_button", at)
		"radio":
			_sfx.play("radio_switch", at)
			_song = randi() % SONGS.size()
			_song_left = _lasts(SONGS[_song])
		"compressor":
			if on and _tank < 0.95:
				_pumping = true # brings its own click
			else:
				_sfx.play("switch", at)
		"fridge", "office_door":
			var d: Array = DOORS[what]
			var shut := _angle(what) < 0.05
			if on and shut:
				_sfx.play(d[1], at)
			elif d[2]:
				_sfx.play(d[2], at)
			_swings[what] = not shut
	_look = 0.0

# ---------- what goes on by itself ----------

func _process(dt: float) -> void:
	for i: int in _garage._roll:
		_roll(i)
	for what: String in _swings.keys():
		_swing(what)
	_air(dt)
	if awake and _garage.light_state == 1: # the tube that does not want to: a tick each time it catches
		var glow: float = _garage._flick
		if glow > _glow + 0.3:
			_sfx.play("lamp_tick", _garage.get_node("lamps/" + _garage.failing_tube).global_position)
		_glow = glow
	_hum_left -= dt * (6.0 if _garage.is_on("fridge") and not _hum else 1.0) # an open door warms it up
	if _hum_left <= 0.0:
		_hum = not _hum
		_hum_left = randf_range(90.0, 180.0) if _hum else randf_range(60.0, 140.0)
	_song_left -= dt
	if _song_left <= 0.0:
		_song = (_song + 1) % SONGS.size()
		_song_left = _lasts(SONGS[_song])
		if _loops.has("radio"):
			_sfx.swap(_loops.radio, SONGS[_song], 1.5)
	_look -= dt
	if _look <= 0.0:
		_look = 0.25
		var cam := get_viewport().get_camera_3d()
		if cam:
			_keep("radio", SONGS[_song], _garage.is_on("radio"), cam)
			_keep("sink", "tap_loop", _garage.is_on("sink"), cam)
			_keep("compressor", "compressor_loop", _pumping, cam)
			_keep("fridge", "fridge_loop", awake and _hum, cam)

## Follows the slats, not the button.
func _roll(i: int) -> void:
	var on := _moving(i)
	var r: Dictionary = _rolls.get(i, {})
	if not on and r.is_empty() or on and r.get("to", -1.0) == _garage._goal[i]:
		return
	var at: Vector3 = _garage.get_node("building/shutter_%d" % (i + 1)).global_position
	var high := at + Vector3.UP * 2.4
	if not r.is_empty():
		_sfx.stop(r.loop, 0.08)
		_rolls.erase(i)
		var open: float = _garage.shutters[i]
		if on or open > 0.005 and open < 0.995:
			_sfx.play("shutter_halt", high)
		elif open < 0.5:
			_sfx.play("shutter_stop", at + Vector3.UP * 0.1)
		else:
			_sfx.play("shutter_top", high)
	if on:
		_rolls[i] = {"loop": _sfx.loop("shutter_loop", high), "to": _garage._goal[i]}

func _moving(i: int) -> bool:
	var t: Tween = _garage._roll[i]
	return t != null and t.is_valid() and t.is_running()

## A door is heard to shut when it is shut.
func _swing(what: String) -> void:
	var a := _angle(what)
	if a > 0.05:
		_swings[what] = true
	elif _swings[what] and not _garage.is_on(what) and a < 0.01:
		_sfx.play(DOORS[what][3], _place(what))
		_swings.erase(what)

func _angle(what: String) -> float:
	var h: Node3D = _garage._n(DOORS[what][0])
	return absf(h.rotation.y - (h.get_meta("closed", Vector3.ZERO) as Vector3).y) / deg_to_rad(absf(_garage.SWING[DOORS[what][0]]))

## The tank fills, leaks and is drawn from. The motor only runs to fill it.
func _air(dt: float) -> void:
	var spraying: bool = _sfx._loops.values().any(func(l: Dictionary) -> bool: return l.id == "spray_loop")
	_tank = clampf(_tank + dt * ((FILL if _pumping else 0.0) - (SPRAY if spraying else _leak)), 0.0, 1.0)
	var run: bool = _garage.is_on("compressor") and (_pumping and _tank < 1.0 or _tank < CUT_IN)
	if run != _pumping:
		_pumping = run
		_leak = LEAK * randf_range(0.6, 1.5)
		_look = 0.0

func _keep(what: String, id: String, on: bool, cam: Camera3D) -> void:
	var h: int = _loops.get(what, 0)
	if not on and h == 0:
		return
	var at := _place(what)
	var near: bool = cam.global_position.distance_to(at) < SoundBank.entry(id).far * (1.2 if h else 1.05)
	if on and near and h == 0:
		_loops[what] = _sfx.loop(id, at)
	elif h and not (on and near):
		if not on and _sfx._loops[h].gain < 0.3:
			_sfx.cut([SoundBank.entry(id).get("start", "")]) # off again before it really ran
			if what == "sink":
				_sfx.play("tap_close", at, -6.0)
		_sfx.stop(h, 0.12, not on)
		_loops.erase(what)

func _lasts(song: String) -> float:
	return SoundBank.entry(song).get("max_s", 50.0) * 2.0

# ---------- where ----------

## Of two switches the one next to you.
func _thing(what: String) -> Node3D:
	var kind := "door" if what == "office_door" else what
	var cam := get_viewport().get_camera_3d()
	var best: Node3D
	for n: Node in get_tree().get_nodes_in_group("interact"):
		if n is Node3D and n.get_meta("kind", "") == kind and _garage.is_ancestor_of(n):
			if best == null or cam and cam.global_position.distance_squared_to(n.global_position) < cam.global_position.distance_squared_to(best.global_position):
				best = n
	return best

const HEIGHT := {"sink": 0.9, "compressor": 0.4, "fridge": 0.6, "office_door": 1.0, "radio": 0.12}

func _place(what: String) -> Vector3:
	var n := _thing(what)
	return n.global_position + Vector3.UP * HEIGHT.get(what, 0.0) if n else _garage.global_position
