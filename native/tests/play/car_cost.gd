extends SceneTree
## What a car costs to bring in, in milliseconds: gd_copy.sh <mirror> -s res://tests/play/car_cost.gd [-- models…]
## read = from disk, reach = what of the paint can be seen (kept on disk after the first time), make = everything but these two, engine = bolts and all

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.position = Vector3(0, 1.5, 6)
	var car_class := load("res://play/car.gd") as GDScript
	var layout := load("res://shaders/body/body_layout.gd") as GDScript
	for f in DirAccess.get_files_at("user://cache") if "fresh" in a else PackedStringArray():
		DirAccess.remove_absolute("user://cache/" + f)
	print("%-8s %7s %7s %7s %7s   second one %7s %7s" % ["", "read", "reach", "make", "engine", "make", "engine"])
	for id: String in SimModels.MODELS:
		if not ResourceLoader.exists("res://assets/vehicles/%s.glb" % id) or (a.size() > int("fresh" in a) and not id in a):
			continue
		var t := Time.get_ticks_msec()
		var kept := load("res://assets/vehicles/%s.glb" % id)
		var read := Time.get_ticks_msec() - t
		var cost: Array = []
		for k in 2:
			t = Time.get_ticks_msec()
			var c: Node3D = car_class.make(SimCar.create(SimRng.make(5 + k), id, "show", 0.6), {})
			var made := Time.get_ticks_msec() - t
			root.add_child(c)
			t = Time.get_ticks_msec()
			c.add_engine()
			cost.append_array([made, Time.get_ticks_msec() - t])
			await process_frame
			await process_frame
			c.queue_free()
			await process_frame
		var reach: int = (layout.get("_known") as Dictionary)[id].reach_ms
		print("%-8s %7d %7d %7d %7d   second one %7d %7d" % [id, read, reach, cost[0] - reach, cost[1], cost[2], cost[3]])
		kept = null
	quit()
