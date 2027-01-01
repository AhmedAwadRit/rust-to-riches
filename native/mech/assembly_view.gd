class_name AssemblyView
extends Node3D
## Shows an Assembly: a model whose parts come off and whose bolts really turn.
## `bind()` takes any model with nodes part_<id> and bolt_<id>. Everything you do to it goes through here, so what you see and what the rules know stay the same.
##
## A clip, clamp, plug or filter without a node of its own is part of its part: then the whole part turns.

signal hover_changed(info: Dictionary)
signal message(text: String, kind: String) ## kind: info, good, warn, bad
signal events(list: Array) ## see assembly.gd
signal part_moved(part: String, where: String) ## where: engine, hand, bench, crate

const LAYER := 1 << 5 ## "parts"
## One language everywhere: info (white) can be looked at, ready (green) can be done now, wait (amber) wants something else first,
## stop (red) is broken or blocked, goal (blue) is what the guide wants you to do. The words beside it say the same.
const COLORS := {"ready": Color("58c47c"), "info": Color("e6e9ec"), "wait": Color("eab03a"), "stop": Color("e0574f"), "good": Color("73ae89"), "goal": Color("4fa3f2"), "click": Color("3f9dff")}
const VISIBLE_TURNS := 9.0 ## a bolt never shows more turns than this on its way out, or it only flickers

var shown_turns := VISIBLE_TURNS
var rise := 0.0 ## a fastener comes at least this far out of its hole before it is off. 0: as far as its thread is long

var asm: Assembly
var model: Node3D
var hand: Node3D ## where a held part goes. The work camera sets it.
var tray: Node3D ## where loose bolts are laid out. Without one they vanish from the hand.
var held := "" ## the part in your hand
var tint_wear := true
var hovered := {} ## the last hover info
var part_nodes := {}
var bolt_nodes := {}

var _home := {} ## part: transform where it is mounted, seen from its parent
var _slide := {} ## part: way out, seen from its parent
var _bolt_home := {}
var _bolt_top := {} ## fastener: height of its head over its seat
var _own := {} ## part: its MeshInstance3Ds
var _box := {} ## part: AABB in its own space
var _stubs := {}
var _benches: Array[Dictionary] = []
var _spots := {} ## part: {bench, rect}
var _flights := {} ## node: Tween
var _overlays := {}
var _lit := {}
var _clean := {} ## MeshInstance3D: its materials as they came
var _rusty := {}
var _ghost: Node3D
var _marks: Node3D
var drawn_on := {} ## part: render layers, where it is not 1. Lamps can leave a layer out of their shadows
var feel := ""  ## the part you are working on, see pick()
var _skins := {} ## [mesh, how many]: points on it, see skin()
var _felt := {} ## "bolt:id" or a part: [[its mesh, the glow that follows it]]
var _veil := {} ## parts behind closed metal
var _inside := {} ## part: the covers that hide it
var _gone := {}
var zone := "" ## which part of a whole car you are at
var _lids: Array = []
var hull := AABB()        ## the whole car round it, in its own space. Empty for an engine on its own
var _set_apart := {} ## nodes that are not part of whatever they hang under
var _flex := {} ## fastener: degrees it gives while you lean on it
var _up := {} ## part: the node it hangs on when it is fitted
var _faces := {} ## gasket: what is left of the old one, stuck where it was
var engine_root: Node3D ## the engine on its stand, or null while it is in the car
var _engine: Node3D ## the engine's own model inside a whole car. Null when the model is nothing but an engine
var turner := Callable() ## (degrees) turns that stand

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

# ---------- binding ----------

## Opens the model named in the data, or null when there is none yet.
static func load_model(data: Dictionary) -> Node3D:
	var path: String = data.get("model", "")
	return load(path).instantiate() if path != "" and ResourceLoader.exists(path) else null

## `lids` are nodes that swing on their own (hood, doors): what hangs on them blocks your view where they are now, not where they were.
func bind(m: Node3D, a: Assembly, lids: Array = []) -> void:
	asm = a
	model = m
	_lids = lids
	if model.get_parent() == null:
		add_child(model)
	var found := {}
	_collect(model, found)
	for id in asm.part_ids:
		var n: Node3D = found.get("part_" + id)
		if n == null:
			push_warning("%s has no node part_%s" % [asm.data.get("id", "model"), id])
			continue
		part_nodes[id] = n
	for fid: String in asm.fasteners:
		if found.has("bolt_" + fid):
			bolt_nodes[fid] = found["bolt_" + fid]
	_engine = _find_engine()
	for id: String in ["gearbox_cover", "gearbox"]: # the car brings its own tail for the gearbox, down to its propeller shaft. It comes off and goes out with it
		if found.has("gearbox_tail") and part_nodes.has(id):
			found.gearbox_tail.reparent(part_nodes[id])
			break
	# What rides on the head hangs under the head, whatever the file says. Bolts stay behind when their part slides away; clips do not.
	for id: String in part_nodes:
		var host: String = asm.parts[id].get("rides_on", "")
		var up: Node3D = part_nodes.get(host) if part_nodes.has(host) else _stays_on(part_nodes[id])
		if part_nodes[id].get_parent() != up:
			part_nodes[id].reparent(up)
	for fid: String in bolt_nodes:
		var f: Dictionary = asm.fasteners[fid]
		var p: Node3D = part_nodes.get(f.part)
		if p:
			var up: Node = p if f.type in ["clip", "clamp", "connector"] else p.get_parent()
			if bolt_nodes[fid].get_parent() != up:
				bolt_nodes[fid].reparent(up)
		_bolt_home[fid] = bolt_nodes[fid].transform
		_bolt_top[fid] = maxf(_bounds(bolt_nodes[fid]).end.y, 0.002)
	for id: String in part_nodes:
		var n: Node3D = part_nodes[id]
		_home[id] = n.transform
		_up[id] = n.get_parent()
		_slide[id] = ((n.get_parent() as Node3D).global_basis.inverse() * way_out(id)).normalized()
		_own[id] = _meshes(n)
		_box[id] = _bounds(n)
		for i: MeshInstance3D in _own[id]:
			_clean[i] = range(i.mesh.get_surface_count()).map(func(k: int) -> Material: return i.get_active_material(k))
		_solid(n, _own[id], found.get("col_" + id), id)
	_solid(model, _meshes(model), null, "")
	for l: Node3D in _lids:
		_solid(l, _meshes(l), null, "")
	for id in asm.part_ids:
		_need_order(id)
	for fid: String in bolt_nodes:
		for i in _meshes(bolt_nodes[fid]):
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # nobody misses it, and there are hundreds
	MechMarks.prepare()
	refresh()
	if not part_moved.is_connected(_moved_part):
		part_moved.connect(_moved_part)
	_dig()

func _find_engine() -> Node3D:
	if not asm.parts.values().any(func(p: Dictionary) -> bool: return p.get("of", "") == "car"):
		return null
	for id: String in part_nodes:
		if asm.parts[id].get("of", "") != "car":
			var n: Node = part_nodes[id]
			while n and n.get_parent() != model:
				n = n.get_parent()
			return n as Node3D
	return null

