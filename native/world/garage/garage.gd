class_name Garage
extends Node3D
## The garage. Origin: floor at the shutter line, middle of the front wall. The building runs toward -Z, the road and the sea are at +Z.
## garage.tscn is written by art/garage/write_scene.py; this script moves the sun, the lamps and the shutters.

signal lights_changed(on: bool)
signal shutter_moved(index: int, open: float)
## For the sound team: "radio", "compressor", "sink", "fridge", "office_door", "shutter", "light_switch". on = started or opened.
signal thing_used(what: String, on: bool)

## Sun table from docs/ART_DIRECTION.md: hour, direction to the sun, sun color, sky color, sun strength, sky strength.
const SUN := [
	[6.0, Vector3(0.98, 0.02, 0.18), Color("#ff9a5a"), Color("#26344a"), 0.0, 0.05],
	[7.0, Vector3(0.95, 0.14, 0.28), Color("#ffb878"), Color("#8fa3bd"), 0.7, 0.45],
	[8.0, Vector3(0.86, 0.30, 0.40), Color("#ffd9a8"), Color("#c4d3e4"), 1.7, 0.75],
	[10.0, Vector3(0.50, 0.57, 0.66), Color("#ffefdb"), Color("#c9d9e8"), 2.6, 1.0],
	[12.0, Vector3(0.0, 0.66, 0.75), Color("#fff4e6"), Color("#ccdcea"), 2.8, 1.05],
	[15.0, Vector3(-0.70, 0.45, 0.55), Color("#ffe9cc"), Color("#c3d2e2"), 2.3, 0.95],
	[17.0, Vector3(-0.96, 0.13, 0.24), Color("#ffb56b"), Color("#a9bbd2"), 1.3, 0.70],
	[17.7, Vector3(-0.98, 0.03, 0.18), Color("#ff8a4a"), Color("#5a6a86"), 0.25, 0.22],
	[18.05, Vector3(-0.98, 0.01, 0.18), Color("#b58a80"), Color("#4c5c80"), 0.08, 0.17],
	[18.9, Vector3(0.4, 0.6, 0.7), Color("#8fa6c4"), Color("#34456a"), 0.10, 0.115],
	[19.7, Vector3(0.4, 0.6, 0.7), Color("#8fa6c4"), Color("#26344a"), 0.10, 0.06],
	[24.0, Vector3(0.4, 0.6, 0.7), Color("#8fa6c4"), Color("#1c2738"), 0.10, 0.045],
]
const SLAT_BASE := 0.103
const SLAT_PITCH := 0.0762
const SHUTTER_TOP := 3.4
var _bars := {}
const GI := "res://world/garage/garage_gi_%s.res"
## Things inside the imported models that hands can use: path, kind, label, verb.
const INNER := [
	["building/office/hinge_door_office", "door", "Office door", "Open"], ["building/door_personnel/hinge_door_personnel", "personnel_door", "Side door", "Go home"],
]
## How far a door swings, in degrees. Paths as in INNER, plus lids and doors of furniture.
const SWING := {"building/office/hinge_door_office": 98.0, "building/door_personnel/hinge_door_personnel": -100.0, "office_things/fridge/hinge_fridge_door": 105.0, "workshop/tool_chest/hinge_chest_lid": -72.0}

@export_range(0.0, 24.0, 0.05) var time_of_day := 10.5: set = set_time
## Clouds: x how much of the sky is shut, y how dark they are. Zero is the clear day of the table. Comes from world/weather/weather.gd.
var lid := Vector2.ZERO: set = set_lid
## 0 = everything off, 1 = ceiling tubes and bench lamp, 2 = only the bench lamp.
@export_enum("Off", "On", "Bench only") var light_state := 1: set = set_lights
## How far each roller shutter is open, 0 to 1. Bays 2 and 3 are blocked at the start of the game.
@export var shutters: Array[float] = [1.0, 0.0, 0.0]: set = set_shutters
## Turn off when the town brings its own sun and sky.
@export var own_sky := true: set = set_own_sky
## The simple road and coast in front. The town replaces it.
@export var show_outside := true: set = set_outside
## The last tenant's boat things, bay by bay.
@export var junk_bay_2 := true: set = set_junk_2
@export var junk_bay_3 := true: set = set_junk_3
## One tube that does not want to start. Path under lights/.
@export var failing_tube := "tube_4"

