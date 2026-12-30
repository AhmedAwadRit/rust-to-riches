class_name MechHoist
extends Node3D
## The garage's engine hoist with a boom that goes up when you pump. The model is one mesh; its loose pieces are sorted here into
## what stands on the floor, the boom, the ram and the chain. Should the model change so much that this fails, it stays in one piece.

const PIN := Vector3(0, 1.47, 0.605)    ## the boom turns about this
const TIP := Vector3(0, 1.965, -0.54)   ## where the chain leaves it
const HOOK := Vector3(0, 1.50, -0.54)   ## where the hook hangs in the model
const FOOT := Vector3(0, 0.74, 0.555)   ## the ram's pin on the post
const EYE := Vector3(0, 1.62, 0.20)     ## and the one on the boom
const LINK := 0.033                     ## from one link of the chain to the next
const LINKS := 24
const SHORTEST := 0.14                  ## of chain: the hook and one link

var hook := HOOK ## where it hangs now, in the hoist's own space
var _parts := {} ## what: Node3D
var _links: Array[MeshInstance3D] = []

static func take(prop: Node3D) -> MechHoist:
	var h := MechHoist.new()
	h.add_child(prop)
	for m: MeshInstance3D in prop.find_children("*", "MeshInstance3D", true, false):
		if m.mesh and not m.name.begins_with("col_"):
			h._sort(m)
	return h

## The hook at this height, on this much chain.
func raise(height: float, drop: float) -> void:
	if _parts.is_empty():
		return
	var arm := TIP - PIN
	var long := Vector2(arm.y, arm.z).length()
	var turn := Basis(Vector3.RIGHT, asin(clampf((height + drop - PIN.y) / long, -0.25, 0.88)) - atan2(arm.y, -arm.z))
	var tip := PIN + turn * arm
	hook = tip - Vector3(0, drop, 0)
	_parts.boom.transform = Transform3D(turn, PIN - turn * PIN)
	_parts.hook.position = hook - HOOK
	for k in _links.size():
		_links[k].position = hook - HOOK + Vector3(0, LINK * (k - k % 2), 0)
		_links[k].visible = 0.135 + LINK * k < drop + 0.01
	var was := EYE - FOOT
	var now := PIN + turn * (EYE - PIN) - FOOT
	var lean := Basis(Vector3.RIGHT, was.signed_angle_to(now, Vector3.RIGHT))
	_parts.ram.transform = Transform3D(lean, FOOT - lean * FOOT)
	_parts.rod.transform = Transform3D(lean, FOOT - lean * FOOT + now.normalized() * (now.length() - was.length()))

static func _what(b: AABB) -> String:
	var lo := b.position
	var hi := b.end
	if hi.z < -0.52 and lo.z > -0.56 and lo.y > 1.4:
		return "link" if lo.y > 1.6 else "hook"
	if lo.y > 1.3 and hi.y > 1.53:
		return "boom"
	if lo.y > 1.1 and hi.y > 1.6:
		return "rod"
	return "ram" if lo.y > 0.72 and hi.y < 1.25 and lo.z < 0.50 else "post"

func _sort(m: MeshInstance3D) -> void:
	var made := {} ## what: ArrayMesh
	var first: Array[ArrayMesh] = [null, null] # the two lowest links, one across the other
	var lows := []
	for s in m.mesh.get_surface_count():
		var a := m.mesh.surface_get_arrays(s)
		var by := {}
		for p: Array in _loose(a):
			var what := _what(p[0])
			if what == "link":
				lows.append([(p[0] as AABB).position.y, a, p[1], m.get_active_material(s)])
				continue
			if not by.has(what):
				by[what] = []
			(by[what] as Array).append_array(p[1])
		for what: String in by:
			if not made.has(what):
				made[what] = ArrayMesh.new()
			_add(made[what], a, by[what], m.get_active_material(s))
	if not made.has_all(["post", "boom", "ram", "rod", "hook"]) or lows.size() < 2:
		return
	lows.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	for i in 2:
		first[i] = ArrayMesh.new()
		_add(first[i], lows[i][1], lows[i][2], lows[i][3])
	m.visible = false
	var piece := func(mesh: Mesh) -> MeshInstance3D:
		var n := MeshInstance3D.new()
		n.mesh = mesh
		n.layers = m.layers
		n.gi_mode = m.gi_mode
		add_child(n)
		return n
	for what: String in made:
		_parts[what] = piece.call(made[what])
	for k in LINKS:
		_links.append(piece.call(first[k % 2]))

## The pieces of a surface that touch nowhere: [box, their corners].
static func _loose(a: Array) -> Array:
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] else PackedInt32Array(range(v.size()))
	var at := {}
	var up := PackedInt32Array()
	up.resize(v.size())
	for i in v.size():
		up[i] = at.get_or_add(Vector3i((v[i] * 10000.0).round()), i)
	for t in range(0, ix.size(), 3):
		var r := _root(up, ix[t])
		up[_root(up, ix[t + 1])] = r
		up[_root(up, ix[t + 2])] = r
	var out := {}
	for t in range(0, ix.size(), 3):
		var r := _root(up, ix[t])
		if not out.has(r):
			out[r] = [AABB(v[r], Vector3.ZERO), []]
		for k in 3:
			out[r][0] = (out[r][0] as AABB).expand(v[ix[t + k]])
			(out[r][1] as Array).append(ix[t + k])
	return out.values()

static func _root(up: PackedInt32Array, i: int) -> int:
	while up[i] != i:
		i = up[i]
	return i

## Copies these corners of a surface, and only them, so that the box around the new mesh is right.
static func _add(to: ArrayMesh, a: Array, corners: Array, material: Material) -> void:
	var fresh := {}
	var ix := PackedInt32Array()
	for i in corners:
		ix.append(fresh.get_or_add(i, fresh.size()))
	var count: int = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var b := []
	b.resize(Mesh.ARRAY_MAX)
	for kind in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
		if a[kind] == null:
			continue
		var wide: int = a[kind].size() / count
		var c: Variant = a[kind].duplicate()
		c.resize(fresh.size() * wide)
		for i: int in fresh:
			for w in wide:
				c[fresh[i] * wide + w] = a[kind][i * wide + w]
		b[kind] = c
	b[Mesh.ARRAY_INDEX] = ix
	to.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b)
	to.surface_set_material(to.get_surface_count() - 1, material)
