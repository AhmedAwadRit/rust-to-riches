class_name HandsOn
extends Node3D
## What measuring and lifting share: eyes of their own, buttons that the assist can press, the list of steps at the side, and giving all of it back.
## Nothing here draws an interface. It says what to show through `hud`, which fits main.hud_call: thing.hud.connect(main.hud_call)

signal hud(method: String, args: Array)

var camera := Camera3D.new()
var lamp := SpotLight3D.new()
var busy := false
var always_assist := false   ## for tests and pictures: as if one button did everything
var auto := false            ## the hands know what to do
var _from := Transform3D.IDENTITY
var _from_fov := 60.0
var _blend := 0.0
var _ghost := {}
var _was := {}
var _away := false
var _mouse_was := Input.MOUSE_MODE_CAPTURED
var _shown := ""

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera.near = 0.02
	camera.fov = 50.0
	add_child(camera)
	lamp.light_color = Color("fff0d8")
	lamp.light_energy = 1.6
	lamp.spot_range = 3.0
	lamp.spot_angle = 38.0
	lamp.spot_angle_attenuation = 1.4
	lamp.light_specular = 0.3
	lamp.position = Vector3(0.05, 0.12, 0.05)
	lamp.visible = false
	camera.add_child(lamp)

## Not in _init: when a node comes into the scene, the engine switches on whatever functions like _input it has. For days this one listened from the
## start, and swallowed every key in the garage.
func _ready() -> void:
	set_process(false)
	set_process_input(false)

## Takes the player's eyes and mouse, starting from where they are.
func _take_over(from_cam: Camera3D) -> void:
	busy = true
	auto = always_assist or _setting("wrench", "manual") == "simple"
	_away = false
	_ghost.clear()
	_was.clear()
	_shown = ""
	_blend = 0.0
	_from = from_cam.global_transform if from_cam else camera.global_transform
	_from_fov = from_cam.fov if from_cam else 60.0
	camera.global_transform = _from
	camera.fov = _from_fov
	_mouse_was = Controls.mouse
	Controls.mouse = Input.MOUSE_MODE_CAPTURED
	hud.emit("crosshair", ["none"])
	camera.make_current()

func _hand_back() -> void:
	hud.emit("tags", [[]])
	hud.emit("checklist", [[], ""])
	hud.emit("crosshair", ["dot"])
	lamp.visible = false
	Controls.mouse = _mouse_was
	busy = false

## Glides back to the player's own eyes. With `facing`, the player ends up looking there: turned by the first parent of the camera that can `face(point)`.
func done(to: Camera3D, facing := Vector3.INF) -> void:
	if facing != Vector3.INF:
		var who: Node = to
		while who and not who.has_method("face"):
			who = who.get_parent()
		if who:
			who.call("face", facing)
	var a := camera.global_transform
	var f := camera.fov
	var t := 0.0
	var sec := 0.0 if _setting("reduced_motion", false) else 0.5
	while t < sec:
		await get_tree().process_frame
		t += get_process_delta_time()
		var x := smoothstep(0.0, 1.0, t / sec)
		camera.global_transform = a.interpolate_with(to.global_transform, x)
		camera.fov = lerpf(f, to.fov, x)
	to.make_current()

## Moves the eyes towards a pose: from the player's in the first second, then straight there.
func _fly(goal: Transform3D, fov: float, dt: float) -> void:
	_blend = 1.0 if _setting("reduced_motion", false) else minf(1.0, _blend + dt / 0.9)
	var x := smoothstep(0.0, 1.0, _blend)
	camera.global_transform = goal if x >= 1.0 else _from.interpolate_with(goal, x)
	camera.fov = lerpf(_from_fov, fov, x)

func _screen() -> Vector2:
	return camera.get_viewport().get_visible_rect().size if camera.is_inside_tree() else Vector2(1920, 1080)

# ---------- buttons ----------

## Is this button down? With the assist on, the plan of the thing itself presses it.
func held_down(action: String) -> bool:
	return bool(_ghost.get(action, false)) or (not auto and Input.is_action_pressed(action))

func pressed(action: String) -> bool:
	return held_down(action) and not _was.get(action, false)

## How far the trigger is in, 0 to 1. A mouse button is all the way.
func squeeze(action: String) -> float:
	return float(_ghost.get(action, 0.0)) if auto else Input.get_action_strength(action)

func _remember_keys() -> void:
	_was = {}
	for a: String in ["use", "alt", "interact", "inspect", "rotate_part", "tool_next", "tool_prev", "move_left", "move_right"]:
		_was[a] = held_down(a)

func _is_away(e: InputEvent) -> bool:
	return e.is_action_pressed("cancel") or (e is InputEventJoypadButton and (e as InputEventJoypadButton).button_index == JOY_BUTTON_B and e.is_pressed())

# ---------- words ----------

func _list(list: Array, title: String) -> void:
	var key := str(list)
	if key != _shown:
		_shown = key
		hud.emit("checklist", [list, title])

## "Hold E: crank it with the remote starter". What to press stands with the step, not over the engine.
func _words(p: Dictionary) -> String:
	if auto and get("stepped") != true:
		return ""
	var key := Controls.words(p.action, _setting_pad())
	var what := ("%s %s" % [p.get("verb", ""), p.get("name", "")]).strip_edges()
	if auto: # where to click is shown at the place itself
		return Facts.up(what)
	return "%s%s: %s%s" % ["Hold " if p.get("hold", 0.0) > 0.0 else "", key, what.left(1).to_lower() + what.substr(1), ". " + p.detail if p.get("detail", "") else ""]

func say(text: String, tone := "") -> void:
	hud.emit("toast", [text, tone])

func sound(id: String, at := Vector3.INF, db := 0.0, speed := 1.0) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s:
		s.call("play", id, at, db, speed)

func wait(sec: float) -> void:
	var t := 0.0
	while t < sec and not _away:
		await get_tree().process_frame
		t += get_process_delta_time()

func _setting(key: String, fallback: Variant) -> Variant:
	var s := get_node_or_null("/root/Settings")
	return s.call("get_value", "gameplay", key, fallback) if s else fallback

func _setting_pad() -> bool:
	var s := get_node_or_null("/root/Settings")
	return s != null and s.get("pad") == true
