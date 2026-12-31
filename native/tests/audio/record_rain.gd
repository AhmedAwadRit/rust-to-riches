extends SceneTree
## Records the rain from every place you can hear it, in the real garage with real cars, to see how loud it is next to an engine and the shop's air.
##   bash tools/gd_copy.sh <mirror> --headless -s res://tests/audio/record_rain.gd -- <folder> [case ...]
## A case is <where you are>:<first shutter>:<rain>:<what else>. About four seconds each. Taken before the limiter, at the player's default volumes.

class Clouds extends Node:
	var rain := 0.0
	var wet := 0.0

const SECONDS := 3.0
const AT := {"hall": Vector3(2.6, 1.6, -7.0), "gate": Vector3(-4.4, 1.6, -1.0), "sill": Vector3(-4.4, 1.6, 0.3), "road": Vector3(2.6, 1.6, 4.0), "far": Vector3(2.6, 1.6, 16.0)}
const CASES := ["hall:up:0:air", "hall:up:0.4:", "hall:up:0.8:", "hall:up:1:", "hall:down:0.8:", "gate:up:0.8:", "sill:up:0.8:", "road:up:0.4:", "road:up:0.8:", "road:down:0.8:", "far:up:0.8:", "seat_out:up:0.4:",
	"seat_out:up:0.8:", "seat_in:up:0.8:", "wing:up:0:engine", "wing:up:0.8:engine", "seat_out:up:0:road", "seat_out:up:0:wet", "seat_out:up:0.8:wet", "sill:up:0:drip", "hall:up:0:talk", "hall:up:0.8:talk", "hall:up:0:ratchet"]

class Speaker extends Node3D:
	var id := "greg_tillman"
	func head_point() -> Vector3:
		return global_position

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
	var sfx: Node = root.get_node("Sfx")
	var garage: Node3D = (load("res://world/garage/garage.tscn") as PackedScene).instantiate()
	root.add_child(garage)
	var car := _car(Vector3(0, 0, -5.0), 3)
	var other := _car(Vector3(0, 0, 7.0), 5)
	var cam := Camera3D.new()
	root.add_child(cam)
	var driver: Node3D = load("res://play/driver.gd").new()
	driver.may_drive = false
	var sky := Clouds.new()
	root.add_child(sky)
	sfx.call("weather", sky)
	var speaker := Speaker.new()
	root.add_child(speaker)
	speaker.global_position = AT.hall + Vector3(0, 0, -1.45) # as far as in a negotiation
	other.crank() # now it has a voice. Then only the tires are wanted
	await create_timer(1.0).timeout
	other.voice.turn_off()
	other.set_process(false)
	other.set_physics_process(false)
	await create_timer(1.5).timeout
	var rec := AudioEffectRecord.new()
	rec.format = AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(0, rec, 0)
	for c: String in args.slice(1) if args.size() > 1 else PackedStringArray(CASES):
		var w := c.split(":")
		garage.call("set_shutter", 0, 1.0 if w[1] == "up" else 0.0)
		sky.rain = float(w[2])
		sky.wet = 1.0 if w[3] in ["wet", "drip"] else 0.0
		for x: Node3D in [car, other]:
			x.shut_all(true)
		if w[0].begins_with("seat"):
			driver.enter(other if w[0] == "seat_out" else car)
		else:
			cam.global_position = car.to_global(Vector3(-1.2, 1.6, -2.6)) if w[0] == "wing" else AT[w[0]]
			cam.make_current()
		if w[3] == "air":
			sfx.call("ambience", "garage_day", 0.2)
		elif w[3] == "engine":
			car.set_open(car.engine_lid(), true, true)
			car.crank()
		await create_timer(3.4 if w[3] == "engine" else 1.8).timeout
		sfx.get("_place").events = []
		rec.set_recording_active(true)
		if w[3] == "talk":
			sfx.call("speak", speaker, SECONDS, "I had it since new, and it never let me down. Want to hear it run?")
		var click := 0
		var end := Time.get_ticks_msec() + int(SECONDS * 1000.0)
		while Time.get_ticks_msec() < end:
			if w[3] in ["road", "wet"]:
				other.voice.wheel_speed = 15.0
			if w[3] == "ratchet" and Time.get_ticks_msec() > click: # an arm's length away
				click = Time.get_ticks_msec() + 70
				sfx.call("play", "ratchet_click", AT.hall + Vector3(0, -0.4, -0.5))
			await process_frame
		rec.set_recording_active(false)
		rec.get_recording().save_to_wav("%s/%s.wav" % [args[0], c.replace(":", "-")])
		other.voice.wheel_speed = 0.0
		sfx.call("ambience", "", 0.1)
		if car.voice and car.voice.running():
			car.voice.turn_off()
		if w[0].begins_with("seat"):
			driver.leave()
		await create_timer(0.9).timeout
	print("recorded")
	quit()
