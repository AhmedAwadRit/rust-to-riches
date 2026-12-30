extends SceneTree
## Many pictures of one car in one go.
##   gd.sh -s res://vehicles/look.gd -- <folder> <view> <view> ... [open=hood,door_l] [rough=0.4] [seed=3] [model=pico] [size=1280x800] [zebra] [bare] [nofloor] [lights] [far] [off=node,node]
## A view is a name from VIEWS or  name:x,y,z:x,y,z:fov  (camera, target). x right, y up, z back.
const VIEWS := {
	"front": "0,0.75,-6.4:0,0.62,0:34", "rear": "0,0.75,6.4:0,0.62,0:34", "left": "-7.2,0.8,0:0,0.66,0:34", "right": "7.2,0.8,0:0,0.66,0:34", "top": "0,8.2,0.01:0,0,0:34",
	"f34": "-3.6,1.45,-4.3:0,0.58,-0.1:38", "r34": "3.7,1.5,4.2:0,0.58,0.1:38", "fr34": "3.4,1.2,-4.4:0,0.58,-0.1:38", "rl34": "-3.5,1.2,4.4:0,0.58,0.1:38", "low": "-2.7,0.45,-3.5:0,0.5,-0.4:42",
	"eye": "-0.34,1.10,0.17:-0.20,0.86,-1.0:78", "eye_in": "0.30,1.12,0.95:-0.10,0.72,-0.6:74", "gauges": "-0.34,1.06,-0.10:-0.34,0.84,-0.75:46",
	"bay": "0,1.72,-2.55:0,0.62,-1.30:46", "bay_l": "-1.25,1.45,-2.0:0,0.6,-1.25:44", "under": "0,-2.7,0.02:0,0.2,0:52", "under_f": "0.5,0.10,-2.3:0,0.32,-0.9:58", "under_r": "-0.5,0.10,2.3:0,0.32,0.9:58",
	"wheel": "-1.55,0.42,-1.55:-0.62,0.30,-1.18:40", "trunk": "0,1.45,3.1:0,0.55,1.2:48", "door": "-1.9,1.15,0.9:-0.45,0.62,-0.2:56",
}

func _init() -> void:
	_go.call_deferred()

func _vec(s: String) -> Vector3:
	var p := s.split_floats(",")
	return Vector3(p[0], p[1], p[2])

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var size := Vector2i(1280, 800)
	var views: Array[String] = []
	var o := {}
	for s in a.slice(1):
		if s.begins_with("size="):
			size = Vector2i(int(s.substr(5).get_slice("x", 0)), int(s.get_slice("x", 1)))
		elif s.contains("=") and not s.contains(":"):
			o[s.get_slice("=", 0)] = s.get_slice("=", 1)
		elif VIEWS.has(s):
			views.append(s + ":" + VIEWS[s])
		elif s.contains(":"):
			views.append(s)
		else:
			o[s] = "1"
	root.unfocusable = true
	root.size = size
	root.msaa_3d = Viewport.MSAA_4X
	var n: Node3D = (load("res://vehicles/preview.tscn") as PackedScene).instantiate()
	n.rough = float(o.get("rough", "0"))
	n.seed_value = int(o.get("seed", "7"))
	n.model = o.get("model", "pico")
	n.with_engine = not o.has("bare")
	n.open.assign(Array(o.get("open", "").split(",", false)))
	root.add_child(n)
	if o.has("nofloor") or views.any(func(v: String) -> bool: return v.begins_with("under:")):
		n.get_node("Floor").visible = false
	if o.has("zebra"):
		n.stripes(true)
	if o.has("lights"):
		n.car.set_lights(true)
	if o.has("far"):          # the light version for the distance, next to the real one
		var f: Node3D = (load("res://assets/vehicles/%s_far.glb" % n.model) as PackedScene).instantiate()
		n.add_child(f)
		f.position.x = 2.3
		for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
			m.set_surface_override_material(0, n.car.surface.material)
	for x: String in Array(o.get("off", "").split(",", false)):
		for m: Node in n.car.model.find_children(x, "Node3D", true, false):
			m.visible = false
	var c := Camera3D.new()
	c.near = 0.02
	root.add_child(c)
	c.make_current()
	for i in 40:
		root.size = size
		await process_frame
	for v in views:
		var p := v.split(":")
		c.fov = float(p[3]) if p.size() > 3 else 40.0
		c.global_position = _vec(p[1])
		var d := (_vec(p[2]) - _vec(p[1])).normalized()
		c.look_at(_vec(p[2]), Vector3.UP if absf(d.y) < 0.99 else Vector3.FORWARD)
		for i in 14:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/g_%s.png" % [a[0], p[0]])
		print("%s: %d draw calls, %d triangles" % [p[0], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
	quit(0)
