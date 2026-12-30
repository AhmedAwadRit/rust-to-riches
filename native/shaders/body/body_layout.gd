class_name BodyLayout
extends RefCounted
## Where every texel of a car's UV2 atlas sits on the car, and where on the atlas a ray lands.
## One per model and size, shared by all cars of that model and kept as long as one of them exists.

const NEEDED := Mesh.ARRAY_FORMAT_NORMAL | Mesh.ARRAY_FORMAT_TEX_UV2

## One painted surface of one mesh: {node: NodePath from the root, surface, rest: Transform3D, part, tree: TriangleMesh, box: AABB,
## at: PackedVector3Array, normal: PackedVector3Array, uv2: PackedVector2Array}. The last three have three entries a triangle.
var pieces: Array[Dictionary] = []
var parts: PackedStringArray = []      ## names of the panels, in the order the maps number them
var box := AABB()                      ## around all painted metal, car at rest
var area := 0.0                        ## square meters of painted metal
var masks: Texture2D                   ## R where rust starts, G where dirt gathers, B 0 = out of reach. May be missing

static var _known := {}

## `root` is the car, standing still with everything closed. Its painted surfaces are those whose material is called paint_body.
static func of(root: Node3D, key := "") -> BodyLayout:
	if key != "" and _known.has(key):
		var old: BodyLayout = _known[key].get_ref()
		if old:
			return old
	var l := BodyLayout.new()
	l._read(root)
	if key != "":
		_known[key] = weakref(l)
	return l

static func is_paint(m: Material) -> bool:
	return m != null and (m.resource_name.begins_with("paint_body") or m.has_meta(&"paint_body"))

## Every painted surface below `root`: [[MeshInstance3D, surface number], ...], in tree order.
static func painted(root: Node3D) -> Array:
	var out := []
	var all: Array[Node] = [root]
	all.append_array(root.find_children("*", "MeshInstance3D", true, false))
	for n in all:
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			if is_paint(mi.mesh.surface_get_material(s)) or is_paint(mi.get_surface_override_material(s)) or is_paint(mi.material_override):
				out.append([mi, s])
	return out

## The panel a mesh belongs to: the nearest thing above it that can swing or come off, or else its own name.
static func panel_of(mi: Node, root: Node) -> String:
	var n: Node = mi
	while n and n != root:
		for p: String in ["hinge_", "part_", "panel_"]:
			if String(n.name).begins_with(p):
				return String(n.name).trim_prefix(p)
		n = n.get_parent()
	return String(mi.name)

func _read(root: Node3D) -> void:
	var inv := root.global_transform.affine_inverse() if root.is_inside_tree() else root.transform.affine_inverse()
	var first := true
	for pair: Array in painted(root):
		var mi: MeshInstance3D = pair[0]
		var a := mi.mesh.surface_get_arrays(pair[1])
		if a[Mesh.ARRAY_TEX_UV2] == null or a[Mesh.ARRAY_NORMAL] == null:
			push_warning("%s has paint_body but no UV2 atlas or no normals, so it cannot rust" % mi.name)
			continue
		var name_ := panel_of(mi, root)
		var part := parts.find(name_)
		if part < 0:
			part = parts.size()
			parts.append(name_)
		var rest := inv * (mi.global_transform if mi.is_inside_tree() else _above(mi, root))
		var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var nr: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(at.size()))
		var f_at := PackedVector3Array()
		var f_nr := PackedVector3Array()
		var f_uv := PackedVector2Array()
		f_at.resize(ix.size()); f_nr.resize(ix.size()); f_uv.resize(ix.size())
		var j := 0
		for i in ix:
			f_at[j] = at[i]; f_nr[j] = nr[i]; f_uv[j] = uv[i]
			j += 1
		for t in range(0, ix.size(), 3):
			area += (f_at[t + 1] - f_at[t]).cross(f_at[t + 2] - f_at[t]).length() * 0.5
		var tree := TriangleMesh.new()
		tree.create_from_faces(f_at)
		var b := mi.mesh.get_aabb()
		pieces.append({"node": root.get_path_to(mi), "surface": pair[1], "rest": rest, "part": part, "tree": tree, "box": b.grow(0.002), "at": f_at, "normal": f_nr, "uv2": f_uv})
		box = rest * b if first else box.merge(rest * b)
		first = false
	box = box.grow(0.001)
	if parts.size() > 126:
		push_error("A car can have 126 panels, this one has %d" % parts.size())

static func _above(n: Node3D, root: Node) -> Transform3D:
	var t := n.transform
	var p := n.get_parent()
	while p and p != root:
		if p is Node3D:
			t = p.transform * t
		p = p.get_parent()
	return (root as Node3D).transform * t

## Where a ray meets the paint. `nodes` are the live meshes, in the order of `pieces`. World space in, world space out.
## {uv2, position, normal, node, part, rest: point on the car at rest, rest_normal} or nothing.
func hit(nodes: Array, from: Vector3, dir: Vector3, reach: float) -> Dictionary:
	var best := reach
	var found := {}
	for i in pieces.size():
		var mi: MeshInstance3D = nodes[i]
		if not is_instance_valid(mi) or not mi.is_visible_in_tree():
			continue
		var p := pieces[i]
		var world := mi.global_transform
		var inv := world.affine_inverse()
		var o := inv * from
		var d := inv.basis * dir
		if (p.box as AABB).intersects_ray(o, d) == null and not (p.box as AABB).has_point(o):
			continue
		var tree: TriangleMesh = p.tree
		var skip := 0.0
		for tries in 4:             # looking past the backs of panels
			var r := tree.intersect_ray(o + d * skip, d)
			if r.is_empty():
				break
			var far := (world * (r.position as Vector3) - from).length()
			if far >= best:
				break
			var t: int = r.face_index * 3
			var at: PackedVector3Array = p.at
			var flat := (at[t + 2] - at[t]).cross(at[t + 1] - at[t])   # Godot winds its front faces clockwise
			if flat.dot(d) < 0.0:
				best = far
				var w := Geometry3D.get_triangle_barycentric_coords(r.position, at[t], at[t + 1], at[t + 2])
				var nr: PackedVector3Array = p.normal
				var uv: PackedVector2Array = p.uv2
				var n := (nr[t] * w.x + nr[t + 1] * w.y + nr[t + 2] * w.z).normalized()
				found = {
					"uv2": uv[t] * w.x + uv[t + 1] * w.y + uv[t + 2] * w.z,
					"position": world * (r.position as Vector3), "normal": (world.basis * n).normalized(), "node": mi, "part": p.part,
					"rest": (p.rest as Transform3D) * (r.position as Vector3), "rest_normal": ((p.rest as Transform3D).basis * n).normalized(),
				}
				break
			skip += (r.position - (o + d * skip)).length() / d.length() + 0.0005
	return found