var _day := 1.0
var _sky_color := Color.WHITE
var _gi_open := -1
var _flick := 0.0
var _flick_t := 6.0
var _tries := -1
var _thin: Array[ShaderMaterial] = []
## What the building shows to the street. Under a shut sky these get the light of the sky from out_light, see outside.gdshaderinc.
const SHELL := ["steel_sheet", "steel_shutter", "steel_galv", "steel_painted", "steel_rust", "steel_bare", "steel_dark", "alloy_cast", "brick_outside", "concrete_out", "wood_painted"]
var _shell: Array[ShaderMaterial] = []
var _probe_time := -99.0

func _ready() -> void:
	for m: Array in INNER:
		var n := _n(m[0] as String)
		if n: n.add_to_group("interact"); n.set_meta("kind", m[1]); n.set_meta("label", m[2]); n.set_meta("verb", m[3])
	for f: String in SWING:
		var h := _n(f) as Node3D
		if h: h.set_meta("closed", h.rotation)
	for f: String in FINE:
		var n := get_node_or_null(f)
		if n: for m: Node in n.find_children("*", "VisualInstance3D", true, false): (m as VisualInstance3D).layers = 2
	for m: Node in find_children("*", "MeshInstance3D", true, false):
		# drawn a second time for the sun without being seen in its shadow: drawers inside their cabinet, the floor
		var v := m as MeshInstance3D
		if v.name.begins_with("drawer") or v.name.contains("_drawer"): v.layers = 2
	var fl := get_node_or_null("building/floor")
	if fl: for m: Node in fl.find_children("*", "MeshInstance3D", true, false): (m as MeshInstance3D).layers = 2
	_no_own_shadow(); _only_from_near()
	_sign()
	var ears := get_node_or_null("/root/Sfx")
	if ears: ears.call("building", self, AABB(Vector3(-9.0, -1.0, -12.0), Vector3(18.0, 8.0, 12.0))) # the shutters muffle the street
	set_outside(show_outside); set_junk_2(junk_bay_2); set_junk_3(junk_bay_3)
	set_shutters(shutters); set_own_sky(own_sky); set_time(time_of_day); set_lights(light_state)
	_sounds = preload("res://audio/garage_sounds.gd").new(); add_child(_sounds)

## From down the street nobody sees a wrench on the bench, but it cost as much to draw as the rest of the town together.
func _only_from_near() -> void:
	for path: String in ["workshop", "office_things", "junk_bay_2", "junk_bay_3"]:
		var n := get_node_or_null(path)
		if n == null: continue
		for m: Node in n.find_children("*", "GeometryInstance3D", true, false):
			var g := m as GeometryInstance3D
			var end := 60.0 if g.get_aabb().size.length() > 0.7 else 32.0
			if g.visibility_range_end == 0.0 or g.visibility_range_end > end: g.visibility_range_end = end; g.visibility_range_end_margin = 2.0
	for l: Node in find_children("*", "Light3D", true, false):
		if l is DirectionalLight3D: continue
		var lamp := l as Light3D
		lamp.distance_fade_enabled = true; lamp.distance_fade_shadow = 15.0; lamp.distance_fade_begin = 90.0; lamp.distance_fade_length = 10.0 # shadows end at 25 m: from the road at night they were 2,300 draw calls

