extends SceneTree
## What the town costs in the real game: garage and town together, as main.gd puts them, with draw calls for fixed views and which part they come from.
##   gd_copy.sh <mirror> -s res://world/town/count.gd -- [parts] [WxH]
const VIEWS := [["shutter", Vector3(-5.2, 1.68, -6.5), Vector3(-5.2, 1.6, 20)], ["shut_side", Vector3(-3.6, 1.68, -5.5), Vector3(-9.5, 1.4, 12)], ["harbor_e", Vector3(-60, 1.68, 17), Vector3(40, 1.5, 17)], ["harbor_w", Vector3(60, 1.68, 17), Vector3(-60, 1.5, 17)],
	["market", Vector3(-62, 1.68, -6), Vector3(-62, 6, -90)], ["railside", Vector3(-120, 14.7, -200), Vector3(60, 14, -200)], ["row", Vector3(-40, 8.1, -95), Vector3(120, 7.5, -95)]]
var _eye: Camera3D
const TOWN_LAYER := 4

func _init() -> void: _go.call_deferred()

func _frames(n: int) -> void: for i in n: await process_frame

func _num() -> Array:
	await _frames(5); var r := root.get_viewport_rid(); var d := RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME; var p := RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
	return [int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, d), RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, d), int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0)]

func _go() -> void:
	var a := OS.get_cmdline_user_args(); root.unfocusable = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	_eye = Camera3D.new(); _eye.fov = 60.0; _eye.near = 0.05; _eye.far = 5000.0; root.add_child(_eye); _eye.make_current(); await _frames(4)
	var g: Node3D = (load("res://world/garage/garage.tscn") as PackedScene).instantiate(); root.add_child(g); await _frames(10); g.set("time_of_day", 10.5); await _frames(20)
	var t: Node3D = (load("res://world/town/town.tscn") as PackedScene).instantiate(); t.set("own_sky", false); var parts: Array[Node3D] = []
	for n in t.get_children(): if n is Node3D and not (n is Light3D) and n.name != "spots": n.visible = false; parts.append(n)
	root.add_child(t)
	for m: GeometryInstance3D in t.find_children("*", "GeometryInstance3D", true, false): m.layers = TOWN_LAYER # as main.gd does it: the garage's lamps must not draw the street into their shadows
	for l: Light3D in g.find_children("*", "Light3D", true, false): l.shadow_caster_mask = (l.shadow_caster_mask & ~TOWN_LAYER) if not l is DirectionalLight3D else (l.shadow_caster_mask | TOWN_LAYER)
	g.set("show_outside", false); t.set("time_of_day", 10.5); await _frames(10)
	for n in parts: n.visible = true; await _frames(8)
	await _frames(30); print("COUNT occlusion %s" % root.use_occlusion_culling)
	for v: Array in VIEWS:
		_eye.position = v[1]; _eye.look_at(v[2]); await _frames(12); var all: Array = await _num(); t.visible = false; var bare: Array = await _num(); t.visible = true; await _frames(4)
		print("COUNT %-9s all %5d (seen %d, shadows %d, %dk tris)   garage alone %5d   town adds %5d" % [v[0], all[0], all[1], all[2], all[3], bare[0], all[0] - bare[0]])
		if "parts" in a:
			var o := ""
			for n in parts: n.visible = false; var w: Array = await _num(); n.visible = true; o += "%s %d (seen %d, shadow %d)  " % [n.name, all[0] - w[0], all[1] - w[1], all[2] - w[2]]
			print("COUNT     ", o)
	quit()
