extends RefCounted
## Shutters, car doors and hoods muffle: known states, no rays. Open, everything has to sound as it did before there were walls.

const T := preload("res://tests/t.gd")
const Player := preload("res://audio/sfx.gd")
const Ears := preload("res://audio/ears.gd")

class House extends Node3D:
	var shutters: Array[float] = [1.0, 0.0, 0.0]

class Lid:
	var at := 0.0

class Wagon extends Node3D:
	var hinges := {"door_l": Lid.new(), "door_r": Lid.new(), "hood": Lid.new(), "glovebox": Lid.new()}
	var spots := {"eye": Vector3(-0.36, 1.12, 0.1)}

const HALL := Vector3(1.0, 1.6, -6.0)
const ROAD := Vector3(1.0, 1.6, 6.0)

var s: Node
var house: House
var cam: Camera3D

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _open() -> void:
	house = House.new()
	_tree().root.add_child(house)
	cam = Camera3D.new()
	_tree().root.add_child(cam)
	cam.make_current()
	s = Player.new()
	_tree().root.add_child(s)
	s.building(house, AABB(Vector3(-9, -1, -12), Vector3(18, 8, 12)))
	s.sit_in(null)

func _shut() -> void:
	s.sit_in(null)
	for n: Node in [s, cam, house]:
		n.queue_free()
	await _tree().process_frame

## Looks at once and lets everything arrive.
func _settle(at: Vector3) -> void:
	cam.global_position = at
	s._look = 0.0
	for i in 90:
		s._process(1.0 / 60.0)

func _db(side: String) -> Vector2:
	return Ears._sides[side].now

func test_an_open_shutter_changes_nothing() -> void:
	_open()
	for at in [HALL, ROAD]:
		_settle(at)
		T.check(_db("street") == Vector2.ZERO and _db("hall") == Vector2.ZERO, "shutter up at %s: street %s, hall %s" % [at, _db("street"), _db("hall")])
	for i in AudioServer.bus_count:
		var n := AudioServer.get_bus_name(i)
		if " " in n:
			T.near(AudioServer.get_bus_effect(i, 0).gain, 1.0, "%s: the shelf is flat" % n)
			T.near(AudioServer.get_bus_effect(i, 1).volume_db, 0.0, "%s: the volume is untouched" % n)
			T.near(AudioServer.get_bus_volume_db(i), 0.0, "%s: so is the bus" % n)
	await _shut()

func test_a_shut_shutter_muffles_the_other_side() -> void:
	_open()
	house.shutters[0] = 0.0
	_settle(HALL)
	T.check(_db("street").x < -5.0 and _db("street").y < -10.0, "from the hall the street is quieter and duller: %s" % _db("street"))
	T.check(_db("hall") == Vector2.ZERO, "the hall itself is not")
	var down := _db("street")
	house.shutters[0] = 0.5
	_settle(HALL)
	T.check(_db("street").x > down.x and _db("street").x < -0.5, "half way up is in between: %s" % _db("street"))
	house.shutters[0] = 0.0
	_settle(ROAD)
	T.check(_db("hall").x < -5.0 and _db("street") == Vector2.ZERO, "from the road it is the other way round: hall %s, street %s" % [_db("hall"), _db("street")])
	house.shutters[1] = 1.0
	_settle(HALL)
	T.check(_db("street") == Vector2.ZERO, "any shutter that is up lets the street in")
	await _shut()

func test_sounds_are_on_the_right_side() -> void:
	_open()
	house.shutters[0] = 0.0
	_settle(HALL)
	for a: Array in [["bolt_drop", HALL, "Tools hall"], ["horn", ROAD, "Engines street"], ["crowd_react", ROAD, "Voices street"], ["ui_select", Vector3.INF, "Interface"], ["paper", Vector3.INF, "Tools"]]:
		s._when.clear()
		s.play(a[0], a[1])
		var on := ""
		for p: Node in s._pool:
			if s._pool[p].id == a[0]:
				on = p.bus
		T.check(on == a[2], "%s goes through \"%s\", not \"%s\"" % [a[0], a[2], on])
	var h: int = s.loop("grinder_free", HALL)
	s.move(h, ROAD)
	_settle(HALL)
	T.check(s._loops[h].player.bus == "Tools street", "a loop that was carried out is outside: %s" % s._loops[h].player.bus)
	s.stop(h)
	s.ambience("garage_day", 0.05)
	s._somewhere("gull", 0.0)
	for p: Node in s._pool:
		if s._pool[p].id == "gull":
			T.check(p.bus == "Ambience street", "a gull is always outside: %s" % p.bus)
	await _shut()