## The axes the data of a part is written in: the engine's own for a part of the engine, however it lies in the car or hangs on the stand; the car's for the rest.
func axes(part: String) -> Basis:
	var of_car: bool = asm.parts.get(part, {}).get("of", "") == "car"
	return (_engine.global_basis if _engine and not of_car else global_basis).orthonormalized()

## Which way a part comes off, in the world.
func way_out(part: String) -> Vector3:
	var s: Array = asm.parts.get(part, {}).get("slide", [0, 1, 0])
	return (axes(part) * Vector3(s[0], s[1], s[2])).normalized()

## What a part hangs on when its data names nothing: where the model has it (a wheel on the knuckle that steers and springs), but never under another part.
func _stays_on(n: Node3D) -> Node3D:
	var out: Node3D = n.get_parent()
	var up: Node = out
	while up and up != model:
		if part_nodes.values().has(up):
			out = up.get_parent()
		up = up.get_parent()
	return out

## Puts everything where the assembly says it is, at once. For loading a save.
func refresh() -> void:
	for id: String in part_nodes:
		wear(id)
		var n: Node3D = part_nodes[id]
		if asm.is_on(id):
			_spots.erase(id)
			n.transform = _home[id]
			n.visible = true
		elif held != id and not _spots.has(id):
			_put_down(id, false)
	for fid: String in asm.fasteners:
		place_bolt(fid)
	for id: String in part_nodes:
		show_face(id)

func _moved_part(_id: String, _to: String) -> void:
	_dig()

# ---------- what is drawn at all ----------

## Not drawn: these parts while `hide` is on (the hood is shut), and parts deep inside while all their covers are on.
## They are only left out of the picture; they are still there to be touched.
func veil(hide: bool, ids: Dictionary) -> void:
	_veil = ids if hide else {}
	_dig()

func _dig() -> void:
	for id: String in part_nodes:
		if not _inside.has(id):
			_inside[id] = asm.data.get("buried", {}).get(id, [])
		var covers: Array = _inside[id]
		var gone := (_veil.has(id) and asm.is_on(id)) or (asm.is_on(id) and not covers.is_empty() and covers.all(func(c: String) -> bool: return not asm.parts.has(c) or asm.is_on(c)))
		if _gone.get(id, false) == gone and _gone.has(id):
			continue
		_gone[id] = gone
		for m: MeshInstance3D in _own.get(id, []):
			m.layers = 0 if gone else drawn_on.get(id, 1)
		for fid: String in asm.ps(id).fasteners:
			if bolt_nodes.has(fid):
				for m in _meshes(bolt_nodes[fid]):
					m.layers = 0 if gone else drawn_on.get(id, 1)

func _collect(n: Node, out: Dictionary) -> void:
	if n is Node3D:
		out[String(n.name)] = n
	for c in n.get_children():
		_collect(c, out)

## The meshes of a part, without those of the parts and bolts that hang under it.
func _meshes(n: Node) -> Array[MeshInstance3D]:
	if _set_apart.size() != part_nodes.size() + bolt_nodes.size() + _lids.size():
		_set_apart.clear()
		for x: Node in part_nodes.values() + bolt_nodes.values() + _lids:
			_set_apart[x] = true
	var out: Array[MeshInstance3D] = []
	if n is MeshInstance3D and n.mesh and n.visibility_range_begin <= 0.0: # not the closed shell that stands in for the car across the road
		out.append(n)
	for c in n.get_children():
		if not (_set_apart.has(c) or String(c.name).begins_with("col_")):
			out.append_array(_meshes(c))
	return out

