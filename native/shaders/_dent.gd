extends SceneTree
func _init() -> void:
	_go.call_deferred()
func _go() -> void:
	root.size = Vector2i(1280, 720)
	var b := (load("res://shaders/bench.tscn") as PackedScene).instantiate() as PaintBench
	b.model = "res://assets/vehicles/pico.glb"
	b.dents = 5
	b.rust_level = 0.1
	b.car_dirt = 0.05
	b.color = Color("2f5d50")
	b.light = "studio"
	root.add_child(b)
	var c := Camera3D.new()
	c.fov = 50
	root.add_child(c)
	c.make_current()
	for i in 4:
		await process_frame
	print("count ", b.body.material.get_shader_parameter("dent_count"), " at ", b.body.material.get_shader_parameter("dent_at"))
	print("out ", b.body.material.get_shader_parameter("dent_out"))
	for i in b.body.dents.size():
		var d: Dictionary = b.body.dents[i]
		print(i, " ", d.at, " normal ", d.normal, " radius ", d.radius, " depth ", d.depth)
		var side: Vector3 = Vector3.UP.cross(d.normal).normalized()
		c.position = d.at + d.normal * 0.55 + side * 0.5 + Vector3(0, 0.2, 0)
		c.look_at(d.at)
		for k in 6:
			root.size = Vector2i(1280, 720)
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/dent_%d.png" % [OS.get_cmdline_user_args()[0], i])
	quit()
