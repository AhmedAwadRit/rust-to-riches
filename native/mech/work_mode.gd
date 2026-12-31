class_name WorkMode
extends Node3D
## Working close up: the camera, the tool in your hand, and what the mouse does to a bolt.
##
##   enter(view, toolbox, from_camera)   leave()
##   Hold `use` on a fastener and turn the mouse round it: real strokes, forward turns, back clicks. Rolling the wheel while you hold does the same.
##   Hold `use` on a loose part to pull it out. `use` on the engine puts the part in your hand back.
##   `alt` drag looks round, `alt` + wheel moves closer, wheel changes the tool, `size_up` and `size_down`, or `sprint` + wheel, change the socket.
##   With the brush or the scraper in your hand, hold `use` and rub: dirt and old gasket come off where the tool goes.
##   With the engine on its stand and nothing in your hands, hold `inspect` and move: the engine turns.
##   `rotate_part` reverses the ratchet. `inspect` looks at the part in your hand. `interact` puts it down. `cancel` goes one step back.
##
## The setting gameplay/wrench is "manual" or "assisted". Assisted: hold, and it runs out by itself with the right tool and socket, if you own them.
## Nothing here draws an interface: it tells, through signals.

signal hover_changed(info: Dictionary)
signal tool_changed(tool: Dictionary) ## the tool's data plus {socket, sockets, left, loosen}
signal message(text: String, kind: String)
signal events(list: Array)
signal turning(info: Dictionary) ## while you work: {id, resist, tight, turn, torque, loosen, done}
signal inspecting(info: Dictionary) ## Assembly.describe() of the part in your hand, or {} when you stop
signal damage_found(mark: Dictionary) ## {text, fault} when you turn it to where you can see it
signal cleaning(info: Dictionary) ## while you rub: {kind: "dirt"|"face", part, name, left 0..1, done}
signal left()

enum Doing { NOTHING, TURNING, PULLING, TREATING, LOOKING, CLEANING }

const CRACK_FEEL := 0.42 ## how much of your hand's movement goes into a stuck bolt
const FIRST_SPIN := 300.0 ## degrees of hand movement to run the first bolt of a part all the way
const LATER_SPIN := 110.0 ## and the ones after it
const MINUTES := 1.0 ## of game time per second here, for oil and heat
const HOP := 0.13 ## seconds to move the tool to the next bolt
const RUB := 3.2 ## how many times across a part it takes to get it clean
const SCRAPE := 4.0 ## and to get an old gasket off, which sits tighter

var view: AssemblyView
var asm: Assembly
var tools: MechTools
var camera := Camera3D.new()
var hand := Node3D.new()
var tool_view := HandTool.new()
var lamp := SpotLight3D.new() ## the work light clipped to your cap. Turn it down if the garage is bright.
var active := false
var doing := Doing.NOTHING
var tool := "ratchet"
var socket := 10.0
var loosen := true
var target := {"kind": "", "id": ""} ## what the pointer is on
var cursor := Vector2.ZERO
var inspect_open := false

var _focus := Vector3.ZERO
var _yaw := 0.5
var _pitch := 0.6
var _dist := 0.9
var _now := {"focus": Vector3.ZERO, "yaw": 0.5, "pitch": 0.6, "dist": 0.9}
var _blend := 1.0
var _from := Transform3D.IDENTITY
var _from_fov := 65.0
var _kick := Vector2.ZERO
var _look := false
var _bolt := "" ## the fastener under the tool
var _lead := Vector3.RIGHT ## zero angle of the handle, square to the bolt
var _ring := false ## a ring spanner, because no socket fits over it
var _arc := 360.0 ## degrees the handle has room for
var _stroke := 0.0 ## where in its sweep the handle is, radians
var _clicked := 0.0
var _hop := 0.0
var _hop_from := Transform3D.IDENTITY
var _lift := 1.0
var _cracked := {} ## part: how many you have broken loose here
var _progress := 0.0
var _clock := 0.0
var _spun := 0.0
var _anyway := ""
var _anyway_until := 0.0
var _said := ""
var _turn_basis := Basis.IDENTITY
var _zoom := 1.0
var _seen_marks: Array[Dictionary] = []
var _mouse_was := Input.MOUSE_MODE_VISIBLE
var _veil := MeshInstance3D.new() ## dims the garage behind a part you inspect
var _rub_at := Vector3.INF ## where the brush touches
var _rub_out := Vector3.UP
var _rub_way := Vector3.RIGHT
var _rub_sound := 0.0
var _last_tool := "" ## goes back into the hand after scraping
var _roll := false ## turning the engine on its stand
var _halt := false ## the click, the snap: nothing moves until you let go

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera.near = 0.015
	camera.far = 200.0
	camera.fov = 46.0
	add_child(camera)
	camera.add_child(hand)
	add_child(tool_view)
	lamp.position = Vector3(0.16, 0.18, 0.05)
	lamp.rotation = Vector3(-0.12, 0.14, 0.0)
	lamp.light_color = Color("ffe2bd")
	lamp.light_energy = 0.55
	lamp.spot_range = 2.6
	lamp.spot_angle = 34.0
	lamp.spot_attenuation = 0.7
	lamp.visible = false
	camera.add_child(lamp)
	var q := QuadMesh.new()
	q.size = Vector2(8, 5)
	_veil.mesh = q
	_veil.material_override = MechShapes.material(Color(0.03, 0.035, 0.04, 0.72))
	_veil.material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_veil.material_override.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_veil.material_override.disable_receive_shadows = true
	_veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_veil.visible = false
	camera.add_child(_veil)

func _ready() -> void: # not in _init, see hands_on.gd
	set_process(false)
	set_process_unhandled_input(false)

# ---------- in and out ----------

func enter(v: AssemblyView, box: MechTools, from: Camera3D = null, part := "") -> void:
	view = v
	asm = v.asm
	tools = box
	view.hand = hand
	view.feel = part
	active = true
	lamp.visible = true
	loosen = true
	if not view.message.is_connected(_say):
		view.message.connect(_say)
		view.events.connect(_pass_on)
	var b := view.bounds()
	_focus = b.get_center() if part == "" else view.part_center(part)
	_dist = clampf(b.size.length() * 0.95, 0.5, 1.7) if part == "" else clampf(view.part_radius(part) * 3.4, 0.35, 1.5)
	if from:
		var d := from.global_position - _focus
		_yaw = atan2(d.x, d.z)
		_pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), 0.15, 1.2)
		_from = from.global_transform
		_from_fov = from.fov
		_blend = 0.0
	_now = {"focus": _focus, "yaw": _yaw, "pitch": _pitch, "dist": _dist}
	camera.make_current()
	cursor = get_viewport().get_visible_rect().size / 2.0
	if not DisplayServer.get_name() == "headless":
		_mouse_was = Controls.mouse
		Controls.mouse = Input.MOUSE_MODE_CONFINED
	set_process(true)
	set_process_unhandled_input(true)
	choose_tool(tool if tools.owns(tool) else "ratchet")
	_place_camera(0.0)

