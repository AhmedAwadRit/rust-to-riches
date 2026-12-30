class_name Figure
extends Node3D
## The body of a person: skeleton, meshes and what they wear. Person and Crowd put it to work.

const CAST := "res://assets/people/cast/"
const TEX := "res://assets/people/tex/"
const WEAVE := {"twill": [60.0, 0.45, 0.92], "plain": [70.0, 0.35, 0.9], "knit": [34.0, 0.9, 0.95], "nylon": [5.0, 0.5, 0.42], "fleece": [22.0, 0.6, 1.0]}

const NEAR := 8.0          ## meters: up to here every hair, from here on one surface
const MID := 20.0          ## from here on the simplest body
const SLACK := 0.4         ## so nobody flickers between two versions
const ROOM := AABB(Vector3(-0.9, -0.1, -0.9), Vector3(1.8, 2.3, 1.8))   ## the same box for all parts, or they would change over at different distances

static var lost: Array[String] = []   ## pictures that were asked for and are not there, for check_people.gd
static var _shared := {}   ## materials that several people use
var _caster: MeshInstance3D

var skeleton: Skeleton3D
var body: MeshInstance3D
var face: MeshInstance3D
var hair: MeshInstance3D
var bone := {}             ## name -> index
var rest: Array[Transform3D] = []   ## global rest
var data: Resource
var look: Dictionary

func build(id: String) -> bool:
	data = load(CAST + id + ".res")
	if data == null:
		return false
	look = data.get_meta("look")
	skeleton = Skeleton3D.new()
	skeleton.name = "skeleton"
	add_child(skeleton)
	var names: PackedStringArray = data.get_meta("names")
	var parents: PackedInt32Array = data.get_meta("parents")
	var r: PackedFloat32Array = data.get_meta("rest")
	for i in names.size():
		var o := i * 12
		rest.append(Transform3D(Basis(Vector3(r[o], r[o + 4], r[o + 8]), Vector3(r[o + 1], r[o + 5], r[o + 9]), Vector3(r[o + 2], r[o + 6], r[o + 10])), Vector3(r[o + 3], r[o + 7], r[o + 11])))
		skeleton.add_bone(names[i])
		bone[names[i]] = i
		if parents[i] >= 0:
			skeleton.set_bone_parent(i, parents[i])
			skeleton.set_bone_rest(i, rest[parents[i]].affine_inverse() * rest[i])
		else:
			skeleton.set_bone_rest(i, rest[i])
	skeleton.reset_bone_poses()
	var skin := Skin.new()
	for i in names.size():
		skin.add_bind(i, rest[i].affine_inverse())
	for part: String in ["body", "head", "hair"]:
		if not data.has_meta(part):
			continue
		var m := MeshInstance3D.new()
		m.name = part
		m.mesh = data.get_meta(part)
		m.skin = skin
		skeleton.add_child(m)
		m.skeleton = NodePath("..")
		for k in m.mesh.get_surface_count():
			m.set_surface_override_material(k, _dress((m.mesh as ArrayMesh).surface_get_name(k)))
		match part:
			"body":
				body = m
			"head":
				face = m
			"hair":
				hair = m
	_far(skin)
	return true

