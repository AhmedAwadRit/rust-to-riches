extends SceneTree
## Finds the parts of an engine that nobody can see until something else is off, so they need not be drawn:
##   gd_copy.sh <mirror> --headless -s res://tools/bury.gd -- i4 <output file>
## Writes {part: [covers]}. The part is drawn as soon as one of its covers is off.

const POINTS := 70
const WAYS := 30
var view: AssemblyView
var space: PhysicsDirectSpaceState3D
var points := {}

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var data := Assembly.load_data("res://mech/data/engines/%s.json" % a[0])
	view = AssemblyView.new()
	root.add_child(view)
	view.bind(AssemblyView.load_model(data), Assembly.create(data, {}))
	for s: CollisionShape3D in view.find_children("*", "CollisionShape3D", true, false):
		if s.shape is ConcavePolygonShape3D:
			s.shape.backface_collision = true
	for i in 3:
		await physics_frame
	space = view.get_world_3d().direct_space_state
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for id: String in view.part_nodes:
		points[id] = _sample(id, rng)
	var everything: Array = view.part_nodes.keys()
	var dark: Array = everything.filter(func(id: String) -> bool: return not _seen(id, {}))
	print("%d of %d parts are out of sight" % [dark.size(), everything.size()])
	var out := {}
	for id: String in dark:
		out[id] = []
	for c: String in everything:
		var off := {}
		_with_blockers(c, off)
		for id: String in dark:
			if off.has(id):
				# To get c off, this one had to come off too: c says nothing new.
				continue
			if _seen(id, off):
				out[id].append(c)
	for id: String in dark:
		# Whatever stands in its own way counts too: never hide what you are about to take off.
		for b: String in view.asm.parts[id].get("blocked_by", []):
			if not out[id].has(b):
				out[id].append(b)
		print("  %-22s %s" % [id, ", ".join(out[id])])
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "", false))
	f.close()
	quit()

func _with_blockers(id: String, off: Dictionary) -> void:
	if off.has(id):
		return
	off[id] = true
	for b: String in view.asm.parts[id].get("blocked_by", []):
		_with_blockers(b, off)

func _sample(id: String, rng: RandomNumberGenerator) -> Array:
	var out: Array = []
	for m: MeshInstance3D in view._own[id]:
		var f := m.mesh.get_faces()
		var n := maxi(8, int(POINTS / float(view._own[id].size())))
		for i in n:
			var t := rng.randi_range(0, f.size() / 3 - 1) * 3
			var a := m.global_transform * f[t]
			var b := m.global_transform * f[t + 1]
			var c := m.global_transform * f[t + 2]
			var u := rng.randf()
			var v := rng.randf() * (1.0 - u)
			out.append([a + (b - a) * u + (c - a) * v, (c - a).cross(b - a).normalized()])
	return out

## Can any point of it look out into the open?
func _seen(id: String, off: Dictionary) -> bool:
	var skip: Array[RID] = []
	for o: String in off:
		for b: Node in view.part_nodes[o].find_children("hit", "StaticBody3D", false, false):
			skip.append(b.get_rid())
	for p: Array in points[id]:
		for k in WAYS:
			var y := 1.0 - 2.0 * (k + 0.5) / WAYS
			var r := sqrt(1.0 - y * y)
			var d := Vector3(cos(k * 2.399963) * r, y, sin(k * 2.399963) * r)
			if d.dot(p[1]) < 0.05:
				continue
			var q := PhysicsRayQueryParameters3D.create(p[0] + p[1] * 0.0012, p[0] + d * 2.5, view.LAYER, skip)
			q.hit_back_faces = true
			if space.intersect_ray(q).is_empty():
				return true
	return false
