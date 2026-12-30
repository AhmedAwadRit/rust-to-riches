class_name FixtureEngine
extends RefCounted
## A small engine built in code, so the assembly can be tried before the real one is modeled.
## Same names and axes as a real model: part_<id>, bolt_<id>, front to -Z, a bolt's +Y points out of its hole.

const CYL := [-0.135, -0.045, 0.045, 0.135]

static var _m := {}

static func mat(id: String) -> StandardMaterial3D:
	if _m.is_empty():
		_m = {
			"cast_iron": MechShapes.material(Color("4a5158"), 0.55, 0.62), "alloy_cast": MechShapes.material(Color("a3a7a8"), 0.75, 0.48),
			"steel_bare": MechShapes.material(Color("b9bdc0"), 0.95, 0.3), "rubber": MechShapes.material(Color("16181a"), 0.0, 0.8),
			"plastic_black": MechShapes.material(Color("222528"), 0.0, 0.5), "cork": MechShapes.material(Color("8a5a35"), 0.0, 0.95),
			"gasket": MechShapes.material(Color("6b6f73"), 0.35, 0.6), "porcelain": MechShapes.material(Color("ece8dd"), 0.0, 0.25),
			"filter_paint": MechShapes.material(Color("b3541e"), 0.1, 0.35), "cover_paint": MechShapes.material(Color("8c2f28"), 0.15, 0.42),
			"dark": MechShapes.material(Color("0c0d0e"), 0.2, 0.7), "iron_rust": MechShapes.material(Color("6a4a3a"), 0.35, 0.85),
		}
		for k: String in _m:
			_m[k].resource_name = k
	return _m[k_or(id)]

static func k_or(id: String) -> String:
	return id if _m.has(id) else "alloy_cast"

static func _part(root: Node3D, id: String, p: Vector3, layers: Array, prefix := "part_") -> Node3D:
	var n := Node3D.new()
	n.name = prefix + id
	n.position = p
	root.add_child(n)
	for l: Array in layers:
		var s: MechShapes = l[1]
		n.add_child(MechShapes.instance(s.commit(mat(l[0])), "mesh_" + l[0]))
	return n

static func _bolt(root: Node3D, id: String, p: Vector3, out: Vector3, mesh: Mesh) -> void:
	var b := MechShapes.instance(mesh, "bolt_" + id)
	var x := (Vector3.FORWARD if absf(out.z) < 0.9 else Vector3.RIGHT).cross(out).normalized()
	b.transform = Transform3D(Basis(x, out, x.cross(out)), p)
	root.add_child(b)

