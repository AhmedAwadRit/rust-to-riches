extends RefCounted
## Rain is heard for where you are: on the road, at the gate, under the roof, in a car, and off the edge for a while after it.

const T := preload("res://tests/t.gd")
const Player := preload("res://audio/sfx.gd")
const Ears := preload("res://audio/ears.gd")
const Rain := preload("res://audio/rain_sounds.gd")

class House extends Node3D:
	var shutters: Array[float] = [1.0, 0.0, 0.0]

class Clouds extends Node:
	var rain := 0.0
	var wet := 0.0

class Lid:
	var at := 0.0

class Wagon extends Node3D:
	var hinges := {"door_l": Lid.new(), "top": Lid.new()}
	var spots := {"eye": Vector3(-0.36, 1.12, 0.1)}

const HALL := Vector3(1.0, 1.6, -7.0)
const ROAD := Vector3(1.0, 1.6, 6.0)

var s: Node
var house: House
var sky: Clouds
var cam: Camera3D
var car: Wagon

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _open() -> void:
	house = House.new()
	var b := Node3D.new()
	b.name = "building"
	house.add_child(b)
	for i in 3:
		var g := Node3D.new()
		g.name = "shutter_%d" % (i + 1)
		g.position = Vector3([-5.2, -0.8, 3.6][i], 0, -0.215)
		b.add_child(g)
	_tree().root.add_child(house)
	sky = Clouds.new()
	_tree().root.add_child(sky)
	cam = Camera3D.new()
	_tree().root.add_child(cam)
	cam.make_current()
	s = Player.new()
	_tree().root.add_child(s)
	s.building(house, AABB(Vector3(-9, -1, -12), Vector3(18, 8, 12)))
	s.sit_in(null)
	s.weather(sky)
	car = Wagon.new()
	_tree().root.add_child(car)

func _shut() -> void:
	s.sit_in(null)
	for n: Node in [s, cam, house, sky, car]:
		if is_instance_valid(n):
			n.queue_free()
	await _tree().process_frame
	await _tree().process_frame

func _settle(at: Vector3, frames := 120) -> void:
	cam.global_position = at
	s._look = 0.0
	s._rain._look = 0.0
	for i in frames:
		s._process(1.0 / 60.0)
		s._rain._process(1.0 / 60.0)

func _heard() -> Array:
	var out := []
	for k: String in s._rain.beds:
		var what := "roof" if k in ["drums", "taps"] else k # two layers of one thing
		if s._rain.beds[k].db > -30.0 and not what in out:
			out.append(what)
	out.sort()
	return out

func _bus(what: String) -> String:
	return s._rain.beds[what].player.bus if s._rain.beds.has(what) else "nothing"

func test_dry_is_silent() -> void:
	_open()
	_settle(ROAD)
	T.check(s._rain.beds.is_empty(), "no rain, no sound: %s" % [s._rain.beds.keys()])
	T.near(EngineVoice.wet, 0.0, "and a dry road")
	await _shut()

func test_every_place_has_its_own_rain() -> void:
	_open()
	sky.rain = 0.9
	sky.wet = 1.0
	_settle(ROAD)
	T.check(_heard() == ["ground", "roof"], "on the road: the ground, and the roof from outside: %s" % [_heard()])
	T.check(_bus("ground") == "Ambience street" and _bus("drums") == "Ambience hall", "on the right sides of the wall")
	T.check(s._rain.beds.drums.db < s._rain.beds.ground.db - 10.0, "the roof is far softer out there")
	_settle(HALL)
	T.check(_heard() == ["gate", "ground", "roof"], "in the shop with the gate open: %s" % [_heard()])
	T.check(_bus("gate") == "Ambience hall" and s._rain.beds.gate.player is AudioStreamPlayer3D, "the gate is a place in the shop")
	T.near(s._rain.beds.gate.player.global_position.x, -5.2, "where the open shutter is", 0.05)
	var open: float = s._rain.beds.ground.db
	house.shutters[0] = 0.0
	_settle(HALL)
	T.check(_heard() == ["ground", "roof"], "gate shut: %s" % [_heard()])
	T.check(s._rain.beds.ground.db > open + 9.0 and Ears._sides.street.now.x < -7.0, "now the wall takes from the street, not the rain")
	house.shutters[0] = 1.0
	house.shutters[2] = 1.0
	_settle(Vector3(3.6, 1.6, -2.0))
	T.check(s._rain.beds.gate.player.global_position.x > 2.0, "with two open the nearer one counts: x %.1f" % s._rain.beds.gate.player.global_position.x)
	await _shut()

