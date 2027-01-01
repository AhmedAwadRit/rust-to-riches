extends RefCounted
## Everything in the garage that hands can use is heard, from where it stands, for as long as it runs and not longer.

const T := preload("res://tests/t.gd")

var g: Garage
var s: Node
var v: Node
var cam: Camera3D

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _open() -> void:
	g = (load("res://world/garage/garage.tscn") as PackedScene).instantiate()
	_tree().root.add_child(g)
	g.show_outside = false
	cam = Camera3D.new()
	_tree().root.add_child(cam)
	cam.global_position = Vector3(-4.0, 1.6, -5.0)
	cam.make_current()
	s = _tree().root.get_node("Sfx")
	s.stop_all(0.01)
	v = g._sounds
	g.title_look(false) # as main.gd does when a career starts
	await _wait(0.5)

func _shut() -> void:
	g.queue_free()
	cam.queue_free()
	s.stop_all(0.01)
	await _wait(0.2)

func _wait(sec: float) -> void:
	await _tree().create_timer(sec).timeout

func _until(f: Callable, most: float) -> bool:
	var end := Time.get_ticks_msec() + int(most * 1000.0)
	while not f.call() and Time.get_ticks_msec() < end:
		await _tree().process_frame
	return f.call()

func _node(kind: String, which := 0) -> Node3D:
	return g.find_children("*", "Node3D", true, false).filter(func(n: Node) -> bool: return n.is_in_group("interact") and n.get_meta("kind", "") == kind)[which]

func _loop(id: String) -> Dictionary:
	for l: Dictionary in s._loops.values():
		if l.id == id:
			return l
	return {}

## Every sound that started since the last call of _mark(): id -> player.
var _since := 0
func _mark() -> void:
	_since = Time.get_ticks_usec()

func _heard() -> Dictionary:
	var out := {}
	for p: Node in s._pool:
		if s._pool[p].since >= _since:
			out[s._pool[p].id] = p
	return out

func _near(p: Vector3, id: String, most := 1.3) -> void:
	var h := _heard()
	T.check(h.has(id), "%s is heard, not only %s" % [id, h.keys()])
	if h.has(id):
		T.check(h[id].global_position.distance_to(p) < most, "%s comes from its place: %s, not %s" % [id, p, h[id].global_position])

func test_every_kind_makes_a_sound() -> void:
	await _open()
	var first := {"light_switch": "switch", "radio": "radio_switch", "compressor": "compressor_start", "sink": "tap_open", "fridge": "fridge_open", "door": "office_door_open", "shutter": "shutter_button"}
	for kind: String in first:
		_mark()
		var n := _node(kind)
		T.check(g.use(n), "%s can be used" % kind)
		await _wait(0.1)
		_near(n.global_position, first[kind])
		if kind != "light_switch":
			await _until(func() -> bool: return g._busy.is_empty(), 9.0) # while it moves a press does nothing
			_mark()
			g.use(n)
			await _wait(0.9)
			T.check(not _heard().is_empty(), "%s is heard the second time too" % kind)
	for n: Node in g.find_children("*", "Node3D", true, false):
		if n.is_in_group("interact") and n.get_meta("kind", "") in ["door", "sink", "fridge", "radio", "compressor", "shutter", "light_switch"]:
			T.check(first.has(n.get_meta("kind")), "%s is covered" % n.name)
	await _shut()

func test_two_light_switches() -> void:
	await _open()
	for i in 2:
		var n := _node("light_switch", i)
		cam.global_position = n.global_position + Vector3(0.0, 0.2, -0.7)
		_mark()
		g.use(n)
		_near(n.global_position, "switch", 0.1)
		await _wait(0.2)
	_mark()
	g._flick = 0.1
	g._flick_t = 9.0
	await _wait(0.1)
	g._flick = 1.0
	await _wait(0.1)
	_near(g.get_node("lamps/" + g.failing_tube).global_position, "lamp_tick", 0.1)
	await _shut()

