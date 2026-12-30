extends SceneTree
## Records what shutters, car doors and hoods do to a sound, in the real garage with a real car, for art/audio/walls.py to measure.
##   bash tools/gd_copy.sh <mirror> --headless -s res://tests/audio/record_walls.gd -- <folder> [case ...]
## A case is <what you hear>:<where you are>:<what is open>. It takes about four seconds each. The recording is taken before the limiter.

const SECONDS := 3.0
const HALL := Vector3(2.6, 1.6, -7.0)
const ROAD := Vector3(2.6, 1.6, 4.0)
const CASES := [
	"road:hall:up", "road:hall:half", "road:hall:down", "air:hall:up", "air:hall:down", "horn_out:hall:up", "horn_out:hall:down", "engine_out:hall:up", "engine_out:hall:down",
	"shop:street:up", "shop:street:down", "road:street:up", "road:street:down", "shop:hall:up", "shop:hall:down", "air:street:up", "air:street:down", "night:hall:up", "night:hall:down",
	"shop:seat:shut", "shop:seat:door", "town:seat:shut", "town:seat:door", "horn:seat:shut", "horn:seat:door", "gear_shift:seat:shut", "gear_shift:seat:door",
	"engine:hall:hood", "engine:hall:shut", "engine:seat:hood", "engine:seat:shut", "bench:hall:up", "bench:hall:down", "flat:hall:down", "music:hall:down"]

var garage: Node3D
var car: Node3D # a Car. This script is compiled before Sfx and the others exist, so it must not name what needs them
var other: Node3D
var driver: Node3D
var cam: Camera3D
var sfx: Node

func _initialize() -> void:
	_run.call_deferred()

func _car(at: Vector3, seed_: int) -> Node3D:
	var d: Dictionary = load("res://sim/sim_car.gd").create(load("res://sim/sim_rng.gd").make(seed_), "pico", "pictures", 0.1)
	d.signs = {}
	var c: Node3D = load("res://play/car.gd").make(d, {"small_maps": true})
	root.add_child(c)
	c.global_position = at
	return c

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		print("Where to?")
		quit(1)
		return
	await process_frame
	sfx = root.get_node("Sfx")
	garage = (load("res://world/garage/garage.tscn") as PackedScene).instantiate()
	root.add_child(garage)
	car = _car(Vector3(0, 0, -5.0), 3)
	other = _car(Vector3(0, 0, 7.0), 5)
	cam = Camera3D.new()
	root.add_child(cam)
	driver = load("res://play/driver.gd").new()
	driver.may_drive = false
	var rec := AudioEffectRecord.new()
	rec.format = AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(0, rec, 0)
	for c: String in args.slice(1) if args.size() > 1 else PackedStringArray(CASES):
		seed(7)
		await _case(c, rec, args[0])
	print("recorded")
	quit()

func _case(c: String, rec: AudioEffectRecord, folder: String) -> void:
	var w := c.split(":")
	garage.call("set_shutter", 0, {"down": 0.0, "half": 0.5}.get(w[2], 1.0))
	for x: Node3D in [car, other]:
		x.shut_all(true)
	var hood: bool = w[2] != "shut" and w[0].begins_with("engine")
	for x: Node3D in [car, other]:
		x.set_open(x.engine_lid(), hood, true)
	if w[2] == "door":
		car.set_open("door_r", true, true)
	if w[1] == "seat":
		driver.enter(car)
	else:
		cam.global_position = HALL if w[1] == "hall" else ROAD
		if w[0] == "engine":
			cam.global_position = car.to_global(Vector3(-1.2, 1.6, -2.6))
		cam.make_current()
	var h := 0
	match w[0]:
		"air": sfx.call("ambience", "garage_day", 0.2)
		"night": sfx.call("ambience", "garage_night", 0.2)
		"town": sfx.call("ambience", "town_day", 0.2)
		"music": sfx.call("music", "radio_1", 0.2)
		"road": h = sfx.call("loop", "compressor_loop", Vector3(0, 0.8, 7.0))
		"shop": h = sfx.call("loop", "compressor_loop", Vector3(-3.0, 0.8, -8.0))
		"engine": car.crank()
		"engine_out": other.crank()
	await create_timer(3.2 if w[0].begins_with("engine") else 1.6).timeout
	sfx.get("_place").events = [] # no gull in the middle of a measurement
	rec.set_recording_active(true)
	var t := 0.0
	var next := 0.0
	var before := Time.get_ticks_usec()
	while t < SECONDS:
		await process_frame
		var now := Time.get_ticks_usec()
		t += (now - before) / 1e6
		before = now
		if t >= next:
			next += 0.7
			match w[0]: # one variation each, at one pitch, so that two recordings can be compared
				"horn_out": _once("horn", Vector3(0, 0.8, 7.0))
				"horn", "gear_shift": _once(w[0], driver.camera.global_position)
				"bench": _once("part_down_heavy", Vector3(4.0, 0.9, -8.0))
				"flat": _once("ui_confirm", Vector3.INF)
	rec.set_recording_active(false)
	rec.get_recording().save_to_wav("%s/%s.wav" % [folder, c.replace(":", "-")])
	sfx.call("ambience", "", 0.1)
	sfx.call("music", "", 0.1)
	if h:
		sfx.call("stop", h, 0.05)
	for x: Node3D in [car, other]:
		if x.voice and x.voice.running():
			x.voice.turn_off()
	if w[1] == "seat":
		driver.leave()
	await create_timer(1.1).timeout

func _once(id: String, at: Vector3) -> void:
	seed(7)
	SoundBank._last.erase(id)
	sfx.call("play", id, at)