func test_the_shop_has_an_air_of_its_own() -> void:
	_open()
	s.ambience("garage_day", 0.05)
	_settle(HALL)
	T.check(s._room.is_empty(), "shutter up: only the bed that was made with the door up")
	T.check(s._place.player.bus == "Ambience street", "and that one is the street")
	house.shutters[0] = 0.0
	_settle(HALL)
	T.check(s._room.get("id", "") == "garage_night" and s._room.gain > 0.95 and s._room.player.bus == "Ambience hall", "shutter down: the deeper room comes in: %s" % [s._room])
	_settle(ROAD)
	T.check(s._room.is_empty(), "out on the road it is not there")
	_settle(HALL)
	s.ambience("town_day", 0.05)
	_settle(HALL)
	T.check(s._room.is_empty() and s._leaving.is_empty(), "it leaves with the place")
	await _shut()

func test_car_doors_keep_the_world_out() -> void:
	_open()
	var car := Wagon.new()
	_tree().root.add_child(car)
	car.position = Vector3(0, 0, -5)
	var eye := car.to_global(car.spots.eye)
	car.hinges.glovebox.at = 1.0
	_settle(eye)
	T.check(_db("hall") == Vector2.ZERO, "standing next to it changes nothing")
	s.sit_in(car)
	_settle(eye)
	var shut := _db("hall")
	T.check(shut.x < -3.0 and shut.y < -10.0 and _db("street") == shut, "all doors shut: hall %s, street %s" % [shut, _db("street")])
	s._when.clear()
	s.play("gear_shift", eye)
	s.play("horn", eye + Vector3(0, 0, -0.4))
	for p: Node in s._pool:
		if s._pool[p].id in ["gear_shift", "horn"]:
			T.check(not " " in p.bus, "%s is in here with you: %s" % [s._pool[p].id, p.bus])
	car.hinges.door_r.at = 1.0
	_settle(eye)
	T.check(_db("hall") == Vector2.ZERO, "one door open: as before, %s" % _db("hall"))
	car.hinges.door_r.at = 0.0
	house.shutters[0] = 0.0
	_settle(eye)
	T.check(_db("street").x < shut.x - 5.0 and _db("hall") == shut, "behind doors and shutter the street is duller still: %s" % _db("street"))
	car.free() # the title screen throws the car away with you in it
	_settle(HALL)
	T.check(_db("hall") == Vector2.ZERO, "no car, no doors")
	await _shut()

func test_a_hood_muffles_what_lies_under_it() -> void:
	_open()
	var car := Wagon.new()
	_tree().root.add_child(car)
	car.position = Vector3(0, 0, -5)
	var v := EngineVoice.new()
	v.set_faults_from(["bigEnd", "belt"])
	car.add_child(v)
	v.start()
	_settle(HALL)
	var run := func(sec: float) -> void:
		for i in int(sec * 60.0):
			s._process(1.0 / 60.0)
			v._process(1.0 / 60.0)
	run.call(3.0)
	T.check(v._ways.hood.now == Vector2.ZERO and v._ways.all.now == Vector2.ZERO, "nobody told it about a hood: as before")
	v.lid = func() -> float: return car.hinges.hood.at
	run.call(1.0)
	T.check(v._ways.hood.now.x < -1.5 and v._ways.hood.now.y < -6.0, "hood shut: %s" % v._ways.hood.now)
	T.check(v._groups.bay.player.bus == v._ways.hood_bus and v._groups.belt.player.bus == v._ways.hood_bus if v._groups.has("belt") else true, "the bay is under it")
	for place: String in ["exhaust", "bottom", "under"]:
		T.check(v._groups[place].player.bus == v._ways.bus, "%s is not: %s" % [place, v._groups[place].player.bus])
	v.listen_to("top")
	run.call(1.0)
	T.check(v._ways.hood.now == Vector2.ZERO, "a stethoscope hears through it")
	v.listen_to("")
	car.hinges.hood.at = 1.0
	run.call(1.0)
	T.check(v._ways.hood.now == Vector2.ZERO, "hood open: as before")
	house.shutters[0] = 0.0
	_settle(ROAD)
	run.call(1.0)
	T.check(v._ways.all.now.x < -5.0, "from the road, behind the shutter: %s" % v._ways.all.now)
	house.shutters[0] = 1.0
	s.sit_in(car)
	_settle(car.to_global(car.spots.eye))
	run.call(1.0)
	T.check(v._ways.all.now == Vector2.ZERO, "your own engine reaches you through the car, not through the doors")
	car.queue_free()
	await _shut()

