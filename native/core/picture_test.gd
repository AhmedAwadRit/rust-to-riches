class_name PictureTest
## Does this computer draw shapes where they belong? On some Intel Macs the way to the graphics card tears every shape apart, and then nobody can read
## the settings to change it. So the game draws a red box and a green ball where nobody sees them, and looks.

const SIZE := 96
const WIDE := 4.0         ## of what the camera sees, in meters
const LOOK := 0.06        ## this close to an edge a pixel may be either
const MOST := 0.03        ## share of the pixels that may be wrong

## Takes a few frames. True also where nobody can tell.
static func right(parent: Node) -> bool:
	if DisplayServer.get_name() == "headless":
		return true
	var v := SubViewport.new()
	v.size = Vector2i(SIZE, SIZE)
	v.own_world_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = WIDE
	cam.position.z = 5.0
	cam.environment = Environment.new()
	cam.environment.background_mode = Environment.BG_COLOR
	cam.environment.background_color = Color.BLACK
	v.add_child(cam)
	var box := BoxMesh.new()
	box.size = Vector3.ONE * 1.4
	var ball := SphereMesh.new()
	ball.radius = 0.7
	ball.height = 1.4
	for a: Array in [[box, -1.0, Color.RED], [ball, 1.0, Color.GREEN]]:
		var m := MeshInstance3D.new()
		m.mesh = a[0]
		m.position.x = a[1]
		var c := StandardMaterial3D.new()
		c.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		c.albedo_color = a[2]
		m.material_override = c
		v.add_child(m)
	parent.add_child(v)
	var wrong := 1.0
	for i in 10: # the first pictures may come before the shapes do
		for n in 8:
			await parent.get_tree().process_frame
		await RenderingServer.frame_post_draw
		wrong = wrong_share(v.get_texture().get_image())
		if wrong <= MOST:
			break
	v.queue_free()
	if wrong > MOST:
		print("PictureTest: %d %% of the picture is wrong" % roundi(wrong * 100.0))
	return wrong <= MOST

## How much of this picture is not what it should be, 0..1.
static func wrong_share(p: Image) -> float:
	if p == null or p.is_empty():
		return 1.0
	var seen := 0
	var wrong := 0
	for y in p.get_height():
		for x in p.get_width():
			var at := (Vector2(x, y) + Vector2(0.5, 0.5)) / Vector2(p.get_size()) * WIDE - Vector2.ONE * WIDE * 0.5
			var box := maxf(absf(at.x + 1.0), absf(at.y)) - 0.7
			var ball := at.distance_to(Vector2(1.0, 0.0)) - 0.7
			if absf(box) < LOOK or absf(ball) < LOOK:
				continue
			seen += 1
			var c := p.get_pixel(x, y)
			var is_red := c.r > 0.5 and c.g < 0.5
			var is_green := c.g > 0.5 and c.r < 0.5
			wrong += 0 if is_red == (box < 0.0) and is_green == (ball < 0.0) and c.b < 0.5 else 1
	return float(wrong) / maxf(seen, 1.0)
