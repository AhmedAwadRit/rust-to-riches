class_name RicoLot
extends Node
## What stands on Valdane Motors' lot across the road, seen from your garage. Cars come and go overnight, and you can watch your old one get a better place.

var main: Node
var cars := {}                 ## ad id: Car

func refresh() -> void:
	var g := Game.g
	var here := {}
	if main.town and SimRival.arrived(g):
		for l: Dictionary in g.rival.lot:
			here[l.id] = l
	for id: String in cars.keys():
		if not here.has(id):
			if is_instance_valid(cars[id]):
				cars[id].queue_free()
			cars.erase(id)
	for id: String in here:
		var spot := Where.spot_of(g, here[id])
		if not Where.has(spot):
			continue
		if not cars.has(id):
			var mine: Dictionary = Game.extra.cars.get(here[id].car.id, {})
			var c := Car.make(here[id].car, mine.duplicate(true) if mine else {"small_maps": true})
			c.process_mode = Node.PROCESS_MODE_DISABLED
			main.add_child(c)
			for w: Node in c.find_children("*", "CollisionObject3D", true, false) + [c]:
				(w as CollisionObject3D).set_collision_layer_value(2, false) # nothing to use from here: you go and see Rico
			cars[id] = c
		(cars[id] as Car).global_transform = Where.grounded(main.get_world_3d(), Where.spot(spot))

## The one you are looking at up close is another, better copy.
func show_all_but(id: String) -> void:
	for k: String in cars:
		cars[k].visible = k != id
		cars[k].collision_layer = (cars[k].collision_layer | 1 << 4) if k != id else 0

func _exit_tree() -> void:
	for c: Variant in cars.values():
		if is_instance_valid(c):
			c.queue_free()
