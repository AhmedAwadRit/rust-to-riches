class_name MyHands
extends Node3D
## Your own hands, wherever your eyes are: at your sides while you walk, on the wheel in a car, round a tool when you hold one.
## One pair for the whole game. It moves from camera to camera with `to`.

const NEAR := 0.018
## What the hands do for a tool, and the model they hold. Models come from assets/engines/tools.glb.
const TOOL := {"wash": ["spray", "tool_spray_wand"], "grind": ["grinder", "tool_grinder"], "sand": ["grinder", "tool_sander"], "fill": ["hold_small", "tool_filler_knife"], "prime": ["spray", "tool_spray_gun"],
	"spray": ["spray", "tool_spray_gun"], "polish": ["grinder", "tool_polisher"], "dent": ["hold_small", "tool_dent_puller"], "magnet": ["hold_small", "tool_magnet"]}
const TOOLS := "res://assets/engines/tools.glb"
const REACH := 0.14        ## seconds until the hand has got hold of a door
const ARM := 0.78          ## meters from the eyes: farther than this a door is let go
const SWINGS := ["door", "fridge"] ## these take the hand along by themselves, see `work`

var hands: Node3D
var tool := ""
var walking := 0.0         ## 0..1, how fast you go
var busy := false
var _eyes: Camera3D
var _pose := ""
var _holds := false        ## there is a model in the hand
var _door := {}            ## what the hand opens or shuts: {on, side, how, done, t}
var _fist := "l"           ## which one went last
static var _models: Node

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	process_priority = 5 # after the doors, so the hand is where the door is

func _ready() -> void:
	if ResourceLoader.exists("res://assets/people/hands.glb"):
		hands = (load("res://people/hands.gd") as GDScript).new()
		hands.process_priority = 6
		add_child(hands)
		mine(hands)
		hands.call("look", {"skin": Settings.get_value("gameplay", "skin", 2), "gloves": Settings.get_value("gameplay", "gloves", false)})
		Settings.changed.connect(_settings)

func _settings(section: String, _key: String) -> void:
	if section == "gameplay" and hands:
		hands.call("look", {"skin": Settings.get_value("gameplay", "skin", 2), "gloves": Settings.get_value("gameplay", "gloves", false)})

## Belongs to these eyes from now on. `body` is what the shoulders hang on, if they should not turn with the head (a car seat).
func to(cam: Camera3D, body: Node3D = null) -> void:
	_eyes = cam
	var home: Node3D = body if body else cam
	if get_parent() != home:
		if get_parent():
			get_parent().remove_child(self)
		home.add_child(self)
	transform = Transform3D.IDENTITY
	cam.near = minf(cam.near, NEAR)
	let_go()

## What you hold moves with every breath. A lamp draws all its shadows again as soon as something moves that throws one into them, for the lamps
## of the garage that is 2,650 draw calls in every picture. So nothing in your hands does.
static func mine(n: Node) -> void:
	for m: Node in n.find_children("*", "GeometryInstance3D", true, false):
		(m as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## Something quick with the right hand: press, door, key, money, handshake.
func act(what: String) -> void:
	if hands == null or busy or tool != "":
		return
	var n := _used()
	if n:
		var kind := String(n.get_meta("kind", ""))
		if n is Hinge or kind in SWINGS or kind in ["person", "passer"]: # it takes the hand along by itself, or it is somebody
			return
		if n.has_meta("handle"): # a door that stays shut: the hand goes to its handle all the same
			var p: Vector3 = n.get_meta("handle")
			var side := signf(((n as Node3D).global_transform.affine_inverse() * _eyes.global_position).z)
			var back := (n as Node3D).global_basis.z * side
			work(n, {"way": "pull", "at": (n as Node3D).global_transform * Vector3(p.x, p.y, p.z * side), "back": back, "along": Vector3.UP, "flap": null}, func() -> float: return 0.0, 0.55)
			return
	busy = true
	await hands.call("play", what)
	busy = false
	if _pose == "steer": # you got into the car meanwhile
		hands.call("pose", "steer", 0.2)
	else:
		_pose = ""

## What you are about to use, if these are the hands of the one who walks.
func _used() -> Node:
	var p := get_tree().get_first_node_in_group("player") if is_inside_tree() else null
	return p.get("looking_at") if p and p.get("hands") == self and is_instance_valid(p.get("looking_at")) else null

## Opens or shuts a door: `on` is what moves, `how` comes from Hinge.hold_of, `done` says how far it has come, 0 to 1. Says how long the door has to
## wait for the hand. A push goes to the panel with the open palm and lets go when the arm is long; a pull closes the fingers round the handle and
## comes back with it. The hand hangs on the door itself, so it goes where the door goes.
func work(on: Node3D, how: Dictionary, done: Callable, most := 2.5) -> float:
	if hands == null or tool != "" or _pose == "steer" or _eyes == null or not _eyes.is_inside_tree() or not is_inside_tree():
		return 0.0
	leave()
	on = how.get("on", on)
	var at := _eyes.global_transform.affine_inverse() * (how.at as Vector3)
	if at.z > -0.1 or at.length() > 1.9: # beside you or too far: it goes without a hand
		return 0.0
	var side := "l" if at.x < -0.16 else "r"
	var palm: bool = how.way == "push" or how.way == "lift" or how.way == "lower" and how.along != Vector3.UP
	var what := "palm" if palm else "pull"
	busy = true
	_door = {"on": on, "side": side, "how": how, "done": done, "t": 0.0, "most": most, "flap": how.flap, "closed": false, "first": at.length(), "back": on.global_basis.inverse() * (how.back as Vector3), "point": on.global_transform.affine_inverse() * (how.at as Vector3)}
	if how.flap:
		_door.home = (how.flap as Node3D).transform
	hands.call("pose", ("palm_" if palm else "reach_") + side, REACH)
	hands.call("hold_at", side, on, on.global_transform.affine_inverse() * (hands.call("lay", side, what, how.at, how.back, how.along) as Transform3D), false, REACH)
	return REACH

## The hand comes back from the door, wherever it is.
func leave() -> void:
	if _door.is_empty():
		return
	if _door.flap and is_instance_valid(_door.flap):
		(_door.flap as Node3D).transform = _door.home
	_door = {}
	busy = false
	_pose = ""
	hands.call("let_go")

func _at_door(dt: float) -> void:
	var d := _door
	d.t += dt
	if not is_instance_valid(d.on) or not (d.on as Node3D).is_inside_tree() or tool != "" or _eyes == null:
		leave()
		return
	if not d.closed and d.t > REACH * 0.7:
		d.closed = true
		if d.how.way == "pull" or d.how.along == Vector3.UP:
			hands.call("pose", "pull_" + d.side, 0.12)
	if d.flap: # the handle gives, and is back before you let go
		var home: Transform3D = d.home
		(d.flap as Node3D).transform = home * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-24.0) * smoothstep(REACH * 0.7, REACH * 1.3, d.t) * (1.0 - smoothstep(0.34, 0.5, d.t))), Vector3.ZERO)
	var at := _eyes.global_transform.affine_inverse() * ((d.on as Node3D).global_transform * (d.point as Vector3))
	var turned := absf(atan2(at.x, -at.z)) > 1.05 or at.z > -0.1
	if d.how.way == "pull" or d.how.way == "push": # it swings past you: nobody holds on to the far side of a door
		var world := (d.on as Node3D).global_transform
		turned = turned or (world.basis * (d.back as Vector3)).normalized().dot((_eyes.global_position - world * (d.point as Vector3)).normalized()) < 0.3
	var far := at.length() > maxf(ARM, d.first + 0.12)
	if d.t > REACH and (turned or far or d.done.call() >= float(d.how.get("until", 0.62)) or d.t > d.most):
		leave()

