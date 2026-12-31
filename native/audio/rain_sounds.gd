extends Node
## What the rain sounds like from where you are. The weather says how hard it rains (`rain`) and how wet the ground is (`wet`), 0 to 1 each;
## ears.gd knows whether you are in the shop, in a car or outside. Sfx makes this node when the weather comes (`Sfx.weather(node)`).
## Nobody calls anything else: a few times a second mix() says how loud each bed has to be, and the beds glide there.

const Ears := preload("res://audio/ears.gd")
const QUIET := -48.0      ## dB. A bed below this is not played at all
const TAPS := 0.40        ## rain this hard is single taps on the roof ...
const DRUMS := 0.75       ## ... and from here on one drumming
const EDGE_Z := 0.42      ## in the garage's own space: drops fall from the upper edge of a gate, on the street's side of the shutter
const EDGE_WIDTH := 3.4
const DRY := 0.5          ## nothing falls from the edge any more, only the ground is still wet
const DRIPS := 4.0        ## drops a second right after the rain, all three gates together
const NEAR_EDGE := 17.0
const LISTEN := 5.0       ## dB the rain steps back while somebody talks to you

var of: Node              ## the weather
var beds := {}            ## what -> the loop, as Sfx keeps them
var _sfx: Node
var _want := {}
var _look := 0.0
var _drop := 0.0

func _ready() -> void:
	_sfx = get_parent()

func _exit_tree() -> void:
	EngineVoice.wet = 0.0

func _process(dt: float) -> void:
	var there := is_instance_valid(of) and of.is_inside_tree()
	var rain := clampf(of.rain, 0.0, 1.0) if there else 0.0
	var wet := clampf(of.wet, 0.0, 1.0) if there else 0.0
	EngineVoice.wet = wet
	_look -= dt
	if _look <= 0.0:
		_look = Ears.LOOK
		_want = mix(rain)
		if beds.has("gate") and _want.gate > QUIET:
			var p: Node3D = beds.gate.player
			p.global_position = _gate().at
	for what: String in _want:
		_bed(what, _want[what], dt)
	if not get_tree().paused:
		_drip(rain, wet, dt)

# ---------- how loud ----------

## Rain ten times as hard is 15 dB louder.
static func strength(rain: float) -> float:
	return 15.0 * log(rain) / log(10.0) if rain > 0.01 else -99.0

## dB for every bed, on top of its level in the table. Walls, shutters and car doors come after this, in ears.gd.
func mix(rain: float) -> Dictionary:
	var out := {"ground": -99.0, "gate": -99.0, "drums": -99.0, "taps": -99.0, "car": -99.0}
	var s := strength(rain) - (LISTEN if _sfx._talk.talking() else 0.0)
	if s < QUIET:
		return out
	var seat := Ears.seat()
	var gate := _gate()
	# In the shop the street comes in at the gate, from where the gate is. What is left of the bed is what fills the room and gets through the wall.
	out.ground = s - (10.0 * Ears.gap() if Ears.inside else 0.0)
	if Ears.inside and gate.open > 0.0:
		out.gate = s + _power(gate.open)
	# The roof is over your head in there. From the street you hear its upper side, less and less the further you go.
	var roof := s if Ears.inside else s - 9.0 - 1.6 * _away()
	if not _garage_stands():
		roof = -99.0
	var hard := smoothstep(TAPS, DRUMS, rain)
	out.drums = roof + _power(lerpf(0.06, 1.0, hard))
	out.taps = roof + _power(1.0 - hard * 0.85)
	# A car in the shop stands dry, and an open top has nothing to drum on.
	if seat and not Ears.in_room(seat.to_global(seat.spots.eye)):
		var top: float = seat.hinges.top.at if seat.hinges.has("top") else 0.0
		out.car = s - 14.0 * clampf(top, 0.0, 1.0)
	return out

static func _power(share: float) -> float:
	return 10.0 * log(maxf(share, 1e-5)) / log(10.0)

func _garage_stands() -> bool:
	return is_instance_valid(Ears._garage) and Ears._garage.is_inside_tree()

## Meters from your ears to the building.
func _away() -> float:
	var cam := get_viewport().get_camera_3d()
	if cam == null or not _garage_stands():
		return 99.0
	var p: Vector3 = Ears._garage.to_local(cam.global_position)
	return p.distance_to(p.clamp(Ears._room.position, Ears._room.end))

## Where the street comes in, all open shutters together: the nearer one counts for more.
func _gate() -> Dictionary:
	var out := {"open": 0.0, "at": Vector3.ZERO}
	var cam := get_viewport().get_camera_3d()
	if cam == null or not _garage_stands():
		return out
	var sum := 0.0
	var open: Array = Ears._garage.shutters
	for i in open.size():
		var n := Ears._garage.get_node_or_null("building/shutter_%d" % (i + 1)) as Node3D
		if n and open[i] > 0.0:
			var at := n.global_position + Vector3.UP * 1.2
			var w: float = open[i] / maxf(at.distance_squared_to(cam.global_position), 4.0)
			out.at += at * w
			sum += w
			out.open += open[i]
	if sum > 0.0:
		out.at /= sum
	out.open = minf(out.open, 1.0)
	return out

# ---------- the beds ----------

const FILES := {"ground": ["rain_ground", "street"], "gate": ["rain_ground", "hall"], "drums": ["rain_roof", "hall"], "taps": ["rain_roof_light", "hall"], "car": ["rain_car", ""]}

func _bed(what: String, db: float, dt: float) -> void:
	var b: Dictionary = beds.get(what, {})
	if b.is_empty():
		if db < QUIET:
			return
		var id: String = FILES[what][0]
		var s := SoundBank.pick(id)
		if s == null:
			return
		var at: Vector3 = _gate().at if what == "gate" else Vector3.INF
		b = _sfx._loop_voice(id, SoundBank.entry(id), s, at, maxf(db, QUIET), 0.0, 2.5, -1.0, FILES[what][1])
		beds[what] = b
	b.db += (maxf(db, QUIET - 6.0) - b.db) * (1.0 - exp(-dt * 6.0))
	b.goal = 0.0 if db < QUIET else 1.0
	_sfx._fade(b, dt)
	if b.goal == 0.0 and b.gain <= 0.0:
		b.player.stop()
		_sfx._pool[b.player].loop = false
		beds.erase(what)

# ---------- single drops ----------

## How many fall in a second. While it still rains they are there too, only you hardly hear them.
static func drips(wet: float) -> float:
	return DRIPS * pow(clampf((wet - DRY) / (1.0 - DRY), 0.0, 1.0), 1.5)

func _drip(rain: float, wet: float, dt: float) -> void:
	var rate := drips(wet)
	if rate <= 0.0:
		_drop = 0.0
		return
	_drop -= dt * rate
	if _drop > 0.0:
		return
	_drop = -log(maxf(randf(), 1e-4)) # no rhythm: the gaps are as uneven as real ones
	var cam := get_viewport().get_camera_3d()
	if cam == null or not _garage_stands():
		return
	var gate := Ears._garage.get_node_or_null("building/shutter_%d" % (1 + randi() % maxi(Ears._garage.shutters.size(), 1))) as Node3D
	if gate == null:
		return
	var at := Ears._garage.to_global(Vector3(Ears._garage.to_local(gate.global_position).x + (randf() - 0.5) * EDGE_WIDTH, 0.05, EDGE_Z))
	if at.distance_to(cam.global_position) < NEAR_EDGE:
		_sfx.play("rain_drip", at, randf_range(-5.0, 0.0) - 5.0 * minf(rain * 2.0, 1.0))
