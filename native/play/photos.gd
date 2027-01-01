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
	for i in 3: # the paint is worked out on the graphics card first
		await get_tree().process_frame
	var im := await of(c)
	if is_instance_valid(c):
		c.queue_free()
	return ImageTexture.create_from_image(im) if im else null

## One picture of a car, where it stands now. Always the same side and distance for the same car. Null when there is none.
func of(c: Car) -> Image:
	var at := c.global_transform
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
	var luck := SimRng.make(int(c.car.get("seed", 1)) + 7)
	var side := 1.0 if luck.whole(0, 1) else -1.0
	var where := Vector3(side * (2.3 + luck.whole(0, 9) * 0.09), 1.3 + luck.whole(0, 9) * 0.045, -(c.size.z * 0.5 + 2.0 + luck.whole(0, 9) * 0.1))
	var eye := Vector3.ZERO
	# The usual place first. Is there a wall or another car in between, then the other side, closer up, and at last from behind.
	for way: Vector3 in [Vector3(1, 1, 1), Vector3(-1, 1, 1), Vector3(1, 1, 0.78), Vector3(-1, 1, 0.78), Vector3(1, 1, -1), Vector3(-1, 1, -1), Vector3(1, 1, -0.78), Vector3(-1, 1, -0.78), Vector3(1, 1, 1)]:
		eye = at * (where * way)
		eye.y = maxf(eye.y, Where.grounded(main.get_world_3d(), Transform3D(Basis.IDENTITY, eye), 1.5).origin.y + 1.1)
		if _sees(c, eye, signf(way.z)):
			cam.fov = 40.0 / lerpf(1.0, absf(way.z), 0.8)
			break
	cam.global_transform = Transform3D(Basis.looking_at(at * Vector3(signf((at.affine_inverse() * eye).x) * 0.12, 0.62, -0.25) - eye), eye)
	cam.rotate_object_local(Vector3.BACK, deg_to_rad(luck.whole(0, 40) * 0.1 - 2.0))
	# Whoever waits for another car may stand right in front of the lens.
	var away: Array = get_tree().get_nodes_in_group("interact").filter(func(n: Node) -> bool:
		return n is Node3D and n.visible and n.get_meta("kind", "") == "person" and _before(eye, at.origin, n.global_position))
	for n: Node3D in away:
		n.visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	for n: Variant in away:
		if is_instance_valid(n):
			n.visible = true
	if not is_inside_tree() or not is_instance_valid(vp):
		return null
	var im := vp.get_texture().get_image()
	vp.queue_free()
	return im if im and not im.is_empty() else null

## Close to the lens, or between it and the car.
static func _before(eye: Vector3, car: Vector3, p: Vector3) -> bool:
	var a := Vector2(eye.x, eye.z)
	var way := Vector2(car.x, car.z) - a
	var to := Vector2(p.x, p.z) - a
	var along := to.dot(way.normalized())
	return to.length() < 1.2 or along > 0.0 and along < way.length() * 0.7 and absf(to.cross(way.normalized())) < 1.3

## Nothing between the camera and both ends of the car. `end`: 1 the front is nearer, -1 the back.
func _sees(c: Car, eye: Vector3, end: float) -> bool:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	for p: Vector3 in [Vector3(0, 1.0, -end * c.size.z * 0.5), Vector3(0, 1.2, 0), Vector3(c.size.x * 0.5, 0.7, -end * c.size.z * 0.45), Vector3(-c.size.x * 0.5, 0.7, -end * c.size.z * 0.45)]:
		var q := PhysicsRayQueryParameters3D.create(eye, c.global_transform * p, 1 | 1 << 4)
		q.hit_from_inside = true
		q.exclude = [c.get_rid()]
		if space.intersect_ray(q):
			return false
	return true