func test_the_shutter_is_heard_while_it_moves() -> void:
	await _open()
	var n := _node("shutter")
	var at := (g.get_node("building/shutter_1") as Node3D).global_position
	_mark()
	g.use(n)
	await _wait(1.6)
	_near(at + Vector3.UP * 2.4, "shutter_loop", 0.1)
	T.check(_loop("shutter_loop").gain > 0.95, "it runs")
	_mark()
	var where: float = g.shutters[0]
	T.check(where > 0.1 and where < 0.95, "half way: %.2f" % where)
	g.use(n)
	await _wait(0.15)
	T.check(_heard().is_empty() and g.shutters[0] < where, "a press while it moves does nothing: %s" % [_heard().keys()])
	T.check(await _until(func() -> bool: return g.shutters[0] <= 0.0, 7.0), "it is down")
	await _wait(0.15)
	g.use(n)
	T.check(await _until(func() -> bool: return g.shutters[0] >= 1.0, 8.0), "it is up")
	await _wait(0.15)
	T.check(_heard().has("shutter_top") and _loop("shutter_loop").is_empty(), "it stops at the top: %s" % [_heard().keys()])
	_mark()
	g.use(n)
	await _wait(1.0)
	g._roll[0].kill() # whoever stops it half way
	await _wait(0.15)
	T.check(_heard().has("shutter_halt") and not _heard().has("shutter_stop") and _loop("shutter_loop").is_empty(), "stopped half way: %s" % [_heard().keys()])
	_mark()
	g.set_shutter(0, 0.0)
	await _wait(0.15)
	T.check(_heard().is_empty(), "set by the game at once, it says nothing: %s" % [_heard().keys()])
	g.set_shutter(0, 0.12)
	g._goal[0] = 1.0
	g.use(n)
	T.check(await _until(func() -> bool: return g.shutters[0] <= 0.0, 3.0), "it is down")
	await _wait(0.15)
	_near(at, "shutter_stop", 0.2)
	await _shut()

func test_the_shutter_is_as_loud_from_the_road() -> void:
	await _open()
	var at := (g.get_node("building/shutter_1") as Node3D).global_position + Vector3.UP * 2.4
	var ears: GDScript = v._sfx.Ears
	g.set_shutter(0, 0.0)
	for p: Array in [[Vector3(-4, 1.6, -5), "hall"], [Vector3(-4, 1.6, 5), "street"]]:
		cam.global_position = p[0]
		s._look = 0.0
		await _wait(0.1)
		T.check(ears.side_of(at) == p[1] and ears.loss(at) == Vector2.ZERO, "from %s it is on side %s, without loss" % [p[0], ears.side_of(at)])
	T.check(ears.side_of(_node("radio").global_position) == "hall" and ears.loss(_node("radio").global_position).x < -5.0, "the radio is behind it")
	await _shut()

func test_the_radio_plays_until_it_is_off() -> void:
	await _open()
	var n := _node("radio")
	g.use(n)
	await _wait(0.4)
	var l := _loop("radio_1") if _loop("radio_1") else _loop("radio_2")
	T.check(not l.is_empty() and l.player.bus == "Music hall" and l.player.global_position.distance_to(n.global_position) < 0.3, "music from the bench: %s" % [l])
	T.check(AudioServer.get_bus_send(AudioServer.get_bus_index("Music hall")) == &"Music", "the music slider is in its way")
	var was: String = l.id
	v._song_left = 0.0
	await _wait(0.2)
	T.check(_loop(was).is_empty() and s._loops.size() >= 1, "the next song comes by itself")
	cam.global_position = Vector3(0, 1.6, 40)
	await _wait(0.5)
	T.check(_loop("radio_1").is_empty() and _loop("radio_2").is_empty(), "out of earshot it costs nothing")
	cam.global_position = Vector3(-4, 1.6, -5)
	await _wait(0.4)
	T.check(not _loop("radio_1").is_empty() or not _loop("radio_2").is_empty(), "back in the shop it still plays")
	g.use(n)
	await _wait(0.3)
	T.check(_loop("radio_1").is_empty() and _loop("radio_2").is_empty(), "off is off")
	await _shut()