## Close by a person is a dozen surfaces. From NEAR on it is one with one picture, from MID on one with fewer triangles.
## A simple body also throws the shadow: one surface in each shadow map, and no lash, brow or beard among them.
func _far(skin: Skin) -> void:
	if not data.has_meta("mid"):
		return
	if not data.has_meta("far_look"):
		var m := _shade("far")
		m.set_shader_parameter("map", ImageTexture.create_from_image(data.get_meta("far_map")))
		data.set_meta("far_look", m)
	if not _shared.has("shade"):
		_shared.shade = _shade("shade")
	for g: MeshInstance3D in [body, face, hair]:
		if g:
			g.custom_aabb = ROOM
			g.visibility_range_end = NEAR
			g.visibility_range_end_margin = SLACK
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for part: String in ["shade", "mid", "far"]:
		var m := MeshInstance3D.new()
		m.name = part
		m.mesh = data.get_meta("far" if part == "far" else "mid")
		m.skin = skin
		skeleton.add_child(m)
		m.skeleton = NodePath("..")
		m.custom_aabb = ROOM
		m.material_override = _shared.shade if part == "shade" else data.get_meta("far_look")
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		match part:
			"shade":
				m.set_instance_shader_parameter("head", data.get_meta("head_corner", 0.0))
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				_caster = m
			"mid":
				m.visibility_range_begin = NEAR
				m.visibility_range_begin_margin = SLACK
				m.visibility_range_end = MID
				m.visibility_range_end_margin = SLACK
			"far":
				m.visibility_range_begin = MID
				m.visibility_range_begin_margin = SLACK

## Lamps do not care about visibility ranges, only the sun does. So one body alone throws the shadow at every distance, and gets simpler here.
func shadow_from(away: float) -> void:
	if _caster:
		var m: Mesh = data.get_meta("far" if away > MID else "mid")
		if _caster.mesh != m:
			_caster.mesh = m

## For looking at it: "near", "mid" or "far" whatever the distance; anything else puts it back.
func show_only(version: String) -> void:
	for g: MeshInstance3D in skeleton.find_children("*", "MeshInstance3D", false, false):
		var part := String(g.name)
		if part == "shade":
			continue
		var ranges: Array = {"mid": [NEAR, MID], "far": [MID, 0.0]}.get(part, [0.0, NEAR])
		var mine := part if part in ["mid", "far"] else "near"
		var free := version not in ["near", "mid", "far"]
		g.visible = free or mine == version
		g.visibility_range_begin = ranges[0] if free else 0.0
		g.visibility_range_end = ranges[1] if free else 0.0

## The skin pictures were not all lit alike.
func _warmth() -> float:
	if String(look.skin).contains("african"):
		return 0.74 if String(look.skin).begins_with("old") else 1.05
	return 1.22 if float(look.get("years", 40)) < 58.0 else 0.98

func _tex(n: String) -> Texture2D:
	var t: Texture2D = load(TEX + n) if ResourceLoader.exists(TEX + n) else null
	if t == null and n != "shoes03_n.png" and not n in lost:   # those shoes have no bumps
		lost.append(n)
	return t

