extends SceneTree
## What the paint costs on this computer. bash native/tools/gd.sh -s res://shaders/bench_cost.gd [-- model.glb]
## Graphics card time comes from its own clock, processor time from ours. Drawing: the fastest tenth of many frames, taking turns.

var root3d: Node3D
var car: Node3D

func _init() -> void:
	_go.call_deferred()

func _middle(a: Array) -> float:
	a.sort()
	return a[a.size() / 2] if a else 0.0

## Other programs use the graphics card too. The quick frames are the ones where they did not.
func _quick(a: Array) -> float:
	a.sort()
	return a[a.size() / 10] if a else 0.0

func _go() -> void:
	var rd := RenderingServer.get_rendering_device()
	root.unfocusable = true
	root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	print("%s, %s" % [rd.get_device_name(), rd.get_device_vendor_name()])
	var bench := (load("res://shaders/bench.tscn") as PackedScene).instantiate() as PaintBench
	root.add_child(bench)
	await process_frame
	var model := OS.get_cmdline_user_args()
	var dict: Dictionary = bench.car()
	dict.body.rustLevel = 0.7
	dict.body.dirt = 0.8
	for size: int in [1024, 2048]:
		bench.panels.free()
		bench.body = null
		bench.panels = (load(model[0]) as PackedScene).instantiate() if model else BenchMesh.car()
		bench.add_child(bench.panels)
		var t := Time.get_ticks_usec()
		var s := BodySurface.dress(bench.panels, dict, {"size": size, "key": "cost%d" % size})
		s.measure()
		print("%d: ready in %.0f ms the first time, area %.2f m2, %.1f mm a texel, %.0f MB for the maps" % [size, (Time.get_ticks_usec() - t) / 1000.0, s.total, sqrt(s.layout.area / (size * size * 0.6)) * 1000.0, s.maps.video_memory() / 1048576.0])
		t = Time.get_ticks_usec()
		for i in 5:
			s.generate()
		print("   a new car of the same model: %.1f ms" % ((Time.get_ticks_usec() - t) / 5000.0))
		var at := Vector3(2.5, 0.6, 0.0)
		var rays := []
		for i in 300:
			t = Time.get_ticks_usec()
			s.hit(at + Vector3(0, 0.2 * sin(i * 0.7), 0.4 * cos(i * 0.31)), Vector3(-1, 0.05 * sin(i), 0.05 * cos(i)), 4.0)
			rays.append((Time.get_ticks_usec() - t) / 1000.0)
		print("   hit(): %.3f ms" % _middle(rays))
		for tool: String in ["wash", "grind", "spray"]:
			var gpu := []
			var cpu := []
			for i in 160:
				var h := s.hit(at + Vector3(0, 0.15 * sin(i * 0.13), 0.4 * cos(i * 0.031)), Vector3.LEFT, 4.0)
				rd.capture_timestamp("rtr_a")
				t = Time.get_ticks_usec()
				s.stroke(tool, h, 1.0 / 60.0)
				cpu.append((Time.get_ticks_usec() - t) / 1000.0)
				rd.capture_timestamp("rtr_b")
				await process_frame
				var a := -1
				for k in rd.get_captured_timestamps_count():
					if rd.get_captured_timestamp_name(k) == "rtr_a":
						a = rd.get_captured_timestamp_gpu_time(k)
					elif rd.get_captured_timestamp_name(k) == "rtr_b" and a >= 0:
						gpu.append((rd.get_captured_timestamp_gpu_time(k) - a) / 1e6)
			s.lift()
			print("   %s: graphics %.3f ms, usually %.3f; processor %.3f ms" % [tool, _quick(gpu), _middle(gpu), _middle(cpu)])
		t = Time.get_ticks_usec()
		s.measure()
		print("   measure() after a stroke: %.2f ms with waiting" % ((Time.get_ticks_usec() - t) / 1000.0))
		t = Time.get_ticks_usec()
		s.measure_later()
		print("   measure_later(): %.3f ms" % ((Time.get_ticks_usec() - t) / 1000.0))
		for j in 5:
			await process_frame
		t = Time.get_ticks_usec()
		var d := s.save()
		print("   save after a little work: %.0f ms, %.0f KB" % [(Time.get_ticks_usec() - t) / 1000.0, (d.data as String).length() / 1024.0])
		s.finish("grind"); s.finish("prime"); s.finish("spray")
		for y in 6:
			for x in 12:
				s.stroke(["wash", "grind", "spray"][x % 3], s.hit(Vector3(3, 0.3 + y * 0.11, -1.1 + x * 0.14), Vector3.LEFT, 5.0), 0.12, {"join": false})
		t = Time.get_ticks_usec()
		d = s.save()
		print("   save after a lot of work: %.0f ms, %.0f KB" % [(Time.get_ticks_usec() - t) / 1000.0, (d.data as String).length() / 1024.0])
		t = Time.get_ticks_usec()
		s.restore(d)
		s.measure()
		print("   restore: %.0f ms" % ((Time.get_ticks_usec() - t) / 1000.0))
		bench.body = s
		await _drawing(bench, s, size)
	await _others(rd)
	quit(0)

