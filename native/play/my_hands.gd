class_name MyHands
extends Node3D
## Your own hands, wherever your eyes are: at your sides while you walk, on the wheel in a car, round a tool when you hold one.
## One pair for the whole game. It moves from camera to camera with `to`.

const NEAR := 0.018
## What the hands do for a tool, and the model they hold. Models come from assets/engines/tools.glb.
const TOOL := {"wash": ["spray", "tool_spray_wand"], "grind": ["grinder", "tool_grinder"], "sand": ["grinder", "tool_sander"], "fill": ["hold_small", "tool_filler_knife"], "prime": ["spray", "tool_spray_gun"],
	"spray": ["spray", "tool_spray_gun"], "polish": ["grinder", "tool_polisher"], "dent": ["hold_small", "tool_dent_puller"], "magnet": ["hold_small", "tool_magnet"]}
const TOOLS := "res://assets/engines/tools.glb"

var hands: Node3D
var tool := ""
var walking := 0.0         ## 0..1, how fast you go
var busy := false
var _eyes: Camera3D
var _pose := ""
var _holds := false        ## there is a model in the hand
static var _models: Node

func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

func _ready() -> void:
	if ResourceLoader.exists("res://assets/people/hands.glb"):
		hands = (load("res://people/hands.gd") as GDScript).new()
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
	busy = true
	await hands.call("play", what)
	busy = false
	if _pose == "steer": # you got into the car meanwhile
		hands.call("pose", "steer", 0.2)
	else:
		_pose = ""

func hold(id: String) -> void:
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
	_pose = ""
	if hands:
		hands.call("let_go")

func _process(_dt: float) -> void:
	visible = _eyes != null and get_viewport().get_camera_3d() == _eyes # nobody else sees them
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