func _shade(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://people/person_%s.gdshader" % shader)
	return m

func _dress(part: String) -> Material:
	var m: ShaderMaterial
	var where := ""
	if part.begins_with("fur_"):
		where = part
		part = "fur"
	match part:
		"skin_head", "skin_body":
			m = _shade("skin")
			m.set_shader_parameter("map", _tex("skin_%s_%s.jpg" % [look.skin, part.substr(5)]))
			m.set_shader_parameter("pores", _tex("weave_fleece.png"))
			var tint := Color(look.get("tint", "#ffffff"))
			if String(look.skin).begins_with("old_african"):
				tint *= Color(0.90, 1.08, 1.0)   # that picture is too red
			m.set_shader_parameter("tint", tint)
			if part == "skin_body":
				m.set_shader_parameter("pore_scale", Vector2(52, 72))
				m.set_shader_parameter("pore_depth", 0.2)
			m.set_shader_parameter("warmth", look.get("warmth", _warmth()))
		"eye":
			m = _shade("eye")
			m.set_shader_parameter("map", _tex("eye_%s.jpg" % look.get("eye", "brown")))
		"eyebrows", "eyelashes":
			m = _shade("brow")
			m.set_shader_parameter("map", _tex(String(look.get("brows", "eyebrow001") if part == "eyebrows" else "eyelashes01") + ".png"))
			m.set_shader_parameter("color", Color(look.get("hair_color", "#2a1d14")).darkened(0.3) if part == "eyebrows" else Color("0d0a08"))
			m.set_shader_parameter("strength", 0.9 if part == "eyebrows" else 0.8)
		"hair":
			m = _shade("hair")
			m.set_shader_parameter("map", _tex("hair_%s.png" % look.hair))
			m.set_shader_parameter("grey", look.get("grey", 0.0))
			m.set_shader_parameter("color", Color(look.get("hair_color", "#2a1d14")))
		"fur":
			m = _shade("fur")
			m.set_shader_parameter("map", _tex("fur.png"))
			m.set_shader_parameter("region", _tex(where + ".png"))
			m.set_shader_parameter("color", Color(look.get("fur_color", look.get("hair_color", "#2a1d14"))))
			m.set_shader_parameter("grey", look.get("fur_grey", look.get("grey", 0.0)))
		"tights":
			var t := StandardMaterial3D.new()
			t.albedo_color = Color(look.get("tights", "#2a2422"))
			t.roughness = 0.62
			t.rim_enabled = true
			t.rim = 0.25
			return t
		"frame":
			var t := StandardMaterial3D.new()
			t.albedo_color = Color(look.get("frame", "#20180f"))
			t.metallic = 0.9 if look.get("frame_metal", false) else 0.0
			t.roughness = 0.3
			return t
		"lens":
			var t := StandardMaterial3D.new()
			t.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			t.albedo_color = Color(look.get("lens", "#c8d4d210"))
			t.roughness = 0.04
			t.metallic_specular = 0.8
			t.cull_mode = BaseMaterial3D.CULL_DISABLED
			return t
		"teeth":
			var t := StandardMaterial3D.new()
			t.albedo_texture = _tex("mouth.jpg")
			t.albedo_color = Color(0.50, 0.46, 0.43)   # it is dark in there
			t.roughness = 0.75
			t.metallic_specular = 0.1
			return t
		"shoes" when look.shoes == "sneaker":
			m = _shade("cloth")
			m.set_shader_parameter("map_m", _tex("sneaker_m.png"))
			m.set_shader_parameter("map_n", _tex("sneaker_n.png"))
			m.set_shader_parameter("weave", _tex("weave_plain.png"))
			m.set_shader_parameter("weave_scale", 14.0)
			m.set_shader_parameter("weave_depth", 0.15)
			m.set_shader_parameter("rough", 0.6)
			for k: String in ["a", "b", "c"]:
				m.set_shader_parameter(k, Color(look.sneaker[k]))
		"shoes":
			var t := StandardMaterial3D.new()
			t.albedo_texture = _tex(String(look.shoes) + ".jpg")
			t.albedo_color = Color(look.get("shoe_tint", "#ffffff"))
			t.roughness = 0.6
			var n := _tex(String(look.shoes) + "_n.png")
			if n:
				t.normal_enabled = true
				t.normal_texture = n
			return t
		_:
			var g: Dictionary = look.get("hat", {}) if part.begins_with("hat_") else look.cloth.get(part, {})
			m = _shade("cloth")
			m.set_shader_parameter("map_m", _tex(String(g.get("tex", part)) + "_m.png"))
			m.set_shader_parameter("map_n", _tex(String(g.get("tex", part)) + "_n.png"))
			var w: Array = WEAVE[g.get("weave", "plain")]
			m.set_shader_parameter("weave", _tex("twill.png" if g.get("weave", "plain") == "twill" else "weave_%s.png" % g.get("weave", "plain")))
			m.set_shader_parameter("weave_scale", w[0])
			m.set_shader_parameter("weave_depth", w[1])
			m.set_shader_parameter("rough", w[2])
			for k: String in ["a", "b", "c"]:
				if g.has(k):
					m.set_shader_parameter(k, Color(g[k]))
			for k: String in ["fuzz", "worn", "check", "check_size", "relief", "rough"]:
				if g.has(k):
					m.set_shader_parameter(k, g[k])
	return m
