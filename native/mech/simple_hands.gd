class_name SimpleHands
extends RefCounted
## Working on a car with one button, for everybody: click what glows. The screws turn out where you can see it, the part comes off and lies down by
## itself, and the same click puts it back on. There is no wrong direction, no wrong tool and no wrong size, and nothing breaks.
## A click does one part from start to end. Keep the button down and the next one follows.
## WorkMode runs this while gameplay/wrench is "simple". The eyes, the tool in the hand and the pointer are its own.

signal asked(n: Dictionary) ## what two hands cannot do alone: {do: buy_part, buy_tool, reach, fill, pan, done, ...} of the guide's step

const TURNS := 2.5        ## what a screw shows on its way out. More looks like standing still
const RISE := 0.026       ## how far it comes out of its hole before it is off, in meters
const FIRST := 0.95       ## seconds for the first screw of a part
const ALL := 4.0          ## and for all of them together, at most
const CLOSE := Vector2(0.36, 0.72) ## meters from your eyes to what you work on. From further away nobody sees a screw turn
const HANDS: Array[String] = ["loosen", "pull", "blocked", "tighten", "fit", "take", "drop", "again", "reach", "buy_part", "buy_tool", "hoist_out", "hoist_in"]
const ASK: Array[String] = ["buy_part", "buy_tool", "reach", "hoist_out", "hoist_in"] ## a click anywhere will do

var w: WorkMode
var part := ""            ## at work on this one. "": the hands are free
var off := true
var bolt := ""
var holding := false
var n := {}               ## what comes next, by the guide
var aim := {}             ## what a click would do now: {part, off, lit}
var strict := false       ## the lesson: nothing but what glows
var lacks := Callable()   ## (fastener) -> id of a tool to buy for it, or ""
var _stage := ""
var _t := 0.0
var _sec := 1.0
var _from := 0.0
var _count := 0
var _many := 1
var _wait := 0.0
var _next_look := 0.0
var _go_on := 0.0
var _anyway := ""
var _anyway_until := 0
var _sound_in := 0.0
var _arrow: MeshInstance3D
var _told := 0
var _led := ""
var _haste := 1.0         ## the second one of a set goes quicker, you have seen how
var _row := 0
var _aside := Vector2.ZERO ## how far the view goes round for the first screw, when it hides on the far side

func _init(work: WorkMode) -> void:
	w = work

func begin() -> void:
	part = ""
	bolt = ""
	aim = {}
	n = {}
	holding = false
	_next_look = 0.0
	_go_on = 0.0
	_told = 0
	_led = ""
	w.asm.make_easy()
	w.view.shown_turns = TURNS
	w.view.rise = RISE

func stop() -> void:
	part = ""
	bolt = ""
	aim = {}
	holding = false
	_go_on = 0.0
	_show_arrow(false)
	if w.view:
		w.view.shown_turns = AssemblyView.VISIBLE_TURNS
		w.view.rise = 0.0
		w.view.show_ghost("")

func at_work() -> bool:
	return part != ""

# ---------- pointing ----------

## The part that glows, or "".
func lit() -> String:
	return n.get("part", "") if n.get("do", "") in HANDS else ""

## Where it is to be clicked: on the engine, also when the part itself still lies on the blanket.
func place(p := lit()) -> Vector3:
	if p == "" or not w.view.part_nodes.has(p):
		return Vector3.INF
	return w.view.part_center(p) if w.asm.is_on(p) else w.view.seat_center(p)

func look() -> void:
	n = w.advisor.call() if w.advisor.is_valid() else w.what_next()
	var p := lit()
	w.view.show_ghost(p if p != "" and not w.asm.is_on(p) and n.do != "hoist_in" else "", "click")

func point() -> void:
	if part != "":
		return
	var hit := w.view.pick(w.camera, w.cursor)
	var p: String = hit.id
	if hit.kind == "fastener":
		p = w.asm.fasteners[hit.id].part
	aim = _means(p)
	if aim and not aim.lit and strict and lit() != "": # the lesson names nothing else: there is enough to read
		aim = {}
	w.target = {"kind": "part", "id": aim.part} if aim else {"kind": "", "id": ""}
	var i := {}
	if aim:
		i = {"kind": "part", "id": aim.part, "part": aim.part, "name": w.asm.parts[aim.part].name, "can": true, "why": "", "verb": _verb() if aim.lit or _anyway == aim.part else "", "at": place(aim.part)}
	if i.hash() != _told:
		_told = i.hash()
		w.hover_changed.emit(i)