func _bounds(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	var inv := n.global_transform.affine_inverse()
	for i in _meshes(n):
		var b := inv * i.global_transform * i.get_aabb()
		out = b if first else out.merge(b)
		first = false
	return out

func _solid(n: Node3D, meshes: Array[MeshInstance3D], simple: Node, id: String) -> void:
	var b := StaticBody3D.new()
	b.name = "hit"
	b.collision_layer = LAYER
	b.collision_mask = 0
	b.set_meta("part", id)
	n.add_child(b)
	var from: Array[MeshInstance3D] = meshes
	if simple is MeshInstance3D:
		from = [simple]
		simple.visible = false
	for i in from:
		var c := CollisionShape3D.new()
		c.shape = Shapes.full_hull(i.mesh) if simple is MeshInstance3D else Shapes.exact(i.mesh)
		b.add_child(c)
		c.global_transform = i.global_transform

## A head with no order in its data gets one from where its bolts are: from the middle out, crossing over.
func _need_order(id: String) -> void:
	var list: Array = asm.parts[id].get("fasteners", [])
	if asm.ordered(id) or list.size() < 8 or not list.all(func(f: Dictionary) -> bool: return Assembly.torque_of(f) >= 40.0 and bolt_nodes.has(f.id)):
		return
	var mid := Vector3.ZERO
	for f: Dictionary in list:
		mid += bolt_nodes[f.id].position / list.size()
	var ids := list.map(func(f: Dictionary) -> String: return f.id)
	ids.sort_custom(func(a: String, b: String) -> bool: return bolt_nodes[a].position.distance_to(mid) + (0.001 if a > b else 0.0) < bolt_nodes[b].position.distance_to(mid) + (0.001 if b > a else 0.0))
	asm.set_order(id, ids)

# ---------- benches and trays ----------

## A flat place to lay parts. The node's origin is the middle of its top, +Y up. Fill the best one first.
func add_bench(node: Node3D, size: Vector2) -> void:
	_benches.append({"node": node, "size": size})

func on_bench() -> Array[String]:
	var out: Array[String] = []
	for id: String in part_nodes:
		if not asm.is_on(id) and id != held and asm.host_off(id) == "":
			out.append(id)
	return out

func _find_spot(id: String) -> Dictionary:
	var box: AABB = _full_box(id)
	var need := Vector2(box.size.x, box.size.z) + Vector2(0.03, 0.03)
	for bench in _benches:
		var turned: Array = [false, true]
		for turn: bool in turned:
			var s := Vector2(need.y, need.x) if turn else need
			var y: float = -bench.size.y / 2.0
			while y + s.y <= bench.size.y / 2.0 + 0.001:
				var x: float = -bench.size.x / 2.0
				while x + s.x <= bench.size.x / 2.0 + 0.001:
					var r := Rect2(x, y, s.x, s.y)
					var hit: Variant = null
					for o: String in _spots:
						if _spots[o].bench == bench.node and _spots[o].rect.intersects(r):
							hit = _spots[o].rect
							break
					if hit == null:
						return {"bench": bench.node, "rect": r, "turn": turn}
					x = (hit as Rect2).end.x + 0.001
				y += 0.02
	return {}

## A part with what still rides on it.
func _full_box(id: String) -> AABB:
	var out: AABB = _box[id]
	for r in asm.riders(id):
		if part_nodes.has(r):
			out = out.merge((_home[r] as Transform3D) * (_box[r] as AABB))
	return out

func _put_down(id: String, fly := true) -> void:
	var n: Node3D = part_nodes[id]
	var spot := _find_spot(id)
	if spot.is_empty():
		n.visible = false # into the crate under the bench
		_spots.erase(id)
		part_moved.emit(id, "crate")
		return
	_spots[id] = spot
	n.visible = true
	var box := _full_box(id)
	var b := Basis(Vector3.UP, PI / 2.0) if spot.turn else Basis.IDENTITY
	var c: Vector2 = spot.rect.get_center()
	var goal := Transform3D(b, Vector3(c.x, 0.001 - box.position.y, c.y) - b * Vector3(box.get_center().x, 0, box.get_center().z))
	if fly:
		_fly(n, spot.bench, goal, 0.45, 0.12, func() -> void:
			var kg := float(asm.parts[id].get("kg", 1.0))
			_sound("part_down_heavy" if kg > 15.0 else "part_down_medium" if kg > 3.0 else "part_down", n.global_position)
			part_moved.emit(id, "bench"))
	else:
		if n.get_parent() != spot.bench:
			n.reparent(spot.bench)
		n.transform = goal

# ---------- flying things ----------

func _fly(n: Node3D, to: Node3D, goal: Transform3D, time: float, arc := 0.0, done := Callable()) -> void:
	_land(n)
	if n.get_parent() != to:
		n.reparent(to)
	var from := n.global_transform
	var t := create_tween()
	_flights[n] = t
	t.tween_method(func(k: float) -> void:
		var there := to.global_transform * goal
		var x := from.interpolate_with(there, k)
		x.origin += Vector3.UP * arc * sin(k * PI)
		n.global_transform = x, 0.0, 1.0, time).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	t.tween_callback(func() -> void:
		n.transform = goal
		_flights.erase(n)
		if done.is_valid():
			done.call())

func _land(n: Node3D) -> void:
	if _flights.has(n):
		_flights[n].kill()
		_flights.erase(n)

func busy() -> bool:
	return not _flights.is_empty()

# ---------- bolts ----------

## Turns and lifts a fastener to where it is on its thread.
func place_bolt(fid: String) -> void:
	var f: Dictionary = asm.fasteners[fid]
	var s := asm.fs(fid)
	var n: Node3D = bolt_nodes.get(fid)
	if n == null:
		_turn_part(fid)
		return
	if _flights.has(n):
		return
	_rust(fid, n, float(s.rust))
	var on := asm.is_on(f.part)
	if s.state == "snapped":
		n.visible = false
		_stub(fid).visible = not on
		return
	if _stubs.has(fid):
		_stubs[fid].visible = false
	var stays: bool = f.type in ["clip", "clamp", "connector"]
	n.visible = stays or (on and s.turn > 0.0 and s.state != "missing")
	if not n.visible:
		return
	var out: float = 1.0 - s.turn
	var x := Transform3D.IDENTITY
	match f.type:
		"clip", "connector":
			x = Transform3D(Basis(Vector3.RIGHT, out * 0.5), Vector3.UP * out * 0.007)
		"clamp":
			x = Transform3D(Basis(Vector3.UP, _angle(f, s, fid)), Vector3.UP * out * 0.002)
		_:
			x = Transform3D(Basis(Vector3.UP, _angle(f, s, fid)), Vector3.UP * out * maxf(rise, float(f.get("thread", 15)) / 1000.0))
	n.transform = (_bolt_home[fid] as Transform3D) * x

func _angle(f: Dictionary, s: Dictionary, fid: String) -> float:
	return (1.0 - float(s.turn)) * minf(Assembly.revs(f), shown_turns) * TAU - deg_to_rad((Assembly.total(s) - 1.0) * Assembly.SEAT_DEG) + deg_to_rad(_flex.get(fid, 0.0))

## A spark plug or an oil filter: the part is its own bolt.
func _turn_part(fid: String) -> void:
	var f: Dictionary = asm.fasteners[fid]
	var n: Node3D = part_nodes.get(f.part)
	if n == null or not asm.is_on(f.part) or _flights.has(n) or not f.type in ["plug", "filter"]:
		return
	var s := asm.fs(fid)
	var axis: Vector3 = (_home[f.part] as Transform3D).basis.inverse() * _slide[f.part]
	n.transform = (_home[f.part] as Transform3D) * Transform3D(Basis(axis.normalized(), _angle(f, s, fid)), axis.normalized() * (1.0 - s.turn) * maxf(rise, float(f.get("thread", 15)) / 1000.0))

func _stub(fid: String) -> Node3D:
	if not _stubs.has(fid):
		var size := maxf(float(asm.fasteners[fid].get("size", 10)), 6.0) / 1000.0
		var m := MechShapes.new().thread(size * 0.3, -0.012, 0.0035).to(Vector3(0, 0.0034, 0)).lathe([Vector2(size * 0.27, 0), Vector2(size * 0.16, 0.0012), Vector2(0, 0.0004)], 9)
		var i := MechShapes.instance(m.commit(MechShapes.material(Color("7a5a48"), 0.7, 0.6)), "stub_" + fid)
		bolt_nodes[fid].get_parent().add_child(i)
		i.transform = _bolt_home[fid]
		_stubs[fid] = i
	return _stubs[fid]

## Which way one corner of its hexagon points, in the world. All bolt heads are modeled with a corner on +X.
func corner_of(fid: String) -> Vector3:
	var n: Node3D = bolt_nodes.get(fid)
	return n.global_basis.x.normalized() if n else Vector3.ZERO

## The top of a fastener's head, +Y out of the hole, in world space: where a tool sits.
func seat_of(fid: String) -> Transform3D:
	var n: Node3D = bolt_nodes.get(fid)
	if n == null:
		var part: String = asm.fasteners[fid].part
		var p: Node3D = part_nodes[part]
		var out: Vector3 = (p.global_basis * ((_home[part] as Transform3D).basis.inverse() * (_slide[part] as Vector3))).normalized()
		var side := out.cross(Vector3.UP if absf(out.y) < 0.9 else Vector3.RIGHT).normalized()
		var far := 0.0
		for i in 8:
			far = maxf(far, (p.global_basis * (_box[part] as AABB).get_endpoint(i)).dot(out))
		if asm.fasteners[fid].type == "plug": # the socket goes over it, down to the hex
			far *= 0.45
		return Transform3D(Basis(side, out, side.cross(out)), p.global_position + out * far)
	if asm.fs(fid).state == "snapped" and _stubs.has(fid):
		n = _stubs[fid]
	var t := n.global_transform.orthonormalized()
	return Transform3D(t.basis, t.origin + t.basis.y * float(_bolt_top[fid]))

## All fastener visuals of a part.
func place_bolts(part: String) -> void:
	for fid: String in asm.ps(part).fasteners:
		place_bolt(fid)

func _bolt_leaves(fid: String) -> void:
	var n: Node3D = bolt_nodes.get(fid)
	if n == null or asm.fasteners[fid].type in ["clip", "clamp", "connector"]:
		return
	n.visible = true
	var goal: Transform3D
	var to: Node3D = tray if tray else model
	if tray:
		goal = _tray_spot(fid)
	else:
		goal = to.global_transform.affine_inverse() * n.global_transform.translated_local(Vector3.UP * 0.05)
	_fly(n, to, goal, 0.32, 0.05, func() -> void:
		n.visible = tray != null
		_sound("bolt_drop_tray", n.global_position))

func _tray_spot(fid: String) -> Transform3D:
	var i := asm.fasteners.keys().find(fid)
	return Transform3D(Basis(Vector3.UP, asm.roll(fid + "lie") * TAU) * Basis(Vector3.RIGHT, PI * 0.5), Vector3((i % 9) * 0.024 - 0.096, 0.008, ((i / 9) % 6) * 0.03 - 0.07))

func _bolts_return(part: String) -> void:
	for fid: String in asm.ps(part).fasteners:
		var n: Node3D = bolt_nodes.get(fid)
		if n == null or asm.fs(fid).state == "snapped" or asm.fasteners[fid].type in ["clip", "clamp", "connector"]:
			place_bolt(fid)
			continue
		_land(n)
		var p := (part_nodes[part] as Node3D).get_parent() as Node3D
		if n.get_parent() != p:
			n.reparent(p)
		place_bolt(fid)
		var goal := n.transform
		n.transform = goal.translated_local(Vector3.UP * 0.05)
		_fly(n, p, goal, 0.2)

# ---------- doing things ----------

## Turns a fastener and shows it. The same arguments and answer as Assembly.turn, plus sounds and signals.
func turn(fid: String, tool: String, degrees: float, opts := {}) -> Dictionary:
	var r := asm.turn(fid, tool, degrees, opts)
	if not r.ok:
		return r
	if r.moved == 0.0 and r.resist > 0.0 and degrees < 0.0:
		_flex[fid] = r.resist * 1.5
	else:
		_flex.erase(fid)
	if "out" in r.marks and asm.fasteners[fid].type in ["bolt", "nut", "screw"]:
		_bolt_leaves(fid)
	else:
		place_bolt(fid)
	if "stub_out" in r.marks:
		_stub(fid).visible = false
	_feel(fid, r)
	if not r.events.is_empty():
		events.emit(r.events)
	return r

## Puts a fastener this far in, 0 out to 1 tight, and shows it. See Assembly.drive.
func drive(fid: String, k: float) -> void:
	var was := float(asm.fs(fid).turn)
	var list := asm.drive(fid, k)
	_flex.erase(fid)
	if k <= 0.0 and was > 0.0 and asm.fasteners[fid].type in ["bolt", "nut", "screw"]:
		_bolt_leaves(fid)
	else:
		place_bolt(fid)
	if list:
		events.emit(list)

## This part or one of its fasteners is still on its way.
func flying(part: String) -> bool:
	return _flights.has(part_nodes.get(part)) or asm.ps(part).fasteners.keys().any(func(f: String) -> bool: return _flights.has(bolt_nodes.get(f)))

func let_go(fid: String) -> void:
	asm.relax(fid)
	if _flex.erase(fid):
		place_bolt(fid)

const FEEL := {"crack": "bolt_crack", "seated": "bolt_seat", "strip": "bolt_round", "slip": "bolt_round", "round": "bolt_round", "snap": "bolt_snap", "creak": "breaker_creak",
	"click": "torque_click", "stub_out": "bolt_spin", "thread_cut": "bolt_spin", "stuck": "breaker_creak"}
const FEEL_CLIP := {"clip": "clip", "connector": "plug_pull"}
const BAD := ["snap", "round", "strip"]
const WARN := ["slip", "stuck", "creak", "spins"]

func _feel(fid: String, r: Dictionary) -> void:
	var p := seat_of(fid).origin
	for m: String in r.marks:
		if FEEL.has(m):
			var f: Dictionary = asm.fasteners[fid]
			_sound(FEEL[m] if not FEEL_CLIP.has(f.type) else FEEL_CLIP[f.type] if m == "seated" else "", p)
		elif m == "out":
			_sound(FEEL_CLIP.get(asm.fasteners[fid].type, ""), p)
	if r.why != "":
		var kind := "info"
		for m: String in r.marks:
			if m in BAD:
				kind = "bad"
			elif m in WARN and kind != "bad":
				kind = "warn"
			elif m in ["stub_out", "thread_cut"]:
				kind = "good"
		message.emit(r.why, kind)

func treat(fid: String, tool: String, amount := 1.0) -> Dictionary:
	var r := asm.treat(fid, tool, amount)
	if r.ok:
		place_bolt(fid)
	return r

## Slides a part along its way out without taking it off yet. 1 is free.
func pull(part: String, amount: float) -> void:
	var n: Node3D = part_nodes.get(part)
	if n and not _flights.has(n):
		n.transform = (_home[part] as Transform3D).translated(_slide[part] * float(asm.parts[part].get("travel", 0.1)) * clampf(amount, 0.0, 1.0))

## Takes a part off and into the hand. The answer is that of Assembly.remove.
func take_off(part: String) -> Dictionary:
	var r := asm.remove(part)
	if not r.ok:
		return r
	var hose: bool = asm.ps(part).fasteners.keys().any(func(f: String) -> bool: return asm.fasteners[f].type == "clamp")
	_sound("hose_pull" if hose else "part_off", part_nodes[part].global_position)
	place_bolts(part)
	to_hand(part)
	show_face(part)
	events.emit(r.events)
	for e: Dictionary in r.events:
		match e.type:
			"proved":
				message.emit(Assembly.texts().faults.get(e.faults[0], {}).get("text", ""), "bad")
			"spill", "drained":
				_sound("oil_drain", part_nodes[part].global_position)
	return r

func to_hand(part: String) -> void:
	if held != "" and held != part:
		put_down()
	held = part
	_spots.erase(part)
	var n: Node3D = part_nodes[part]
	n.visible = true
	if hand:
		var box := _full_box(part)
		_fly(n, hand, Transform3D(Basis.IDENTITY, -box.get_center()), 0.35, 0.03)
	part_moved.emit(part, "hand")

## How far from the eye a part has to be to fit in view.
func hold_distance(part: String) -> float:
	return clampf(_full_box(part).size.length() * 0.95 + 0.16, 0.24, 1.1)

func put_down() -> void:
	if held == "":
		return
	var id := held
	held = ""
	hide_marks()
	show_ghost("")
	_put_down(id)

## The held part, or `part` straight from the bench, goes back where it belongs. `anyway` ignores a warning, not a fact.
func fit(part: String, anyway := false) -> Dictionary:
	var r := asm.fit(part, anyway)
	if not r.ok:
		return r
	if held == part:
		held = ""
	_spots.erase(part)
	hide_marks()
	show_ghost("")
	var n: Node3D = part_nodes[part]
	n.visible = true
	var up: Node3D = _up[part]
	var home: Transform3D = _home[part]
	var travel := float(asm.parts[part].get("travel", 0.1))
	for fid: String in asm.ps(part).fasteners:
		if bolt_nodes.has(fid) and not asm.fasteners[fid].type in ["clip", "clamp", "connector"]:
			bolt_nodes[fid].visible = false
	_fly(n, up, home.translated(_slide[part] * travel), 0.3, 0.0, func() -> void:
		_fly(n, up, home, 0.22, 0.0, func() -> void:
			_sound("part_seat", n.global_position)
			_bolts_return(part)
			part_moved.emit(part, "engine")))
	show_face(part)
	for e: Dictionary in r.events:
		if e.type == "soiled" and e.soil > Assembly.SOIL:
			message.emit("There is dirt under the %s now. It will not seal for long." % asm.name_of(e.part), "warn")
	events.emit(r.events)
	return r

## A new part where the old one was: in the hand or on the bench. The answer is that of Assembly.swap.
func swap(part: String, grade: String) -> Dictionary:
	var riders := asm.riders(part)
	var r := asm.swap(part, grade)
	if r.ok:
		hide_marks()
		wear(part)
		for id in riders:
			_put_down(id)
			place_bolts(id)
		if held != part and not _spots.has(part):
			_put_down(part, false)
	return r

## Brush on a part. True when it got cleaner.
func clean(part: String, amount: float) -> bool:
	var was := float(asm.ps(part).dirt)
	asm.clean(part, amount)
	var now := float(asm.ps(part).dirt)
	if now < 0.03:
		asm.ps(part).dirt = 0.0
	if floorf(was * 24.0) != floorf(now * 24.0) or now < 0.03:
		wear(part)
	return now < was

func scrape(part: String, amount: float) -> Dictionary:
	var r := asm.scrape(part, amount)
	if r.ok:
		show_face(part)
	return r

# ---------- looks ----------

## What an old gasket left on its face. Gone when there is nothing, or when the new one covers it.
func show_face(part: String) -> void:
	var left := float(asm.ps(part).get("face", 0.0))
	if left <= 0.0 or asm.is_on(part):
		if _faces.has(part):
			_faces[part].queue_free()
			_faces.erase(part)
		return
	if not _faces.has(part):
		var n := Node3D.new()
		n.name = "face_" + part
		var m := ShaderMaterial.new()
		m.shader = preload("res://mech/remains.gdshader")
		n.set_meta("look", m)
		var b := StaticBody3D.new()
		b.collision_layer = LAYER
		b.collision_mask = 0
		b.set_meta("part", "")
		b.set_meta("face", part)
		n.add_child(b)
		var inv: Transform3D = (part_nodes[part] as Node3D).global_transform.affine_inverse()
		for i: MeshInstance3D in _own[part]:
			var g := MechShapes.instance(i.mesh)
			g.material_override = m
			n.add_child(g)
			g.transform = inv * i.global_transform
			var c := CollisionShape3D.new()
			c.shape = Shapes.exact(i.mesh)
			b.add_child(c)
			c.transform = g.transform
		(_up[part] as Node3D).add_child(n)
		n.transform = _home[part]
		_faces[part] = n
	(_faces[part].get_meta("look") as ShaderMaterial).set_shader_parameter("left", left)

## Where a gasket sits, in world space: middle and size.
func face_bounds(part: String) -> AABB:
	return ((_up[part] as Node3D).global_transform * (_home[part] as Transform3D)) * (_box[part] as AABB)

## The surface under this point of the screen: {kind: "part"|"face"|"", id, at, normal}
func touch(cam: Camera3D, at: Vector2) -> Dictionary:
	var from := cam.project_ray_origin(at)
	var hit := _ray(from, from + cam.project_ray_normal(at) * 6.0)
	if hit.is_empty():
		return {"kind": "", "id": ""}
	var face: String = hit.collider.get_meta("face", "")
	return {"kind": "face" if face else "part" if hit.collider.get_meta("part", "") else "", "id": face if face else hit.collider.get_meta("part", ""), "at": hit.position, "normal": hit.normal}

## Dirt and age on a part. A new one is clean. A shader with a `wear` uniform gets the numbers instead.
func wear(part: String) -> void:
	if not tint_wear:
		return
	var s := asm.ps(part)
	var dirt := float(s.dirt)
	var age := 1.0 - float(s.cond)
	for i: MeshInstance3D in _own.get(part, []):
		for k: int in _clean[i].size():
			var m: Material = _clean[i][k]
			if m is BaseMaterial3D:
				if dirt < 0.05 and age < 0.05:
					i.set_surface_override_material(k, m)
					continue
				var d := m.duplicate() as BaseMaterial3D
				var c := d.albedo_color
				var grime := Color(0.16, 0.13, 0.10).lerp(c, 0.25)
				d.albedo_color = c.lerp(grime, clampf(dirt * 0.55 + age * 0.12, 0.0, 0.7))
				d.roughness = clampf(d.roughness + dirt * 0.3 + age * 0.1, 0.0, 1.0)
				d.metallic *= 1.0 - dirt * 0.45
				i.set_surface_override_material(k, d)
			elif m is ShaderMaterial:
				i.set_instance_shader_parameter("dirt", dirt)
				i.set_instance_shader_parameter("wear", age)

func _rust(fid: String, n: Node3D, rust: float) -> void:
	var step := roundi(rust * 6.0)
	if _rusty.get(fid, 0) == step:
		return
	_rusty[fid] = step
	for i in _meshes(n):
		for k in i.mesh.get_surface_count():
			var m := i.mesh.surface_get_material(k)
			if m is BaseMaterial3D:
				var key := "%d/%d" % [m.get_instance_id(), step]
				if not _overlays.has(key):
					var d := m.duplicate() as BaseMaterial3D
					var x := step / 6.0
					d.albedo_color = d.albedo_color.lerp(Color("7a4021"), minf(1.0, x * 1.5))
					d.roughness = lerpf(d.roughness, 0.95, minf(1.0, x * 1.7))
					d.metallic = lerpf(d.metallic, 0.1, minf(1.0, x * 1.4))
					_overlays[key] = d
				i.set_surface_override_material(k, _overlays[key] if step > 0 else null)

func _overlay(kind: String) -> ShaderMaterial:
	if not _overlays.has(kind):
		var m := ShaderMaterial.new()
		m.shader = preload("res://mech/glow.gdshader") if kind.ends_with("click") else preload("res://mech/highlight.gdshader")
		m.set_shader_parameter("tint", COLORS[kind.trim_prefix("small_")])
		if kind.begins_with("small_"): # a bolt is a few pixels wide: it has to answer louder
			m.set_shader_parameter("fill", 0.35)
			m.set_shader_parameter("strength", 1.2)
		var s := get_node_or_null("/root/Settings")
		if s and s.call("get_value", "gameplay", "reduced_motion", false):
			m.set_shader_parameter("pulse", 0.0)
		if kind == "click":
			m.next_pass = _through()
		_overlays[kind] = m
	return _overlays[kind]

## The same glow, faint, where something stands in front of it.
func _through() -> ShaderMaterial:
	if not _overlays.has("through"):
		var m := ShaderMaterial.new()
		m.shader = preload("res://mech/through.gdshader")
		m.set_shader_parameter("tint", COLORS.click)
		m.render_priority = 19
		var s := get_node_or_null("/root/Settings")
		if s and s.call("get_value", "gameplay", "reduced_motion", false):
			m.set_shader_parameter("pulse", 0.0)
		_overlays["through"] = m
	return _overlays["through"]

var _pointed := {}
var _marked := {}

## What stays lit without being pointed at: the next step of the guide. Same keys and kinds as `light`.
func mark(what: Dictionary) -> void:
	if what != _marked:
		_marked = what.duplicate()
		_shine()

func _shine() -> void:
	var all := _marked.duplicate()
	for key: String in _pointed: # the hand on it does not turn the blue one into just any green one
		if all.get(key, "") != "goal" or _pointed[key] != "ready":
			all[key] = _pointed[key]
	light(all)

## Lights up parts and fasteners: {id or "bolt:"+fastener: "ready"|"info"|"stop"|"good"}. Anything else goes dark.
func light(what: Dictionary) -> void:
	if what == _lit:
		return
	for key: String in _lit:
		if not what.has(key):
			_overlay_on(key, null)
	for key: String in what:
		if _lit.get(key, "") != what[key]:
			_overlay_on(key, _overlay(("small_" if key.begins_with("bolt:") else "") + what[key]))
	_lit = what.duplicate()

func _overlay_on(key: String, m: Material) -> void:
	var list: Array
	if key.begins_with("bolt:"):
		var fid := key.substr(5)
		if _stubs.has(fid):
			(_stubs[fid] as MeshInstance3D).material_overlay = m
		if not bolt_nodes.has(fid):
			return
		list = _meshes(bolt_nodes[fid])
	else:
		list = _own.get(key, [])
	for i: MeshInstance3D in list:
		i.material_overlay = m

## A see-through copy where the part belongs. Empty string hides it.
func show_ghost(part: String, kind := "ready") -> void:
	if _ghost and _ghost.get_meta("part") == part and _ghost.get_meta("kind") == kind:
		return
	if _ghost:
		_ghost.queue_free()
		_ghost = null
	if part == "" or not part_nodes.has(part):
		return
	_ghost = Node3D.new()
	_ghost.set_meta("part", part)
	_ghost.set_meta("kind", kind)
	var m := ShaderMaterial.new()
	m.shader = preload("res://mech/ghost.gdshader")
	m.set_shader_parameter("tint", COLORS[kind])
	m.set_shader_parameter("strength", 2.4 if kind == "click" else 1.0)
	if kind == "click":
		m.next_pass = _through()
	var inv: Transform3D = part_nodes[part].global_transform.affine_inverse()
	for i: MeshInstance3D in _own[part]:
		var g := MechShapes.instance(i.mesh)
		g.material_override = m
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_ghost.add_child(g)
		g.transform = inv * i.global_transform
	(_up[part] as Node3D).add_child(_ghost)
	_ghost.transform = _home[part]

func ghost_center() -> Vector3:
	return _ghost.global_transform * (_box[_ghost.get_meta("part")] as AABB).get_center() if _ghost else Vector3.INF

## Draws the damage of a part on it, with a ring round each place. Returns [{text, node, normal}] to look for.
func show_marks(part: String) -> Array[Dictionary]:
	hide_marks()
	var out: Array[Dictionary] = []
	var d := asm.describe(part)
	if d.marks.is_empty():
		return out
	_marks = Node3D.new()
	part_nodes[part].add_child(_marks)
	for i: MeshInstance3D in _own[part]:
		i.layers = i.layers | (1 << 18)
	var size := clampf((_box[part] as AABB).size.length() * 0.14, 0.010, 0.05)
	var taken: Array[Vector3] = []
	for m: Dictionary in d.marks:
		var at := _surface_point(part, int(m.seed), taken, size * 2.4)
		if at.is_empty():
			continue
		taken.append(at.point)
		var y: Vector3 = at.normal
		var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
		var spot := Node3D.new()
		spot.transform = Transform3D(Basis(x, y, x.cross(y)), at.point)
		_marks.add_child(spot)
		var decal := Decal.new()
		var tex := MechMarks.textures(m.kind, int(m.seed))
		decal.texture_albedo = tex.albedo
		decal.texture_orm = tex.orm
		decal.size = Vector3(size * 1.7, size * 0.9, size * 1.7)
		decal.cull_mask = 1 << 18
		decal.upper_fade = 0.1
		decal.lower_fade = 0.1
		decal.normal_fade = 0.2
		decal.modulate.a = 1.0 - 0.7 * float(asm.ps(part).dirt) # brush it, and you see more
		spot.add_child(decal)
		var ring := MeshInstance3D.new()
		var t := TorusMesh.new()
		t.inner_radius = size * 0.94
		t.outer_radius = size
		t.rings = 48
		t.ring_segments = 6
		ring.mesh = t
		var rm := StandardMaterial3D.new()
		rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		rm.albedo_color = COLORS.ready
		ring.material_override = rm
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ring.visible = false
		ring.top_level = true
		spot.add_child(ring)
		out.append({"text": m.text, "fault": m.fault, "node": spot, "ring": ring, "size": size})
	return out

## Keeps the rings around the marks, between the part and the eye, so that no bump cuts them. A mark on the far side has none: turn the part.
func aim_rings(marks: Array[Dictionary], eye: Vector3) -> void:
	for m in marks:
		var n: Node3D = m.node
		var ring: MeshInstance3D = m.ring
		var away := n.global_position - eye
		var d := away.length()
		var y := -away / d
		ring.visible = n.global_basis.y.normalized().dot(y) > 0.12
		if not ring.visible:
			continue
		var near := maxf(d - part_radius(held) * 1.3, d * 0.45) if held != "" else d * 0.8
		var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
		ring.global_transform = Transform3D(Basis(x, y, x.cross(y)).scaled(Vector3.ONE * near / d), eye - y * near)

func hide_marks() -> void:
	if _marks:
		_marks.queue_free()
		_marks = null

## A place on the outside of a part that depends only on `seed_value`: a big, open face is likelier than a small one. Keeps `apart` from the others.
func _surface_point(part: String, seed_value: int, taken: Array[Vector3], apart: float) -> Dictionary:
	var n: Node3D = part_nodes[part]
	var inv := n.global_transform.affine_inverse()
	var tris := PackedVector3Array()
	for i: MeshInstance3D in _own[part]:
		var to := inv * i.global_transform
		for v in i.mesh.get_faces():
			tris.append(to * v)
	if tris.is_empty():
		return {}
	var sum := PackedFloat32Array()
	var total := 0.0
	for t in range(0, tris.size(), 3):
		total += (tris[t + 1] - tris[t]).cross(tris[t + 2] - tris[t]).length()
		sum.append(total)
	var mid := (_box[part] as AABB).get_center()
	var best := {}
	var score := -INF
	for k in 24:
		var i := clampi(sum.bsearch(asm.roll("%d:%d" % [seed_value, k]) * total), 0, sum.size() - 1) * 3
		var normal := -(tris[i + 1] - tris[i]).cross(tris[i + 2] - tris[i]).normalized()
		var p := (tris[i] + tris[i + 1] + tris[i + 2]) / 3.0
		var outward := (p - mid).normalized().dot(normal)
		if taken.any(func(o: Vector3) -> bool: return o.distance_to(p) < apart):
			outward -= 2.0
		if outward > score:
			score = outward
			best = {"point": p, "normal": normal}
		if outward > 0.5:
			break
	return best

# ---------- pointing ----------

## What is under this point of the screen: {kind: "fastener"|"part"|"", id}
## `feel`: a part whose bolts your fingers find even where you cannot see them. A visible one comes first.
func pick(cam: Camera3D, at: Vector2, reach_px := 26.0) -> Dictionary:
	var scale := cam.get_viewport().get_visible_rect().size.y / 1080.0
	var best := ""
	var score := reach_px * scale
	var across := cam.global_basis.x * 0.0007
	for fid: String in asm.fasteners:
		if not can_point(fid):
			continue
		var seat := seat_of(fid)
		if cam.is_position_behind(seat.origin):
			continue
		var mid := cam.unproject_position(seat.origin)
		var wide := cam.unproject_position(seat.origin + across * float(asm.fasteners[fid].get("size", 10))).distance_to(mid)
		var d := maxf(0.0, mid.distance_to(at) - wide)
		if d >= score:
			continue
		if not asm.can_turn(fid).ok: # slow, so only for the few under the mouse
			d += 9.0 * scale
		if d >= score:
			continue
		if not _sees(cam, seat.origin + seat.basis.y * 0.003, asm.fasteners[fid].part if not bolt_nodes.has(fid) else ""):
			if asm.fasteners[fid].part != feel or not asm.can_turn(fid).ok:
				continue
			d += 12.0 * scale
			if d >= score:
				continue
		score = d
		best = fid
	if best != "":
		return {"kind": "fastener", "id": best}
	var hit := touch(cam, at)
	return {"kind": hit.kind, "id": hit.id}

## Is there a fastener here to put a tool on?
func can_point(fid: String) -> bool:
	var s := asm.fs(fid)
	var part: String = asm.fasteners[fid].part
	if not part_nodes.has(part):
		return false
	if not asm.is_on(part):
		return s.state in ["snapped", "stripped"] and bolt_nodes.has(fid)
	return s.turn > 0.0 and not s.state in ["snapped", "missing"]

## What goes between the socket and the handle, in meters, in the order you would try them. The last one is no socket at all but a ring spanner.
const EXTENSIONS := [0.032, 0.002, 0.10, 0.20, 0.32, -1.0]
const ARC := 70.0 ## degrees a handle wants to swing

## Where a handle of this length can swing on a fastener: {ext, lead (middle of the free arc, world), arc (degrees)}. `ext` -1: only a ring spanner
## goes on. The first extension that gives it room, or the one that gives it most. `like` is where you would want the handle.
func room(fid: String, length: float, like: Vector3) -> Dictionary:
	var seat := seat_of(fid)
	var up := seat.basis.y
	var best := {"ext": EXTENSIONS[0], "lead": like, "arc": 0.0}
	var x := (like - up * like.dot(up)).normalized()
	for ext: float in EXTENSIONS:
		var a := seat.origin + up * (ext + 0.026) # the near end of the handle
		var b := a
		var long := length
		if ext < 0.0:
			a = seat.origin + up * 0.007
			b = seat.origin + up * HandTool.CRANK
			long = minf(length, HandTool.SPANNER)
		elif not _ray(seat.origin + up * 0.012, a + up * 0.012).is_empty():
			continue
		var free := []
		for k in 48:
			var d := Basis(up, TAU * k / 48.0) * x
			free.append(_ray(a + (d * 0.012 if ext < 0.0 else Vector3.ZERO), b + d * long).is_empty())
		var got := _widest(free)
		if got.arc > best.arc:
			best = {"ext": ext, "lead": Basis(up, deg_to_rad(got.mid)) * x, "arc": got.arc}
		if best.arc >= ARC:
			break
	return best

## The widest free arc of a circle in 48 steps, or of several wide ones the one nearest to step 0: {arc, mid} in degrees.
static func _widest(free: Array) -> Dictionary:
	if not free.has(false):
		return {"arc": 360.0, "mid": 0.0}
	var out := {"arc": 0.0, "mid": 0.0}
	var best := -INF
	var k := free.find(false)
	var run := 0
	for i in 48:
		k = (k + 1) % 48
		if not free[k]:
			run = 0
			continue
		run += 1
		if free[(k + 1) % 48]:
			continue
		var mid := (k - (run - 1) * 0.5) * 7.5
		var worth := minf(run * 7.5, ARC * 1.3) - absf(wrapf(mid, -180.0, 180.0)) * 0.2
		if run * 7.5 < ARC * 0.6:
			worth -= 100.0
		if worth > best:
			best = worth
			out = {"arc": run * 7.5, "mid": mid}
	return out

func _sees(cam: Camera3D, p: Vector3, own := "") -> bool:
	var from := cam.global_position
	var hit := _ray(from, p)
	return hit.is_empty() or (own != "" and hit.collider.get_meta("part", "") == own) or from.distance_to(hit.position) > from.distance_to(p) - 0.004

## From where a part is now, in your hand or on the blanket, to where it belongs.
func to_place(part: String) -> Transform3D:
	return (_up[part] as Node3D).global_transform * (_home[part] as Transform3D) * (part_nodes[part] as Node3D).global_transform.affine_inverse()

## Bolts of the part you work on that something hides from this eye glow through the metal, and so does the part itself once it is loose. pick() finds them there.
func feel_out(cam: Camera3D, on := true) -> void:
	var want := {}
	if on and feel != "" and part_nodes.has(feel) and asm.is_on(feel):
		var up: bool = asm.ps(feel).get("job", "") == "up"
		for fid: String in asm.ps(feel).fasteners:
			var s := asm.fs(fid)
			if not can_point(fid) or not asm.can_turn(fid).ok or up and Assembly.total(s) >= Assembly.SNUG:
				continue
			var seat := seat_of(fid)
			if not _sees(cam, seat.origin + seat.basis.y * 0.003, "" if bolt_nodes.has(fid) else feel):
				want["bolt:" + fid if bolt_nodes.has(fid) else feel] = true
		if not up and asm.can_remove(feel).ok and not skin(feel, 12).any(func(p: Vector3) -> bool: return shows(cam.global_position, p)):
			want[feel] = true
	for key: String in _felt.keys():
		if not want.has(key):
			for pair: Array in _felt[key]:
				pair[1].queue_free()
			_felt.erase(key)
	for key: String in want:
		if not _felt.has(key):
			_felt[key] = []
			for i: MeshInstance3D in _meshes(bolt_nodes[key.substr(5)]) if key.begins_with("bolt:") else _own.get(key, []):
				var g := MechShapes.instance(i.mesh)
				g.material_override = _felt_material()
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				g.top_level = true
				add_child(g)
				_felt[key].append([i, g])
	follow_felt()

## They turn and come out with the bolt they belong to.
func follow_felt() -> void:
	for key: String in _felt:
		for pair: Array in _felt[key]:
			pair[1].global_transform = pair[0].global_transform

func _felt_material() -> ShaderMaterial:
	if not _overlays.has("felt"):
		var m := ShaderMaterial.new()
		m.shader = preload("res://mech/felt.gdshader")
		m.set_shader_parameter("tint", COLORS.ready)
		m.render_priority = 20
		var s := get_node_or_null("/root/Settings")
		if s and s.call("get_value", "gameplay", "reduced_motion", false):
			m.set_shader_parameter("pulse", 0.0)
		_overlays["felt"] = m
	return _overlays["felt"]

## A few points spread over the surface of a part, in the world.
func skin(part: String, count: int) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var list: Array = _own.get(part, [])
	for m: MeshInstance3D in list:
		var here := maxi(1, count / list.size())
		var key := [m.mesh, here]
		if not _skins.has(key): # taking a mesh apart costs more than all the looking
			var f := m.mesh.get_faces()
			var n := f.size() / 3
			var some := PackedVector3Array()
			for i in mini(here, n):
				var k := (n * i / here) * 3
				some.append((f[k] + f[k + 1] + f[k + 2]) / 3.0)
			_skins[key] = some
		for p: Vector3 in _skins[key]:
			out.append(m.global_transform * p)
	return out

## Is this point in the open for an eye there? Asked both ways, because metal has only one side to a ray.
func shows(eye: Vector3, p: Vector3) -> bool:
	var hit := _ray(eye, p)
	if hit and hit.position.distance_to(p) > 0.005:
		return false
	var back := _ray(p + (eye - p).normalized() * 0.006, eye)
	return back.is_empty() or back.position.distance_to(p) < 0.012

## What the way from one point to another costs the eyes (see ViewRoute): nothing with room for a head, half a meter where only a thread goes through.
func toll(a: Vector3, b: Vector3) -> float:
	if _ray(a, b) or _ray(b, a):
		return ViewRoute.BLOCKED
	var d := (b - a).normalized()
	var u := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized() * 0.07
	var v := d.cross(u)
	return 0.0 if [u, -u, v, -v].all(func(o: Vector3) -> bool: return _ray(a + o * 0.4, b + o).is_empty()) else 0.5

var _query := PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, LAYER) ## one for all: choosing a view asks thousands of times