func leave() -> void:
	if not active:
		return
	release()
	if inspect_open:
		inspect(false)
	if view.held != "":
		view.put_down()
	active = false
	view.light({})
	view.show_ghost("")
	tool_view.visible = false
	lamp.visible = false
	target = {"kind": "", "id": ""}
	view.message.disconnect(_say)
	view.events.disconnect(_pass_on)
	set_process(false)
	set_process_unhandled_input(false)
	if not DisplayServer.get_name() == "headless":
		Controls.mouse = _mouse_was
	left.emit()

func manual() -> bool:
	return _setting("gameplay", "wrench", "manual") != "assisted"

func _setting(section: String, key: String, fallback: Variant) -> Variant:
	var s := get_node_or_null("/root/Settings")
	return s.call("get_value", section, key, fallback) if s else fallback

func _say(text: String, kind := "info") -> void:
	if text != "":
		message.emit(text, kind)

func _pass_on(list: Array) -> void:
	events.emit(list)

# ---------- input ----------

func _unhandled_input(e: InputEvent) -> void:
	if not active:
		return
	var used := true
	if e is InputEventMouseMotion:
		drag(e.relative, e.position)
	elif e.is_action_pressed("use"):
		press()
	elif e.is_action_released("use"):
		release()
	elif e.is_action_pressed("alt"):
		_look = true
	elif e.is_action_released("alt"):
		_look = false
	elif e.is_action_pressed("tool_next"):
		scroll(1)
	elif e.is_action_pressed("tool_prev"):
		scroll(-1)
	elif e.is_action_pressed("size_up"):
		next_socket(1)
	elif e.is_action_pressed("size_down"):
		next_socket(-1)
	elif e.is_action_pressed("rotate_part") and not inspect_open:
		reverse()
	elif e.is_action_pressed("inspect"):
		if can_roll():
			_roll = true
		else:
			inspect(not inspect_open)
	elif e.is_action_released("inspect"):
		_roll = false
	elif e.is_action_pressed("interact"):
		put_down()
	elif e.is_action_pressed("cancel") or e is InputEventJoypadButton and e.button_index == JOY_BUTTON_B and e.pressed:
		back()
	else:
		used = false
	if used:
		get_viewport().set_input_as_handled()

func _process(dt: float) -> void:
	if _roll and not Input.is_action_pressed("inspect"):
		_roll = false
	var p := Vector2.ZERO
	if InputMap.has_action("look_left"):
		p = Input.get_vector("look_left", "look_right", "look_up", "look_down")
	if p.length() > 0.05: # the right stick is the mouse of a controller
		var s: float = _setting("controls", "pad_sensitivity", 1.0)
		drag(p * dt * 900.0 * s, cursor if doing == Doing.TURNING or _look or _roll else (cursor + p * dt * 900.0 * s).clamp(Vector2.ZERO, get_viewport().get_visible_rect().size))
	tick(dt)

## The mouse moved by `by` pixels and is now at `to`.
func drag(by: Vector2, to: Vector2) -> void:
	if _roll:
		roll((by.x - by.y) * 0.25)
		return
	if inspect_open and doing == Doing.CLEANING:
		_rub(by.length(), to)
		return
	if inspect_open:
		if doing == Doing.LOOKING or _look or (InputMap.has_action("rotate_part") and Input.is_action_pressed("rotate_part")):
			_turn_basis = Basis(Vector3.UP, by.x * 0.007) * Basis(Vector3.RIGHT, by.y * 0.007) * _turn_basis
		cursor = to
		return
	if _look:
		var up := -1.0 if _setting("controls", "invert_y", false) else 1.0
		_yaw -= by.x * 0.0055
		_pitch = clampf(_pitch + by.y * 0.0055 * up, -1.35, 1.45)
		return
	if doing == Doing.TURNING:
		if manual() and not MechTools.tool_data(tool).get("hammer", false):
			_push(by)
		return
	cursor = to
	if doing == Doing.CLEANING:
		_rub(by.length(), to)

## The engine is on the stand and your hands are empty: `inspect` turns it.
func can_roll() -> bool:
	return asm.state.engine_out and view.turner.is_valid() and view.held == "" and not inspect_open and not (target.kind == "part" and not asm.is_on(target.id))

func roll(degrees: float) -> void:
	if view.turner.is_valid():
		view.turner.call(degrees)

func scroll(steps: int) -> void:
	if inspect_open:
		_zoom = clampf(_zoom - steps * 0.08, 0.55, 1.5)
	elif _look:
		_dist = clampf(_dist * pow(0.88, steps), 0.22, 2.2)
	elif doing == Doing.TURNING:
		if manual():
			_work(deg_to_rad(26.0) * absi(steps))
	elif InputMap.has_action("sprint") and Input.is_action_pressed("sprint"):
		next_socket(steps)
	else:
		next_tool(steps)

## Esc: one step back. Returns true when that was the last step.
func back() -> bool:
	if inspect_open:
		inspect(false)
	elif view.held != "":
		put_down()
	else:
		leave()
		return true
	return false

# ---------- tools ----------

func choose_tool(id: String) -> void:
	if not tools.owns(id):
		_say("You do not own one.", "warn")
		return
	tool = id
	_tell_tool()

func choose_socket(mm: float) -> void:
	socket = mm
	_tell_tool()

func _tell_tool() -> void:
	var t := MechTools.tool_data(tool).duplicate()
	t.merge({"socket": socket if t.get("group", "") == "socket" else 0.0, "sockets": tools.sizes(), "left": tools.uses.get(tool, -1), "loosen": loosen}, true)
	if _ring and _bolt != "":
		t.name = "Ring spanner"
	tool_changed.emit(t)
	if target.kind == "fastener" and doing == Doing.TURNING: # nobody points while a tool turns, so this keeps the words beside the bolt right
		aim(target.kind, target.id, false)