func test_more_engines_than_buses() -> void:
	_open()
	var all: Array[EngineVoice] = []
	for i in AudioBuses.ENGINES + 1:
		var v := EngineVoice.new()
		_tree().root.add_child(v)
		v.start()
		all.append(v)
	var seen := {}
	for v in all.slice(0, AudioBuses.ENGINES):
		seen[v._ways.bus] = true
	T.check(seen.size() == AudioBuses.ENGINES, "each has its own: %s" % [seen.keys()])
	T.check(all[-1]._ways.is_empty() and all[-1]._groups.bay.player.bus == "Engines", "one too many is heard as before")
	all[1].turn_off() # it was still cranking, so it stops at once
	all[-1].turn_off()
	all[-1].start()
	T.check(not all[-1]._ways.is_empty() and all[1]._ways.is_empty() and all[1]._groups.bay.player.bus == "Engines", "a silent engine gives its buses up")
	for v in all:
		v.queue_free()
	await _shut()

func test_it_glides() -> void:
	var w: RefCounted = Ears.Way.new()
	w.goal = Ears.WALL + Ears.CABIN
	var worst := 0.0
	var past := 0.0
	var sec := 0.0
	while w.now != w.goal and sec < 3.0:
		var was: Vector2 = w.now
		w.glide(1.0 / 60.0)
		sec += 1.0 / 60.0
		worst = maxf(worst, was.distance_to(w.now))
		past = maxf(past, w.goal.x - w.now.x)
	T.check(sec > 0.2 and sec < 1.2, "it takes %.2f s" % sec)
	T.check(worst < 3.5, "the largest step in a frame is %.2f dB" % worst)
	T.check(past < 0.05, "it does not swing past: %.3f dB" % past)
	w.goal = Vector2.ZERO
	w.glide(2.0)
	T.check(w.now.x < -1.0, "a frame that took two seconds is not a jump: %s" % w.now)

## Plays a stream into a bus and hears what comes out of the next one.
func _through(stream: AudioStream, into: String, out: String, seconds: float, during := Callable()) -> PackedVector2Array:
	var c := AudioEffectCapture.new()
	c.buffer_length = seconds + 2.0
	var b := AudioServer.get_bus_index(out)
	AudioServer.add_bus_effect(b, c, 0)
	var p := AudioStreamPlayer.new()
	p.stream = stream
	p.bus = into
	_tree().root.add_child(p)
	p.play()
	var want := int(seconds * AudioServer.get_mix_rate())
	var end := Time.get_ticks_msec() + 20000
	while c.get_frames_available() < want and Time.get_ticks_msec() < end:
		if during.is_valid():
			during.call(c.get_frames_available() / AudioServer.get_mix_rate())
		await _tree().process_frame
	var x := c.get_buffer(mini(want, c.get_frames_available()))
	p.queue_free()
	AudioServer.remove_bus_effect(b, 0)
	return x

## Two sine waves, whole cycles in the file. Godot plays the frame at loop_end too, so there is one more, the same as the first.
func _tones(low: float, high: float) -> AudioStreamWAV:
	var d := PackedByteArray()
	d.resize(44101 * 2)
	for i in 44101:
		d.encode_s16(i * 2, int(9000.0 * sin(TAU * low * i / 44100.0) + 9000.0 * sin(TAU * high * i / 44100.0)))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = 44100
	w.data = d
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = 44100
	return w

## How loud one tone is in the last half second, in dB.
func _tone(x: PackedVector2Array, hz: float) -> float:
	var rate := AudioServer.get_mix_rate()
	var n := int(rate * 0.5)
	var a := 0.0
	var b := 0.0
	for i in n:
		var v := x[x.size() - n + i].x
		a += v * cos(TAU * hz * i / rate)
		b += v * sin(TAU * hz * i / rate)
	return linear_to_db(maxf(sqrt(a * a + b * b) * 2.0 / n, 1e-6))

