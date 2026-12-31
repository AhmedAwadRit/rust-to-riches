class_name ToolFx
extends Node3D
## What flies off when a tool meets a panel. One scene a kind; keep one of each and move it, never make new ones while working.
##   var fx := ToolFx.make("grind"); add_child(fx)
##   fx.aim(hit.position, hit.normal, nozzle_position); fx.run(true)      every frame while the tool works
##   fx.run(false)                                                        what is in the air still comes down
## The scenes point +Y out of the panel and +X the way things are thrown.

const SCENES := {"grind": "sparks", "sand": "dust", "fill": "dust", "prime": "spray", "spray": "spray", "wash": "water", "polish": "foam", "foam": "foam", "sparks": "sparks", "dust": "dust", "water": "water"}

@export var tinted := false                ## takes the color of the paint
@export var from_nozzle: Array[NodePath] = []   ## these start at the nozzle and fly to the panel
@export var glow := 0.0                    ## how bright the light at the contact is
@export var share := 1.0 : set = set_share  ## fewer particles for weak computers

var on := false
var _parts: Array[GPUParticles3D] = []
var _light: OmniLight3D
var _jet: MeshInstance3D
var _t := 0.0

static func make(tool: String) -> ToolFx:
	return (load("res://shaders/fx/%s.tscn" % SCENES.get(tool, tool)) as PackedScene).instantiate() as ToolFx

func _ready() -> void:
	for n in get_children():
		if n is GPUParticles3D:
			_parts.append(n)
			n.emitting = false
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # see Car._cloud
		elif n is OmniLight3D:
			_light = n
			n.visible = false
		elif n is MeshInstance3D:
			_jet = n
			n.visible = false
	set_share(share)
	set_process(false)

func set_share(v: float) -> void:
	share = clampf(v, 0.05, 1.0)
	for p in _parts:
		p.amount_ratio = share

func set_color(c: Color) -> void:
	c = c.lerp(Color.WHITE, 0.35)              # fine droplets scatter light, so mist is paler than the paint it is made of
	if tinted:
		for p in _parts:
			(p.process_material as ParticleProcessMaterial).color = Color(c, (p.process_material as ParticleProcessMaterial).color.a)

func aim(at: Vector3, normal: Vector3, nozzle := Vector3.INF, throw := Vector3.ZERO) -> void:
	var y := normal.normalized()
	var x := throw - y * throw.dot(y)
	if x.length_squared() < 1e-6:
		# A disc turning clockwise throws down and to the side; on a flat roof any way will do.
		x = (Vector3.DOWN * 0.75 + Vector3.UP.cross(y) * 0.65) if absf(y.y) < 0.9 else Vector3.RIGHT
		x -= y * x.dot(y)
	x = x.normalized()
	global_transform = Transform3D(Basis(x, y, x.cross(y)), at + y * 0.004)
	if nozzle == Vector3.INF:
		return
	var way := at - nozzle
	var far := maxf(way.length(), 0.02)
	var turn := Basis.looking_at(way / far, Vector3.UP if absf(way.y / far) < 0.95 else Vector3.RIGHT)
	for path in from_nozzle:
		var n := get_node(path) as Node3D
		n.global_transform = Transform3D(turn, nozzle)
		if n is GPUParticles3D:
			var m := (n as GPUParticles3D).process_material as ParticleProcessMaterial
			(n as GPUParticles3D).lifetime = clampf(far / maxf(m.initial_velocity_min, 0.1), 0.03, 0.6)
		else:
			n.scale = Vector3(far, far, far)

func run(v: bool) -> void:
	if on == v:
		return
	on = v
	for p in _parts:
		p.emitting = v
	if _light:
		_light.visible = v
	if _jet:
		_jet.visible = v
	set_process(v and _light != null)

func _process(dt: float) -> void:
	_t += dt
	_light.light_energy = glow * (0.75 + 0.25 * sin(_t * 71.0) * sin(_t * 43.0) + 0.2 * sin(_t * 131.0))