## The ones worth holding here: over a fastener only what does something to it.
func useful_tools() -> Array[String]:
	var out: Array[String] = []
	var bolt: String = target.id if target.kind == "fastener" else ""
	for id in tools.owned:
		var t := MechTools.tool_data(id)
		if not t.kind in ["driver", "treat", "clean"] or (t.has("uses") and tools.uses.get(id, 0) <= 0):
			continue
		if bolt == "" or t.kind == "treat" or t.kind != "clean" and MechTools.accepts(t, asm.fasteners[bolt], asm.fs(bolt), loosen).ok:
			out.append(id)
	return out

func next_tool(step: int) -> void:
	var list := useful_tools()
	if list.is_empty():
		return
	var i := list.find(tool)
	choose_tool(list[posmod(i + step, list.size())] if i >= 0 else list[0 if step > 0 else -1])

func next_socket(step: int) -> void:
	var list := tools.sizes()
	if not list.is_empty():
		var i := list.find(socket)
		choose_socket(list[clampi(i + step, 0, list.size() - 1)] if i >= 0 else list[0])

## Flips the ratchet, or changes your mind.
func reverse() -> void:
	loosen = not loosen
	_sound("ratchet_back")
	_say("Undo." if loosen else "Do up.")
	_tell_tool()
	_point()

func _picks_for_you() -> bool:
	return not manual() or _setting("gameplay", "auto_socket", false)

## The tool a careful person takes: one that moves the bolt before it breaks it. {tool, socket, why}
func best_tool(fid: String) -> Dictionary:
	var f: Dictionary = asm.fasteners[fid]
	var s := asm.fs(fid)
	var order := ["impact_wrench", "ratchet", "screwdriver_slotted", "screwdriver_phillips", "hand", "pliers", "filter_wrench", "breaker_bar", "extractor_set"] if loosen \
		else ["torque_wrench", "ratchet", "screwdriver_slotted", "screwdriver_phillips", "hand", "pliers", "filter_wrench"]
	if s.state in ["snapped", "stripped"]:
		order = ["extractor_set"]
	var why := ""
	for id: String in order:
		var fit := tools.fits(id, f, s, loosen)
		if not fit.ok:
			if tools.owns(id) and why == "":
				why = fit.why
			continue
		if not loosen or s.state in ["snapped", "stripped"]:
			return {"tool": id, "socket": fit.socket, "why": ""}
		var p := asm.predict(fid, id, fit.socket)
		if p.end == "moves":
			return {"tool": id, "socket": fit.socket, "why": ""}
		why = {"snaps": "This one is rusted solid and will snap.", "slips": "Nothing you own holds this without rounding it.", "stuck": "It wants a longer bar."}.get(p.end, why)
	if loosen and s.state != "rounded" and s.rust > 0.3 and why != "":
		var cure := "penetrating_oil" if not s.has("oil") else "torch"
		if tools.owns(cure) and asm.parts[f.part].get("sys", "") != "fuel":
			return {"tool": cure, "socket": 0.0, "why": why + (" Oil it first." if cure == "penetrating_oil" else " Oil alone will not do. Heat it.")}
		return {"tool": "", "socket": 0.0, "why": why + (" Penetrating oil would help." if not s.has("oil") else " It needs heat.")}
	return {"tool": "", "socket": 0.0, "why": why if why != "" else "You have nothing that fits it."}

# ---------- pointing ----------

func _point() -> void:
	if doing != Doing.NOTHING or inspect_open:
		return
	var was := target
	target = view.pick(camera, cursor)
	if target.kind == "fastener" and _brush() == "dirt": # a brush does not care about bolts
		target = {"kind": "part", "id": asm.fasteners[target.id].part}
	aim(target.kind, target.id, was != target)

## Points at something, as if the mouse was on it.
func aim(kind: String, id: String, fresh := true) -> void:
	target = {"kind": kind, "id": id}
	var extra := {}
	if view.held != "":
		var c := asm.can_fit(view.held)
		view.show_ghost(view.held, "ready" if c.ok or c.soft else "stop")
		if _over_ghost() or (kind == "part" and asm.is_on(id)) or kind == "":
			extra = {"kind": "fit", "id": view.held, "part": view.held, "name": asm.parts[view.held].name, "verb": "Put back", "can": c.ok, "why": c.why, "at": view.ghost_center()}
			if kind == "" and not _over_ghost():
				extra = {}
	elif kind == "fastener":
		if fresh:
			loosen = _want_loosen(id)
			if _picks_for_you():
				var b := best_tool(id)
				if b.tool != "":
					tool = b.tool
					if b.socket > 0.0:
						socket = b.socket
			_tell_tool()
		var t := MechTools.tool_data(tool)
		var f: Dictionary = asm.fasteners[id]
		var a := MechTools.accepts(t, f, asm.fs(id), loosen) if t.kind == "driver" else {"ok": true, "why": ""}
		var why: String = a.why
		if a.ok and t.get("group", "") == "socket" and f.head == "hex" and not asm.fs(id).state in ["rounded", "snapped"]:
			why = "" if absf(socket - float(f.size)) < 0.3 else "The %s mm socket is too small." % MechTools.num(socket) if socket < float(f.size) else "A %s mm socket is loose on it." % MechTools.num(socket)
		extra = {"verb": "Treat" if t.kind == "treat" else "Undo" if loosen else "Do up", "tool": tool, "tool_ok": a.ok, "tool_why": why}
	elif kind == "part" and _brush() == "dirt":
		extra = {"verb": "Clean" if float(asm.ps(id).dirt) >= 0.03 else "", "can": true, "why": "", "blockers": [], "bolts": [], "tool": tool, "tool_ok": true, "tool_why": "", "size": _dirt_words(id), "plain": true}
	view.hover(kind, id, extra)
	if view.hovered.hash() != _said.to_int():
		_said = str(view.hovered.hash())
		hover_changed.emit(view.hovered)

## "dirt" with the brush in your hand, "face" with the scraper, else nothing.
func _brush() -> String:
	return MechTools.tool_data(tool).get("cleans", "")

func _dirt_words(part: String) -> String:
	var d := float(asm.ps(part).dirt)
	return "clean" if d < 0.03 else "%d%% dirt" % ceili(d * 100.0)