func test_a_car_keeps_you_dry() -> void:
	_open()
	sky.rain = 0.9
	car.position = Vector3(0, 0, 9)
	s.sit_in(car)
	_settle(car.to_global(car.spots.eye))
	T.check("car" in _heard() and _bus("car") == "Ambience", "rain on your own roof, no door in between: %s, %s" % [_heard(), _bus("car")])
	var shut: float = s._rain.beds.car.db
	car.hinges.top.at = 1.0
	_settle(car.to_global(car.spots.eye))
	T.check(s._rain.beds.car.db < shut - 13.0, "an open top has nothing to drum on")
	car.hinges.top.at = 0.0
	car.position = Vector3(0, 0, -6)
	_settle(car.to_global(car.spots.eye))
	T.check(not s._rain.beds.has("car"), "a car in the shop stands dry")
	await _shut()

func test_taps_become_drumming() -> void:
	_open()
	_settle(HALL)
	var last := -99.0
	for r: float in [0.05, 0.4, 0.6, 0.8, 1.0]:
		sky.rain = r
		_settle(HALL, 5)
		var m: Dictionary = s._rain._want
		var all: float = 10.0 * log(pow(10.0, m.drums / 10.0) + pow(10.0, m.taps / 10.0)) / log(10.0)
		T.check(all > last, "harder rain is louder: %.2f gives %.1f dB" % [r, all])
		last = all
		if r <= 0.4:
			T.check(m.taps > m.drums + 6.0, "%.2f is taps: %.1f against %.1f" % [r, m.taps, m.drums])
		elif r >= 0.8:
			T.check(m.drums > m.taps + 6.0, "%.2f is drumming: %.1f against %.1f" % [r, m.drums, m.taps])
	await _shut()

func test_it_steps_back_while_somebody_talks() -> void:
	_open()
	sky.rain = 0.8
	_settle(HALL)
	var before: float = s._rain.beds.drums.db
	s.speak(car, 1.0, "You want how much for that?")
	_settle(HALL, 60)
	T.near(s._rain.beds.drums.db, before - Rain.LISTEN, "you can hear them", 0.3)
	s._talk.hush()
	_settle(HALL, 60)
	T.near(s._rain.beds.drums.db, before, "and it comes back", 0.3)
	await _shut()

func test_the_edge_drips_after_the_rain() -> void:
	T.near(Rain.drips(1.0), Rain.DRIPS, "most right after it")
	T.check(Rain.drips(0.75) < Rain.drips(1.0) * 0.5 and Rain.drips(0.75) > 0.2, "fewer later: %.2f" % Rain.drips(0.75))
	T.near(Rain.drips(0.5), 0.0, "gone while the ground is still wet")
	_open()
	sky.wet = 1.0
	cam.global_position = Vector3(-4.0, 1.6, -3.0)
	var places := {}
	var end := Time.get_ticks_msec() + 4000
	while Time.get_ticks_msec() < end:
		await _tree().process_frame
		for p: Node in s._pool:
			if s._pool[p].id == "rain_drip":
				places[p.global_position] = p.bus
	T.check(places.size() >= 5 and places.size() <= 32, "%d drops in four seconds" % places.size())
	for at: Vector3 in places:
		T.check((absf(at.x + 5.2) < 1.75 or absf(at.x + 0.8) < 1.75 or absf(at.x - 3.6) < 1.75) and at.z > 0.0 and places[at] == "Ambience street", "a drop at the edge, outside: %s %s" % [at, places[at]])
	await _shut()

func test_it_ends() -> void:
	_open()
	sky.rain = 0.8
	sky.wet = 1.0
	_settle(HALL)
	T.check(s._rain.beds.size() >= 3 and EngineVoice.wet == 1.0, "it rains")
	var held: Array = s._rain.beds.values().map(func(b: Dictionary) -> Node: return b.player)
	sky.queue_free() # the title: the weather is gone, or the game was left
	await _tree().process_frame
	await _tree().process_frame
	_settle(HALL, 240)
	T.check(s._rain.beds.is_empty() and EngineVoice.wet == 0.0, "nothing goes on: %s" % [s._rain.beds.keys()])
	T.check(held.all(func(p: Node) -> bool: return not p.playing and not s._pool[p].loop), "and the players are free again")
	await _shut()

func test_wet_tires_hiss() -> void:
	var v := EngineVoice.new()
	_tree().root.add_child(v)
	v.wheel_speed = 15.0
	v._road()
	T.check(not v._steady.has("tire_wet"), "not on a dry road")
	EngineVoice.wet = 1.0
	v._road()
	var fast: float = v._steady.tire_wet.volume_db
	T.check(v._steady.tire_wet.playing, "a wet one hisses")
	v.wheel_speed = 5.0
	v._road()
	T.check(v._steady.tire_wet.volume_db < fast - 12.0, "far less when slow: %.1f against %.1f" % [v._steady.tire_wet.volume_db, fast])
	v.wheel_speed = 0.0
	v._road()
	T.check(not v._steady.tire_wet.playing, "and not at all standing still")
	EngineVoice.wet = 0.0
	v.queue_free()
	await _tree().process_frame
