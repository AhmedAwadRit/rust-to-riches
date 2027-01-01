class_name LastRun
## Knows whether the game ended properly the last time, and starts it with the other graphics driver interface if the player wants that.
## When a graphics driver fails, the game is gone at once and can say nothing. So it says it the next time.

const MARK := "user://still_running"
const TRIED := "--driver-tried"   ## this start already asked for the other one: whatever came out of it stays
const WRONG := "--drew-wrong"     ## this start comes from one that drew a torn picture
const NEVER := "--never-came-up"  ## and this one from starts that broke off before the title
const NAMES := {"vulkan": "Vulkan", "d3d12": "Direct3D 12"}
const MAC_NAMES := {"vulkan": "Vulkan", "opengl3": "OpenGL"}
const STUCK := 2                    ## so many starts in a row may end before the title comes up

static var mark := MARK
static var mac := OS.get_name() == "macOS"
static var stuck := 0               ## starts in a row before this one that never came as far as the title

static func names() -> Dictionary:
	return MAC_NAMES if mac else NAMES

## What the engine takes by itself, as project.godot says. On an Intel Mac there is no Metal for it.
static func first() -> String:
	return "vulkan" if mac else "d3d12"

## A saved driver this computer has, or else the engine's own choice.
static func known(driver: String) -> String:
	return driver if names().has(driver) else first()

## Tests, helpers and the game's own check leave no trace.
static func counts() -> bool:
	return DisplayServer.get_name() != "headless" and not OS.has_environment("RTR_DEV") and not "--check" in OS.get_cmdline_user_args()

## Call once at the start. True if the game before this one never came to its end.
static func begin() -> bool:
	var broke := FileAccess.file_exists(mark)
	var was := FileAccess.get_file_as_string(mark) if broke else ""
	stuck = was.get_slice(" ", 1).to_int() + 1 if was.begins_with("loading ") else 0
	_note("loading %d %s" % [stuck, Time.get_datetime_string_from_system()])
	return broke

## The title is there: whatever breaks off now, it was not the start.
static func arrived() -> void:
	if FileAccess.file_exists(mark):
		_note("playing %s" % Time.get_datetime_string_from_system())

static func _note(t: String) -> void:
	var f := FileAccess.open(mark, FileAccess.WRITE)
	if f:
		f.store_string(t)

static func end() -> void:
	if FileAccess.file_exists(mark):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(mark))

## On a Mac with an Apple chip there is only one good way to the graphics card, and the engine finds it by itself: Metal. Intel Macs have two.
static func can_choose() -> bool:
	return OS.get_name() == "Windows" or OS.get_name() == "macOS" and Engine.get_architecture_name() == "x86_64"

static func other(driver: String) -> String:
	if mac:
		return "vulkan" if driver.begins_with("opengl3") else "opengl3"
	return "vulkan" if driver == "d3d12" else "d3d12"

## The start has to go another way: it never got as far as the title, or the picture was torn. True if the game is on its way out.
## Only for Intel Macs. On Windows the first start takes minutes, and who loses patience twice must not land on the driver that runs worse.
static func give_up(tree: SceneTree, settings: Node, why: String) -> bool:
	if not can_choose() or why == WRONG and TRIED in OS.get_cmdline_user_args(): # torn both ways: then this one stays
		return false
	var to := other(RenderingServer.get_current_rendering_driver_name())
	if counts():
		settings.set_value("display", "driver", to)
		settings.save()
	return use(tree, to, true, why)

## What has to be added to the start for this driver. Empty: it runs already, or it was tried. The engine keeps --rendering-driver to itself, so
## nobody here can see that somebody typed it. Who has the other one saved and wants to try this one adds  -- --driver-tried  by hand.
static func start_with(driver: String, running: String, user: PackedStringArray, choice := can_choose()) -> PackedStringArray:
	if not choice or driver == running or not names().has(driver) or TRIED in user:
		return PackedStringArray()
	return PackedStringArray(["--rendering-driver", driver, "--"]) + user + PackedStringArray([TRIED])

## At a plain start: whether the saved driver needs another one. The engine's own choice does not, it was tried already: where something else runs
## after that, this PC cannot do it. And after a crash the game stays with that one until the player has read what happened. It would break off
## again before it could say so.
static func wanted(driver: String) -> bool:
	return driver != first() and not FileAccess.file_exists(mark)

## The engine picks its driver before any script runs. So the game ends and starts again by itself. True if it does. What is still set up until
## the end of this picture has to look at OS.is_restart_on_exit_set().
static func use(tree: SceneTree, driver: String, again := false, why := "") -> bool:
	if not again and not wanted(driver):
		return false
	var user := OS.get_cmdline_user_args()
	if again: # a new try: what the last one had to say does not count any more
		user = PackedStringArray(Array(user).filter(func(a: String) -> bool: return not a in [TRIED, WRONG, NEVER]))
	if why:
		user.append(why)
	var with := start_with(driver, RenderingServer.get_current_rendering_driver_name(), user)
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
	var why := "OpenGL looks simpler, but it runs on almost every Mac." if mac and other(driver) == "opengl3" else "%s uses it in another way and may run better." % names()[other(driver)]
	return {"title": "The game crashed last time", "text": when + "If it keeps happening, the graphics driver may be the reason. %s The first start with it takes a minute or two." % why,
		"yes": "Use %s" % names()[other(driver)], "no": "Carry on", "calm": true}

## The words after the game has changed the driver by itself. Empty: it has not.
static func words_changed(user: PackedStringArray, running: String) -> Dictionary:
	var now: String = names().get(running, running)
	if WRONG in user:
		return {"title": "Simpler graphics", "text": "This Mac drew the full graphics wrong, so the game uses %s now. You can try the other way again in the settings, under Display." % now, "yes": "Good", "no": ""}
	if NEVER in user:
		return {"title": "Another graphics driver", "text": "The last two starts broke off before you got here, so the game uses %s now. You can change that in the settings, under Display." % now, "yes": "Good", "no": ""}
	return {}
