extends SceneTree
## Pictures of the bench, many in one run:
##   gd.sh -s res://shaders/bench_shots.gd -- <folder> [name filter ...]
## Every entry: name, properties of the bench, camera, target, field of view, and what to do to the car first.

const FRONT := [Vector3(2.35, 0.95, -0.02), Vector3(0.78, 0.6, -0.02)]
const CLOSE := [Vector3(1.09, 0.58, 0.0), Vector3(0.78, 0.56, 0.0)]
const GLANCE := [Vector3(0.98, 0.72, 0.95), Vector3(0.78, 0.60, -0.05)]
const FAR := [Vector3(7.6, 1.65, -7.5), Vector3(0.78, 0.6, -0.3)]
const THREE := [Vector3(2.6, 1.55, -2.4), Vector3(0.5, 0.65, -0.5)]

var folder := ""

func _init() -> void:
	_go.call_deferred()

func jobs() -> Array:
	var bare := {"show_state": true, "old": 0.0, "primer": 0.0}
	var j := [
		["ramp_rust", {"show_state": true, "ramp": "rust", "old": 0.0, "primer": 0.0}, FRONT, 40],
		["ramp_rust_close", {"show_state": true, "rust": 0.45, "old": 0.0, "primer": 0.0}, CLOSE, 50],
		["ramp_scratch", bare.merged({"ramp": "scratch"}), FRONT, 40],
		["ramp_primer", bare.merged({"ramp": "primer"}), FRONT, 40],
		["ramp_filler", bare.merged({"ramp": "filler", "scratch": 0.9}), FRONT, 40],
		["ramp_coat", {"show_state": true, "ramp": "coat", "old": 0.0, "gloss": 0.92}, FRONT, 40],
		["ramp_gloss_old", {"show_state": true, "ramp": "gloss"}, FRONT, 40],
		["ramp_gloss_new", {"show_state": true, "ramp": "gloss", "coat": 0.75}, FRONT, 40],
		["ramp_dirt", {"show_state": true, "ramp": "dirt"}, FRONT, 40],
		["ramp_wet", {"show_state": true, "ramp": "wet"}, FRONT, 40],
		["hidden_head", {"show_state": true, "rust": 0.5, "filler": 0.78, "scratch": 0.28, "gloss": 0.75}, FRONT, 40],
		["hidden_glance", {"show_state": true, "rust": 0.5, "filler": 0.78, "scratch": 0.28, "gloss": 0.75}, GLANCE, 45],
	]
	for l: String in ["sun", "overcast", "lamp"]:
		j.append(["car_%s" % l, {"light": l}, THREE, 45])
		j.append(["car_%s_front" % l, {"light": l}, FRONT, 40])
	j.append_array([
		["car_close", {}, [Vector3(1.05, 0.33, 0.1), Vector3(0.76, 0.31, 0.1)], 55],
		["car_close_lamp", {"light": "lamp"}, [Vector3(1.05, 0.33, 0.1), Vector3(0.76, 0.31, 0.1)], 55],
		["car_glance", {}, GLANCE, 45],
		["car_far", {}, FAR, 40],
		["car_cover_head", {"cover": 1.0, "car_dirt": 0.05}, FRONT, 40],
		["car_cover_glance", {"cover": 1.0, "car_dirt": 0.05}, GLANCE, 45],
		["edge_close", {"rust_level": 0.45, "car_dirt": 0.05}, [Vector3(1.0, 0.46, 0.28), Vector3(0.76, 0.42, 0.26)], 50],
		["wet_close", {"show_state": true, "wet": 1.0, "gloss": 0.9}, CLOSE, 50],
		["runs_close", {"show_state": true, "coat": 0.98, "gloss": 0.9}, CLOSE, 50],
		["filler_close", {"show_state": true, "filler": 0.7, "scratch": 0.95, "old": 0.0, "primer": 0.0}, CLOSE, 50],
		["old_close", {"show_state": true, "gloss": 0.35, "wear": 0.6, "scratch": 0.2}, CLOSE, 50],
		["steel_close", {"show_state": true, "scratch": 1.0, "old": 0.0, "primer": 0.0}, CLOSE, 50],
		["studio_cover_glance", {"cover": 1.0, "car_dirt": 0.05, "rust_level": 0.5, "light": "studio"}, GLANCE, 45],
		["studio_cover_head", {"cover": 1.0, "car_dirt": 0.05, "rust_level": 0.5, "light": "studio"}, FRONT, 40],
		["studio_dents", {"dents": 4, "rust_level": 0.1, "car_dirt": 0.05, "color": Color("2f5d50"), "light": "studio"}, FRONT, 40],
		["studio_metallic", {"flake": 1.0, "color": Color("4d6a83"), "rust_level": 0.1, "car_dirt": 0.05, "light": "studio"}, THREE, 45],
		["studio_solid", {"color": Color("4d6a83"), "rust_level": 0.1, "car_dirt": 0.05, "light": "studio"}, THREE, 45],
		["car_metallic", {"flake": 1.0, "color": Color("4d6a83"), "rust_level": 0.3, "car_dirt": 0.05}, THREE, 45],
		["car_dents", {"dents": 4, "rust_level": 0.15, "car_dirt": 0.05, "color": Color("2f5d50")}, THREE, 45],
		["car_mismatch", {"mismatch": "shade", "rust_level": 0.15, "car_dirt": 0.05}, FRONT, 40],
		["work", {"rust_level": 0.75, "new_color": Color("7a2f2a")}, FRONT, 40, "steps"],
		["work_close", {"rust_level": 0.75, "new_color": Color("7a2f2a")}, [Vector3(1.25, 0.45, -0.05), Vector3(0.76, 0.42, -0.05)], 60, "steps"],
		["work_blue", {"rust_level": 0.75, "new_color": Color("2b4f8c")}, FRONT, 40, "spray"],
	])
	var car := "res://assets/vehicles/pico.glb"
	if ResourceLoader.exists(car):
		var three := [Vector3(3.1, 1.55, -3.4), Vector3(0.0, 0.62, -0.15)]
		var side := [Vector3(4.4, 1.3, 0.0), Vector3(0.0, 0.62, 0.0)]
		j.append_array([
			["pico_sun", {"model": car}, three, 42],
			["pico_rear", {"model": car, "rust_level": 0.8}, [Vector3(3.0, 1.6, 3.5), Vector3(0, 0.62, 0.1)], 42],
			["pico_side", {"model": car}, side, 45],
			["pico_overcast", {"model": car, "light": "overcast", "color": Color("8fa3a0")}, three, 42],
			["pico_lamp", {"model": car, "light": "lamp"}, three, 42],
			["pico_blue", {"model": car, "flake": 1.0, "color": Color("35537a"), "rust_level": 0.3, "car_dirt": 0.05}, three, 42],
			["pico_white", {"model": car, "color": Color("d8d6cc"), "rust_level": 0.7, "car_dirt": 0.9}, three, 42],
			["pico_cover", {"model": car, "cover": 1.0, "car_dirt": 0.05}, three, 42],
			["pico_cover_glance", {"model": car, "cover": 1.0, "car_dirt": 0.05}, [Vector3(1.0, 0.95, -2.3), Vector3(0.72, 0.5, 0.0)], 45],
			["pico_sill", {"model": car}, [Vector3(1.35, 0.55, 0.15), Vector3(0.72, 0.33, 0.25)], 55],
			["pico_arch", {"model": car}, [Vector3(1.35, 0.75, 0.7), Vector3(0.72, 0.5, 1.1)], 55],
			["pico_hood", {"model": car, "car_dirt": 0.7}, [Vector3(0.4, 1.7, -2.4), Vector3(0.0, 0.9, -1.2)], 50],
			["pico_far", {"model": car}, [Vector3(7.0, 1.65, -7.5), Vector3(0.0, 0.6, 0.0)], 40],
			["pico_dents_studio", {"model": car, "dents": 5, "rust_level": 0.1, "car_dirt": 0.05, "color": Color("2f5d50"), "light": "studio"}, three, 42],
			["pico_dents_studio_side", {"model": car, "dents": 5, "rust_level": 0.1, "car_dirt": 0.05, "color": Color("2f5d50"), "light": "studio"}, [Vector3(2.6, 1.3, 1.6), Vector3(0.5, 0.6, 0.2)], 45],
			["pico_dents", {"model": car, "dents": 5, "rust_level": 0.15, "car_dirt": 0.05, "color": Color("2f5d50")}, side, 45],
		])
	return j

