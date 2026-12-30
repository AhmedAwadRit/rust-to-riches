extends RefCounted
## Shorthand for the tests in this folder.

const T := preload("res://tests/t.gd")

func ok(v: bool, message := "") -> bool:
	if not v: # run.gd only names the first one
		print("       not so: ", message.left(400))
	return T.check(v, message)

func eq(got: Variant, want: Variant, message := "") -> bool:
	return T.check(got == want, "%s: got %s, wanted %s" % [message, got, want])

static func tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

## The engines that have a model.
static func engines() -> Array[String]:
	var out: Array[String] = []
	for f in DirAccess.get_files_at("res://mech/data/engines"):
		if f.get_extension() == "json" and ResourceLoader.exists("res://assets/engines/%s.glb" % f.get_basename()):
			out.append(f.get_basename())
	return out

## Gives a car another engine, before it has its own: the car then says that it is a model which has this one.
static func give_engine(car: Node3D, engine: String) -> void:
	for id: String in SimModels.MODELS:
		if SimModels.MODELS[id].get("engine", "i4") == engine:
			(car.get("car") as Dictionary).model = id
			return
	push_error("no car has the engine " + engine)

## A box from one place to another as a part of the car, with its origin at `origin`. All in the car's space.
static func _rod(car: Node3D, id: String, origin: Vector3, from: Vector3, to: Vector3, thick: Vector2, color: Color) -> void:
	var box := BoxMesh.new()
	box.size = Vector3(thick.x, thick.y, from.distance_to(to))
	var way := (to - from).normalized()
	var t := SurfaceTool.new()
	t.append_from(box, 0, Transform3D(Basis.looking_at(way, Vector3.UP if absf(way.y) < 0.9 else Vector3.RIGHT), (from + to) * 0.5 - origin))
	var n := MeshInstance3D.new()
	n.mesh = t.commit()
	n.name = "part_" + id
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	n.material_override = m
	(car.get("model") as Node3D).add_child(n)
	n.position = origin

static func _nut(car: Node3D, id: String, at: Vector3, out: Vector3) -> void:
	var n := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.011
	c.bottom_radius = 0.011
	c.height = 0.012
	n.mesh = c
	n.name = "bolt_" + id
	(car.get("model") as Node3D).add_child(n)
	n.transform = Transform3D(Basis(Quaternion(Vector3.UP, out)), at)

## Gives a Pico the rear end of a rear-wheel-drive car, before it has its engine: "arms" (trailing arms, separate differential) or "axle"
## (live axle on two links with a Panhard rod). Names and places as in art/vehicles/common_rwd.py, in simple boxes.
static func lay_rear(car: Node3D, kind: String) -> void:
	var info: Dictionary = car.get("info")
	info.parts = info.parts.filter(func(p: Dictionary) -> bool: return p.id != "beam")
	for id: String in ["part_beam", "bolt_beam_1", "bolt_beam_2"]:
		car.call("find", id).free()
	var y := 0.2735
	var z := 1.18
	var add := func(id: String, slide: Array, nuts: Array) -> void:
		info.parts.append({"id": id, "name": id, "sys": "chassis", "slide": slide, "travel": 0.15, "blocked_by": [], "holds": [], "where": "under", "shows": [], "cures": [], "price": 50,
			"fasteners": nuts.map(func(n: String) -> Dictionary: return {"id": n, "type": "bolt", "head": "hex", "size": 19, "thread": 50, "pitch": 1.75, "torque": 80})})
	for k: String in ["l", "r"]:
		var s := -1.0 if k == "l" else 1.0
		var wheel := Vector3(0.67 * s, y, z)
		var arm := "arm_r" + k
		if kind == "arms":
			var p := Vector3(0.190 * s, y - 0.048, z - 0.290)
			var q := Vector3(0.465 * s, y - 0.022, z - 0.285)
			_rod(car, arm, (p + q) * 0.5, (p + q) * 0.5, wheel - Vector3(0.09 * s, 0.03, 0), Vector2(0.16, 0.03), Color(0.75, 0.2, 0.12))
			var way := (q - p).normalized()
			_nut(car, arm + "_1", p + way * 0.026, way)
			_nut(car, arm + "_2", q + way * 0.026, way)
			_rod(car, "driveshaft_r" + k, wheel, wheel - Vector3(0.05 * s, 0, 0), Vector3(0.11 * s, y, z), Vector2(0.03, 0.03), Color(0.2, 0.5, 0.75))
			add.call("driveshaft_r" + k, [0, -1, 0], [])
		else:
			var p := Vector3(0.495 * s, y + 0.010, z - 0.455)
			var q := Vector3(0.495 * s, y - 0.044, z)
			_rod(car, arm, p, p, q, Vector2(0.026, 0.026), Color(0.75, 0.2, 0.12))
			_nut(car, arm + "_1", p + Vector3(0.026 * s, 0, 0), Vector3(s, 0, 0))
			_nut(car, arm + "_2", q + Vector3(0.026 * s, 0, 0), Vector3(s, 0, 0))
		add.call(arm, [0, -1, 0], [arm + "_1", arm + "_2"])
	if kind == "axle":
		_rod(car, "axle_rear", Vector3(0, y, z), Vector3(-0.60, y, z), Vector3(0.60, y, z), Vector2(0.07, 0.07), Color(0.2, 0.5, 0.75))
		add.call("axle_rear", [0, -1, 0], [])
		var body := Vector3(-0.47, y + 0.030, z + 0.110)
		var there := Vector3(0.47, y - 0.010, z + 0.110)
		_rod(car, "panhard", body, body, there, Vector2(0.024, 0.024), Color(0.8, 0.65, 0.15))
		_nut(car, "panhard_1", body + Vector3(0, 0, 0.0185), Vector3.BACK)
		_nut(car, "panhard_2", there + Vector3(0, 0, 0.0185), Vector3.BACK)
		add.call("panhard", [0, -0.34, 0.94], ["panhard_1", "panhard_2"])

## Puts the engine of a car that has none yet somewhere else, and turns it: what the cars with a lengthwise or a rear engine have in their files.
static func lay_engine(car: Node3D, at: Vector3, degrees: float, file := {}) -> void:
	var n := car.call("find", "mount_engine") as Node3D
	n.global_transform = car.global_transform * Transform3D(Basis(Vector3.UP, deg_to_rad(degrees)), at)
	car.call("_find_spots")
	(car.get("info") as Dictionary).merge(file, true)
	if at.z > 0.0: # the Pico has a trunk there, and a roof over it
		for id: String in ["parcel_shelf", "trunk_board", "body_trunk", "carpet"] + ([] if file.get("engine_out", "") == "back" else ["body_roof", "headliner", "drip_rail_l", "drip_rail_r"]):
			var m := car.call("find", id) as MeshInstance3D
			if m:
				m.mesh = null
