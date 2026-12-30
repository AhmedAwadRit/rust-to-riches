@tool
class_name BodyLayout
extends RefCounted
## Where every texel of a car's UV2 atlas sits on the car, and where on the atlas a ray lands.
## One per model and size, shared by all cars of that model and kept as long as one of them exists.

const NEEDED := Mesh.ARRAY_FORMAT_NORMAL | Mesh.ARRAY_FORMAT_TEX_UV2

## One painted surface of one mesh: {node: NodePath from the root, surface, rest: Transform3D, part, tree: TriangleMesh, box: AABB,
## at: PackedVector3Array, normal: PackedVector3Array, uv2: PackedVector2Array, open: PackedFloat32Array}. The last four have three entries
## a triangle. open is 1 where paint can be seen from outside, 0 in the engine bay, door shuts and behind bumpers: that rusts along but never counts.
var pieces: Array[Dictionary] = []
var parts: PackedStringArray = []      ## names of the panels, in the order the maps number them
var box := AABB()                      ## around all painted metal, car at rest
var area := 0.0                        ## square meters of painted metal
var reach_ms := 0                      ## how long finding out what can be reached took, for the benchmark
var masks: Texture2D                   ## R where rust starts, G where dirt gathers. May be missing

static var _known := {}                 ## the last eight models, so the next car of a kind does not start from nothing

## `root` is the car, standing still with everything closed. Its painted surfaces are those whose material is called paint_body.
static func of(root: Node3D, key := "") -> BodyLayout:
	if key != "" and _known.has(key):
		return _known[key]
	var l := BodyLayout.new()
	l._read(root)
	if key != "":
		if _known.size() >= 8:
			_known.erase(_known.keys()[0])
		_known[key] = l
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
		pieces.append({"node": root.get_path_to(mi), "surface": pair[1], "rest": rest, "part": part, "tree": tree, "box": b.grow(0.002), "at": f_at, "normal": f_nr, "uv2": f_uv, "open": PackedFloat32Array()})
		box = rest * b if first else box.merge(rest * b)
		first = false
	box = box.grow(0.001)
	var began := Time.get_ticks_msec()
	_find_open(root)
	reach_ms = Time.get_ticks_msec() - began
	if parts.size() > 126:
		push_error("A car can have 126 panels, this one has %d" % parts.size())

## Looks out from every painted triangle, straight and at four slants. If none of the five gets away from the car, the spot is inside:
## engine bay, door shuts, trunk, behind a bumper. Windows count as closed. Small things like bolts and needles hide nothing, so they are
## left out. All processor cores share the work, and the answer is kept on disk, because it is the slowest step of loading a car.
func _find_open(root: Node3D) -> void:
	var needed: int = pieces.reduce(func(sum: int, p: Dictionary) -> int: return sum + p.at.size() / 3, 0)
	var free := []
	var kept: PackedByteArray = root.get_meta("paint_reach", PackedByteArray()) # worked out while importing, see vehicles/model_import.gd
	if kept.size() != needed or root.get_meta("paint_reach_rule", "") != OPEN_RULE:
		kept = _look_at_all(root, needed)
	var from := 0
	for p in pieces:
		free.append(kept.slice(from, from + p.at.size() / 3))
		from += p.at.size() / 3
	for i in pieces.size():
		var each := PackedFloat32Array()
		each.resize(pieces[i].at.size())
		for t in free[i].size():
			for k in 3:
				each[t * 3 + k] = float(free[i][t])
		pieces[i].open = each

func _look_at_all(root: Node3D, needed: int) -> PackedByteArray:
	var faces := PackedVector3Array()
	var all: Array[Node] = [root]
	all.append_array(root.find_children("*", "MeshInstance3D", true, false))
	var inv := root.global_transform.affine_inverse() if root.is_inside_tree() else root.transform.affine_inverse()
	var id := HashingContext.new()
	id.start(HashingContext.HASH_MD5)
	id.update(OPEN_RULE.to_utf8_buffer())
	for n in all:
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null or String(mi.name).begins_with("col_") or mi.mesh.get_aabb().size.length() < 0.12:
			continue
		var t := inv * (mi.global_transform if mi.is_inside_tree() else _above(mi, root))
		id.update(var_to_bytes([String(mi.name), t.origin.snappedf(0.001), mi.mesh.get_aabb().size.snappedf(0.0001), mi.mesh.get_surface_count()]))
		faces.append_array(t * mi.mesh.get_faces())
	id.update(var_to_bytes([faces.size(), pieces.map(func(p: Dictionary) -> int: return p.at.size())]))
	var file := "user://cache/reach_%s.bin" % id.finish().hex_encode()
	var importing := Engine.is_editor_hint() # then it has to end up in the model, whatever this computer still knows from before
	var kept := FileAccess.get_file_as_bytes(file) if FileAccess.file_exists(file) and not importing else PackedByteArray()
	if kept.size() == needed:
		return kept
	var tree := TriangleMesh.new()
	if not tree.create_from_faces(faces):
		return PackedByteArray()
	var jobs := []                                     # [piece, first triangle, last]
	for i in pieces.size():
		for t in range(0, pieces[i].at.size() / 3, 256):
			jobs.append([i, t, mini(t + 256, pieces[i].at.size() / 3)])
	var done := []
	done.resize(jobs.size())
	var group := WorkerThreadPool.add_group_task(func(j: int) -> void: done[j] = _look_out(tree, pieces[jobs[j][0]], jobs[j][1], jobs[j][2]), jobs.size(), -1, true, "paint in reach")
	WorkerThreadPool.wait_for_group_task_completion(group)
	var out := PackedByteArray()
	for j in jobs.size():
		out.append_array(done[j])
	if importing:
		root.set_meta("paint_reach", out)
		root.set_meta("paint_reach_rule", OPEN_RULE)
	else:
		DirAccess.make_dir_recursive_absolute("user://cache")
		var f := FileAccess.open(file, FileAccess.WRITE)
		if f:
			f.store_buffer(out)
	return out

