class_name LastRun
## Knows whether the game ended properly the last time, and starts it with the other graphics driver interface if the player wants that.
## When a graphics driver fails, the game is gone at once and can say nothing. So it says it the next time.

const MARK := "user://still_running"
const TRIED := "--driver-tried"   ## this start already asked for the other one: whatever came out of it stays
const FIRST := "d3d12"              ## what the engine takes by itself, as project.godot says
const NAMES := {"vulkan": "Vulkan", "d3d12": "Direct3D 12"}

static var mark := MARK

## Tests, helpers and the game's own check leave no trace.
static func counts() -> bool:
	return DisplayServer.get_name() != "headless" and not OS.has_environment("RTR_DEV") and not "--check" in OS.get_cmdline_user_args()

## Call once at the start. True if the game before this one never came to its end.
static func begin() -> bool:
	var broke := FileAccess.file_exists(mark)
	var f := FileAccess.open(mark, FileAccess.WRITE)
	if f:
		f.store_string(Time.get_datetime_string_from_system())
	return broke

static func end() -> void:
	if FileAccess.file_exists(mark):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(mark))

## On a Mac there is only one way to the graphics card, and the engine finds it by itself: Metal on Apple chips, Vulkan on Intel.
static func can_choose() -> bool:
	return OS.get_name() == "Windows"

static func other(driver: String) -> String:
	return "vulkan" if driver == "d3d12" else "d3d12"

## What has to be added to the start for this driver. Empty: it runs already, or it was tried. The engine keeps --rendering-driver to itself, so
## nobody here can see that somebody typed it. Who has the other one saved and wants to try this one adds  -- --driver-tried  by hand.
static func start_with(driver: String, running: String, user: PackedStringArray, choice := can_choose()) -> PackedStringArray:
	if not choice or driver == running or not NAMES.has(driver) or TRIED in user:
		return PackedStringArray()
	return PackedStringArray(["--rendering-driver", driver, "--"]) + user + PackedStringArray([TRIED])

## At a plain start: whether the saved driver needs another one. The engine's own choice does not, it was tried already: where something else runs
## after that, this PC cannot do it. And after a crash the game stays with that one until the player has read what happened. It would break off
## again before it could say so.
static func wanted(driver: String) -> bool:
	return driver != FIRST and not FileAccess.file_exists(mark)

## The engine picks its driver before any script runs. So the game ends and starts again by itself. True if it does. What is still set up until
## the end of this picture has to look at OS.is_restart_on_exit_set().
static func use(tree: SceneTree, driver: String, again := false) -> bool:
	if not again and not wanted(driver):
		return false
	var with := start_with(driver, RenderingServer.get_current_rendering_driver_name(), PackedStringArray() if again else OS.get_cmdline_user_args())
	if with.is_empty():
		return false
	end()
	OS.set_restart_on_exit(true, with)
	tree.quit()
	return true

## The words for the title, when the game before this one broke off. `saved`: when the newest career was written, or 0.
static func words(saved: int, driver: String, choice := can_choose()) -> Dictionary:
	var when := ""
	if saved > 0:
		var t := Time.get_datetime_dict_from_unix_time(saved + int(Time.get_time_zone_from_system().bias) * 60)
		when = "Your career is there as it was saved at %d:%02d. " % [t.hour, t.minute]
	if not choice:
		return {"title": "The game crashed last time", "text": when + "If it keeps happening, choose Settings, Graphics, Low.", "yes": "Carry on", "no": ""}
	return {"title": "The game crashed last time", "text": when + "If it keeps happening, the graphics driver may be the reason. %s uses it in another way and may run better. The first start with it takes a minute or two." % NAMES[other(driver)],
		"yes": "Use %s" % NAMES[other(driver)], "no": "Carry on", "calm": true}
