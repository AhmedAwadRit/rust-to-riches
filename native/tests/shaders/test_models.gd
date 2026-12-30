extends RefCounted
## Is the paint atlas of every car model fit to be painted in?

const T := preload("res://tests/t.gd")

func test_no_two_places_share_a_texel() -> void:
	for f in DirAccess.get_files_at("res://assets/vehicles"):
		if not f.trim_suffix(".import").ends_with(".glb") or not f.ends_with(".import") or f.contains("_far"):
			continue
		var root := (load("res://assets/vehicles/" + f.trim_suffix(".import")) as PackedScene).instantiate() as Node3D
		var l := BodyLayout.of(root)
		if T.check(not l.pieces.is_empty(), "%s has paint_body with UV2" % f):
			var d := l.doubled()
			var worst := ""
			for k: String in d.pairs:
				if worst == "" or d.pairs[k] > d.pairs[worst]:
					worst = k
			T.check(d.share < 0.005, "%s: %.1f %% of the painted metal shares its texels with another place on the car, most of it %s (%.2f m2)" % [f.trim_suffix(".import"), d.share * 100.0, worst, d.pairs.get(worst, 0.0)])
			T.check(l.parts.size() <= 126, "%s has %d panels" % [f, l.parts.size()])
		root.free()

func test_dents_are_where_people_see_them() -> void:
	var file := "res://assets/vehicles/pico.glb"
	if not ResourceLoader.exists(file):
		return
	var tree := Engine.get_main_loop() as SceneTree
	for seed_: int in [3, 77, 4021]:
		var root := (load(file) as PackedScene).instantiate() as Node3D
		tree.root.add_child(root)
		var dents := []
		for i in 5:
			dents.append({"seed": seed_ + i * 13, "size": 0.18, "out": 0.0})
		var car := {"seed": seed_, "color": "#2f5d50", "body": {"rustLevel": 0.1, "cover": 0.0, "dirt": 0.1, "mismatch": null, "mismatchHex": null, "dents": dents, "metrics": null, "map": null, "paint": null}}
		var s := BodySurface.dress(root, car, {"size": 256, "key": "pico"})
		T.check(s.dents.size() == 5, "five dents")
		for d: Dictionary in s.dents:
			var h := s.hit(d.at + d.normal * 0.6, -d.normal, 1.2)
			T.check(not h.is_empty() and h.position.distance_to(d.at) < 0.03, "seed %d: from outside one sees the dent at %s, not %s" % [seed_, d.at, h.get("position", "nothing")])
			T.check(s.dent_at(h) >= 0, "and it can be worked on")
		root.free()