func _over_ghost() -> bool:
	var at := view.ghost_center()
	if not at.is_finite() or camera.is_position_behind(at):
		return false
	var edge := camera.unproject_position(at + camera.global_basis.x * view.part_radius(view.held))
	var mid := camera.unproject_position(at)
	return mid.distance_to(cursor) < mid.distance_to(edge) + 40.0

## A fresh part wants doing up; anything that is tight wants undoing. In between, you keep going the way you were.
func _want_loosen(fid: String) -> bool:
	var s := asm.fs(fid)
	var part: String = asm.fasteners[fid].part
	if s.state in ["snapped", "stripped", "rounded", "seized"]:
		return true
	if asm.ps(part).get("job", "") == "up":
		return false
	return Assembly.total(s) > 0.0 or asm.ps(part).get("job", "") == "off" or loosen

# ---------- the button ----------

func press() -> void:
	if doing != Doing.NOTHING or not active:
		return
	_halt = false
	_clock = 0.0
	_progress = 0.0
	if inspect_open:
		if _brush() == "dirt" and view.touch(camera, cursor).id == view.held:
			_start_rub("part", view.held)
		else:
			doing = Doing.LOOKING
		return
	if view.held != "":
		_try_fit()
		return
	if target.kind == "face" or (target.kind == "part" and _brush() == "dirt"):
		_start_rub(target.kind, target.id)
		return
	match target.kind:
		"fastener":
			_start_bolt(target.id)
		"part":
			_start_part(target.id)

func release() -> void:
	if doing == Doing.TURNING and _bolt != "":
		view.let_go(_bolt)
	elif doing == Doing.PULLING and view.part_nodes.has(target.id) and asm.is_on(target.id):
		view.pull(target.id, 0.0)
	tool_view.blast = 0.0
	if doing == Doing.CLEANING:
		tool_view.visible = false
	doing = Doing.NOTHING
	_bolt = ""
	_halt = false
	_rub_at = Vector3.INF
	if _last_tool != "" or _ring:
		tool = _last_tool if _last_tool != "" else tool
		_last_tool = ""
		_ring = false
		_tell_tool()

func _refuse(why: String) -> void:
	_say(why, "warn")
	_sound("ui_refuse")

func _try_fit() -> void:
	var part := view.held
	var c := asm.can_fit(part)
	var anyway := false
	if not c.ok:
		if not c.soft:
			_refuse(c.why)
			return
		anyway = _anyway == part and Time.get_ticks_msec() < _anyway_until
		if not anyway:
			_anyway = part
			_anyway_until = Time.get_ticks_msec() + 5000
			_refuse(c.why + " Press again to do it anyway.")
			return
	var r := view.fit(part, anyway)
	if r.ok:
		asm.ps(part)["job"] = "up"
		loosen = false
		_cracked.erase(part)
		_tell_tool()

func _start_part(part: String) -> void:
	if not asm.is_on(part):
		view.to_hand(part)
		_sound("tool_pick")
		return
	var host := asm.host_off(part)
	if host != "" and not asm.can_remove(part).ok: # a plug still screwed into the head on the bench: you pick up the head
		view.to_hand(host)
		return
	var c := asm.can_remove(part)
	view.feel = part
	if not c.ok:
		_refuse(c.why)
		return
	doing = Doing.PULLING

func _start_bolt(fid: String) -> void:
	var c := asm.can_turn(fid)
	if not c.ok:
		_refuse(c.why)
		return
	var t := MechTools.tool_data(tool)
	if t.kind == "treat":
		doing = Doing.TREATING
		_put_tool(fid)
		return
	if _picks_for_you():
		var b := best_tool(fid)
		if b.tool == "" or MechTools.tool_data(b.tool).kind == "treat":
			_refuse(b.why)
			if b.tool != "":
				choose_tool(b.tool)
			return
		if not tools.fits(tool, asm.fasteners[fid], asm.fs(fid), loosen).ok or not manual():
			tool = b.tool
			socket = b.socket if b.socket > 0.0 else socket
			_tell_tool()
	var a := MechTools.accepts(MechTools.tool_data(tool), asm.fasteners[fid], asm.fs(fid), loosen)
	if not a.ok:
		_refuse(a.why)
		return
	doing = Doing.TURNING
	asm.ps(asm.fasteners[fid].part)["job"] = "off" if loosen else "up"
	_put_tool(fid)

# ---------- brush and scraper ----------

func _start_rub(kind: String, id: String) -> void:
	if kind == "face":
		var c := asm.can_scrape(id)
		if not c.ok:
			_refuse(c.why)
			return
		if _brush() != "face": # only one tool does this, so it is in your hand
			if not tools.owns("gasket_scraper"):
				_refuse("That wants a gasket scraper.")
				return
			_last_tool = tool
			tool = "gasket_scraper"
			_tell_tool()
	elif float(asm.ps(id).dirt) <= 0.0:
		_say("The %s is clean." % asm.name_of(id), "info")
		return
	doing = Doing.CLEANING
	target = {"kind": kind, "id": id}
	_clock = 0.0
	_rub_sound = 0.0
	tool_view.hold(tool)
	_rub(0.0, cursor)

## The tool moved this many pixels and is at `to` now. What counts is how far that is on the metal, against the size of the part.
func _rub(px: float, to: Vector2) -> void:
	cursor = to
	if _halt:
		return
	var hit := view.touch(camera, to)
	var face: bool = target.kind == "face"
	var on: bool = hit.id == target.id and hit.kind == ("face" if face else "part")
	if face and not on and hit.has("at"): # between two islands of it is still the same face
		on = view.face_bounds(target.id).grow(0.006).has_point(hit.at)
	if not on and not face and hit.kind == "part" and view.held == "" and float(asm.ps(hit.id).dirt) > 0.0:
		target = {"kind": "part", "id": hit.id} # the brush goes over whatever it meets
		on = true
	if not hit.has("at"):
		_rub_at = Vector3.INF
		return
	var was := _rub_at
	_rub_at = hit.at
	_rub_out = _rub_out.slerp(hit.normal, 0.35).normalized() if _rub_out.dot(hit.normal) > -0.9 else hit.normal
	if not on:
		return
	var move := px * camera.global_position.distance_to(hit.at) * 2.0 * tan(deg_to_rad(camera.fov * 0.5)) / get_viewport().get_visible_rect().size.y
	if was != Vector3.INF and was.distance_to(hit.at) > 0.0005:
		_rub_way = (hit.at - was).normalized()
	_rub_sound += move
	var id: String = target.id
	var left := 0.0
	if face:
		left = view.scrape(id, move / (view.face_bounds(id).size.length() * SCRAPE)).left
		if _rub_sound > 0.05:
			_rub_sound = 0.0
			_sound("gasket_scrape", -5.0)
	else:
		view.clean(id, move / (view.part_radius(id) * 2.0 * RUB))
		left = float(asm.ps(id).dirt)
		if _rub_sound > 0.22:
			_rub_sound = 0.0
			_sound(MechTools.tool_data(tool).get("sounds", {}).get("turn", ""), -9.0)
	cleaning.emit({"kind": "face" if face else "dirt", "part": id, "name": asm.name_of(id), "left": left, "done": left <= 0.0})
	if left <= 0.0:
		_halt = true
		_say("Bare metal. A new gasket will hold on that." if face else "The %s is clean." % asm.name_of(id), "good")
	elif not inspect_open:
		aim(target.kind, id, false)