## Only what glows says what a click does. The rest has a name and no more, or two places would ask for it at the same time.
func _verb() -> String:
	if aim.lit:
		match n.do:
			"buy_part": return "Buy a new one"
			"buy_tool": return "Buy the tool for it"
			"reach": return "Raise the car"
			"hoist_out": return "Lift the engine out"
			"hoist_in": return "Lower the engine in"
			"again": return "Tighten it again"
	return "Unscrew it" if aim.off and w.asm.bolts_in(aim.part) else "Take it off" if aim.off else "Tighten it" if w.asm.is_on(aim.part) else "Put it on"

## What somebody means who clicks there. What glows wins, and it does not have to be hit exactly.
func _means(p: String) -> Dictionary:
	var l := lit()
	if l != "" and (p == l or n.do in ASK or _near(l)):
		return {"part": l, "off": n.do in ["loosen", "pull", "blocked"] and w.asm.is_on(l), "lit": true}
	if p == "" or not w.asm.parts.has(p):
		return {}
	if not w.asm.is_on(p):
		return {"part": p, "off": false, "lit": false}
	var way := w.asm.path_to(p)
	return {"part": way[0] if way else p, "off": true, "lit": false}

func _near(p: String) -> bool:
	if w._way or w._blend < 1.0: # still on the way there: nobody hits anything now
		return true
	var at := place(p)
	if not at.is_finite() or w.camera.is_position_behind(at):
		return false
	var mid := w.camera.unproject_position(at)
	var wide := mid.distance_to(w.camera.unproject_position(at + w.camera.global_basis.x * w.view.part_radius(p) * 0.7))
	return mid.distance_to(w.cursor) < clampf(wide, 60.0, 190.0) * w.get_viewport().get_visible_rect().size.y / 1080.0

# ---------- the button ----------

func press() -> void:
	holding = true
	if part != "":
		return
	look()
	point()
	if n.get("do", "") == "fill":
		_fill()
		return
	if lit() == "" and (strict or aim.is_empty()): # nothing is left to do here
		asked.emit({"do": "done"})
		return
	if aim.is_empty():
		w._say("Click the %s. It glows." % w.asm.name_of(lit()) if lit() != "" else "Click what glows.", "info")
		show_it()
		return
	if not aim.lit and not _insists(aim.part):
		return
	if aim.lit and n.do in ASK:
		holding = false
		asked.emit(n)
		return
	start(aim.part, aim.off, aim.lit and n.do == "again")

func release() -> void:
	holding = false
	_go_on = 0.0

## Something else than what glows: once it is a slip of the hand, twice is what you want.
func _insists(p: String) -> bool:
	if not strict and _anyway == p and Time.get_ticks_msec() < _anyway_until:
		_anyway = ""
		return true
	_anyway = p
	_anyway_until = Time.get_ticks_msec() + 6000
	var anyway := " Click again if you want the %s anyway." % w.asm.name_of(p)
	w._say("First the %s. It glows." % w.asm.name_of(lit()) + ("" if strict else anyway) if lit() != "" else "Nothing has to come off here." + anyway, "info")
	show_it()
	return false

## What ran out goes back in, or new comes from the shelf. That may have been the last of it.
func _fill() -> void:
	asked.emit(n)
	look()
	_or_done()

## Nothing glows any more: then the work here is over. What the pan caught costs nothing, so it goes back in without a click.
func _or_done() -> void:
	if n.get("do", "") == "fill":
		if w.asm.has_caught(n.fluid):
			_fill()
	elif lit() == "":
		asked.emit({"do": "done"})

## Turns the view to what glows when it cannot be seen from here.
func show_it() -> void:
	var p := lit()
	if p != "" and not _seen(p):
		w.turning_to.emit(p)
		w.focus_part(p)

## The first look: what glows in the middle, and as much of the rest round it as can be had without something in front of it.
func face(p: String, far: float) -> void:
	if p == "":
		w._dist = far
		return
	var mid := w._focus
	var at := place(p)
	for side: float in [0.0, 0.5, -0.5, 1.0, -1.0]: # from where you stand, or a step to the side
		for to: Vector3 in [mid.lerp(at, 0.5), at]:
			var eye := w._eye(to, w._yaw + side, maxf(w._pitch, 0.55), far)
			if at.distance_to(mid) < far * 2.0 and _open(p, eye) > 0.4:
				w._focus = to
				w._yaw += side
				w._pitch = maxf(w._pitch, 0.55)
				w._dist = far
				return
	w._turn_to(p)

## How much of a part can be seen from there, 0 to 1. Of one that is still off: of the place where it goes.
func _open(p: String, eye: Vector3) -> float:
	var home := w.view.to_place(p)
	var all := w.view.skin(p, 16)
	var n_ := 0
	for s in all:
		n_ += 1 if w.view.shows(eye, home * s) else 0
	return float(n_) / maxf(1.0, all.size())

