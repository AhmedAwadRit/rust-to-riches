class_name Photos
extends Node
## The pictures in the paper. Each one is taken of the real car, in the place where you will find it, by somebody who was not trying very hard.
## Nothing is drawn while you do not look at the paper.

signal taken(id: String)

const SIZE := Vector2i(516, 344)

var main: Node
var shots := {}                ## ad id: Texture2D
var _queue: Array = []
var _busy := false

## Take what is still missing, one after the other.
func want(ads: Array) -> void:
	if DisplayServer.get_name() == "headless":
		return
	_queue = ads.filter(func(l: Dictionary) -> bool: return not shots.has(l.id))
	if not _busy:
		_work()

func stop() -> void:
	_queue.clear()

## Forget the ones that are out of the paper.
func keep_only(ads: Array) -> void:
	var here := {}
	for l: Dictionary in ads:
		here[l.id] = true
	for id: String in shots.keys():
		if not here.has(id):
			shots.erase(id)

func _work() -> void:
	_busy = true
	while _queue and is_inside_tree():
		var l: Dictionary = _queue.pop_front()
		var t := await _take(l)
		if t:
			shots[l.id] = t
			taken.emit(l.id)
	_busy = false

func _take(l: Dictionary) -> Texture2D:
	var spot := Where.spot_of(Game.g, l)
	if not Where.has(spot) or main == null:
		return null
	var at := Where.grounded(main.get_world_3d(), Where.spot(spot))
	var c := Car.make(l.car, Game.extra.cars.get(l.car.id, {}).duplicate(true))
	c.process_mode = Node.PROCESS_MODE_DISABLED
	c.collision_layer = 0
	c.collision_mask = 0
	main.add_child(c)
	c.global_transform = at
	var vp := SubViewport.new()
	vp.size = SIZE
	vp.world_3d = main.get_world_3d()
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var cam := Camera3D.new()
	cam.fov = 40.0
	cam.near = 0.1
	cam.far = 400.0
	var light := CameraAttributesPractical.new()
	light.exposure_multiplier = 1.0 + 1.6 * smoothstep(16.5, 19.0, Facts.clock(Game.g))
	cam.attributes = light
	vp.add_child(cam)
	# Nobody holds a camera level, and everybody stands on the side with the sun.
	var luck := SimRng.make(int(l.car.get("seed", 1)) + 7)
	var side := 1.0 if luck.whole(0, 1) else -1.0
	var where := Vector3(side * (2.3 + luck.whole(0, 9) * 0.09), 1.3 + luck.whole(0, 9) * 0.045, -(c.size.z * 0.5 + 2.0 + luck.whole(0, 9) * 0.1))
	var eye := at * where
	eye.y = maxf(eye.y, Where.grounded(main.get_world_3d(), Transform3D(Basis.IDENTITY, eye)).origin.y + 1.1)
	cam.global_transform = Transform3D(Basis.looking_at(at * Vector3(side * 0.12, 0.62, -0.25) - eye), eye)
	cam.rotate_object_local(Vector3.BACK, deg_to_rad(luck.whole(0, 40) * 0.1 - 2.0))
	for i in 3: # the paint is worked out on the graphics card first
		await get_tree().process_frame
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	var t: Texture2D
	if is_inside_tree() and is_instance_valid(vp):
		var im := vp.get_texture().get_image()
		if im and not im.is_empty():
			t = ImageTexture.create_from_image(im)
		vp.queue_free()
	if is_instance_valid(c):
		c.queue_free()
	return t
