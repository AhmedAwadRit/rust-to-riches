extends Node
## See garage_in_game.gd. This part names the autoloads, so it is loaded after them.

var main: Node
var bad := 0
var good := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_go.call_deferred()

func ok(yes: bool, what: String) -> void:
	good += int(yes)
	bad += int(not yes)
	print("  ok   " if yes else "  FAIL ", what)

func sec(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func until(f: Callable, what: String, most := 60.0) -> void:
	var end := Time.get_ticks_msec() + int(most * 1000.0)
	while not f.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	if not f.call():
		ok(false, "waited for " + what)

func _go() -> void:
	Saves.set("folder", "user://test_saves_sound")
	main = (load("res://main/main.tscn") as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	await until(func() -> bool: return main.mode == 1, "the title")
	await sec(1.0)
	ok(sounding().is_empty(), "the first title is quiet: %s" % [sounding()])
	await main._start(func() -> bool:
		Game.new_career("Sound", {"seed": 7})
		return true)
	await everything_on()
	await main.title()
	await sec(0.7)
	ok(sounding().is_empty(), "back at the title it is quiet: %s" % [sounding()])
	await main._start(func() -> bool: return Game.load_career(Saves.newest()))
	await sec(0.7)
	ok(sounding().is_empty(), "a loaded career begins quiet: %s" % [sounding()])
	await everything_on()
	await main._start(func() -> bool: return Game.load_career(Saves.newest())) # from the pause menu, without the title
	await sec(0.7)
	ok(sounding().is_empty(), "loaded over a running one, too: %s" % [sounding()])
	await everything_on()
	await main._start(func() -> bool:
		Game.new_career("Sound 2", {"seed": 8})
		return true)
	await sec(0.7)
	ok(sounding().is_empty(), "and a new one: %s" % [sounding()])
	ok(not main.garage.is_on("radio") and not main.garage.is_on("sink") and not main.garage.is_on("compressor"), "everything is off")
	print("garage: %d good, %d bad" % [good, bad])
	get_tree().quit(1 if bad else 0)

func everything_on() -> void:
	await sec(0.5)
	main.player.cam.make_current()
	for n: Node in get_tree().get_nodes_in_group("interact"):
		if main.garage.is_ancestor_of(n) and n.get_meta("kind", "") in ["radio", "compressor", "sink", "fridge", "shutter", "door"]:
			main.garage.use(n)
	await sec(1.2)
	var s := sounding()
	ok("compressor_loop" in s and "tap_loop" in s and "shutter_loop" in s and ("radio_1" in s or "radio_2" in s), "everything runs: %s" % [s])

## What comes out of the garage's things now. While a career is open the fridge may hum and the bad tube tick.
func sounding() -> Array:
	var out := []
	var mine: Array = main.garage._sounds.ONCE + ["shutter_loop", "compressor_loop", "tap_loop", "radio_1", "radio_2"]
	for p: Node in Sfx._pool:
		var id: String = Sfx._pool[p].id
		if p.playing and (id in mine and not (id in ["fridge_start", "lamp_tick"] and main.mode != 1) or id == "fridge_loop" and main.mode == 1):
			out.append(id)
	return out
