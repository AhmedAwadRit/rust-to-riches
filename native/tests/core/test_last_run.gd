extends RefCounted
## The game notices that it broke off, and starts itself again with another driver once and never in a circle.

const T := preload("res://tests/t.gd")

func test_notices_a_run_without_an_end() -> void:
	LastRun.mark = "user://test_still_running"
	LastRun.end()
	T.check(not LastRun.begin(), "the first run has nothing to report")
	T.check(LastRun.begin(), "that one never ended")
	LastRun.end()
	T.check(not LastRun.begin(), "this one did")
	LastRun.end()
	LastRun.mark = LastRun.MARK

func test_starts_again_once() -> void:
	var none := PackedStringArray()
	T.check(LastRun.start_with("vulkan", "vulkan", none).is_empty(), "nothing to do")
	var with := LastRun.start_with("d3d12", "vulkan", PackedStringArray(["--no-town"]))
	T.check(with == PackedStringArray(["--rendering-driver", "d3d12", "--", "--no-town", LastRun.TRIED]), "asks for it and keeps the rest, got %s" % [with])
	T.check(LastRun.start_with("d3d12", "vulkan", with.slice(3)).is_empty(), "where Direct3D cannot run the engine takes Vulkan again: no circle")
	T.check(LastRun.start_with("nonsense", "vulkan", none).is_empty(), "a broken setting does no harm")

func test_the_engine_has_tried_its_own_choice() -> void:
	T.check(LastRun.FIRST == ProjectSettings.get_setting("rendering/rendering_device/driver.windows"), "both name the same driver")
	T.check(preload("res://core/settings.gd").DEFAULTS.display.driver == LastRun.FIRST, "and so do the settings")
	LastRun.mark = "user://test_still_running"
	LastRun.end()
	T.check(not LastRun.wanted(LastRun.FIRST), "where it is not running after a plain start, this PC cannot do it: no second try at every start")
	T.check(LastRun.wanted(LastRun.other(LastRun.FIRST)), "the player's own choice needs the second start")
	LastRun.begin()
	T.check(not LastRun.wanted(LastRun.other(LastRun.FIRST)), "but not after it broke off: first the game has to say so")
	LastRun.end()
	LastRun.mark = LastRun.MARK

func test_says_what_was_saved() -> void:
	var w := LastRun.words(1798680720, "vulkan")
	T.check("saved at" in w.text and "Direct3D 12" in w.yes, "time and the way out: %s" % w.text)
	T.check(not "saved" in LastRun.words(0, "d3d12").text and "Vulkan" in LastRun.words(0, "d3d12").yes, "without a career, and back again")

func test_a_mac_has_nothing_to_choose() -> void:
	T.check(LastRun.start_with("vulkan", "metal", PackedStringArray(), false).is_empty(), "it never starts a second time")
	var w := LastRun.words(1798680720, "d3d12", false)
	T.check(w.no == "" and "saved at" in w.text and not "Vulkan" in w.text + w.yes, "one button, and no driver a Mac does not have: %s" % w.text)
