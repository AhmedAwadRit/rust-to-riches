class_name Where
## Addresses in town. Reads the same plan the town was built from, so a seller's car stands in front of the right house.

const PLAN := "res://world/town/plan.json"
const STREET := {"street": "Caulkers Row", "lot": "the trader pitches", "barn": "Top Farm"}

static var _plan := {}

static func plan() -> Dictionary:
	if _plan.is_empty() and FileAccess.file_exists(PLAN):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(PLAN))
		if d is Dictionary:
			_plan = d
	return _plan

static func has(id: String) -> bool:
	return not _find(id).is_empty()

static func _find(id: String) -> Dictionary:
	for s: Dictionary in plan().get("spots", []):
		if s.id == id:
			return s
	return {}

## Where a parked car stands: the middle of it, nose along -Z of the result.
static func spot(id: String) -> Transform3D:
	var s := _find(id)
	if s.is_empty():
		return Transform3D.IDENTITY
	return Transform3D(Basis(Vector3.UP, deg_to_rad(s.rotation)), Vector3(s.at[0], _floor(s.get("plot", "")), s.at[1]))

static func _floor(plot: String) -> float:
	for p: Dictionary in plan().get("plots", []):
		if p.id == plot:
			return float(p.get("floor", 0.0))
	return 0.0

static func seller(name_: String) -> Dictionary:
	return plan().get("sellers", {}).get(name_, {})

## "No. 5, Caulkers Row"
static func address(l: Dictionary) -> String:
	if l.get("rico", false):
		return "Valdane Motors, across the road"
	var s := seller(l.sellerName)
	return "%s, %s" % [s.get("address", "Somewhere in town"), STREET.get(l.get("place", "street"), "Careen")]

## The spot for a listing. Two ads from the same person use two spots.
static func spot_of(g: Dictionary, l: Dictionary) -> String:
	if l.get("rico", false):
		return "valdane_%d" % (clampi(g.rival.lot.find(l), 0, 4) + 1)
	var s := seller(l.sellerName)
	var same: Array = g.listings.filter(func(x: Dictionary) -> bool: return x.get("sellerName") == l.sellerName)
	return s.get("second_spot" if same.find(l) > 0 else "spot", "")

## A piece of ground to stand on where the town has none yet. Belongs to `owner_`, and goes when it goes.
static func ground_if_missing(owner_: Node, world: World3D, at: Transform3D) -> void:
	var q := PhysicsRayQueryParameters3D.create(at.origin + Vector3.UP * 3.0, at.origin + Vector3.DOWN * 12.0, 1)
	if world.direct_space_state.intersect_ray(q):
		return
	var b := StaticBody3D.new()
	b.collision_layer = 1
	var c := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(90, 1, 90)
	c.shape = box
	b.add_child(c)
	var m := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = box.size
	m.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("6f6d66")
	mat.roughness = 0.95
	if ResourceLoader.exists("res://assets/materials/concrete_floor.tres"):
		m.material_override = load("res://assets/materials/concrete_floor.tres")
	else:
		m.material_override = mat
	b.add_child(m)
	owner_.add_child(b)
	b.global_position = at.origin + Vector3.DOWN * 0.5

## Puts a point on the ground that is really there. Without ground, it stays where it is.
static func grounded(world: World3D, at: Transform3D, up := 3.0) -> Transform3D:
	var q := PhysicsRayQueryParameters3D.create(at.origin + Vector3.UP * up, at.origin + Vector3.DOWN * 12.0, 1)
	var hit := world.direct_space_state.intersect_ray(q)
	if hit:
		at.origin.y = hit.position.y
	return at