func _seen(p: String) -> bool:
	if w._way or not w.camera.is_inside_tree():
		return true # on the way already
	var box := w.get_viewport().get_visible_rect()
	box = box.grow_individual(-box.size.x * 0.1, -box.size.y * 0.1, -box.size.x * 0.1, -box.size.y * 0.1)
	var home := w.view.to_place(p)
	var count := 0
	var all := w.view.skin(p, 12)
	for s in all:
		var at := home * s
		if not w.camera.is_position_behind(at) and box.has_point(w.camera.unproject_position(at)) and w.view.shows(w.camera.global_position, at):
			count += 1
	return all.is_empty() or count * 6 >= all.size()

# ---------- one part from start to end ----------

func start(p: String, off_: bool, again := false, haste := 1.0) -> void:
	var asm := w.asm
	if off_:
		if not asm.is_on(p):
			return
		if not asm.reach(p).ok:
			asked.emit({"do": "reach", "part": p})
			return
	elif not asm.is_on(p):
		var c := asm.can_fit(p)
		var guard := 0
		while not c.ok and c.soft and c.parts and guard < 30: # what belongs under it goes in before it
			guard += 1
			p = c.parts[0]
			if asm.is_on(p):
				break
			c = asm.can_fit(p)
		if not asm.is_on(p) and not c.ok and not c.soft:
			w._say(c.why, "warn")
			w._sound("ui_refuse")
			return
	if again:
		asm.make_right(p)
	var bolts := _left(p, off_, again)
	for fid in bolts:
		var buy: String = lacks.call(fid) if lacks.is_valid() else ""
		if buy != "":
			asked.emit({"do": "buy_tool", "part": p, "buy": buy})
			return
	if off_ and asm.holds_wet(p) and not asm.state.pan:
		asked.emit({"do": "pan"})
	part = p
	off = off_
	_haste = haste
	_row = _row + 1 if haste < 1.0 else 0
	bolt = ""
	_count = 0
	_aside = Vector2.ZERO
	_many = maxi(1, asm.ps(p).fasteners.size())
	_t = 0.0
	_wait = 0.0
	asm.ps(p)["job"] = "off" if off else "up"
	w.view.feel = p
	w.view.mark({})
	w.view.show_ghost("")
	w._loose = ""
	_told = 0
	w.hover_changed.emit({})
	_stage = "bolts"
	if not off and not asm.is_on(p):
		_stage = "scrape" if float(asm.ps(p).get("face", 0.0)) > 0.0 and asm.can_scrape(p).ok else "fit"
	w._sound("tool_pick", -4.0)

## The screws that still have to turn.
func _left(p: String, off_: bool, again := false) -> Array:
	if off_:
		return w.asm.bolts_in(p)
	if again:
		for fid: String in w.asm.ps(p).fasteners:
			w.view.drive(fid, 0.5)
	return w.asm.ps(p).fasteners.keys().filter(func(f: String) -> bool: return Assembly.total(w.asm.fs(f)) < 0.995)

func tick(dt: float) -> void:
	if part == "":
		_idle(dt)
		return
	if _wait > 0.0:
		_wait -= dt
		return
	match _stage:
		"bolts": _screw(dt)
		"pull":
			_t += dt / 0.4
			w.view.pull(part, smoothstep(0.0, 1.0, _t))
			if _t >= 1.0:
				_take()
		"show":
			w.view.put_down()
			_done()
		"scrape": _scrape(dt)
		"fit":
			w.asm.make_clean(part)
			var r := w.view.fit(part, true)
			if not r.ok:
				w._say(r.why, "warn")
				_give_up()
				return
			_stage = "land"
		"land":
			if not w.view.flying(part):
				_stage = "bolts"

func _idle(dt: float) -> void:
	_next_look -= dt
	if _next_look <= 0.0:
		_next_look = 0.2
		look()
		if lit() != _led and w._way.is_empty() and w._blend >= 1.0: # once for each step. Whoever looks elsewhere after that means to
			_led = lit()
			show_it()
	if _go_on > 0.0 and holding:
		_go_on -= dt
		if _go_on <= 0.0 and lit() != "" and not n.do in ASK:
			start(lit(), n.do in ["loosen", "pull", "blocked"], n.do == "again")

