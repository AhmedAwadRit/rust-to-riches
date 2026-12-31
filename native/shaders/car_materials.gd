class_name CarMaterials
extends RefCounted
## Gives a loaded car or engine its living materials, by the names the models use. What is not in the list keeps the material it came with.
## Numbers for one part go in as instance parameters, so all parts of a kind share one material:
##   CarMaterials.dress(model)                        once after loading
##   CarMaterials.tell(node, {"dirt": 0.6, "wear": 0.3})   whenever a part changes; also "rain", "crack", "wiper", "lit", "middle"

const PLACE := "res://shaders/%s.gdshader"
## model's name: [shader, uniforms]. A name ending in * stands for everything that begins like that.
const LIST := {
	"chrome": ["chrome", {}], "steel_chrome": ["chrome", {"polish": 0.85}],
	"glass_clear": ["glass_car", {}],
	"lens_clear": ["lamp_lens", {"solid": 0.16}],
	"lens_amber": ["lamp_lens", {"color": Color(0.98, 0.45, 0.06), "solid": 0.72, "rib": 0.006, "prisms": true}],
	"lens_red": ["lamp_lens", {"color": Color(0.74, 0.05, 0.05), "solid": 0.74, "rib": 0.006, "prisms": true}],
	"rubber": ["rubber", {}], "tire_*": ["rubber", {"road": true}], "rubber_mat": ["rubber", {"road": true}],
	"plastic_black": ["rubber", {"road": true}], "plastic_trim": ["rubber", {"road": true}],
	"alloy_cast": ["cast_metal", {"grain": 0.6}], "alloy_machined": ["cast_metal", {"grain": 0.04}], "alloy_dull": ["cast_metal", {"grain": 0.3}],
	"cast_iron": ["cast_metal", {"grain": 0.7, "iron": 1.0}], "cast_iron_painted": ["cast_metal", {"grain": 0.5, "iron": 1.0}],
	"wheel_rim": ["cast_metal", {"grain": 0.03, "iron": 0.6, "road": true}], "steel_wheel": ["cast_metal", {"grain": 0.03, "iron": 0.6, "road": true}],
	"exhaust_steel": ["cast_metal", {"grain": 0.08, "iron": 1.0, "road": true}], "tank_steel": ["cast_metal", {"grain": 0.05, "iron": 0.8, "road": true}],
	# Bolts, rotors, brackets. Tools and brake pads keep them barer than what is around them (take), and a rotor sits in the shade of its wheel.
	"steel_zinc": ["cast_metal", {"grain": 0.02, "iron": 0.45, "take": 0.55}], "steel_bare": ["cast_metal", {"grain": 0.05, "iron": 0.8, "take": 0.8}],
	"steel_disc": ["cast_metal", {"grain": 0.03, "iron": 1.0, "take": 0.6, "shade": 0.6}],
	"iron_raw": ["cast_metal", {"grain": 0.6, "iron": 1.0}], "iron_machined": ["cast_metal", {"grain": 0.05, "iron": 1.0}],
}
const DETAIL := ["rust", "paint", "fine", "water"]

static var _made := {}

static func dress(root: Node3D, first := {}) -> int:
	var n := 0
	var all: Array[Node] = [root]
	all.append_array(root.find_children("*", "MeshInstance3D", true, false))
	for i in all:
		var mi := i as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		for k in mi.mesh.get_surface_count():
			var was := mi.mesh.surface_get_material(k)
			var m := of(was, mi.mesh is ArrayMesh and (mi.mesh as ArrayMesh).surface_get_format(k) & Mesh.ARRAY_FORMAT_COLOR != 0, _inside(mi, root)) if was else null
			if m == null:
				continue
			mi.set_surface_override_material(k, m)
			_rest(mi, root)
			if first:
				tell(mi, first)
			n += 1
	return n

## The living material for one that came with a model, or null.
## `inside`: it is a part under the hood, where no road dirt gets.
static func of(was: Material, colored := false, inside := false) -> ShaderMaterial:
	var name := was.resource_name
	var row: Array = LIST.get(name, [])
	if row.is_empty():
		for k: String in LIST:
			if k.ends_with("*") and name.begins_with(k.trim_suffix("*")):
				row = LIST[k]
	if row.is_empty():
		return null
	var key := "%d/%s/%s" % [was.get_instance_id(), colored, inside]
	var old: Variant = _made.get(key)
	if old is WeakRef and (old as WeakRef).get_ref():
		return (old as WeakRef).get_ref()
	var m := ShaderMaterial.new()
	m.resource_name = name
	m.shader = load(PLACE % row[0])
	for d: String in DETAIL:
		m.set_shader_parameter("detail_" + d, load("res://shaders/tex/%s_detail.png" % d))
	m.set_shader_parameter("vertex_mask", colored)
	if row[0] in ["cast_metal", "rubber"] and was is BaseMaterial3D:          # color, lettering and casting marks stay the model's own
		var b := was as BaseMaterial3D
		m.set_shader_parameter("color", b.albedo_color)
		m.set_shader_parameter("rough", b.roughness)
		if b.albedo_texture:
			m.set_shader_parameter("albedo_tex", b.albedo_texture)
		if row[0] == "cast_metal":
			m.set_shader_parameter("metal", b.metallic)
			if b.roughness_texture:
				m.set_shader_parameter("orm_tex", b.roughness_texture)
		if b.normal_enabled and b.normal_texture:
			m.set_shader_parameter("normal_tex", b.normal_texture)
			m.set_shader_parameter("has_normal", true)
	for u: String in row[1]:
		m.set_shader_parameter(u, row[1][u])
	if (colored or inside) and row[0] == "rubber":  # the same black plastic covers the timing belt, and there the model says where the dirt is
		m.set_shader_parameter("road", false)
		m.set_shader_parameter("tint_mask", colored and name.begins_with("plastic"))       # art/engines/mask.py packs plastics as a tint
	_made[key] = weakref(m)
	return m

## Parts that come off are machinery, except wheels. Bumpers, trims and tires are not parts, or are below a wheel.
static func _inside(mi: Node, root: Node) -> bool:
	var n := mi
	while n and n != root:
		if String(n.name).begins_with("part_"):
			return not String(n.name).begins_with("part_wheel")
		n = n.get_parent()
	return false

static func tell(node: Node, what: Dictionary) -> void:
	for mi: Node in ([node] if node is MeshInstance3D else node.find_children("*", "MeshInstance3D", true, false)):
		for k: String in what:
			(mi as MeshInstance3D).set_instance_shader_parameter(k, what[k])

## Tells the shader where this mesh sits on the car, so grime does not repeat on every bolt or swim when a door opens.
static func _rest(mi: MeshInstance3D, root: Node3D) -> void:
	var t := mi.transform
	var p := mi.get_parent()
	if mi == root:
		t = Transform3D.IDENTITY
	while p and p != root and mi != root:
		if p is Node3D:
			t = (p as Node3D).transform * t
		p = p.get_parent()
	for i in 3:
		mi.set_instance_shader_parameter(["rest_x", "rest_y", "rest_z"][i], Vector4(t.basis.x[i], t.basis.y[i], t.basis.z[i], t.origin[i]))
