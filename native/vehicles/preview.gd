extends Node3D
## One car on a studio floor, dressed the way the game dresses it. Opens in the editor or from tools/shot.gd; look.gd takes a whole set of pictures of it.

@export var model := "pico"
@export_range(0.0, 1.0) var rough := 0.0     ## how badly it was treated: 0 a clean one, 1 a wreck
@export var with_engine := true
@export var open: Array[String] = []         ## hood, hatch, door_l, door_r, glovebox, fuel
@export var seed_value := 7
var car: Node3D

func _ready() -> void:
	_studio()
	var d: Dictionary = SimCar.create(SimRng.make(seed_value), model, "show", rough)
	if rough <= 0.0:
		d.color = "#c8443a"
		d.body.merge({"rustLevel": 0.0, "dirt": 0.0, "cover": 0.0, "mismatch": false, "paint": null}, true)
		d.body.erase("map")
	car = Car.make(d)
	add_child(car)
	if with_engine:
		car.add_engine()
	for id in open:
		car.set_open(id, true, true)

func _studio() -> void:
	var e := Environment.new()
	var sky := Sky.new()
	var s := ShaderMaterial.new()
	s.shader = Shader.new()
	# A big bright ceiling panel, two long wall lights and a dark horizon: enough to show every dent.
	s.shader.code = "shader_type sky;
uniform float stripes = 0.0;
float box(vec2 p, vec2 c, vec2 h) { vec2 d = abs(p - c) - h; return 1.0 - smoothstep(0.0, 0.05, max(d.x, d.y)); }
void sky() {
	vec3 d = EYEDIR; vec3 c = mix(vec3(0.16, 0.165, 0.175), vec3(0.42, 0.44, 0.47), smoothstep(-0.05, 0.9, d.y));
	if (d.y < 0.0) c = mix(vec3(0.16, 0.165, 0.175), vec3(0.09, 0.088, 0.085), smoothstep(0.0, -0.25, d.y));
	if (d.y > 0.02) { vec2 p = d.xz / d.y; c += vec3(2.6, 2.55, 2.45) * box(p, vec2(0.0), vec2(0.7, 1.7)); }
	c += vec3(1.1, 1.12, 1.15) * smoothstep(0.93, 0.95, abs(d.x)) * step(0.06, d.y) * step(d.y, 0.34);
	if (stripes > 0.5 && d.y > -0.4) c = vec3(step(0.5, fract(d.y * 9.0))) * 1.3;
	COLOR = c;
}"
	sky.sky_material = s
	sky.radiance_size = Sky.RADIANCE_SIZE_1024
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("565a5e")
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 0.6
	e.ssao_enabled = true
	e.ssao_radius = 0.35
	e.ssil_enabled = true
	var w := WorldEnvironment.new()
	w.name = "Studio"
	w.environment = e
	add_child(w)
	for d: Array in [[Vector3(-58, 32, 0), 1.5, true], [Vector3(-24, -145, 0), 0.45, false]]:
		var l := DirectionalLight3D.new()
		l.rotation_degrees = d[0]
		l.light_energy = d[1]
		l.shadow_enabled = d[2]
		l.light_angular_distance = 2.0
		l.directional_shadow_max_distance = 14.0
		add_child(l)
	var f := MeshInstance3D.new()
	f.name = "Floor"
	var p := PlaneMesh.new()
	p.size = Vector2(30, 30)
	f.mesh = p
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("5c5b59")
	m.roughness = 0.75
	f.material_override = m
	add_child(f)

func stripes(on: bool) -> void:
	(($Studio as WorldEnvironment).environment.sky.sky_material as ShaderMaterial).set_shader_parameter("stripes", 1.0 if on else 0.0)