func _screw(dt: float) -> void:
	if bolt == "":
		bolt = _nearest(_left(part, off)) if _count else _in_sight(_left(part, off))
		if bolt == "":
			w.doing = WorkMode.Doing.NOTHING
			w._bolt = ""
			_show_arrow(false)
			if off:
				_stage = "pull"
				_t = 0.0
			else:
				_done()
			return
		_take_tool()
		_from = float(w.asm.fs(bolt).turn)
		_t = 0.0
		_sec = (clampf((ALL - FIRST) / _many, 0.16, 0.6) if _count else FIRST) * _haste * (0.5 if MechTools.tool_data(w.tool).get("hammer", false) else 1.0)
		_sound_in = 0.0
		_show_arrow(true)
		return
	if w._hop > 0.0:
		return
	_t = minf(1.0, _t + dt / _sec)
	var k := lerpf(_from, 0.0 if off else 1.0, smoothstep(0.0, 1.0, _t) if _count == 0 else _t)
	if _t < 1.0 and not off:
		k = minf(k, 0.999)
	_sound_in -= dt
	var t := MechTools.tool_data(w.tool)
	if _sound_in <= 0.0:
		_sound_in = 0.16
		var s: String = t.get("sounds", {}).get("turn", "")
		w._sound(s if s else "bolt_spin", -5.0)
	w._stroke = _swing(t)
	_turn_arrow(k)
	w.view.drive(bolt, k)
	if _t >= 1.0:
		w._sound("bolt_seat" if not off else "bolt_crack", -4.0)
		_count += 1
		bolt = ""

## The ratchet goes forward with the screw and back in a click.
func _swing(t: Dictionary) -> float:
	var room := deg_to_rad(float(t.get("stroke", 90)))
	if t.get("hammer", false):
		return fposmod(w._stroke + 0.6, TAU)
	var k := fposmod(w._clock * 2.4, 1.0)
	return room * ((k / 0.7 - 0.5) if k < 0.7 else (0.5 - (k - 0.7) / 0.3))

## The first screw is the one you watch: one that can be seen from here, or the view goes round to it.
func _in_sight(list: Array) -> String:
	var best := ""
	var least := INF
	for fid: String in list:
		var seat := w.view.seat_of(fid)
		var tip := seat.origin + seat.basis.y.normalized() * 0.004
		for side: float in [0.0, 0.45, -0.45, 0.9, -0.9, 1.5, -1.5]:
			for up: float in [0.0, 0.35, -0.35]:
				var cost := absf(side) + absf(up) * 1.3
				if cost >= least:
					continue
				var eye := w._eye(tip, w._yaw + side, clampf(w._pitch + up, -1.2, 1.35), close())
				if w.view.shows(eye, tip):
					least = cost
					best = fid
					_aside = Vector2(side, up)
	return best if best else _nearest(list)

## How near the eyes come to this part while it comes off or goes on.
func close() -> float:
	return minf(w._dist, clampf(w.view.part_radius(part) * 2.6, CLOSE.x, CLOSE.y))

## Where they look then: mostly at the screw.
func gaze() -> Vector3:
	var mid := w.view.seat_center(part) # not the part itself: it may be on its way from the blanket
	return mid.lerp(w.view.seat_of(bolt).origin, 0.8) if bolt != "" and mid.is_finite() else mid

func _nearest(list: Array) -> String:
	var best := ""
	var near := INF
	var here := w.tool_view.global_position if w.tool_view.visible else w.camera.global_position
	for fid: String in list:
		var d := w.view.seat_of(fid).origin.distance_to(here)
		if d < near:
			near = d
			best = fid
	return best

func _take_tool() -> void:
	w.loosen = off
	var f: Dictionary = w.asm.fasteners[bolt]
	var b := w.best_tool(bolt)
	var right: bool = b.tool != "" and MechTools.tool_data(b.tool).kind == "driver"
	w.tool = b.tool if right else {"slotted": "screwdriver_slotted", "phillips": "screwdriver_phillips", "hand": "hand"}.get(f.get("head", "hex"), "ratchet")
	w.socket = float(f.get("size", 10.0))
	w.doing = WorkMode.Doing.TURNING
	w._put_tool(bolt)

func _take() -> void:
	var r := w.view.take_off(part)
	if not r.ok:
		w._say(r.why, "warn")
		w.view.pull(part, 0.0)
		_give_up()
		return
	_stage = "show"
	_wait = 1.3 if r.events.any(func(e: Dictionary) -> bool: return e.type == "proved") else 0.0 # the bad one is held up to the light