## A lamp's own housing need not be drawn into its shadow: the cone of the light already ends where the shade would.
func _no_own_shadow() -> void:
	for path: String in ["lamps/door_lamp", "workshop/bench_lamp_prop", "outside/wall_lamp_1", "outside/wall_lamp_2", "outside/wall_lamp_door"]:
		var n := get_node_or_null(path)
		if n == null: continue
		for m: Node in n.find_children("*", "GeometryInstance3D", true, false): (m as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## The name on the board over the shutters.
func _sign() -> void:
	var board := find_child("sign_panel", true, false) as Node3D
	if board == null or not ResourceLoader.exists("res://assets/garage/textures/sign_name.png"): return
	var box := AABB()
	for m: Node in [board] + board.find_children("*", "MeshInstance3D", true, false):
		if m is MeshInstance3D:
			var b := (global_transform.affine_inverse() * (m as MeshInstance3D).global_transform) * (m as MeshInstance3D).get_aabb()
			box = b if box.size == Vector3.ZERO else box.merge(b)
	var paint := MeshInstance3D.new(); var quad := QuadMesh.new(); quad.size = Vector2(box.size.x, box.size.y); paint.mesh = quad; paint.name = "sign_name"
	var mat := ShaderMaterial.new(); mat.shader = load("res://world/garage/sign_paint.gdshader")
	mat.set_shader_parameter("mask", load("res://assets/garage/textures/sign_name.png")); mat.set_shader_parameter("grunge_tex", load("res://assets/materials/textures/grunge.png"))
	mat.set_shader_parameter("size_m", quad.size); paint.material_override = mat; paint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	paint.position = Vector3(box.get_center().x, box.get_center().y, box.end.z + 0.0015); add_child(paint)

## Finds a path like building/office/hinge_door_office, also when the imported model kept a root of its own in between.
func _n(path: String) -> Node:
	var n: Node = self
	for s: String in path.split("/"):
		var c := n.get_node_or_null(s)
		if c == null and n.get_child_count() == 1: c = n.get_child(0).get_node_or_null(s)
		if c == null: return null
		n = c
	return n

func _process(dt: float) -> void:
	if light_state != 1: return
	_flick_t -= dt
	if _flick_t > 0.0: return
	# burns for a while, then stutters a few times. Mostly on: at night half the shop hangs on this tube
	if _tries > 0: _tries -= 1; _flick = 1.0 if _tries == 0 or _flick < 0.6 else (0.12 if randf() < 0.4 else 0.45); _flick_t = randf_range(0.03, 0.13)
	if _tries == 0: _tries = -1; _flick = 1.0; _flick_t = randf_range(3.0, 14.0)
	elif _tries < 0: _tries = randi_range(3, 9)
	_lamp(failing_tube, _flick)

# ---- what other code may call

## The hands used something of kind radio, light_switch, shutter, compressor, sink, fridge or door. Returns false when it is not ours.
func use(node: Node) -> bool:
	var kind := String(node.get_meta("kind", ""))
	match kind:
		"light_switch":
			set_lights(0 if light_state == 1 else 1)
			for s: Node in find_children("hinge_switch", "MeshInstance3D", true, false): (s as Node3D).rotation.x = deg_to_rad(6.0 if light_state == 1 else -6.0)
			thing_used.emit("light_switch", light_state == 1)
		"shutter":
			var i := node.get_meta("index", 0) as int; var to := 0.0 if _shutter_to(i) > 0.5 else 1.0
			_goal[i] = to
			if _roll.has(i) and (_roll[i] as Tween).is_valid(): (_roll[i] as Tween).kill()
			var t := create_tween(); _roll[i] = t; t.tween_method(func(v: float) -> void: set_shutter(i, v), shutters[i], to, maxf(0.05, absf(to - shutters[i]) * 7.0))
			_said(node, "shutter", to > 0.5, "Close", "Open")
		"radio": _on[kind] = not _on.get(kind, false); _said(node, kind, _on[kind], "Switch off", "Switch on")
		"compressor": _on[kind] = not _on.get(kind, false); _said(node, kind, _on[kind], "Switch off", "Switch on")
		"sink": _on[kind] = not _on.get(kind, false); _said(node, kind, _on[kind], "Turn off", "Wash hands")
		"fridge": _swing(node, "office_things/fridge/hinge_fridge_door", "fridge")
		"door": _swing(node, "building/office/hinge_door_office", "office_door")
		_: return false
	return true

## The title picture: blue hour, the shop lit, bay 1 open and a hand lamp on the engine. Call with false to give the garage back.
var _before := []
## The title is half an hour after sunset. What is left of the sun then (0.08) changed nothing one could see, but its shadow was more than half of all draw calls.
func title_look(on := true) -> void:
	if _sounds: _sounds.call("hush", on) # a career ends or begins: radio, compressor and tap go off
	if on and _before.is_empty(): _before = [time_of_day, light_state, shutters[0]]; set_time(18.1); set_lights(1); set_shutter(0, 1.0)
	elif not on and not _before.is_empty(): var b := _before; _before = []; set_time(b[0]); set_lights(b[1]); set_shutter(0, b[2])
	var l := get_node_or_null("lights/title_lamp") as Light3D
	if l: l.visible = on

func is_on(kind: String) -> bool: return _on.get(kind, false)

var _on := {}
var _sounds: Node ## what all this sounds like
var _goal := {}
var _roll := {}

func _shutter_to(i: int) -> float: return _goal.get(i, shutters[i])

## Both light switches say the same, whoever changed the light.
func _verb(kind: String, verb: String) -> void:
	for n: Node in get_tree().get_nodes_in_group("interact"):
		if is_ancestor_of(n) and n.get_meta("kind", "") == kind: n.set_meta("verb", verb)

func _said(node: Node, what: String, on: bool, verb_on: String, verb_off: String) -> void:
	node.set_meta("verb", verb_on if on else verb_off); thing_used.emit(what, on)

func _swing(node: Node, path: String, what: String) -> void:
	_on[what] = not _on.get(what, false); var to := 1.0 if _on[what] else 0.0
	var t := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); t.tween_method(func(v: float) -> void: set_door(path, v), 1.0 - to, to, 0.7)
	_said(node, what, _on[what], "Close", "Open")

