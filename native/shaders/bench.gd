@tool
class_name PaintBench
extends Node3D
## The place to look at paint and rust. Open bench.tscn, pick a light and move the sliders in the inspector.
## show_state off: the panels are part of a car made from the sliders under "Car"; work() does things to it.
## show_state on: the panels wear one state everywhere, from the sliders under "State", or a ramp of one of them from front to back.

@export_enum("sun", "overcast", "lamp", "studio") var light := "sun":
	set(v):
		light = v
		_queue()
@export_file("*.glb", "*.tscn") var model := "":       ## a real car instead of the panels
	set(v):
		model = v
		_queue()
@export_group("Car")
@export var seed_value := 4711:
	set(v):
		seed_value = v
		_queue()
@export_range(0.0, 1.0) var rust_level := 0.6:
	set(v):
		rust_level = v
		_queue()
@export_range(0.0, 1.0) var cover := 0.0:
	set(v):
		cover = v
		_queue()
@export_range(0.0, 1.0) var car_dirt := 0.4:
	set(v):
		car_dirt = v
		_queue()
@export var color := Color("7a2f2a"):
	set(v):
		color = v
		_queue()
@export var new_color := Color("7a2f2a"):
	set(v):
		new_color = v
		_queue()
@export_range(0, 6) var dents := 0:
	set(v):
		dents = v
		_queue()
@export_enum("no", "shade", "other") var mismatch := "no":
	set(v):
		mismatch = v
		_queue()
@export_range(0.0, 1.0) var flake := 0.0:
	set(v):
		flake = v
		_queue()
@export_range(0.0, 1.0) var wear := 0.3:
	set(v):
		wear = v
		_queue()
@export_range(0.0, 1.0) var rain := 0.0:
	set(v):
		rain = v
		_queue()
@export_group("State")
@export var show_state := false:
	set(v):
		show_state = v
		_queue()
@export_enum("none", "rust", "filler", "primer", "old", "coat", "gloss", "dirt", "scratch", "wet") var ramp := "none":
	set(v):
		ramp = v
		_queue()
@export_range(0.0, 1.0) var rust := 0.0:
	set(v):
		rust = v
		_queue()
@export_range(0.0, 1.0) var filler := 0.0:
	set(v):
		filler = v
		_queue()
@export_range(0.0, 1.0) var primer := 1.0:
	set(v):
		primer = v
		_queue()
@export_range(0.0, 1.0) var old := 1.0:
	set(v):
		old = v
		_queue()
@export_range(0.0, 1.0) var coat := 0.0:
	set(v):
		coat = v
		_queue()
@export_range(0.0, 1.0) var gloss := 0.8:
	set(v):
		gloss = v
		_queue()
@export_range(0.0, 1.0) var dirt := 0.0:
	set(v):
		dirt = v
		_queue()
@export_range(0.0, 1.0) var scratch := 0.0:
	set(v):
		scratch = v
		_queue()
@export_range(0.0, 1.0) var wet := 0.0:
	set(v):
		wet = v
		_queue()

const CHANNELS: Array[String] = ["rust", "filler", "primer", "old", "coat", "gloss", "dirt", "scratch"]
const LOOKS := {   # sky top, sky at the horizon, ground, light: turn, color, strength, sky strength
	"sun": ["5f86ad", "c9d3d6", "6b675f", Vector3(-38, 62, 0), "fff1dc", 1.35, 0.75],
	"overcast": ["98a5ae", "ccd2d3", "6a6965", Vector3(-70, 40, 0), "e8eef2", 0.45, 1.0],
	"lamp": ["0c0e11", "17191c", "15130f", Vector3(-70, 40, 0), "ffb469", 0.0, 0.5],
	"studio": ["4c5358", "5d656b", "3a3d40", Vector3(-50, 70, 0), "ffffff", 0.6, 1.0],
}

var body: BodySurface
var panels: Node3D
var _late := false

func _ready() -> void:
	build()

func _queue() -> void:
	if not _late and is_inside_tree():
		_late = true
		build.call_deferred()

## A car dictionary like the rules make them, from the sliders.
func car() -> Dictionary:
	var hurt := []
	for i in dents:
		hurt.append({"seed": seed_value + i * 77, "size": 0.16 + 0.05 * (i % 3), "out": 0.0})
	return {"seed": seed_value, "color": "#" + color.to_html(false), "body": {"rustLevel": rust_level, "cover": cover, "dirt": car_dirt, "mismatch": null if mismatch == "no" else mismatch,
		"mismatchHex": "#c9b458" if mismatch == "other" else null, "dents": hurt, "metrics": null, "map": null, "paint": "#" + new_color.to_html(false), "metallic": flake}}