static func build() -> Node3D:
	var e := Node3D.new()
	e.name = "fixture_engine"
	var o := Vector3.ZERO
	# Block and pan: nothing here comes off.
	var iron := MechShapes.new().to(Vector3(0, 0.02, 0)).block(Vector3(0.18, 0.218, 0.40), 0.004, 0.008)
	iron.to(Vector3(0, 0.225, 0)).block(Vector3(0.196, 0.015, 0.416), 0.002, 0.012)
	for z: float in CYL:
		iron.to(Vector3(0.09, 0.12, z), Vector3(0, 0, -90)).lathe([Vector2(0, 0), Vector2(0.024, 0), Vector2(0.024, 0.004), Vector2(0.021, 0.007), Vector2(0.017, 0.007), Vector2(0.015, 0.003), Vector2(0, 0.003)], 24)
		iron.to(Vector3(-0.088, 0.03, z + 0.03)).block(Vector3(0.014, 0.18, 0.012), 0.003, 0.004)
	var pan := MechShapes.new().to(Vector3(0, -0.085, 0)).block(Vector3(0.15, 0.10, 0.36), 0.008, 0.03)
	pan.to(Vector3(0, 0.008, 0)).block(Vector3(0.186, 0.012, 0.406), 0.002, 0.014)
	var bores := MechShapes.new()
	var crowns := MechShapes.new()
	for z: float in CYL:
		bores.to(Vector3(0, 0.2395, z)).lathe([Vector2(0, 0), Vector2(0.0385, 0), Vector2(0.0385, 0.0011), Vector2(0, 0.0011)], 32)
		crowns.to(Vector3(0, 0.2400, z)).lathe([Vector2(0.036, 0), Vector2(0.036, 0.0012), Vector2(0.022, 0.0015), Vector2(0, 0.0009)], 32)
	var pulley := MechShapes.new().to(Vector3(0, 0.075, -0.205), Vector3(-90, 0, 0)).lathe([Vector2(0, 0), Vector2(0.058, 0), Vector2(0.06, 0.002), Vector2(0.06, 0.006), Vector2(0.05, 0.012), Vector2(0.06, 0.018), Vector2(0.06, 0.022), Vector2(0.056, 0.024), Vector2(0.03, 0.024), Vector2(0.028, 0.016), Vector2(0, 0.016)], 36)
	_part(e, "block", o, [["cast_iron", iron], ["steel_bare", pan], ["dark", bores], ["alloy_cast", crowns], ["steel_bare", pulley]], "static_")
	# Gasket and head
	var hg := MechShapes.new().to(o).block(Vector3(0.19, 0.0014, 0.41), 0.0004, 0.012)
	_part(e, "head_gasket", Vector3(0, 0.2412, 0), [["gasket", hg]])
	var head := MechShapes.new().to(o).block(Vector3(0.18, 0.085, 0.40), 0.003, 0.008)
	head.to(Vector3(0, 0.084, 0)).block(Vector3(0.186, 0.012, 0.404), 0.002, 0.012)
	var ports := MechShapes.new()
	for z: float in CYL:
		head.to(Vector3(0.088, 0.045, z), Vector3(0, 0, -90)).block(Vector3(0.05, 0.010, 0.046), 0.002, 0.008)
		ports.to(Vector3(0.0982, 0.045, z), Vector3(0, 0, -90)).lathe([Vector2(0.0145, 0), Vector2(0.0145, 0.0006), Vector2(0, 0.0004)], 24)
		head.to(Vector3(-0.086, 0.05, z), Vector3(0, 0, 90)).lathe([Vector2(0.0, 0), Vector2(0.019, 0), Vector2(0.019, 0.008), Vector2(0.016, 0.011), Vector2(0, 0.011)], 24)
	for i in 4: # studs for the manifold
		ports.to(Vector3(0.095, 0.045, [-0.18, -0.09, 0.09, 0.18][i]), Vector3(0, 0, -90)).thread(0.004, 0.0, 0.028)
	head.to(Vector3(0, 0.05, -0.198), Vector3(-90, 0, 0)).block(Vector3(0.05, 0.008, 0.05), 0.002, 0.01)
	var gear := MechShapes.new().to(Vector3(0, 0.112, -0.17), Vector3(90, 0, 0)).lathe([Vector2(0, 0), Vector2(0.009, 0), Vector2(0.009, 0.34), Vector2(0, 0.34)], 16)
	for i in 8:
		gear.to(Vector3(0, 0.112, -0.155 + i * 0.042), Vector3(90, 0, 0)).lathe([Vector2(0.009, 0), Vector2(0.017, 0.001), Vector2(0.018, 0.003), Vector2(0.018, 0.011), Vector2(0.017, 0.013), Vector2(0.009, 0.014)], 20)
	_part(e, "cylinder_head", Vector3(0, 0.2427, 0), [["alloy_cast", head], ["dark", ports], ["steel_bare", gear]])
	var hb := MechShapes.new().hex_bolt(0.017, 0.09).commit(mat("steel_bare"))
	for i in 8:
		_bolt(e, "head_%d" % (i + 1), Vector3(-0.058 if i % 2 == 0 else 0.058, 0.2427 + 0.096, [-0.175, -0.075, 0.075, 0.175][i / 2]), Vector3.UP, hb)
	# Valve cover and its gasket
	var cork := MechShapes.new()
	for s in [-1.0, 1.0]:
		cork.to(Vector3(s * 0.082, 0, 0)).block(Vector3(0.018, 0.003, 0.40), 0.0008)
		cork.to(Vector3(0, 0, s * 0.191)).block(Vector3(0.150, 0.003, 0.018), 0.0008)
	_part(e, "valve_cover_gasket", Vector3(0, 0.3390, 0), [["cork", cork]])
	var cover := MechShapes.new().to(o).block(Vector3(0.184, 0.008, 0.404), 0.0015, 0.014)
	cover.to(Vector3(0, 0.006, 0)).block(Vector3(0.136, 0.054, 0.372), 0.006, 0.02)
	for i in 5:
		cover.to(Vector3(0, 0.058, -0.02 + i * 0.026)).block(Vector3(0.10, 0.005, 0.008), 0.0018)
	var cap := MechShapes.new().to(Vector3(0, 0.058, -0.13)).lathe([Vector2(0.021, 0), Vector2(0.021, 0.004), Vector2(0.024, 0.006), Vector2(0.024, 0.014), Vector2(0.021, 0.017), Vector2(0, 0.017)], 18, true)
	_part(e, "valve_cover", Vector3(0, 0.3421, 0), [["cover_paint", cover], ["plastic_black", cap]])
	var small := MechShapes.new().hex_bolt(0.010, 0.022).commit(mat("steel_bare"))
	for i in 6:
		_bolt(e, "valve_cover_%d" % (i + 1), Vector3(-0.080 if i % 2 == 0 else 0.080, 0.3501, [-0.165, 0.0, 0.165][i / 2]), Vector3.UP, small)
	# Air box
	var box := MechShapes.new().to(o).block(Vector3(0.17, 0.05, 0.22), 0.004, 0.025)
	box.to(Vector3(0, 0.048, 0)).block(Vector3(0.18, 0.018, 0.23), 0.004, 0.03)
	box.to(Vector3(0, 0.030, 0.11), Vector3(90, 0, 0)).lathe([Vector2(0.024, 0), Vector2(0.024, 0.05), Vector2(0.027, 0.052), Vector2(0.027, 0.06), Vector2(0.021, 0.06), Vector2(0.021, 0.0)], 24)
	_part(e, "air_box", Vector3(0, 0.409, 0.06), [["plastic_black", box]])
	var clip := MechShapes.new().to(Vector3(0, 0.001, 0)).block(Vector3(0.016, 0.003, 0.026), 0.001, 0.003).to(Vector3(0, 0.003, 0.009)).block(Vector3(0.014, 0.004, 0.006), 0.001).commit(mat("steel_bare"))
	_bolt(e, "air_box_clip_1", Vector3(-0.090, 0.455, 0.06), Vector3.LEFT, clip)
	_bolt(e, "air_box_clip_2", Vector3(0.090, 0.455, 0.06), Vector3.RIGHT, clip)
	var wing := MechShapes.new().to(o).lathe([Vector2(0, 0), Vector2(0.008, 0), Vector2(0.006, 0.009), Vector2(0, 0.009)], 16)
	for s in [-1.0, 1.0]:
		wing.to(Vector3(s * 0.011, 0.003, 0)).block(Vector3(0.012, 0.012, 0.003), 0.001)
	_bolt(e, "air_box_nut", Vector3(0, 0.475, 0.06), Vector3.UP, wing.commit(mat("steel_bare")))
	# Spark plugs: the part itself is what turns.
	for i in 4:
		var steel := MechShapes.new().to(Vector3(0, 0, 0), Vector3(0, 0, 90)).lathe([Vector2(0.0092, 0), Vector2(0.0092, 0.010), Vector2(0.0078, 0.0115), Vector2(0.006, 0.0115)], 6, true)
		steel.to(Vector3(0.0, 0, 0), Vector3(0, 0, 90)).thread(0.006, -0.019, 0.0, 0.00125)
		steel.to(Vector3(-0.046, 0, 0), Vector3(0, 0, 90)).lathe([Vector2(0.003, 0), Vector2(0.003, 0.007), Vector2(0, 0.008)], 12)
		var white := MechShapes.new().to(Vector3(-0.0115, 0, 0), Vector3(0, 0, 90)).lathe([Vector2(0.0058, 0), Vector2(0.0058, 0.016), Vector2(0.0048, 0.018), Vector2(0.0052, 0.020), Vector2(0.0046, 0.023), Vector2(0.005, 0.025), Vector2(0.0042, 0.035), Vector2(0, 0.035)], 16)
		_part(e, "spark_plug_%d" % (i + 1), Vector3(-0.097, 0.2927, CYL[i]), [["steel_bare", steel], ["porcelain", white]])
	# Thermostat housing on the front
	var th := MechShapes.new().to(o, Vector3(-90, 0, 0)).prism([Vector2(-0.034, -0.012), Vector2(-0.022, -0.024), Vector2(0.022, -0.024), Vector2(0.034, -0.012), Vector2(0.034, 0.012), Vector2(0.022, 0.024), Vector2(-0.022, 0.024), Vector2(-0.034, 0.012)], 0, 0.009, 0.0015)
	th.to(o, Vector3(-90, 0, 0)).lathe([Vector2(0.021, 0.008), Vector2(0.020, 0.018), Vector2(0.012, 0.03), Vector2(0, 0.032)], 24)
	th.to(o).pipe(MechShapes.curve([Vector3(0, 0, -0.018), Vector3(0, 0.012, -0.034), Vector3(0, 0.03, -0.05), Vector3(0, 0.05, -0.062)]), 0.0125, 18)
	var hose := MechShapes.new().to(o).pipe(MechShapes.curve([Vector3(0, 0.036, -0.0535), Vector3(0, 0.07, -0.075), Vector3(0.02, 0.09, -0.10)]), 0.0165, 18)
	_part(e, "thermostat_housing", Vector3(0, 0.2927, -0.2065), [["alloy_cast", th], ["rubber", hose]])
	var mid := MechShapes.new().hex_bolt(0.012, 0.025).commit(mat("steel_bare"))
	_bolt(e, "thermostat_1", Vector3(-0.026, 0.2927, -0.2155), Vector3.FORWARD, mid)
	_bolt(e, "thermostat_2", Vector3(0.026, 0.2927, -0.2155), Vector3.FORWARD, mid)
	var clamp_screw := MechShapes.new().to(Vector3(0, -0.004, 0)).lathe([Vector2(0.0035, 0), Vector2(0.0035, 0.004), Vector2(0.0048, 0.005), Vector2(0.0048, 0.009), Vector2(0.0042, 0.0098), Vector2(0, 0.0098)], 16)
	clamp_screw.to(Vector3(0, 0.0055, 0)).block(Vector3(0.0085, 0.0009, 0.0012), 0.0002)
	_bolt(e, "thermostat_clamp", Vector3(0.019, 0.346, -0.271), Vector3.RIGHT, clamp_screw.commit(mat("steel_bare")))
	# Exhaust manifold on the right
	var man := MechShapes.new()
	for z: float in CYL:
		man.to(Vector3(0, 0, z), Vector3(0, 0, -90)).block(Vector3(0.046, 0.009, 0.052), 0.0015, 0.01)
		man.to(o).pipe(MechShapes.curve([Vector3(0.004, 0, z), Vector3(0.035, -0.006, z), Vector3(0.058, -0.028, z * 0.86), Vector3(0.064, -0.06, z * 0.6)]), 0.0165, 16)
	man.to(o).pipe(MechShapes.curve([Vector3(0.062, -0.055, -0.115), Vector3(0.066, -0.066, -0.05), Vector3(0.066, -0.068, 0.05), Vector3(0.062, -0.055, 0.115)]), 0.021, 18)
	man.to(o).pipe(MechShapes.curve([Vector3(0.066, -0.06, 0), Vector3(0.07, -0.10, 0), Vector3(0.07, -0.15, 0.01)]), 0.024, 20)
	for i in 4:
		man.to(Vector3(0, 0, [-0.18, -0.09, 0.09, 0.18][i]), Vector3(0, 0, -90)).block(Vector3(0.024, 0.009, 0.05), 0.0015, 0.008)
	_part(e, "exhaust_manifold", Vector3(0.0985, 0.2877, 0), [["iron_rust", man]])
	var nut := MechShapes.new().to(o).lathe([Vector2(0.004, 0), Vector2(0.0085, 0), Vector2(0.0088, 0.0015), Vector2(0.0075, 0.002)], 18).lathe([Vector2(0.0075, 0.0015), Vector2(0.0075, 0.0092), Vector2(0.0064, 0.0106), Vector2(0.0044, 0.0106), Vector2(0.004, 0.0098), Vector2(0.004, 0.0)], 6, true).commit(mat("steel_bare"))
	for i in 4:
		_bolt(e, "exhaust_nut_%d" % (i + 1), Vector3(0.1076, 0.2877, [-0.18, -0.09, 0.09, 0.18][i]), Vector3.RIGHT, nut)
	# Oil filter, low on the left
	var can := MechShapes.new().to(o, Vector3(0, 0, 90)).lathe([Vector2(0, 0), Vector2(0.036, 0), Vector2(0.038, 0.003), Vector2(0.038, 0.066), Vector2(0.034, 0.074), Vector2(0.012, 0.078), Vector2(0, 0.078)], 30)
	_part(e, "oil_filter", Vector3(-0.092, 0.085, -0.12), [["filter_paint", can]])
	return e
