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
	T.check(LastRun.first() == ProjectSettings.get_setting("rendering/rendering_device/driver.windows"), "both name the same driver")
	T.check(preload("res://core/settings.gd").DEFAULTS.display.driver == LastRun.first(), "and so do the settings")
	LastRun.mark = "user://test_still_running"
	LastRun.end()
	T.check(not LastRun.wanted(LastRun.first()), "where it is not running after a plain start, this PC cannot do it: no second try at every start")
	T.check(LastRun.wanted(LastRun.other(LastRun.first())), "the player's own choice needs the second start")
	LastRun.begin()
	T.check(not LastRun.wanted(LastRun.other(LastRun.first())), "but not after it broke off: first the game has to say so")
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

## A start that breaks off before the title can never say so. After two of them the third goes another way.
func test_counts_starts_that_never_came_up() -> void:
	LastRun.mark = "user://test_still_running"
	LastRun.end()
	LastRun.begin()
	T.check(LastRun.stuck == 0, "a fresh start")
	LastRun.begin()
	T.check(LastRun.stuck == 1, "one broke off")
	LastRun.begin()
	T.check(LastRun.stuck == LastRun.STUCK, "and another: %d" % LastRun.stuck)
	LastRun.arrived()
	T.check(LastRun.begin() and LastRun.stuck == 0, "this one came up and broke off later: that is for the player to decide")
	LastRun.end()
	LastRun.arrived()
	T.check(not FileAccess.file_exists(LastRun.mark), "what has ended stays ended")
	LastRun.stuck = 0
	LastRun.mark = LastRun.MARK

func test_an_intel_mac_has_opengl_to_fall_back_on() -> void:
	var was := LastRun.mac
	LastRun.mac = true
	T.check(LastRun.first() == "vulkan" and LastRun.other("vulkan") == "opengl3" and LastRun.other("opengl3") == "vulkan", "to and fro")
	T.check(LastRun.known("d3d12") == "vulkan" and LastRun.known("opengl3") == "opengl3", "the settings start with a driver Windows has")
	var with := LastRun.start_with("opengl3", "vulkan", PackedStringArray([LastRun.WRONG]), true)
	T.check(with == PackedStringArray(["--rendering-driver", "opengl3", "--", LastRun.WRONG, LastRun.TRIED]), "got %s" % [with])
	T.check(LastRun.start_with("d3d12", "vulkan", PackedStringArray(), true).is_empty(), "never a driver the engine would refuse")
	var w := LastRun.words(0, "vulkan", true)
	T.check("OpenGL" in w.yes and not "Direct3D" in w.text, "after a crash: %s" % w.text)
	T.check("OpenGL" in LastRun.words_changed(with.slice(3), "opengl3").text, "it says what it did")
	LastRun.mac = was
	T.check(LastRun.known("opengl3") == LastRun.first() and LastRun.known("vulkan") == "vulkan", "and Windows does not take a Mac's")
	T.check(LastRun.words_changed(PackedStringArray([LastRun.TRIED]), "vulkan").is_empty(), "nothing to say when the player chose it")
	T.check("Vulkan" in LastRun.words_changed(PackedStringArray([LastRun.NEVER]), "vulkan").text, "two starts that never came up")
