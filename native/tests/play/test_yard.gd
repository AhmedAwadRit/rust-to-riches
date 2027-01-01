extends RefCounted
## The fourth bay: dry under its roof, and room to drive in and out, there and in the sales row.

const T := preload("res://tests/t.gd")
const BIGGEST := Vector3(2.1, 1.9, 5.4)  ## more than any car in the game
const BAY := Vector3(-10.9, 0.0, -4.6)   ## as Shop.home_of has it

func test_dry_and_roomy() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var yard := Yard.new()
	tree.root.add_child(yard)
	await tree.physics_frame
	await tree.physics_frame
	var space := yard.get_world_3d().direct_space_state
	for x: float in [-1.0, 0.0, 1.0]:
		for z: float in [-2.6, 0.0, 2.6]:
			var from := BAY + Vector3(x, 12.0, z)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 12.0))
			T.check(not hit.is_empty() and hit.position.y > 3.2, "no rain on the car at %s, and it can go up on the lift" % Vector2(x, z))
	var box := BoxShape3D.new()
	box.size = BIGGEST
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	for home: Vector3 in [BAY] + range(4).map(func(i: int) -> Vector3: return Vector3(13.5 + i * 5.0, 0.0, 4.0)):
		for step in 9: # straight out, toward the road
			q.transform = Transform3D(Basis.IDENTITY, home + Vector3(0, BIGGEST.y * 0.5 + 0.1, step))
			T.check(space.intersect_shape(q).is_empty(), "nothing in the way at %s" % q.transform.origin)
	# With a shadow of everything in reach, this one lamp drew the car in bay 1 a second time: 730 draws.
	T.check((yard._spots + yard._warm).all(func(l: Light3D) -> bool: return l.shadow_caster_mask == 1), "no lamp draws small parts or streets into its shadow")
	yard.light(1.0, true)
	T.check(yard._warm.all(func(l: Light3D) -> bool: return l.visible) and not yard._bulbs.is_empty(), "the bulbs come on at dusk")
	yard.light(0.0, false)
	T.check(not yard._warm.any(func(l: Light3D) -> bool: return l.visible) and not yard._spots.any(func(l: Light3D) -> bool: return l.visible), "and everything goes off")
	yard.free()