func set_time(v: float) -> void:
	time_of_day = fposmod(v, 24.0)
	if is_inside_tree(): _apply_time()

func set_lid(v: Vector2) -> void:
	if v == lid: return
	lid = v; _probe_time = -99.0
	if is_inside_tree(): _apply_time()

func set_lights(v: int) -> void:
	light_state = v
	if is_inside_tree(): _apply_lights(); lights_changed.emit(v > 0)

func set_shutters(v: Array[float]) -> void:
	shutters = v
	if is_inside_tree():
		for i in shutters.size(): _pose_shutter(i)
		_pick_gi()

func set_shutter(i: int, open: float) -> void:
	shutters[i] = clampf(open, 0.0, 1.0); _pose_shutter(i); _pick_gi(); shutter_moved.emit(i, shutters[i])

## open: 0 closed, 1 fully open. path: a key of SWING.
func set_door(path: String, open: float) -> void:
	var h := _n(path) as Node3D
	if h: h.rotation = (h.get_meta("closed", Vector3.ZERO) as Vector3) + Vector3(0.0, deg_to_rad(SWING.get(path, 90.0) as float) * open, 0.0) if not path.ends_with("lid") else Vector3(deg_to_rad(SWING[path] as float) * open, 0.0, 0.0)

## Turns the hands of the wall clock.
func set_clock(hour: float) -> void:
	var h := _n("workshop/clock/clock_hour") as Node3D; var m := _n("workshop/clock/clock_minute") as Node3D
	if h: h.rotation.z = TAU * hour / 12.0
	if m: m.rotation.z = TAU * fposmod(hour, 1.0)

func set_own_sky(v: bool) -> void:
	own_sky = v
	if not is_inside_tree(): return
	var we := get_node_or_null("environment") as WorldEnvironment
	if we:
		if not we.has_meta("env"): we.set_meta("env", we.environment)
		we.environment = we.get_meta("env") if v else null
	_apply_time()

func set_outside(v: bool) -> void: show_outside = v; _show("outside/ground", v); _show("outside/coast", v)
func set_junk_2(v: bool) -> void: junk_bay_2 = v; _show("junk_bay_2", v)
func set_junk_3(v: bool) -> void: junk_bay_3 = v; _show("junk_bay_3", v)

## Small things do not throw sun shadows of their own; nobody sees them and each costs a draw.
const FINE := ["workshop/bench_clutter", "workshop/pegboard", "workshop/shelf_load_1", "workshop/shelf_load_2", "workshop/notebook", "workshop/inspection_lamp", "workshop/wall_calendar", "workshop/clock", "building/services",
	"office_things/desk_clutter", "office_things/phone", "office_things/ledger", "office_things/key_board", "office_things/notice_board", "office_things/binder_shelf", "office_things/coffee_corner"]

## Hidden things must not stop anybody either.
func _show(path: String, v: bool) -> void:
	var n := _n(path) as Node3D
	if n == null: return
	n.visible = v
	for b in n.find_children("*", "CollisionShape3D", true, false): (b as CollisionShape3D).disabled = not v

# ---- inside