## Assisted: the hand goes back and forth by itself, over the whole of it.
func _rub_by_itself(dt: float) -> void:
	var box := view.face_bounds(target.id) if target.kind == "face" else AABB(view.part_center(target.id) - Vector3.ONE * view.part_radius(target.id) * 0.5, Vector3.ONE * view.part_radius(target.id))
	var mid := camera.unproject_position(box.get_center())
	var wide := camera.unproject_position(box.get_center() + camera.global_basis.x * box.size.length() * 0.42).distance_to(mid)
	var to := mid + Vector2(sin(_clock * 2.1) * wide, sin(_clock * 13.0) * wide * 0.16 + cos(_clock * 1.3) * wide * 0.35)
	_rub(maxf(cursor.distance_to(to), dt * wide * 5.0) * 0.4, to)

# ---------- the tool on the bolt ----------

func _put_tool(fid: String) -> void:
	var had := _bolt
	_hop_from = view.seat_of(had) if had != "" else Transform3D.IDENTITY
	_hop = HOP if had != "" else 0.0
	_bolt = fid
	_clock = 0.0
	_spun = 0.0
	var f: Dictionary = asm.fasteners[fid]
	var t := MechTools.tool_data(tool)
	if had == "":
		_lift = 1.0
		_stroke = 0.0
	# The handle starts where there is room for it: away from the engine, a little toward you.
	var seat := view.seat_of(fid)
	var out := seat.basis.y
	var want := (seat.origin - view.bounds().get_center()) + (camera.global_basis.x * 0.6 - camera.global_basis.y * 0.5) * 0.3
	if t.get("hammer", false): # the pistol grip and its hose out of your line of sight
		want = camera.global_basis.x * 0.9 - camera.global_basis.z * 0.5
	want -= out * want.dot(out)
	if want.length() < 0.02:
		want = camera.global_basis.x - out * camera.global_basis.x.dot(out)
	if had == "" or _lead.cross(out).length() < 0.9:
		_lead = want.normalized()
	else:
		_lead = (_lead - out * _lead.dot(out)).normalized()
	_arc = 360.0
	var reach := HandTool.REACH
	if t.get("grip", "") == "swing":
		var r := view.room(fid, float(t.get("length", 0.2)), _lead)
		if t.get("group", "") == "socket" or tool == "extractor_set":
			reach = r.ext
		if r.arc > 0.0:
			_lead = r.lead
			_arc = r.arc
	tool_view.hold(tool, socket if f.head == "hex" and t.get("group", "") == "socket" else float(f.get("size", 0)), f.head, reach)
	tool_view.visible = true
	_ring = reach < 0.0
	_tell_tool()

func _seat() -> Transform3D:
	var s := view.seat_of(_bolt)
	var out := s.basis.y
	var x := (_lead - out * _lead.dot(out)).normalized()
	return Transform3D(Basis(x, out, x.cross(out)), s.origin)

## How far the corners of the bolt are turned against the seat, so the hexagon of the socket sits on them and goes round with them.
func _corner(seat: Transform3D, otherwise: float) -> float:
	var c := view.corner_of(_bolt)
	c -= seat.basis.y * c.dot(seat.basis.y)
	return otherwise if c.length() < 0.1 else seat.basis.x.signed_angle_to(c, seat.basis.y)

## The mouse pushes on the end of the handle. Works from any side, because it asks the camera where the handle would go.
func _push(by: Vector2) -> void:
	if _bolt == "" or _halt or _hop > 0.0:
		return
	var along := _round()
	var per := clampf(along.length(), 170.0, 1500.0)
	var angle := by.dot(along.normalized()) / per * float(_setting("controls", "sensitivity", 1.0))
	var ahead := angle if loosen else -angle
	if ahead > 0.0:
		_work(ahead)
	else:
		_swing(ahead)

## Which way on the screen the handle goes when it turns counterclockwise, in pixels per radian.
func _round() -> Vector2:
	var seat := _seat()
	var out := seat.basis.y
	var arm := float(MechTools.tool_data(tool).get("length", 0.2)) if tool_view.data.get("grip", "") == "swing" else 0.09
	var lever := Basis(out, tool_view.spin) * seat.basis.x
	var eye := (camera.global_position - seat.origin).normalized()
	if tool_view.data.get("grip", "") != "swing": # a screwdriver has no handle to push round, so sideways on the screen will do
		lever = -camera.global_basis.y - out * (-camera.global_basis.y).dot(out)
		lever = lever.normalized() if lever.length() > 0.2 else camera.global_basis.x
	elif absf(eye.dot(out)) < 0.35: # seen from the side a handle only comes and goes: then the near half of the circle counts
		lever = (eye - out * eye.dot(out)).normalized()
		arm = minf(arm, 0.15)
	arm = minf(arm, camera.global_position.distance_to(seat.origin) * 0.5) # the end of a long bar can be beside your ear: push it where you see it
	var a := camera.unproject_position(seat.origin + lever * arm)
	var b := camera.unproject_position(seat.origin + Basis(out, 0.05) * lever * arm)
	return (b - a) / 0.05

## The way back: the ratchet clicks, the bolt stays.
func _swing(by: float) -> void:
	var room := deg_to_rad(float(MechTools.tool_data(tool).get("stroke", 90)))
	_stroke = maxf(_stroke + by, -room * 0.5)
	_clicked += absf(by)
	if _clicked > 0.16:
		_clicked = 0.0
		_sound(MechTools.tool_data(tool).get("sounds", {}).get("back", ""), -6.0)

