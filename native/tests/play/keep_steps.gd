extends "res://tests/play/career_steps.gd"
## Half-finished jobs on all the cars, saved and loaded twice: bolts, parts, stands, lids and windows are as you left them.
func _state(c: Car) -> Dictionary:
	var lids := {}
	for id: String in c.hinges:
		lids[id] = c.is_open(id)
	var s := c.get_node_or_null("SeatControls") as SeatControls
	var panes := {}
	if s:
		for x in s.glasses:
			panes[x.id] = x.at
	var t := c.global_transform
	var st: LiftState = main.shop.lifting.state_of(c)
	return JSON.parse_string(JSON.stringify({"mech": c.asm.to_dict(), "lids": lids, "windows": panes, "at": [t.origin.x, t.origin.y, t.origin.z, t.basis.y.x, t.basis.y.z], "how": st.how(), "stands": st.stands, "signs": c.signs(), "reach": c.asm.removable()}, "", true, true))

## Nothing stands where the car stands.
func _room(c: Car) -> void:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(c.size.x - 0.1, c.size.y - 0.3, c.size.z - 0.1)
	q.shape = box
	q.transform = main.shop.home_of(c.car) * Transform3D(Basis.IDENTITY, Vector3(0, 0.25 + box.size.y * 0.5, 0))
	q.collision_mask = 1
	q.exclude = [c.get_rid()]
	var hit: Array = main.get_world_3d().direct_space_state.intersect_shape(q).map(func(h: Dictionary) -> String: return str(h.collider.get_path()).get_slice("Garage/", 1))
	ok(hit.is_empty(), "%s has bay %d to itself %s" % [c.car.model, int(c.car.slot) + 1, hit])

func _near(a: Variant, b: Variant, at := "", out_ := []) -> Array:
	if out_.size() > 12:
		return out_
	if a is float and b is float:
		if absf(a - b) > 1e-5 * maxf(1.0, absf(a)):
			out_.append("%s was %s is %s" % [at, a, b])
	elif a is Dictionary and b is Dictionary:
		for k: Variant in a.merged(b):
			if k != "data":
				_near(a.get(k), b.get(k), at + "/" + str(k), out_)
	elif a is Array and b is Array and a.size() == b.size():
		for i: int in a.size():
			_near(a[i], b[i], "%s/%d" % [at, i], out_)
	elif a != b:
		out_.append("%s was %s is %s" % [at, str(a).left(90), str(b).left(90)])
	return out_

func _go() -> void:
	if OS.get_cmdline_user_args():
		out = OS.get_cmdline_user_args()[0]
		DirAccess.make_dir_recursive_absolute(out)
	get_node("/root/Saves").set("folder", "user://test_saves_keep_%d" % OS.get_process_id())
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await act("title", "new_career")
	await act("new_career", "start", {"name": "Test garage", "seed": 7, "tutorial": false})
	await until(free_hands, "walking", 40)
	game.g.cash = 90000
	game.g.bay = SimGame.BAYS.size() - 1
	var all: Array = SimModels.MODELS.keys()
	while all:
		for c: Dictionary in game.g.cars.duplicate():
			SimGame.scrap_car(game.g, c)
		main.shop.place_cars()
		var now: Array = all.slice(0, 4)
		all = all.slice(4)
		for m: String in now:
			_give(m, 0.6, 50 + all.size() * 5 + now.find(m))
		await sec(0.5)
		var was := {}
		for i: int in now.size():
			var c: Car = main.shop.cars[game.g.cars[i].id]
			c.add_engine()
			var lift: LiftState = main.shop.lifting.state_of(c)
			if i < 3: # the fourth stands outside
				for id: String in ["fl", "fr", "rl", "rr"]:
					lift.place(id)
					for k in 12:
						lift.pump()
					lift.set_stand(id)
					lift.release(1.0)
				main.shop.lifting.car = c
				main.shop.lifting.state = lift
				main.shop.lifting._keep()
				Lifting.pose(c, lift)
			c.asm.fill("coolant")
			var n := 0
			_room(c)
			for r in 12: # first a few bolts loosened here and there, then one layer of parts after the other
				for p: String in c.asm.part_ids:
					if r and r < 11 and (not c.asm.is_on(p) or c.asm.blockers(p)):
						continue
					for f: String in c.asm.bolts_in(p):
						if r == 0 and n % 3 == 0 or r == 11 and n % 2 == 0:
							c.asm.fs(f).turn = float(c.asm.fs(f).get("turn", 1.0)) * 0.4
						elif r:
							c.asm.fs(f).turn = 0.0
						n += 1
						if r == 0 and n > 20:
							break
					if r and r < 11:
						c.asm.remove(p)
			for id: String in c.hinges:
				c.set_open(id, true, true)
			var s := SeatControls.on(c)
			s.make_all()
			for x in s.glasses:
				x.at = 0.6
			s.place_window()
			was[c.car.id] = _state(c)
		for k in 2:
			await act("pause", "title")
			await until(func() -> bool: return main.mode == 1, "back at the title", 40)
			await sec(0.3)
			await act("title", "continue")
			await until(func() -> bool: return main.mode == 2 and free_hands(), "the career again", 40)
			for id: String in was:
				var c: Car = main.shop.cars[id]
				c.add_engine()
				var d := _near(was[id], _state(c))
				if out and k == 0:
					(await main.shop.photos.of(c)).save_jpg(out.path_join(c.car.model + ".jpg"))
				ok(d.is_empty(), "%s, start %d, %d parts off: %s" % [c.car.model, k + 1, c.asm.part_ids.filter(func(p: String) -> bool: return not c.asm.is_on(p)).size(), "as you left it" if d.is_empty() else "\n      " + "\n      ".join(d)])
	print("keep: %d good, %d bad" % [good, bad.size()])
	get_tree().quit(1 if bad else 0)
