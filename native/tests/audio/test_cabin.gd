extends RefCounted
## What the driver operates: turn signals, wipers, side windows. Long enough, short enough, and never behind a wall.

const T := preload("res://tests/t.gd")
const Player := preload("res://audio/sfx.gd")
const Ears := preload("res://audio/ears.gd")

class Wagon extends Node3D:
	var hinges := {}
	var spots := {"eye": Vector3(-0.36, 1.12, 0.1)}

var s: Node
var car: Wagon
var cam: Camera3D

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _open() -> void:
	car = Wagon.new()
	_tree().root.add_child(car)
	cam = Camera3D.new()
	_tree().root.add_child(cam)
	cam.global_position = car.spots.eye
	cam.make_current()
	s = Player.new()
	_tree().root.add_child(s)
	s.sit_in(car)

func _shut() -> void:
	s.sit_in(null)
	for n: Node in [s, cam, car]:
		n.queue_free()
	await _tree().process_frame

func _wait(sec: float) -> void:
	await _tree().create_timer(sec).timeout

func _pooled(id: String) -> Array:
	return s._pool.keys().filter(func(p: Node) -> bool: return s._pool[p].id == id)

func test_they_fit_the_movement() -> void:
	var t := SoundBank.table()
	for a: Array in [["signal_on", 3, 0.01, 0.08], ["signal_off", 3, 0.01, 0.08], ["wiper_sweep", 3, 0.50, 0.62], ["window_stop", 3, 0.05, 0.45], ["window_motor_start", 2, 0.1, 0.4], ["window_motor_stop", 2, 0.1, 0.6]]:
		if not T.check(t.has(a[0]), "%s is in the table" % a[0]):
			continue
		T.check(t[a[0]].files.size() >= a[1], "%s has %d variations" % [a[0], t[a[0]].files.size()])
		for f: String in t[a[0]].files:
			var len := SoundBank.stream(f).get_length()
			T.check(len >= a[2] and len <= a[3], "%s is %.3f s long" % [f, len])
	for f: String in t.wiper_sweep.files: # slow 0.67 s a stroke, fast 0.46 s at pitch 1.35, the spread of the table on top
		T.check(SoundBank.stream(f).get_length() / (1.35 * (1.0 - t.wiper_sweep.pitch)) < 0.46, "%s is over before the wiper turns round" % f)
	for id: String in ["signal_on", "signal_off"]:
		T.check(t[id].pitch <= 0.01, "%s hardly changes its pitch" % id)
	for id: String in ["window_wind", "window_motor"]:
		T.check(t[id].loop and t.has(t[id].stop), "%s loops and has an end" % id)

func test_no_wall_between_the_hand_and_the_ear() -> void:
	_open()
	var far := Vector3(1.3, 0.9, 0.0) # the other door of a wide car: more than Ears.REACH from the head
	T.check(far.distance_to(car.spots.eye) > Ears.REACH and Ears.side_of(far) != "", "the far door counts as outside for everything else")
	for id: String in ["signal_on", "signal_off", "wiper_sweep", "window_stop", "window_motor_stop"]:
		s.play(id, far)
		var p := _pooled(id)
		T.check(p.size() == 1 and p[0].bus == "Tools", "%s is in the car with you: %s" % [id, p])
	var h: int = s.loop("window_wind", far)
	s._look = 0.0
	s._process(1.0 / 60.0)
	T.check(s._loops[h].player.bus == "Tools", "and so is a loop when the walls are looked at again: %s" % s._loops[h].player.bus)
	s.stop(h)
	await _shut()

func test_they_keep_time_together() -> void:
	_open()
	var missed := 0
	var twice := 0
	var last := {}
	for i in 12: # 4.2 s of turning with the wipers on fast
		var id := "signal_on" if i % 2 == 0 else "signal_off"
		missed += int(s.play(id, Vector3(-0.3, 0.8, -0.5)) <= 0.0)
		missed += int(s.play("wiper_sweep", Vector3(0, 0.9, -0.7), 0.0, 1.35) <= 0.0)
		var now: Array = _pooled(id).filter(func(p: Node) -> bool: return p.playing)
		if now:
			twice += int(last.get(id) == now[-1].stream)
			last[id] = now[-1].stream
		await _wait(0.35)
	T.check(missed == 0, "%d of 24 were swallowed" % missed)
	T.check(last.size() == 2 and twice == 0, "%d times the same click twice" % twice)
	await _shut()

func test_a_window_goes_down_and_stops() -> void:
	_open()
	var crank := Node3D.new()
	car.add_child(crank)
	crank.position = Vector3(-0.75, 0.7, -0.1)
	for id: String in ["window_wind", "window_motor"]:
		var h: int = s.loop(id, crank.global_position)
		s.follow(h, crank)
		await _wait(0.6)
		T.check(s.playing(h) and s._loops[h].gain > 0.9, "%s runs" % id)
		s.stop(h)
		T.check(not s.playing(h) and _pooled(SoundBank.table()[id].stop).size() > 0, "%s ends with the glass at home" % id)
		await _wait(0.4)
		T.check(s._leaving.is_empty(), "and nothing goes on")
	await _shut()