## How used you are to this part: 0 for its first bolt, 1 once you have the hang of it.
func ease_of(part: String) -> float:
	return clampf(float(_cracked.get(part, 0)) / 2.0, 0.0, 1.0)

## `angle` radians of handle in the working direction.
func _work(angle: float) -> void:
	if _bolt == "" or _halt or _hop > 0.0:
		return
	var f: Dictionary = asm.fasteners[_bolt]
	var s := asm.fs(_bolt)
	var ease := ease_of(f.part)
	var full := Assembly.revs(f) * 360.0
	var gear := 1.0
	if s.state in ["snapped", "stripped"]:
		gear = 4.0
	elif loosen and (s.tight > 0.0 or (s.rust > 0.2 and not s.get("broke", false))):
		gear = lerpf(CRACK_FEEL, 1.0, ease)
	elif s.turn < 1.0 or loosen:
		gear = maxf(1.0, full / lerpf(FIRST_SPIN, LATER_SPIN, ease))
	else:
		gear = lerpf(1.0, 0.5, clampf(Assembly.total(s), 0.0, 1.0)) * lerpf(1.0, 1.4, ease)
	var room := deg_to_rad(float(MechTools.tool_data(tool).get("stroke", 90)))
	_stroke += angle * (0.35 if gear < 1.0 else 1.0)
	if _stroke > room * 0.6: # end of the swing: the hand goes back by itself so you can keep turning in circles
		_stroke -= room
	_turn(rad_to_deg(angle) * gear)

func _turn(degrees: float) -> Dictionary:
	var fid := _bolt
	var f: Dictionary = asm.fasteners[fid]
	var opts := {"socket": socket}
	var goal := {}
	if not loosen:
		goal = asm.next_to_tighten(f.part) if asm.ordered(f.part) else {}
		if not manual():
			opts["stop"] = _good_enough(fid)
	var was := float(asm.fs(fid).turn)
	var r := view.turn(fid, tool, -degrees if loosen else degrees, opts)
	if not r.ok:
		_say(r.why, "warn")
		_halt = true
		return r
	var s := asm.fs(fid)
	var spinning := absf(float(s.turn) - was) > 0.0
	_spun += absf(r.moved)
	if _spun > (24.0 if not spinning else 130.0):
		_spun = 0.0
		var sounds: Dictionary = MechTools.tool_data(tool).get("sounds", {})
		_sound(sounds.get("stub", sounds.turn) if "drill" in r.marks else sounds.get("spin", "") if spinning and s.turn < 0.95 else sounds.turn, -3.0)
	if "crack" in r.marks:
		_cracked[f.part] = _cracked.get(f.part, 0) + 1
		_shake(0.006, 0.35)
	for m in ["snap", "round", "strip", "slip"]:
		if m in r.marks:
			_shake(0.014, 0.8)
			_halt = true
	if "stuck" in r.marks:
		_shake(0.003, 0.2)
		_halt = true
	var done := _is_done(fid, r)
	turning.emit({"id": fid, "resist": r.resist, "tight": Assembly.total(s), "turn": s.turn, "torque": r.torque, "loosen": loosen, "done": done, "goal": goal})
	if done:
		if "click" in r.marks:
			_shake(0.002, 0.25)
		_next(fid)
	return r

## A click, a hand's guess, or the stage of the head bolts you are at.
func _good_enough(fid: String) -> float:
	var part: String = asm.fasteners[fid].part
	var stop := 1.0
	if asm.ordered(part):
		var n := asm.next_to_tighten(part)
		stop = float(n.get("stop", 1.0))
	var t := MechTools.tool_data(tool)
	if t.get("hammer", false):
		return minf(stop, 0.75)
	return stop if t.get("clicks", false) else stop * (0.88 + 0.12 * asm.roll(fid + ":hand"))

func _is_done(fid: String, r: Dictionary) -> bool:
	var s := asm.fs(fid)
	if s.state in ["snapped", "missing"]:
		return s.state == "missing"
	if loosen:
		return s.turn <= 0.0
	if s.state == "stripped" or s.turn < 1.0:
		return false
	if "click" in r.marks:
		return true
	return Assembly.total(s) >= _good_enough(fid) - 0.005 if not manual() else false

## Still holding the button: on to the nearest one of the same part that this tool fits.
func _next(fid: String) -> void:
	var part: String = asm.fasteners[fid].part
	var best := ""
	if not loosen and asm.ordered(part):
		best = asm.next_to_tighten(part).get("id", "")
		if best != "" and not _suits(best):
			best = ""
	else:
		var near := INF
		var here := view.seat_of(fid).origin if view.bolt_nodes.has(fid) and not view.busy() else tool_view.global_position
		for o: String in asm.ps(part).fasteners:
			var s := asm.fs(o)
			var open: bool = s.turn > 0.0 if loosen else Assembly.total(s) < Assembly.SNUG
			if o == fid or not open or s.state in ["snapped", "missing", "rounded"] or not asm.can_turn(o).ok or not _suits(o):
				continue
			var d := view.seat_of(o).origin.distance_to(here)
			if d < near:
				near = d
				best = o
	if best == "":
		var left := asm.bolts_in(part)
		if loosen and left.is_empty() and asm.is_on(part):
			_say("The %s is loose. Pull it out." % asm.name_of(part), "good")
		elif not loosen and asm.settled(part):
			asm.ps(part).erase("job")
			_say("The %s is on." % asm.name_of(part), "good")
			_sound("tool_put", -4.0)
		_halt = true
		return
	_put_tool(best)
	target = {"kind": "fastener", "id": best}
	aim("fastener", best, false)

func _suits(fid: String) -> bool:
	var f: Dictionary = asm.fasteners[fid]
	if not MechTools.accepts(MechTools.tool_data(tool), f, asm.fs(fid), loosen).ok:
		return false
	if MechTools.tool_data(tool).get("group", "") == "socket" and f.head == "hex" and absf(socket - float(f.size)) > 0.3:
		return false
	return manual() or not loosen or asm.predict(fid, tool, socket).end == "moves"

# ---------- every frame ----------