func test_the_compressor_rests() -> void:
	await _open()
	var n := _node("compressor")
	g.use(n)
	await _wait(0.2)
	T.check(not _loop("compressor_loop").is_empty(), "it fills its tank")
	v._tank = 0.999
	_mark()
	await _wait(0.4)
	T.check(_loop("compressor_loop").is_empty() and v._tank > 0.95, "full: it cuts out by itself")
	var sec := 0.0
	while not v._pumping and sec < 300.0:
		v._air(0.5)
		sec += 0.5
	T.check(sec > 50.0 and sec < 170.0, "after %.0f s it starts again" % sec)
	sec = 0.0
	while v._pumping and sec < 60.0:
		v._air(0.5)
		sec += 0.5
	T.check(sec > 5.0 and sec < 25.0, "for %.0f s" % sec)
	var h: int = s.loop("spray_loop", Vector3(0, 1, -5))
	sec = 0.0
	while not v._pumping and sec < 60.0:
		v._air(0.5)
		sec += 0.5
	T.check(sec < 12.0, "a spray gun empties it in %.0f s" % sec)
	s.stop(h)
	_mark()
	g.use(n)
	await _wait(0.2)
	T.check(_loop("compressor_loop").is_empty() and not v._pumping, "off is off")
	v._tank = 1.0
	_mark()
	g.use(n)
	await _wait(0.2)
	T.check(_heard().has("switch") and not v._pumping, "on with a full tank: a click and nothing more: %s" % [_heard().keys()])
	await _shut()

func test_doors_and_the_tap() -> void:
	await _open()
	for a: Array in [["door", "office_door_open", "office_door_shut"], ["fridge", "fridge_open", "fridge_shut"]]:
		_mark()
		g.use(_node(a[0]))
		await _wait(0.9)
		T.check(_heard().has(a[1]) and not _heard().has(a[2]), "%s opens: %s" % [a[0], _heard().keys()])
		_mark()
		g.use(_node(a[0]))
		await _wait(0.3)
		T.check(not _heard().has(a[2]), "%s is not shut before it is" % a[0])
		await _wait(0.6)
		T.check(_heard().has(a[2]) and not _heard().has(a[1]), "%s shuts: %s" % [a[0], _heard().keys()])
	g.use(_node("sink"))
	await _wait(1.0)
	T.check(not _loop("tap_loop").is_empty(), "the water runs")
	_mark()
	g.use(_node("sink"))
	await _wait(0.3)
	T.check(_loop("tap_loop").is_empty() and _heard().has("tap_close"), "until it is turned off")
	cam.global_position = _node("fridge").global_position + Vector3(0, 1.4, 1.5)
	await _wait(0.4)
	T.check(not _loop("fridge_loop").is_empty(), "the fridge hums")
	v._hum_left = 0.0
	_mark()
	await _wait(0.5)
	T.check(_loop("fridge_loop").is_empty() and _heard().has("fridge_stop"), "and rests")
	await _shut()

func _everything_on() -> void:
	for k: String in ["radio", "compressor", "sink", "fridge", "shutter"]:
		g.use(_node(k))
	await _wait(1.0)

func test_nothing_goes_on_after_a_career() -> void:
	await _open()
	for title: bool in [true, false]:
		await _everything_on()
		T.check(s._loops.size() >= 4, "everything runs: %d loops" % s._loops.size())
		_mark()
		g.title_look(title)
		await _wait(0.6)
		T.check(s._loops.size() == (0 if title else s._loops.values().filter(func(l: Dictionary) -> bool: return l.id == "fridge_loop").size()), "title %s: these go on: %s" % [title, s._loops.values().map(func(l: Dictionary) -> String: return l.id)])
		T.check(s._leaving.is_empty(), "and nothing is fading for ever")
		T.check(_heard().keys().all(func(id: String) -> bool: return id in ["fridge_loop", "fridge_start"]), "title %s: nothing says goodbye: %s" % [title, _heard().keys()])
		T.check(not g.is_on("radio") and not g.is_on("compressor") and not g.is_on("sink"), "the switches are off as well")
		T.check(_node("radio").get_meta("verb") == "Switch on" and _node("sink").get_meta("verb") == "Wash hands", "and say so")
		if title:
			_mark()
			g._flick = 0.1
			await _wait(0.05)
			g._flick = 1.0
			await _wait(1.0)
			T.check(_heard().is_empty(), "behind the menu the garage keeps quiet: %s" % [_heard().keys()])
			g.title_look(false)
			await _wait(0.4)
	await _shut()
