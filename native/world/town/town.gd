class_name Town
extends Node3D
## Careen. The garage's shutter line is the origin, the sea is at +Z, east is +X. town.tscn is written by art/town/write_scene.py.
##   spot("caulkers_2")      where a car stands, or a door, a customer, a view, the start of a test stretch. All ids: spot_ids().
##   seller("Ines Kowalczyk")  door, places to stand and both car spots of one person.
##   surface_at(point)       what is under a point: surface, grip, height, normal, road.

signal time_changed(hour: float)

## Hour, direction to the sun, its color, the sky's color, sun strength, sky strength. Same table as the garage's (docs/ART_DIRECTION.md).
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
const MATERIALS := ["town_solid", "town_glass", "town_road", "town_ground", "town_sea", "town_sign", "town_decal", "town_leaf", "town_far", "town_beacon"]
const DIR := "res://assets/town/materials/"

@export_range(0.0, 24.0, 0.05) var time_of_day := 10.5: set = set_time
## 0 dry, 1 after rain: puddles in the low spots.
@export_range(0.0, 1.0, 0.01) var wet := 0.0: set = set_wet
## How hard it rains: rings in the puddles.
var rain := 0.0: set = set_rain
## Off when somebody else brings the sun, the sky and the haze.
@export var own_sky := true: set = set_own_sky

## Clouds, as in garage.gd: x how much of the sky is shut, y how dark they are.
var lid := Vector2.ZERO: set = set_lid
var night := 0.0
var _mats: Array[ShaderMaterial] = []
var _hands: Array[Node3D] = []

func _ready() -> void:
	for id: String in MATERIALS:
		var m := (load(DIR + id + ".tres") if ResourceLoader.exists(DIR + id + ".tres") else null) as ShaderMaterial
		if m: _mats.append(m)
	for n: Node in get_tree().get_nodes_in_group("town_many"):
		if is_ancestor_of(n) and n.has_meta("places"): (n as MultiMeshInstance3D).multimesh.buffer = n.get_meta("places")
	_clock(); set_own_sky(own_sky); set_wet(wet); set_time(time_of_day)

func set_own_sky(on: bool) -> void:
	own_sky = on
	if not is_inside_tree(): return
	var we := get_node_or_null("environment") as WorldEnvironment
	if we and not on: we.queue_free()
	var sun := get_node_or_null("sun") as DirectionalLight3D
	if sun: sun.visible = on

func set_wet(v: float) -> void:
	wet = v
	for m in _mats: m.set_shader_parameter("wet", v)

func set_rain(v: float) -> void:
	rain = v
	for m in _mats: m.set_shader_parameter("rain", v)

func set_lid(v: Vector2) -> void:
	if v == lid: return
	lid = v; set_time(time_of_day)

func set_time(v: float) -> void:
	time_of_day = fposmod(v, 24.0)
	if not is_inside_tree(): return
	var s := Weather.veil(sun_at(time_of_day), lid.x, lid.y); night = s.night
	for m in _mats: m.set_shader_parameter("night", night); m.set_shader_parameter("day", s.day)
	var sun := get_node_or_null("sun") as DirectionalLight3D
	if sun and own_sky: sun.visible = s.strength > 0.01; sun.light_energy = s.strength; sun.light_color = s.color; sun.basis = Basis.looking_at(-s.dir, Vector3.UP)
	var we := get_node_or_null("environment") as WorldEnvironment
	if we and own_sky: _sky(we.environment, s)
	for l: Light3D in get_tree().get_nodes_in_group("town_lamps"): l.visible = night > float(l.get_meta("order", 0.0)) * 0.9 + 0.02
	for i in _hands.size(): _hands[i].rotation.z = -TAU * (time_of_day / 12.0 if i % 2 == 0 else fposmod(time_of_day, 1.0))
	time_changed.emit(time_of_day)

## Hands for the four faces of the town hall clock. It shows the game's time.
func _clock() -> void:
	var dark := StandardMaterial3D.new(); dark.albedo_color = Color("#20262a"); dark.roughness = 0.5
	for face in 4:
		var pivot := Node3D.new(); pivot.name = "clock_%d" % face; add_child(pivot); pivot.rotation.y = face * PI * 0.5; pivot.position = Vector3(-62, 21.9, -108.5) + pivot.basis * Vector3(0, 0, 2.21)
		for h: Array in [[0.10, 0.62, 0.0], [0.065, 0.90, 0.02]]:
			var hand := Node3D.new(); var m := MeshInstance3D.new(); var blade := PrismMesh.new(); blade.size = Vector3(h[0], h[1] + 0.16, 0.014); m.mesh = blade; m.material_override = dark; m.position = Vector3(0, h[1] * 0.5 - 0.08, h[2]); m.visibility_range_end = 260.0
			hand.add_child(m); pivot.add_child(hand); _hands.append(hand)

## Sun or moon at an hour: dir (toward it), color, sky, strength, day 0..1, night 0..1.
static func sun_at(hour: float) -> Dictionary:
	var a: Array = SUN[-1]; var b: Array = SUN[-1]; var f := 0.0
	if hour >= SUN[0][0]:
		for i in SUN.size() - 1:
			if hour >= SUN[i][0]: a = SUN[i]; b = SUN[i + 1]; f = clampf((hour - a[0]) / (b[0] - a[0]), 0.0, 1.0)
	var moon := hour > 18.05 or hour < 6.0; var day := lerpf(a[5], b[5], f)
	return {"dir": Vector3(0.4, 0.6, 0.7).normalized() if moon else (a[1] as Vector3).slerp(b[1], f).normalized(), "color": (a[2] as Color).lerp(b[2], f), "sky": (a[3] as Color).lerp(b[3], f), "strength": lerpf(a[4], b[4], f), "day": day, "night": smoothstep(0.50, 0.06, day)}