func tick(dt: float) -> void:
	if not active:
		return
	dt = minf(dt, 0.05) # a hitch must not strip a thread
	asm.advance(dt * MINUTES)
	_clock += dt
	_hop = maxf(0.0, _hop - dt)
	match doing:
		Doing.TURNING:
			if _hop <= 0.0 and not _halt and (not manual() or MechTools.tool_data(tool).get("hammer", false)):
				_by_itself(dt)
		Doing.PULLING:
			_pull(dt)
		Doing.TREATING:
			_treat(dt)
		Doing.CLEANING:
			if not manual() and not _halt:
				_rub_by_itself(dt)
		_:
			_point()
	_place_tool(dt)
	_place_camera(dt)
	_place_hand(dt)

## Holding the button in assisted mode, or the trigger of the impact wrench in either.
func _by_itself(dt: float) -> void:
	var f: Dictionary = asm.fasteners[_bolt]
	var s := asm.fs(_bolt)
	var ease := ease_of(f.part)
	var full := Assembly.revs(f) * 360.0
	var hammer: bool = MechTools.tool_data(tool).get("hammer", false)
	var speed := 0.0
	if s.state in ["snapped", "stripped"]:
		speed = 1440.0
	elif loosen and (s.tight > 0.0 or (s.rust > 0.2 and not s.get("broke", false))):
		speed = 14.0 / lerpf(0.5, 0.16, ease) if not hammer else 16.0
	elif loosen or s.turn < 1.0:
		speed = full / (0.16 if hammer else lerpf(0.75, 0.3, ease))
	else:
		speed = 60.0 / (0.4 if hammer else lerpf(0.55, 0.25, ease))
	var room := deg_to_rad(float(MechTools.tool_data(tool).get("stroke", 90)))
	if hammer:
		_stroke += dt * 40.0
		_shake(0.0014, 0.12)
	else: # the hand keeps swinging: forward slowly, back fast
		var k := fposmod(_clock * 2.6, 1.0)
		_stroke = room * ((k / 0.65 - 0.5) if k < 0.65 else (0.5 - (k - 0.65) / 0.35)) if speed > 200.0 else minf(_stroke + dt * 0.8, room * 0.5)
	_turn(speed * dt)

func _pull(dt: float) -> void:
	var part: String = target.id
	_progress += dt / (0.28 + minf(float(asm.parts[part].get("kg", 1)), 30.0) * 0.018)
	view.pull(part, smoothstep(0.0, 1.0, _progress))
	if _progress >= 1.0:
		doing = Doing.NOTHING
		var r := view.take_off(part)
		if not r.ok:
			_refuse(r.why)

func _treat(dt: float) -> void:
	var t := MechTools.tool_data(tool)
	if _halt or _bolt == "":
		tool_view.blast = 0.0
		return
	tool_view.blast = 1.0
	if t.treats == "oil":
		if _clock > 0.35:
			var r := view.treat(_bolt, tool)
			tools.uses[tool] = maxf(0.0, float(tools.uses.get(tool, 1)) - 1.0)
			_sound(t.sounds.turn)
			_say("Oiled. Give it ten minutes." if r.ok else r.why, "good" if r.ok else "warn")
			_tell_tool()
			_halt = true
	else:
		var r := view.treat(_bolt, tool, dt / 3.0)
		if not r.ok:
			_refuse(r.why)
			_halt = true
		elif "hot" in r.marks:
			_say("Hot enough. Quick, before it cools.", "good")
			_halt = true
		_spun += dt
		if _spun > 0.3:
			_spun = 0.0
			_sound(t.sounds.turn, -4.0)

func _shake(amount: float, buzz: float) -> void:
	if not _setting("gameplay", "reduced_motion", false):
		_kick += Vector2(randf_range(-1, 1), randf_range(-1, 1)).normalized() * amount
	if not Input.get_connected_joypads().is_empty():
		Input.start_joy_vibration(Input.get_connected_joypads()[0], buzz * 0.5, buzz, 0.09)

func _place_tool(dt: float) -> void:
	if doing == Doing.CLEANING:
		tool_view.visible = _rub_at != Vector3.INF
		_lift = 0.0
		if tool_view.visible: # it leans to your side of the surface, and turns a little with the stroke
			var x := camera.global_basis.x * 0.7 - camera.global_basis.y * 0.55 + camera.global_basis.z * 0.45 + _rub_way * 0.12
			x = (x - _rub_out * x.dot(_rub_out)).normalized()
			tool_view.place(Transform3D(Basis(x, _rub_out, x.cross(_rub_out)), _rub_at))
		return
	var on := _bolt != "" and doing in [Doing.TURNING, Doing.TREATING] and view.can_point(_bolt)
	_lift = move_toward(_lift, 0.0 if on else 1.0, dt * 9.0)
	if _bolt == "":
		if _lift >= 1.0:
			tool_view.visible = false
		return
	if not view.can_point(_bolt) and _hop <= 0.0:
		return
	var seat := _seat()
	if _hop > 0.0 and _hop_from != Transform3D.IDENTITY:
		var k := 1.0 - _hop / HOP
		var from := _hop_from
		seat.origin = from.origin.lerp(seat.origin, smoothstep(0.0, 1.0, k)) + seat.basis.y * sin(k * PI) * 0.035
	var way := 1.0 if loosen else -1.0
	tool_view.spin = clampf(_stroke * way, -deg_to_rad(_arc) * 0.5, deg_to_rad(_arc) * 0.5)
	tool_view.socket_spin = _corner(seat, way * _stroke)
	tool_view.place(seat, _lift)

func _place_camera(dt: float) -> void:
	var k := 1.0 - exp(-9.0 * dt) if dt > 0.0 else 1.0
	var want := _focus
	var far := _dist
	if _bolt != "" and doing in [Doing.TURNING, Doing.TREATING]:
		want = _focus.lerp(view.seat_of(_bolt).origin, 0.45)
		far = minf(_dist, maxf(_dist * 0.8, 0.42))
	if inspect_open: # a step back, so that nothing stands between you and what you hold
		far = maxf(_dist, view.bounds().size.length() * 0.5 + view.hold_distance(view.held) + view.part_radius(view.held) * 1.3)
	_now.focus = (_now.focus as Vector3).lerp(want, k * 0.6)
	_now.yaw = lerp_angle(_now.yaw, _yaw, k)
	_now.pitch = lerpf(_now.pitch, _pitch, k)
	_now.dist = lerpf(_now.dist, far, k)
	_kick = _kick.lerp(Vector2.ZERO, 1.0 - exp(-16.0 * dt))
	var d := Vector3(sin(_now.yaw) * cos(_now.pitch), sin(_now.pitch), cos(_now.yaw) * cos(_now.pitch))
	var there := Transform3D(Basis.IDENTITY, (_now.focus as Vector3) + d * float(_now.dist)).looking_at(_now.focus, Vector3.UP)
	there = there * Transform3D(Basis.from_euler(Vector3(_kick.y, _kick.x, 0)), Vector3.ZERO)
	_blend = minf(1.0, _blend + dt / 0.55)
	var b := smoothstep(0.0, 1.0, _blend)
	camera.global_transform = _from.interpolate_with(there, b) if _blend < 1.0 else there
	camera.fov = lerpf(_from_fov, 46.0, b)