func _pose_shutter(i: int) -> void:
	var occ := get_node_or_null("building/occ_shutter_%d" % (i + 1)) as Node3D
	if occ: occ.visible = shutters[i] < 0.01
	var s := get_node_or_null("building/shutter_%d" % (i + 1))
	if s == null: return
	if s.has_node("shutter"): s = s.get_node("shutter")
	var up := shutters[i] * (SHUTTER_TOP - 0.10)
	_bar(i, s as Node3D, up)
	for c: Node in s.get_children():
		var n := c as Node3D
		if n == null: continue
		if n.name.begins_with("slat_"):
			var y := SLAT_BASE + SLAT_PITCH * n.name.trim_prefix("slat_").to_int() + up
			n.visible = y < SHUTTER_TOP + 0.12; n.position.y = y
		elif n.name.begins_with("shutter_bottom_bar"): n.position.y = up

## What stops people and cars at a shutter: a thin plate from its bottom edge up to the lintel. The model has no collision of its own.
## The same plate throws the shutter's shadow.
func _bar(i: int, at: Node3D, up: float) -> void:
	var b := _bars.get(i) as StaticBody3D
	if b == null:
		b = StaticBody3D.new(); b.name = "col_shutter_%d" % (i + 1); b.collision_layer = 1; b.collision_mask = 0
		var c := CollisionShape3D.new(); c.name = "shape"; c.shape = BoxShape3D.new(); b.add_child(c)
		var p := MeshInstance3D.new(); p.name = "shade"; p.mesh = BoxMesh.new(); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; b.add_child(p) # one plate throws the shadow instead of 26 slats
		for m: Node in at.get_children(): if m.name.begins_with("slat_"): for q: Node in [m] + m.get_children(): if q is GeometryInstance3D: (q as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		at.get_parent().add_child(b); _bars[i] = b
	var k := b.get_child(0) as CollisionShape3D; var h := SHUTTER_TOP - up
	(k.shape as BoxShape3D).size = Vector3(3.4, maxf(h, 0.01), 0.06)
	b.position = at.position + Vector3(0, up + h * 0.5, 0) if at.get_parent() == get_node_or_null("building") else Vector3(0, up + h * 0.5, 0)
	k.disabled = h < 0.2
	var pl := b.get_child(1) as MeshInstance3D
	(pl.mesh as BoxMesh).size = Vector3(3.4, maxf(h, 0.01), 0.03); pl.visible = h > 0.05

## Two bakes of the room, with bay 1 open and closed. The light itself stays live in both.
func _pick_gi() -> void:
	var o := 1 if shutters[0] > 0.35 else 0
	if o == _gi_open: return
	_gi_open = o
	var g := get_node_or_null("gi") as VoxelGI; var p := GI % ("open" if o else "closed")
	if g and ResourceLoader.exists(p): g.data = load(p)
	_probe_time = -99.0; _refresh_probes()

func _refresh_probes() -> void:
	if absf(_probe_time - time_of_day) < 0.4: return
	_probe_time = time_of_day
	for n: String in ["probe_shop", "probe_office"]:
		var p := get_node_or_null(n) as ReflectionProbe
		if p: p.max_distance = 60.0 if p.max_distance != 60.0 else 60.01 # a changed probe is captured again

func _apply_time() -> void:
	var a: Array = SUN[0]; var b: Array = SUN[0]; var f := 0.0
	if time_of_day < SUN[0][0]: a = SUN[-1]; b = SUN[-1]
	else:
		for i in SUN.size() - 1:
			if time_of_day >= SUN[i][0]: a = SUN[i]; b = SUN[i + 1]; f = clampf((time_of_day - a[0]) / (b[0] - a[0]), 0.0, 1.0)
	var moon := time_of_day > 18.05 or time_of_day < 6.0; var dir: Vector3 = (a[1] as Vector3).slerp(b[1], f).normalized() if not moon else Vector3(0.4, 0.6, 0.7).normalized()
	_day = lerpf(a[5], b[5], f); var sun_e := lerpf(a[4], b[4], f); var sky_c: Color = (a[3] as Color).lerp(b[3], f); var sun_c: Color = (a[2] as Color).lerp(b[2], f)
	if lid.x > 0.0: sun_e *= Weather.sun_through(lid.x); sky_c = Weather.gray(sky_c, lid.x, _day); _day *= Weather.dim(lid.x, lid.y, _day); sun_c = sun_c.lerp(Color.WHITE, lid.x * 0.5)
	var sun := get_node_or_null("lights/sun") as DirectionalLight3D
	if sun:
		sun.visible = own_sky and sun_e > 0.01 and _before.is_empty(); sun.light_energy = sun_e; sun.light_color = sun_c; sun.basis = Basis.looking_at(-dir, Vector3.UP)
	if _thin.is_empty(): for n: String in ["steel_sheet", "steel_shutter"]: _thin.append(load("res://assets/materials/%s.tres" % n) as ShaderMaterial)
	for m: ShaderMaterial in _thin: m.set_shader_parameter("sun_dir", dir)
	if _shell.is_empty() and lid.x > 0.0: for n: String in SHELL: _shell.append(load("res://assets/materials/%s.tres" % n) as ShaderMaterial)
	for m: ShaderMaterial in _shell: m.set_shader_parameter("out_light", Vector3(sky_c.r, sky_c.g, sky_c.b) * _day * 0.62 * (1.0 - Weather.sun_through(lid.x)))
	_sky_color = sky_c
	var we := get_node_or_null("environment") as WorldEnvironment
	if we and we.environment and we.environment.sky:
		var m := we.environment.sky.sky_material as ShaderMaterial; var night := clampf(1.0 - _day * 3.0, 0.0, 1.0)
		m.set_shader_parameter("horizon", sky_c.lerp(sun_c, 0.25 * (1.0 - clampf(dir.y * 2.0, 0.0, 1.0)) * (1.0 - night))); m.set_shader_parameter("zenith", sky_c * Color(0.42, 0.58, 0.80)); m.set_shader_parameter("ground", sky_c * Color(0.32, 0.33, 0.32))
		m.set_shader_parameter("cloud_lit", sun_c.lerp(Color.WHITE, 0.4)); m.set_shader_parameter("energy", _day); m.set_shader_parameter("night", night); m.set_shader_parameter("lid", lid)
	for n: Node in find_children("window_*", "", true, false) + [get_node_or_null("building/roof")]:
		if n == null: continue
		for g: Node in n.find_children("*", "MeshInstance3D", true, false): (g as MeshInstance3D).set_instance_shader_parameter("glow", Color(sky_c.r * _day, sky_c.g * _day, sky_c.b * _day) * 0.55)
	for l: Node in get_tree().get_nodes_in_group("garage_outdoor"):
		if is_ancestor_of(l): (l as Light3D).visible = _day < 0.3
	for l: Node in find_children("light_wall_bulb*", "MeshInstance3D", true, false): (l as MeshInstance3D).set_instance_shader_parameter("on", 1.0 if _day < 0.3 else 0.0)
	set_clock(time_of_day); _refresh_probes(); _fill()

func _fill() -> void:
	var l := get_node_or_null("lights/night_fill") as Light3D
	if l: l.light_energy = 0.5 * clampf(1.0 - _day * 2.2, 0.0, 1.0) * [0.0, 1.0, 0.3][light_state]; l.visible = l.light_energy > 0.01

## k: 0 off, 1 on, anything between glows weakly.
func _lamp(n: String, k: float) -> void:
	var l := get_node_or_null("lights/" + n) as Light3D
	if l:
		if not l.has_meta("full"): l.set_meta("full", l.light_energy)
		l.light_energy = (l.get_meta("full") as float) * k; l.visible = k > 0.0 and l.get_meta("full") > 0.0
	var fix := get_node_or_null("lamps/" + n)
	if fix:
		for t: Node in fix.find_children("light_tube_*", "MeshInstance3D", true, false): (t as MeshInstance3D).set_instance_shader_parameter("on", k if l == null or l.get_meta("full") > 0.0 else 0.0)

func _apply_lights() -> void:
	_fill()
	for l: Node in get_tree().get_nodes_in_group("garage_tubes"):
		if is_ancestor_of(l): _lamp(l.name, 1.0 if light_state == 1 else 0.0)
	_verb("light_switch", "Switch off" if light_state == 1 else "Switch on")
	var b := get_node_or_null("lights/bench_lamp") as Light3D
	if b: b.visible = light_state > 0
	var bulb := _n("workshop/bench_lamp_prop/light_bench_bulb") as MeshInstance3D
	if bulb: bulb.set_instance_shader_parameter("on", 1.0 if light_state > 0 else 0.0)
	var d := get_node_or_null("lights/door_lamp") as Light3D # shines into an open engine bay in bay 1
	if d: d.visible = light_state == 1
	var db := _n("lamps/door_lamp/light_bench_bulb") as MeshInstance3D
	if db: db.set_instance_shader_parameter("on", 1.0 if light_state == 1 else 0.0)