func _sky(e: Environment, s: Dictionary) -> void:
	var m := e.sky.sky_material as ShaderMaterial; var c: Color = s.sky; var sun: Color = s.color; var low := 1.0 - clampf(s.dir.y * 2.0, 0.0, 1.0); var n := clampf(1.0 - s.day * 3.0, 0.0, 1.0)
	m.set_shader_parameter("horizon", c.lerp(sun, 0.25 * low * (1.0 - n))); m.set_shader_parameter("zenith", c * Color(0.42, 0.58, 0.80)); m.set_shader_parameter("ground", c * Color(0.32, 0.33, 0.32)); m.set_shader_parameter("cloud_lit", sun.lerp(Color.WHITE, 0.4)); m.set_shader_parameter("energy", s.day); m.set_shader_parameter("night", n)
	e.ambient_light_sky_contribution = 0.7; e.ambient_light_color = Color(0.92, 0.81, 0.66) * s.day; e.ambient_light_energy = lerpf(1.0, 1.3, s.day) # light thrown back by the ground: shade is not only blue
	e.fog_light_color = c.lerp(sun, 0.3 * low * (1.0 - n)); e.fog_light_energy = s.day * 0.95

# ---------- before the first look ----------

## Where the eye stands and what it looks at, so that every material of the town is drawn once in every kind of light.
const WARM := [[Vector3(0, 1.4, 15), Vector3(-40, 2, 15)], [Vector3(-40, 1.4, 15), Vector3(-80, 1, 24)], [Vector3(-188, 1.4, 10), Vector3(-180, 4, -40)], [Vector3(-173, 14.3, -198), Vector3(-120, 13, -196)], [Vector3(-53, 14.3, -198), Vector3(0, 13, -190)],
	[Vector3(168, 12.8, -168), Vector3(168, 6, -110)], [Vector3(168, 7.6, -106), Vector3(150, 5, -70)], [Vector3(110, 1.4, 15), Vector3(60, 1, 10)], [Vector3(56, 1.4, 15), Vector3(0, 1, 2)], [Vector3(-62, 7.6, -92), Vector3(-62, 1, 0)], [Vector3(0, 1.7, -5), Vector3(0, 1.2, 30)]]

## The graphics card gets its orders for a material the first time it is drawn, 40 ms each and in the middle of the picture: the first look down Customs Hill
## took a third of a second. This looks everywhere once, by night and by day. Call it while the screen is dark:   await town.warm_up(set_hour, [car, person])
## set_hour: who sets the clock for everybody (main.set_hour). Camera and clock are put back.
## things: what else will be seen out there. The garage has bounced light, so whatever was drawn only beside it gets new orders the moment it leaves:
## a car and a person, any, are held before the camera at every place and put back.
func warm_up(set_hour := Callable(), things: Array = []) -> void:
	var view := get_viewport(); var was := view.get_camera_3d(); var hour := time_of_day; var clock := set_hour if set_hour.is_valid() else set_time
	var cam := Camera3D.new(); cam.fov = 95.0; cam.near = 0.05; cam.far = was.far if was else 4000.0; add_child(cam); cam.make_current()
	var homes: Array = []; for n: Node3D in things: homes.append([n.global_transform, n.visible, n.process_mode]); n.process_mode = Node.PROCESS_MODE_DISABLED; n.visible = true
	for h: float in [20.5, 10.5]:
		clock.call(h)
		for v: Array in WARM:
			cam.look_at_from_position(v[0], v[1])
			for i in things.size(): (things[i] as Node3D).global_position = cam.to_global(Vector3(i * 2.4 - 0.6, -1.3, -3.6))
			for i in 2: await get_tree().process_frame
	if time_of_day == 10.5: clock.call(hour)
	for i in things.size():
		if is_instance_valid(things[i]): things[i].global_transform = homes[i][0]; things[i].visible = homes[i][1]; things[i].process_mode = homes[i][2]
	if is_instance_valid(was) and view.get_camera_3d() == cam: was.make_current() # unless somebody else took over meanwhile
	cam.queue_free()

# ---------- places ----------

func has_spot(id: String) -> bool: return has_node("spots/" + id)

func spot_ids(prefix := "") -> PackedStringArray:
	var o := PackedStringArray()
	for c in $spots.get_children():
		if String(c.name).begins_with(prefix): o.append(c.name)
	return o

## Forward (-Z) is where the car or the person looks. Unknown ids give the origin and a warning.
func spot(id: String) -> Transform3D:
	var n := get_node_or_null("spots/" + id) as Node3D
	if n == null: push_warning("town has no spot '%s'" % id); return global_transform
	return n.global_transform

## door: on the step, looking out. stand: where they talk to you beside the car. visit: where you stand to knock. car, car_b: both car spots.
func seller(who: String) -> Dictionary:
	var key := who.to_snake_case(); var n := get_node_or_null("spots/door_" + key)
	if n == null: return {}
	return {"address": n.get_meta("address", ""), "place": n.get_meta("place", ""), "door": spot("door_" + key), "stand": spot("stand_" + key), "visit": spot("visit_" + key), "car": spot(n.get_meta("car", "")), "car_b": spot(n.get_meta("car_b", ""))}

func surface_at(p: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.6, p + Vector3.DOWN * 6.0, 1); var h := get_world_3d().direct_space_state.intersect_ray(q)
	if h.is_empty(): return {"surface": "water", "grip": 0.0, "height": -3.0, "normal": Vector3.UP, "road": ""}
	var n: Node = h.collider
	return {"surface": n.get_meta("surface", "concrete"), "grip": n.get_meta("grip", 1.0), "height": h.position.y, "normal": h.normal, "road": n.get_meta("road", "")}