func _place_hand(dt: float) -> void:
	if view.held == "":
		return
	var far := view.hold_distance(view.held)
	var goal := Vector3(0, 0, -far * _zoom) if inspect_open else Vector3(far * 0.34, -far * 0.24, -far * 1.25)
	var turned := _turn_basis if inspect_open else Basis.from_euler(Vector3(0.35, -0.5, 0.05)) * Basis(camera.global_basis.get_rotation_quaternion().inverse())
	var k := 1.0 - exp(-10.0 * dt)
	# Carried parts would reach into the engine. So they are held nearer and made smaller by the same factor: that looks exactly the same and nothing cuts into them.
	var small := 1.0 if inspect_open else clampf(minf(0.42, _dist * 0.62) / (goal.length() + view.part_radius(view.held)), 0.22, 1.0)
	var was := hand.scale.x
	small = lerpf(was, small, k)
	hand.transform = Transform3D(Basis(hand.basis.get_rotation_quaternion().slerp(turned.get_rotation_quaternion(), k)).scaled(Vector3.ONE * small), (hand.position / was).lerp(goal, k) * small)
	if inspect_open:
		view.aim_rings(_seen_marks, camera.global_position)
		for m in _seen_marks:
			if m.get("found", false):
				continue
			var n: Node3D = m.node
			var facing := n.global_basis.y.normalized().dot((camera.global_position - n.global_position).normalized())
			m["time"] = m.get("time", 0.0) + dt if facing > 0.55 else 0.0
			if m.time > 0.35:
				m["found"] = true
				(m.ring as MeshInstance3D).material_override.albedo_color = AssemblyView.COLORS.stop
				_say(m.text, "bad" if m.fault != "" else "info")
				damage_found.emit({"text": m.text, "fault": m.fault, "part": view.held})

# ---------- the part in your hand ----------

func inspect(open: bool) -> void:
	if open == inspect_open:
		return
	if open and view.held == "":
		if target.kind != "part" or asm.is_on(target.id):
			_say("Take something in your hand first.", "info")
			return
		view.to_hand(target.id)
	inspect_open = open
	release()
	var a := CameraAttributesPractical.new()
	if open:
		_turn_basis = Basis.from_euler(Vector3(0.45, 0.6, 0.0))
		_zoom = 1.0
		_seen_marks = view.show_marks(view.held)
		view.light({})
		view.show_ghost("")
		var d := view.hold_distance(view.held)
		a.dof_blur_far_enabled = _setting("graphics", "dof", true)
		a.dof_blur_far_distance = d + view.part_radius(view.held) * 1.1
		a.dof_blur_far_transition = d * 0.8
		a.dof_blur_amount = 0.16
		_veil.position.z = -(d + view.part_radius(view.held) * 1.25)
		var info := asm.describe(view.held)
		inspecting.emit(info)
		if _seen_marks.is_empty():
			_say(info.text, "info")
	else:
		_seen_marks = []
		view.hide_marks()
		inspecting.emit({})
	_veil.visible = open
	lamp.light_energy = 1.5 if open else 0.55
	camera.attributes = a if open else null

func put_down() -> void:
	if inspect_open:
		inspect(false)
	view.put_down()

## A bought part takes the place of the one in your hand, or of one on the bench.
func new_part(part: String, grade: String) -> Dictionary:
	var r := view.swap(part, grade)
	if not r.ok:
		_refuse(r.why)
	elif inspect_open:
		inspect(false)
	return r

## Looks at one part from its open side.
func focus_part(part: String) -> void:
	view.feel = part
	_focus = view.part_center(part)
	_dist = clampf(view.part_radius(part) * 3.4, 0.35, 1.5)
	var out := view.way_out(part)
	if absf(out.y) < 0.8:
		_yaw = atan2(out.x, out.z) + 0.35
		_pitch = 0.4
	else:
		_pitch = 0.75 if out.y > 0.0 else -0.6
	_look_past_the_body(part, out)

## An engine under the rear shelf cannot be looked at from above. When bodywork is in the way, the nearest direction without any is better.
## Bolts are worked from above or from the side they face: a view along the metal is no use for turning them.
func _look_past_the_body(part: String, out: Vector3) -> void:
	var clear := view.part_radius(part) + 0.08
	if not _body_between(_yaw, _pitch, clear):
		return
	var best := Vector2(_yaw, _pitch)
	var least := INF
	for i in 24:
		for p: float in [0.05, 0.2, 0.4, 0.75, 1.1, -0.5]:
			var y := _yaw + TAU * i / 24.0
			var facing := Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)).dot(out)
			var cost := absf(angle_difference(y, _yaw)) + absf(p - _pitch) * 1.2 + (0.8 if p < 0.0 and _pitch > 0.0 else 0.0) + maxf(0.0, 0.55 - facing) * 6.0
			if cost < least and not _body_between(y, p, clear):
				least = cost
				best = Vector2(y, p)
	_yaw = best.x
	_pitch = best.y

## `clear`: what is this near belongs to the part's surroundings, like the shield behind a brake disc, and hides nothing.
func _body_between(yaw: float, pitch: float, clear: float) -> bool:
	var eye := _focus + Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)) * _dist
	for pair: Array in [[eye, _focus], [_focus, eye]]: # metal has only one side to a ray
		var hit := view._ray(pair[0], pair[1])
		if hit and String(hit.collider.get_meta("part", "")) == "" and _focus.distance_to(hit.position) > clear:
			return true
	return false

func orbit(yaw: float, pitch: float, dist: float) -> void:
	_yaw = yaw
	_pitch = pitch
	_dist = dist

func _sound(id: String, db := 0.0) -> void:
	var s := get_node_or_null("/root/Sfx")
	if s and id != "":
		s.call("play", id, tool_view.global_position if tool_view.visible else camera.global_position, db)