## A straight punch, once left, once right. Says how long until the fist is out.
func punch() -> float:
	if hands == null or busy or tool != "" or _pose == "steer":
		return 0.0
	busy = true
	_fist = "r" if _fist == "l" else "l"
	_punch(_fist)
	return 0.14

func _punch(side: String) -> void:
	await hands.call("play", "punch_" + side, 0.05)
	busy = false
	if _pose != "steer":
		_pose = ""

func hold(id: String) -> void:
	leave()
	tool = id
	_pose = ""
	if hands == null:
		return
	var old: Node = hands.call("grip", null)
	if old:
		old.queue_free()
	_holds = false
	if TOOL.has(id):
		var m := _model(TOOL[id][1])
		if m:
			mine(m)
			hands.call("grip", m)
			_holds = true

func steer(wheel: Node3D, axis: Vector3, eye: Vector3) -> void:
	if hands == null or wheel == null:
		return
	leave()
	# The rim looks along its own Z. Give it a node that does, whichever way the car's wheel was built.
	var rim: Node3D = wheel.get_node_or_null("rim_for_hands")
	if rim == null:
		rim = Node3D.new()
		rim.name = "rim_for_hands"
		wheel.add_child(rim)
		var z := axis.normalized()
		if (wheel.global_basis * z).dot(eye - wheel.global_position) < 0.0:
			z = -z
		var up := (wheel.global_basis.inverse() * Vector3.UP).slide(z).normalized()
		rim.transform = Transform3D(Basis(up.cross(z), up, z), Vector3.ZERO)
	var r := 0.17
	for m in Hinge.meshes_of(wheel):
		var s := m.get_aabb().size
		r = maxf(s.x, maxf(s.y, s.z)) * 0.5 - 0.012
		break
	_pose = "steer"
	hands.call("steer", rim, r)

func let_go() -> void:
	leave()
	_pose = ""
	if hands:
		hands.call("let_go")

func _process(dt: float) -> void:
	visible = _eyes != null and get_viewport().get_camera_3d() == _eyes # nobody else sees them
	if not _door.is_empty():
		_at_door(dt)
	if hands == null or busy or _pose == "steer":
		return
	var want := "idle"
	if TOOL.has(tool) and _holds:
		want = TOOL[tool][0]
	elif walking > 0.25 and not Settings.get_value("gameplay", "reduced_motion", false):
		want = "walk"
	if want != _pose:
		_pose = want
		if want == "walk":
			hands.call("play", "walk", 0.3, clampf(walking, 0.6, 1.5))
		else:
			hands.call("pose", want, 0.25)

static func _model(id: String) -> Node3D:
	if _models == null and ResourceLoader.exists(TOOLS):
		_models = (load(TOOLS) as PackedScene).instantiate()
	var n: Node = _models.find_child(id, true, false) if _models else null
	if n == null:
		return null
	var c := n.duplicate() as Node3D
	c.transform = Transform3D.IDENTITY
	return c