## From front to back: as found, washed, ground, primed, sprayed.
func do_work(b: PaintBench, what: String) -> void:
	if what == "spray":
		b.work("spray", Rect2(0.35, 0.3, 0.3, 0.4), 4.0)
		return
	b.work("wash", Rect2(0.25, 0, 0.75, 1), 8.0)
	b.body.maps.dry(1.0)
	b.work("grind", Rect2(0.45, 0, 0.55, 1), 14.0)
	b.work("prime", Rect2(0.68, 0, 0.32, 1), 9.0, {"radius": 0.12})
	b.work("spray", Rect2(0.88, 0, 0.12, 1), 6.0, {"radius": 0.12})

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	folder = a[0]
	DirAccess.make_dir_recursive_absolute(folder)
	root.unfocusable = true
	root.size = Vector2i(1280, 720)
	var b := (load("res://shaders/bench.tscn") as PackedScene).instantiate() as PaintBench
	var plain := {}
	for p in b.get_property_list():
		if p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE and p.usage & PROPERTY_USAGE_EDITOR:
			plain[p.name] = b.get(p.name)
	root.add_child(b)
	var c := Camera3D.new()
	c.near = 0.02
	root.add_child(c)
	c.make_current()
	for j: Array in jobs():
		if a.size() > 1 and not Array(a.slice(1)).any(func(s: String) -> bool: return (j[0] as String).match(s)):
			continue
		for k: String in plain:
			b.set(k, j[1].get(k, plain[k]))
		await process_frame
		b.build()
		if j.size() > 4:
			do_work(b, j[4])
		c.position = j[2][0]
		c.fov = j[3]
		c.look_at(j[2][1])
		for i in 24:
			root.size = Vector2i(1280, 720)
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(folder.path_join(j[0] + ".png"))
		if b.body:
			print(j[0], " ", b.body.measure())
		else:
			print(j[0])
	quit(0)