## Change this whenever _look_out changes, or old answers stay in use.
const OPEN_RULE := "2"

static func _look_out(tree: TriangleMesh, p: Dictionary, first: int, last: int) -> PackedByteArray:
	var rest: Transform3D = p.rest
	var at: PackedVector3Array = p.at
	var nr: PackedVector3Array = p.normal
	var out := PackedByteArray()
	for i in range(first, last):
		var t := i * 3
		var n := (rest.basis * (nr[t] + nr[t + 1] + nr[t + 2])).normalized()
		var o := rest * ((at[t] + at[t + 1] + at[t + 2]) / 3.0) + n * 0.002
		var side := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
		var up := side.cross(n)
		var open := 0
		for d: Vector3 in [n, n * 0.6 + side, n * 0.6 - side, n * 0.6 + up, n * 0.6 - up]:
			var way := d.normalized()
			if way.y > -0.45 and tree.intersect_segment(o, o + way * 8.0).is_empty():      # steeply down is the ground, and nobody looks from there
				open = 1
				break
		out.append(open)
	return out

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

## How much painted metal shares its place in the atlas with another spot more than 2 cm away: {share: of the whole area, pairs: {"a + b": m2}}.
## One texel holds one state, so there rust from one panel would show on the other. For checking models, takes a second or two.
func doubled() -> Dictionary:
	const CELLS := 256
	var uv := PackedVector2Array()
	var at := PackedVector3Array()
	var of_part := PackedInt32Array()
	for p in pieces:
		uv.append_array(p.uv2)
		at.append_array((p.rest as Transform3D) * (p.at as PackedVector3Array))
		for i in p.at.size() / 3:
			of_part.append(p.part)
	var cells := {}
	for t in of_part.size():
		var a := uv[t * 3].min(uv[t * 3 + 1]).min(uv[t * 3 + 2])
		var b := uv[t * 3].max(uv[t * 3 + 1]).max(uv[t * 3 + 2])
		for y in range(int(a.y * CELLS), int(b.y * CELLS) + 1):
			for x in range(int(a.x * CELLS), int(b.x * CELLS) + 1):
				var k := y * 4096 + x
				if not cells.has(k):
					cells[k] = PackedInt32Array()
				cells[k].append(t)
	var all := 0.0
	var twice := 0.0
	var pairs := {}
	for t in of_part.size():
		var mid := (uv[t * 3] + uv[t * 3 + 1] + uv[t * 3 + 2]) / 3.0
		var here := (at[t * 3] + at[t * 3 + 1] + at[t * 3 + 2]) / 3.0
		var m2 := (at[t * 3 + 1] - at[t * 3]).cross(at[t * 3 + 2] - at[t * 3]).length() * 0.5
		all += m2
		for o: int in cells.get(int(mid.y * CELLS) * 4096 + int(mid.x * CELLS), PackedInt32Array()):
			if o == t or not Geometry2D.point_is_inside_triangle(mid, uv[o * 3], uv[o * 3 + 1], uv[o * 3 + 2]):
				continue
			var w := Geometry3D.get_triangle_barycentric_coords(Vector3(mid.x, mid.y, 0), Vector3(uv[o * 3].x, uv[o * 3].y, 0), Vector3(uv[o * 3 + 1].x, uv[o * 3 + 1].y, 0), Vector3(uv[o * 3 + 2].x, uv[o * 3 + 2].y, 0))
			if here.distance_to(at[o * 3] * w.x + at[o * 3 + 1] * w.y + at[o * 3 + 2] * w.z) > 0.02:
				twice += m2
				var k := "%s + %s" % [parts[mini(of_part[t], of_part[o])], parts[maxi(of_part[t], of_part[o])]]
				pairs[k] = pairs.get(k, 0.0) + m2
				break
	return {"share": twice / maxf(all, 1e-9), "pairs": pairs}
