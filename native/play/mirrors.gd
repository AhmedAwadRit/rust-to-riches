class_name Mirrors
extends Node3D
## The driver's door mirror and the one on the windshield, reflecting while somebody sits there. A small camera stands where your eye would be
## behind the glass, and its near plane lies just past the housing. One mirror a frame, and only if you can see it.

const SHOWS := {                   ## glass: [where it looks, in the car's space; how much wider than a flat mirror]
	"mirror_glass_l": [Vector3(-0.16, -0.06, 1.0), 1.7],
	"mirror_glass_inside": [Vector3(0.0, -0.03, 1.0), 1.15],
}
const FINE := 300.0                ## pixels across
const HOUSING := 0.12              ## meters that the housing may stand out round the glass

var _sets: Array = []              ## {glass, box, view, cam, look, wide, was}
var _turn := 0
var _air_time := 99.0
var _air: Environment

static func wanted() -> bool:
	return int(Settings.get_value("graphics", "detail", 2)) >= 2 and DisplayServer.get_name() != "headless"

func open(car: Node3D) -> void:
	shut()
	for id: String in SHOWS:
		var glass := car.find(id) as MeshInstance3D
		if glass == null:
			continue
		var box := glass.get_aabb()
		if box.size.x < 0.02 or box.size.y < 0.02:
			continue
		var v := SubViewport.new()
		v.size = Vector2i(int(FINE), maxi(32, int(FINE * box.size.y / box.size.x))) if box.size.x > box.size.y else Vector2i(maxi(32, int(FINE * box.size.x / box.size.y)), int(FINE))
		v.use_hdr_2d = true
		v.msaa_3d = get_viewport().msaa_3d # like the big picture, or every material has to be built a second time, and that takes seconds
		v.positional_shadow_atlas_size = 0
		v.mesh_lod_threshold = 5.0
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED
		v.gui_disable_input = true
		add_child(v)
		var c := Camera3D.new()
		c.projection = Camera3D.PROJECTION_FRUSTUM
		c.far = 420.0
		c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		v.add_child(c)
		c.make_current()
		var m := ShaderMaterial.new()
		m.shader = preload("res://play/mirror.gdshader")
		m.set_shader_parameter("view", v.get_texture())
		m.set_shader_parameter("middle", box.get_center())
		m.set_shader_parameter("half_size", Vector2(box.size.x, box.size.y) * 0.5)
		_sets.append({"glass": glass, "box": box, "view": v, "cam": c, "look": SHOWS[id][0], "wide": SHOWS[id][1], "was": glass.material_override, "seen": false})
		glass.material_override = m
	set_process(not _sets.is_empty())

func shut() -> void:
	for s: Dictionary in _sets:
		if is_instance_valid(s.glass):
			s.glass.material_override = s.was
		s.view.queue_free()
	_sets.clear()
	set_process(false)

func _process(dt: float) -> void:
	var eye := get_viewport().get_camera_3d()
	if eye == null:
		return
	_air_time += dt
	if _air_time > 6.0: # the light of the day moves on
		_air_time = 0.0
		_breathe()
	_turn = (_turn + 1) % maxi(2, _sets.size()) # at most every other frame for each
	if _turn >= _sets.size():
		return
	var s: Dictionary = _sets[_turn]
	var glass: MeshInstance3D = s.glass
	# Where things are drawn, not where the last physics step put them: at 40 km/h the two are 18 cm apart.
	var at := glass.get_global_transform_interpolated()
	var middle: Vector3 = at * (s.box as AABB).get_center()
	if not glass.is_visible_in_tree() or not eye.is_position_in_frustum(middle) and not eye.is_position_in_frustum(at * (s.box as AABB).position):
		return
	var frame := (get_parent() as Node3D).get_global_transform_interpolated().basis.orthonormalized() # the seat looks where the car looks
	var from := eye.get_global_transform_interpolated().origin
	var n := ((from - middle).normalized() + (frame * (s.look as Vector3)).normalized()).normalized()
	var up := (frame.y - n * frame.y.dot(n)).normalized()
	var right := n.cross(up)
	var deep := (from - middle).dot(n)
	if deep < 0.05:
		return
	var behind := from - n * 2.0 * deep
	var to := middle - behind
	var cam: Camera3D = s.cam
	cam.global_transform = Transform3D(Basis(right, up, -n), behind)
	# Not the glass itself is the near plane but a hand's width behind it, or the mirror's own housing would stand in the picture.
	var k := (deep + HOUSING) / deep
	cam.set_frustum((s.box as AABB).size.y * at.basis.y.length() * float(s.wide) * k, Vector2(to.dot(right), to.dot(up)) * k, deep + HOUSING, 420.0)
	cam.environment = _air
	(s.view as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE

## The same air as outside, without what a picture this small cannot show.
func _breathe() -> void:
	var e := get_world_3d().environment
	if e == null:
		return
	_air = e.duplicate()
	_air.ssao_enabled = false
	_air.ssil_enabled = false
	_air.ssr_enabled = false
	_air.sdfgi_enabled = false
	_air.glow_enabled = false
	_air.volumetric_fog_enabled = false
	_air.adjustment_enabled = false
	_air.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_air.tonemap_exposure = 1.0