func _scrape(dt: float) -> void:
	if _t == 0.0:
		w.tool_view.hold("gasket_scraper")
		w.target = {"kind": "face", "id": part}
		w.doing = WorkMode.Doing.CLEANING
		w._halt = false
		_from = float(w.asm.ps(part).get("face", 0.0))
	_t += dt / 1.3
	var at := w.cursor
	var box := w.view.face_bounds(part)
	var mid := w.camera.unproject_position(box.get_center())
	var wide := w.camera.unproject_position(box.get_center() + w.camera.global_basis.x * box.size.length() * 0.4).distance_to(mid)
	w._rub(0.0, mid + Vector2(lerpf(-wide, wide, _t) * 0.8, sin(_t * 22.0) * wide * 0.3))
	w.cursor = at
	w.view.scrape(part, _from * dt / 1.2)
	_sound_in -= dt
	if _sound_in <= 0.0:
		_sound_in = 0.22
		w._sound("gasket_scrape", -5.0)
	if _t >= 1.0:
		w.asm.make_clean(part)
		w.view.show_face(part)
		w.doing = WorkMode.Doing.NOTHING
		w.tool_view.visible = false
		_stage = "fit"

func _give_up() -> void:
	w.asm.ps(part).erase("job")
	part = ""
	bolt = ""
	holding = false
	w.doing = WorkMode.Doing.NOTHING
	w._bolt = ""
	_show_arrow(false)

func _done() -> void:
	var p := part
	var was_off := off
	var bare: bool = w.asm.ps(p).fasteners.is_empty()
	if not was_off:
		w._sound("tool_put", -4.0)
	var hold := holding
	_give_up()
	holding = hold
	look()
	var next := lit()
	if next == "":
		if not was_off:
			_or_done()
		return
	# What has no screws of its own comes along with the part before it, and goes in together with the one after it.
	if was_off and n.do == "pull" and w.asm.ps(next).fasteners.is_empty() or not was_off and bare and n.do == "take":
		start(next, was_off)
		_wait = 0.15
		return
	# One click does a whole set: the other spark plugs, the other pistons.
	var out_: bool = n.do in ["loosen", "pull", "blocked"]
	if not n.do in ASK and n.do != "again" and kind_of(next) != "" and kind_of(next) == kind_of(p) and (next != p or was_off and not out_) and _row < 60:
		start(next, out_, false, 0.5)
		show_it()
		return
	_go_on = 0.45 if holding else 0.0
	show_it()

## "spark_plug" of spark_plug_3. "" for a part there is only one of.
static func kind_of(id: String) -> String:
	var end := id.get_slice("_", id.get_slice_count("_") - 1)
	return id.trim_suffix("_" + end) if end.is_valid_int() and not id.begins_with("engine_mount") else ""

# ---------- the arrow round the screw ----------

func _show_arrow(on: bool) -> void:
	if not on or bolt == "":
		if is_instance_valid(_arrow):
			_arrow.visible = false
		return
	if not is_instance_valid(_arrow):
		_arrow = MeshInstance3D.new()
		_arrow.mesh = _arrow_mesh()
		_arrow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = AssemblyView.COLORS.goal
		m.no_depth_test = true
		m.render_priority = 20
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		_arrow.material_override = m
		w.add_child(_arrow)
	_arrow.visible = true
	_turn_arrow(_from)

## It lies round the head, turns with it, and shows the way: to the left and out, to the right and in.
func _turn_arrow(k: float) -> void:
	if not is_instance_valid(_arrow) or bolt == "":
		return
	var f: Dictionary = w.asm.fasteners[bolt]
	var seat := w.view.seat_of(bolt)
	var wide := clampf(float(f.get("size", 10)) * 0.0024, 0.024, 0.04) if w.view.bolt_nodes.has(bolt) else clampf(w.view.part_radius(f.part) * 0.8, 0.026, 0.07)
	var b := seat.basis.orthonormalized() * Basis(Vector3.UP, (1.0 - k) * TURNS * TAU)
	_arrow.global_transform = Transform3D(b.scaled_local(Vector3(wide, wide, wide if off else -wide)), seat.origin)

## An open ring of radius 1 with a head, flat, going round to the left as seen from above.
static func _arrow_mesh() -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var at := func(a: float, r: float) -> Vector3: return Vector3(cos(a), 0.0, -sin(a)) * r
	var end := deg_to_rad(250.0)
	for i in 30:
		var a := end * i / 30.0
		var b := end * (i + 1) / 30.0
		for v: Vector3 in [at.call(a, 0.86), at.call(a, 1.14), at.call(b, 1.14), at.call(a, 0.86), at.call(b, 1.14), at.call(b, 0.86)]:
			s.add_vertex(v)
	for v: Vector3 in [at.call(end, 0.6), at.call(end, 1.4), at.call(end + 0.62, 1.0)]:
		s.add_vertex(v)
	return s.commit()