func test_the_sound_does_what_the_numbers_say() -> void:
	_open()
	var w := _tones(100.0, 4000.0)
	house.shutters[0] = 1.0
	_settle(HALL)
	var plain: PackedVector2Array = await _through(w, "Tools", "Tools", 0.8)
	var up: PackedVector2Array = await _through(w, "Tools street", "Tools", 0.8)
	house.shutters[0] = 0.0
	_settle(HALL)
	var down: PackedVector2Array = await _through(w, "Tools street", "Tools", 0.8)
	for hz: float in [100.0, 4000.0]:
		T.near(_tone(up, hz), _tone(plain, hz), "%d Hz through an open shutter" % hz, 0.02)
	T.near(_tone(down, 100.0) - _tone(plain, 100.0), Ears.WALL.x, "100 Hz through a shut one", 1.5)
	T.near(_tone(down, 4000.0) - _tone(plain, 4000.0), Ears.WALL.x + Ears.WALL.y, "4 kHz through a shut one", 1.5)
	await _shut()

func test_nothing_clicks() -> void:
	_open()
	_settle(HALL)
	var w := _tones(220.0, 220.0)
	var steady: PackedVector2Array = await _through(w, "Tools street", "Tools", 0.6)
	var moving: PackedVector2Array = await _through(w, "Tools street", "Tools", 2.4, func(t: float) -> void:
		house.shutters[0] = 1.0 if fmod(t, 0.8) < 0.4 else 0.0) # slammed, much faster than the motor
	# A click bends the wave: the third difference of a pure tone is tiny, that of a step is not.
	var bend := func(x: PackedVector2Array) -> float:
		var most := 0.0
		for i in range(2048, x.size() - 3):
			most = maxf(most, absf(x[i + 3].x - 3.0 * x[i + 2].x + 3.0 * x[i + 1].x - x[i].x))
		return most
	var a: float = bend.call(steady)
	var b: float = bend.call(moving)
	for i in range(12000, steady.size()):
		steady[i] *= 0.944 # half a dB at once: that is what a click looks like to this test
	T.check(bend.call(steady) > 0.004, "it would hear a click: %.5f" % bend.call(steady))
	T.check(b < maxf(a * 4.0, 0.004), "a slammed shutter bends the tone by %.5f, a steady one by %.5f" % [b, a])
	await _shut()

# ---------- the game itself ----------

func test_the_garage_says_where_it_is() -> void:
	var g := Garage.new()
	_tree().root.add_child(g)
	T.check(Ears._garage == g, "world/garage/garage.gd tells Sfx about itself")
	T.check(Ears._room == (load("res://main/main.gd") as GDScript).get_script_constant_map().INDOORS, "with the same walls as main.gd")
	T.near(Ears.gap(), 1.0, "bay 1 is open in the morning")
	g.set_shutter(0, 0.0)
	T.near(Ears.gap(), 0.0, "set_shutter() is heard")
	g.queue_free()
	await _tree().process_frame

func test_a_real_car() -> void:
	var d := SimCar.create(SimRng.make(3), "pico", "pictures", 0.1)
	var c := Car.make(d, {"small_maps": true})
	_tree().root.add_child(c)
	var who := Driver.new()
	who.may_drive = false
	who.enter(c)
	T.check(Ears.seat() == c, "sitting down is heard")
	T.near(Ears.doors(), 0.0, "all doors shut")
	c.set_open("door_r", true, true)
	T.near(Ears.doors(), 1.0, "one open")
	c.set_open("door_r", false, true)
	c.set_open("glovebox", true, true)
	c.set_open("hood", true, true)
	T.near(Ears.doors(), 0.0, "hood and glovebox are no way out")
	c.crank()
	T.check(c.voice.lid.is_valid() and is_equal_approx(c.voice.lid.call(), 1.0), "the engine knows its hood is up")
	c.set_open("hood", false, true)
	T.near(c.voice.lid.call(), 0.0, "and down")
	c.from_below = true
	T.near(c.voice.lid.call(), 1.0, "from underneath there is no hood")
	who.leave()
	T.check(Ears.seat() == null, "getting out is heard")
	c.queue_free()
	await _tree().process_frame