func _ray(from: Vector3, to: Vector3) -> Dictionary:
	_query.from = from
	_query.to = to
	return get_world_3d().direct_space_state.intersect_ray(_query)

## Everything the interface wants to say about a thing: {kind, id, part, name, size, head, state, trouble, why, can, verb, at, ...}
func info(kind: String, id: String) -> Dictionary:
	if kind == "fastener":
		var f: Dictionary = asm.fasteners[id]
		var c := asm.can_turn(id)
		var s := asm.fs(id)
		var o: int = asm.parts[f.part].get("order", []).find(id) if asm.ordered(f.part) else -1
		return {"kind": kind, "id": id, "part": f.part, "name": asm.fastener_name(id), "size": MechTools.size_text(f), "head": f.get("head", "hex"), "type": f.type, "torque": Assembly.torque_of(f),
			"turn": s.turn, "tight": Assembly.total(s), "rust": s.rust, "state": s.state, "trouble": asm.bolt_trouble(id), "order": o + 1, "can": c.ok, "why": c.why, "verb": "", "at": seat_of(id).origin}
	if kind == "part":
		var p: Dictionary = asm.parts[id]
		var on := asm.is_on(id)
		var c := asm.can_remove(id) if on else {"ok": true, "why": "", "blockers": [], "bolts": []}
		var s := asm.ps(id)
		return {"kind": kind, "id": id, "part": id, "name": p.get("name", id), "about": p.get("about", ""), "size": "%s kg" % MechTools.num(p.get("kg", 0)), "on": on, "can": c.ok, "why": c.why,
			"blockers": c.blockers, "bolts": c.bolts, "verb": "Take off" if on else "Pick up", "state": "on" if on else "hand" if held == id else "bench", "trouble": "",
			"grade": s.grade, "dirt": s.dirt, "at": part_nodes[id].global_transform * (_box[id] as AABB).get_center() if part_nodes.has(id) else Vector3.ZERO}
	if kind == "face":
		var c := asm.can_scrape(id)
		return {"kind": kind, "id": id, "part": id, "name": "Old %s" % asm.name_of(id), "about": "", "size": "%d%% left" % ceili(float(asm.ps(id).get("face", 0.0)) * 100.0), "on": false, "can": c.ok, "why": c.why,
			"verb": "Scrape off", "state": "face", "trouble": "A new one does not seal on top of this.", "at": face_bounds(id).get_center()}
	return {"kind": "", "id": ""}

