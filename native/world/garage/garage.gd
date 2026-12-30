class_name Garage
extends Node3D
## The garage. Origin: floor at the shutter line, middle of the front wall. The building runs toward -Z, the road and the sea are at +Z.
## garage.tscn is written by art/garage/write_scene.py; this script moves the sun, the lamps and the shutters.

signal lights_changed(on: bool)
signal shutter_moved(index: int, open: float)

## Sun table from docs/ART_DIRECTION.md: hour, direction to the sun, sun color, sky color, sun strength, sky strength.
const SUN := [
	[6.0, Vector3(0.98, 0.02, 0.18), Color("#ff9a5a"), Color("#26344a"), 0.0, 0.05],
	[7.0, Vector3(0.95, 0.14, 0.28), Color("#ffb878"), Color("#8fa3bd"), 0.7, 0.45],
	[8.0, Vector3(0.86, 0.30, 0.40), Color("#ffd9a8"), Color("#c4d3e4"), 1.7, 0.75],
	[10.0, Vector3(0.50, 0.57, 0.66), Color("#ffefdb"), Color("#c9d9e8"), 2.6, 1.0],
	[12.0, Vector3(0.0, 0.66, 0.75), Color("#fff4e6"), Color("#ccdcea"), 2.8, 1.05],
	[15.0, Vector3(-0.70, 0.45, 0.55), Color("#ffe9cc"), Color("#c3d2e2"), 2.3, 0.95],
	[17.0, Vector3(-0.96, 0.13, 0.24), Color("#ffb56b"), Color("#a9bbd2"), 1.3, 0.55],
	[17.7, Vector3(-0.98, 0.03, 0.18), Color("#ff8a4a"), Color("#5a6a86"), 0.25, 0.22],
	[18.4, Vector3(0.4, 0.6, 0.7), Color("#8fa6c4"), Color("#26344a"), 0.10, 0.06],
	[24.0, Vector3(0.4, 0.6, 0.7), Color("#8fa6c4"), Color("#1c2738"), 0.10, 0.045],
]
const SLAT_BASE := 0.103
const SLAT_PITCH := 0.0762
const SHUTTER_TOP := 3.4

@export_range(0.0, 24.0, 0.05) var time_of_day := 10.5: set = set_time
## 0 = everything off, 1 = ceiling tubes and bench lamp, 2 = only the bench lamp.
@export_enum("Off", "On", "Bench only") var light_state := 1: set = set_lights
@export var shutters: Array[float] = [1.0, 0.0, 0.0]: set = set_shutters
## Turn off when the town brings its own sun and sky.
@export var own_sky := true

func _ready() -> void:
	set_shutters(shutters); set_time(time_of_day); set_lights(light_state)

func set_time(v: float) -> void:
	time_of_day = fposmod(v, 24.0)
	if is_inside_tree(): _apply_time()

func set_lights(v: int) -> void:
	light_state = v
	if is_inside_tree(): _apply_lights(); lights_changed.emit(v > 0)

func set_shutters(v: Array[float]) -> void:
	shutters = v
	if is_inside_tree():
		for i in shutters.size(): _pose_shutter(i)
		_apply_daylight()

func set_shutter(i: int, open: float) -> void:
	shutters[i] = clampf(open, 0.0, 1.0); _pose_shutter(i); _apply_daylight(); shutter_moved.emit(i, shutters[i])

func _pose_shutter(i: int) -> void:
	var s := get_node_or_null("building/shutter_%d/shutter" % (i + 1))
	if s == null: s = get_node_or_null("building/shutter_%d" % (i + 1))
	if s == null: return
	var up := shutters[i] * (SHUTTER_TOP - 0.10)
	for c in s.get_children():
		if c.name.begins_with("slat_"):
			var y := SLAT_BASE + SLAT_PITCH * c.name.trim_prefix("slat_").to_int() + up
			c.visible = y < SHUTTER_TOP + 0.12; c.position.y = y
		elif c.name.begins_with("shutter_bottom_bar"): c.position.y = up

func _apply_time() -> void:
	var a: Array = SUN[0]; var b: Array = SUN[0]; var f := 0.0
	if time_of_day < SUN[0][0]: a = SUN[-1]; b = SUN[-1]
	else:
		for i in SUN.size() - 1:
			if time_of_day >= SUN[i][0]: a = SUN[i]; b = SUN[i + 1]; f = clampf((time_of_day - a[0]) / (b[0] - a[0]), 0.0, 1.0)
	var moon := time_of_day > 18.05 or time_of_day < 6.0; var dir: Vector3 = (a[1] as Vector3).slerp(b[1], f).normalized() if not moon else Vector3(0.4, 0.6, 0.7).normalized()
	_day = lerpf(a[5], b[5], f); var sun_e := lerpf(a[4], b[4], f); var sky_c: Color = (a[3] as Color).lerp(b[3], f); var sun_c: Color = (a[2] as Color).lerp(b[2], f)
	var sun := get_node_or_null("lights/sun") as DirectionalLight3D
	if sun:
		sun.visible = own_sky and sun_e > 0.01; sun.light_energy = sun_e; sun.light_color = sun_c
		sun.basis = Basis.looking_at(-dir, Vector3.UP); sun.light_volumetric_fog_energy = 1.4
	_sky_color = sky_c
	var we := get_node_or_null("environment") as WorldEnvironment
	if we and we.environment and we.environment.sky:
		var m := we.environment.sky.sky_material as ShaderMaterial; var night := clampf(1.0 - _day * 3.0, 0.0, 1.0)
		m.set_shader_parameter("horizon", sky_c.lerp(sun_c, 0.25 * (1.0 - clampf(dir.y * 2.0, 0.0, 1.0)) * (1.0 - night))); m.set_shader_parameter("zenith", sky_c * Color(0.42, 0.58, 0.80)); m.set_shader_parameter("ground", sky_c * Color(0.32, 0.33, 0.32))
		m.set_shader_parameter("cloud_lit", sun_c.lerp(Color.WHITE, 0.4)); m.set_shader_parameter("energy", _day); m.set_shader_parameter("night", night)
	_apply_daylight()

var _day := 1.0
var _sky_color := Color.WHITE

func _apply_daylight() -> void:
	for l in get_tree().get_nodes_in_group("garage_daylight"):
		var e := _day
		if l.name.begins_with("day_shutter_"): var i := l.name.trim_prefix("day_shutter_").to_int() - 1; e *= 0.55 * shutters[i]; l.area_size.y = maxf(0.05, SHUTTER_TOP * shutters[i]); l.position.y = SHUTTER_TOP - l.area_size.y * 0.5
		elif l.name.begins_with("day_window_"): e *= 0.55
		else: e *= 0.45
		l.light_energy = e; l.light_color = _sky_color; l.visible = e > 0.004

func _apply_lights() -> void:
	for l in get_tree().get_nodes_in_group("garage_tubes"): l.visible = light_state == 1
	var b := get_node_or_null("lights/bench_lamp"); if b: b.visible = light_state > 0
