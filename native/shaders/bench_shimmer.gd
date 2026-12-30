extends SceneTree
## Does the paint crawl when the camera moves? Turns the camera by a quarter of a pixel a frame and adds up how much the picture changes,
## with our paint and with a plain material on the same car. A detail finer than a pixel flickers and shows as a higher number.
##   gd.sh -s res://shaders/bench_shimmer.gd [-- model.glb]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	root.unfocusable = true
	root.msaa_3d = Viewport.MSAA_DISABLED          # the worst case: nothing smooths the picture afterwards
	root.use_taa = false
	root.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	var b := (load("res://shaders/bench.tscn") as PackedScene).instantiate() as PaintBench
	b.model = a[0] if a else ""
	b.rust_level = 0.8
	b.car_dirt = 0.5
	root.add_child(b)
	var c := Camera3D.new()
	c.fov = 45
	root.add_child(c)
	c.make_current()
	await process_frame
	await process_frame
	var plain := StandardMaterial3D.new()
	plain.albedo_color = Color(0.5, 0.25, 0.2)
	plain.roughness = 0.4
	for far: float in [1.0, 3.0, 10.0]:
		var out := []
		for paint: bool in [true, false]:
			for i in b.body.nodes.size():
				b.body.nodes[i].set_surface_override_material(b.body.layout.pieces[i].surface, b.body.material if paint else plain)
			out.append(await _crawl(c, Vector3(0.7, 0.6, -0.3) + Vector3(0.68, 0.11, -0.72).normalized() * far, Vector3(0.6, 0.6, -0.3), "paint" if paint else "plain"))
		print("%4.0f m: paint %.3f, plain %.3f of 255 a pixel; pixels jumping by more than 16: paint %.3f %%, plain %.3f %%" % [far, out[0][0], out[1][0], out[0][1], out[1][1]])
	quit(0)

func _crawl(c: Camera3D, from: Vector3, to: Vector3, name_: String) -> Array:
	var last: PackedByteArray
	var sum := 0.0
	var jumps := 0
	var n := 0
	for i in 14:
		root.size = Vector2i(1280, 720)
		c.position = from
		c.look_at(to)
		c.rotate_y(deg_to_rad(c.fov / 720.0) * 0.25 * i)
		await process_frame
		await RenderingServer.frame_post_draw
		if i < 5:                       # the picture settles first
			continue
		var img := root.get_texture().get_image()
		img.convert(Image.FORMAT_L8)
		var now := img.get_region(Rect2i(440, 210, 400, 300)).get_data()
		if last:
			for k in now.size():
				var d := absi(now[k] - last[k])
				sum += d
				jumps += int(d > 16)
			n += now.size()
		last = now
	root.get_texture().get_image().save_png("user://shimmer_%d_%s.png" % [roundi(from.distance_to(to)), name_])          # to see that the car was in the picture
	return [sum / n, 100.0 * jumps / n]