func build() -> void:
	_late = false
	_light_up()
	if panels:
		panels.free()
	panels = (load(model) as PackedScene).instantiate() if model else BenchMesh.car()
	add_child(panels)
	if model:
		for n in panels.find_children("col_*", "", true, false):          # shapes to bump into, not to look at
			n.visible = false
		CarMaterials.dress(panels, {"dirt": car_dirt * 0.7, "wear": clampf(rust_level, 0.05, 1.0)})
	body = null
	if not show_state:
		body = BodySurface.dress(panels, car(), {"key": model.get_file().get_basename() if model else "bench"})
		body.material.set_shader_parameter("wear", wear)
		body.set_rain(rain)
		return
	# One texel per step of the ramp; the shader does the rest.
	var m := (load("res://shaders/car_paint.tres") as ShaderMaterial).duplicate() as ShaderMaterial
	var im: Array[Image] = []
	for k in 3:
		im.append(Image.create_empty(256, 8, false, Image.FORMAT_RGBA8))
	for x in 256:
		var s := {"rust": rust, "filler": filler, "primer": primer, "old": old, "coat": coat, "gloss": gloss, "dirt": dirt, "scratch": scratch, "wet": wet}
		if ramp != "none":
			s[ramp] = clampf(x / 154.0, 0.0, 1.0)       # the door is the first 60 % of the atlas
		for y in 8:
			im[0].set_pixel(x, y, Color(s.rust, s.filler, s.primer, s.old))
			im[1].set_pixel(x, y, Color(s.coat, s.gloss, s.dirt, s.scratch))
			im[2].set_pixel(x, y, Color(color.r, color.g, color.b, s.wet))
	for k in 3:
		m.set_shader_parameter(["state_a", "state_b", "state_c"][k], ImageTexture.create_from_image(im[k]))
	m.set_shader_parameter("has_state", true)
	m.set_shader_parameter("base_color", color)
	m.set_shader_parameter("metallic_flake", flake)
	m.set_shader_parameter("wear", wear)
	m.set_shader_parameter("rain", rain)
	for mi in panels.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).set_surface_override_material(0, m)

## Runs a tool along the door in even strokes, as a careful person would. `box` is the part of the door, front to back and bottom to top, 0..1.
func work(tool: String, box := Rect2(0, 0, 1, 1), seconds := 6.0, o := {}) -> void:
	var r: float = o.get("radius", BodySurface.RADIUS[tool])
	var rows := maxi(1, ceili(box.size.y * 0.67 / (r * 0.8)))
	var steps := maxi(4, int(seconds * 60.0 / rows))
	for j in rows:
		for i in steps:
			var u := box.position.x + box.size.x * i / (steps - 1.0)
			var v := box.position.y + box.size.y * ((j + 0.5) / rows)
			body.stroke(tool, body.hit(Vector3(2.0, lerpf(0.26, 0.93, v), lerpf(-0.55, 0.50, u if j % 2 == 0 else box.position.x * 2.0 + box.size.x - u)), Vector3.LEFT, 3.0), 1.0 / 60.0, o)
		body.lift()

func _light_up() -> void:
	var l: Array = LOOKS[light]
	var env: Environment = $World.environment
	var sky := env.sky.sky_material as ProceduralSkyMaterial
	sky.sky_top_color = Color(l[0]); sky.sky_horizon_color = Color(l[1]); sky.ground_horizon_color = Color(l[1]).lerp(Color(l[2]), 0.6); sky.ground_bottom_color = Color(l[2])
	sky.sky_energy_multiplier = l[6]; sky.ground_energy_multiplier = l[6]
	$Sun.rotation_degrees = l[3]; $Sun.light_color = Color(l[4]); $Sun.light_energy = l[5]; $Sun.visible = l[5] > 0.0
	$Lamp.visible = light == "lamp"
	$Tube.visible = light == "lamp"
	$Panels.visible = light == "studio"
	$Yard/Windows.visible = light != "lamp"
	$Mirror.update_mode = ReflectionProbe.UPDATE_ONCE
	$Mirror.position.y = 1.0 + randf() * 0.001              # moving a probe is what makes it look again