## Sets what the player points at. Lights it, and what stands in its way.
func hover(kind: String, id: String, extra := {}) -> Dictionary:
	var i := info(kind, id)
	i.merge(extra, true)
	var lit := {}
	if kind == "fastener":
		lit["bolt:" + id] = "stop" if not i.can else "wait" if i.state in ["seized", "rounded", "stripped"] or not i.get("tool_ok", true) or i.get("tool_why", "") != "" else "ready"
	elif kind == "part":
		lit[id] = "ready" if i.can else "wait" if i.get("bolts", []) else "stop"
		if i.get("broken", false):
			lit[id] = "stop"
		for b: String in i.get("blockers", []):
			lit[b] = "wait"
		if i.get("blockers", []).is_empty():
			for b: String in i.get("bolts", []):
				lit["bolt:" + b] = "ready"
	if i.get("plain", false): # you want to see the metal, not a color on it
		lit = {}
	_pointed = lit
	_shine()
	if i.hash() != hovered.hash():
		hovered = i
		hover_changed.emit(i)
	return i

func part_center(part: String) -> Vector3:
	return part_nodes[part].global_transform * (_box[part] as AABB).get_center()

## Where the middle of it sits when it is on, wherever it is now.
func seat_center(part: String) -> Vector3:
	return (_up[part] as Node3D).global_transform * (_home[part] as Transform3D) * (_box[part] as AABB).get_center()