## The two ways we did not take, doing the least they would have to: one brush of 13 cm on three maps of 1024.
func _others(rd: RenderingDevice) -> void:
	var im: Array[Image] = []
	var tex: Array[ImageTexture] = []
	for k in 3:
		im.append(Image.create_empty(1024, 1024, true, Image.FORMAT_RGBA8))
		tex.append(ImageTexture.create_from_image(im[k]))
	var loop := []
	var send := []
	for i in 12:
		var t := Time.get_ticks_usec()
		for y in range(-56, 57):
			for x in range(-56, 57):
				if x * x + y * y < 56 * 56:
					for k in 3:
						var q := im[k].get_pixel(500 + x, 500 + y)
						q.r = move_toward(q.r, 1.0, 0.02)
						im[k].set_pixel(500 + x, 500 + y, q)
		loop.append((Time.get_ticks_usec() - t) / 1000.0)
		t = Time.get_ticks_usec()
		for k in 3:
			im[k].generate_mipmaps()
			tex[k].update(im[k])
		send.append((Time.get_ticks_usec() - t) / 1000.0)
		await process_frame
	print("processor images: brush loop in GDScript %.1f ms, mipmaps and upload %.1f ms" % [_middle(loop), _middle(send)])
	var views: Array[SubViewport] = []
	for k in 6:                                          # two of each: a viewport cannot read what it is painting on
		var v := SubViewport.new()
		v.size = Vector2i(1024, 1024)
		v.disable_3d = true
		v.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED
		var r := TextureRect.new()
		r.size = Vector2(1024, 1024)
		v.add_child(r)
		root.add_child(v)
		views.append(v)
		RenderingServer.viewport_set_measure_render_time(v.get_viewport_rid(), true)
	for k in 6:
		(views[k].get_child(0) as TextureRect).texture = views[(k + 3) % 6].get_texture()
	var gpu := []
	var cpu := []
	for v in views:
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS          # twice what a frame would need, so halve it
	for i in 60:
		await process_frame
		var g := 0.0
		var p := 0.0
		for v in views:
			g += RenderingServer.viewport_get_measured_render_time_gpu(v.get_viewport_rid()) * 0.5
			p += RenderingServer.viewport_get_measured_render_time_cpu(v.get_viewport_rid()) * 0.5
		if i > 20:
			gpu.append(g)
			cpu.append(p)
	print("SubViewports, only copying three maps: graphics %.3f ms, processor %.3f ms, no mipmaps, twice the memory" % [_quick(gpu), _middle(cpu)])
	for v in views:
		v.free()

## The whole screen full of paint, against the same meshes in a plain material.
func _drawing(bench: PaintBench, s: BodySurface, size: int) -> void:
	var c := Camera3D.new()
	c.near = 0.02
	c.fov = 50
	root.add_child(c)
	c.make_current()
	var vp := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	for v: Array in [["filling the screen, 45 cm away", Vector3(1.22, 0.45, 0.0), Vector3(0.78, 0.45, 0.0)], ["whole, 3 m away", Vector3(3.6, 1.2, -1.4), Vector3(0.4, 0.6, -0.4)]]:
		c.position = v[1]
		c.look_at(v[2])
		var out := {false: [], true: []}
		for turn in 6:
			for plain: bool in out:
				var m := StandardMaterial3D.new()
				m.roughness = 0.4
				for i in s.nodes.size():
					s.nodes[i].set_surface_override_material(s.layout.pieces[i].surface, m if plain else s.material)
				for i in 30:
					root.size = Vector2i(1920, 1080)
					await process_frame
					if i > 7:
						out[plain].append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		var a := _quick(out[false])
		var b := _quick(out[true])
		print("   drawing it %s: frame %.2f ms, in a plain material %.2f, so the paint costs %.2f ms" % [v[0], a, b, a - b])
	c.queue_free()