func part_radius(part: String) -> float:
	return (_box[part] as AABB).size.length() * 0.5

## Room taken by everything that is on, in world space.
func whole() -> AABB:
	var out := AABB()
	for id: String in part_nodes:
		if asm.is_on(id) and part_nodes[id].is_inside_tree():
			var b: AABB = part_nodes[id].global_transform * (_box[id] as AABB)
			out = out.merge(b) if out.has_volume() else b
	return out

## Room taken by what you came to work on, in world space: the parts of one `zone` (bay, wheel, under, cabin), or everything.
func bounds() -> AABB:
	var out := AABB()
	var first := true
	if asm.state.engine_out and engine_root and engine_root.is_inside_tree():
		for id: String in part_nodes:
			if asm.is_on(id) and engine_root.is_ancestor_of(part_nodes[id]):
				var b: AABB = part_nodes[id].global_transform * (_box[id] as AABB)
				out = b if first else out.merge(b)
				first = false
		if not first:
			return out
	if zone != "":
		for id: String in part_nodes:
			if asm.parts[id].get("where", "bay") == zone and asm.is_on(id):
				var b: AABB = part_nodes[id].global_transform * (_box[id] as AABB)
				out = b if first else out.merge(b)
				first = false
		if not first:
			return out
	for i in model.find_children("*", "MeshInstance3D", true, false):
		if i.is_visible_in_tree():
			var b: AABB = i.global_transform * i.get_aabb()
			out = b if first else out.merge(b)
			first = false
	return out

func _sound(sound: String, at := Vector3.INF, db := 0.0) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s and sound != "":
		s.call("play", sound, at, db)
