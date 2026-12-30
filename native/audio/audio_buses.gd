class_name AudioBuses
## The mixer: Master and one bus per kind of sound. Made in code so nothing depends on a bus layout file.

const NAMES: Array[String] = ["Music", "Ambience", "Engines", "Tools", "Interface", "Voices"]
const ROOMY: Array[String] = ["Engines", "Tools", "Voices"]        ## these get the room's echo
const OUTSIDE: Array[String] = ["Engines", "Tools", "Voices", "Ambience"] ## these are muffled when you sit in a closed car
const MAKEUP := 5.0 ## dB before the limiter. The files leave headroom, this takes some of it back.

## How a place answers. room and damp: 0..1. wet: how much of it. muffle: cutoff in Hz, 0 for none.
const SPACES := {
	"outside": {"room": 0.35, "damp": 0.9, "wet": 0.015, "muffle": 0.0},
	"garage": {"room": 0.52, "damp": 0.55, "wet": 0.13, "muffle": 0.0},
	"hall": {"room": 0.82, "damp": 0.45, "wet": 0.22, "muffle": 0.0},
	"office": {"room": 0.22, "damp": 0.8, "wet": 0.07, "muffle": 0.0},
	"car": {"room": 0.10, "damp": 0.95, "wet": 0.02, "muffle": 1100.0},
}

static func ensure() -> void:
	for n in NAMES:
		if AudioServer.get_bus_index(n) < 0:
			var i := AudioServer.bus_count
			AudioServer.add_bus(i)
			AudioServer.set_bus_name(i, n)
			AudioServer.set_bus_send(i, "Master")
	for n in OUTSIDE:
		if _effect(n, "AudioEffectLowPassFilter") == null:
			var f := AudioEffectLowPassFilter.new()
			f.cutoff_hz = 20000.0
			_add(n, f)
			AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index(n), AudioServer.get_bus_effect_count(AudioServer.get_bus_index(n)) - 1, false)
	for n in ROOMY:
		if _effect(n, "AudioEffectReverb") == null:
			var r := AudioEffectReverb.new()
			r.dry = 1.0
			r.wet = 0.0
			r.hipass = 0.12
			r.predelay_msec = 14.0
			r.predelay_feedback = 0.0
			r.spread = 0.9
			_add(n, r)
	if _effect("Master", "AudioEffectHardLimiter") == null:
		var l := AudioEffectHardLimiter.new()
		l.pre_gain_db = MAKEUP
		l.ceiling_db = -1.0
		l.release = 0.12
		_add("Master", l)

static func _add(bus: String, e: AudioEffect) -> void:
	AudioServer.add_bus_effect(AudioServer.get_bus_index(bus), e)

static func _effect(bus: String, kind: String) -> AudioEffect:
	var b := AudioServer.get_bus_index(bus)
	for i in AudioServer.get_bus_effect_count(b):
		if AudioServer.get_bus_effect(b, i).is_class(kind):
			return AudioServer.get_bus_effect(b, i)
	return null

## 0..1 as a person means it: half the slider sounds about half as loud.
static func set_volume(bus: String, v: float) -> void:
	var b := AudioServer.get_bus_index(bus)
	if b < 0:
		return
	v = clampf(v, 0.0, 1.0)
	AudioServer.set_bus_mute(b, v < 0.005)
	AudioServer.set_bus_volume_db(b, linear_to_db(maxf(v * v, 0.00001)))

static func volume(bus: String) -> float:
	var b := AudioServer.get_bus_index(bus)
	return 0.0 if b < 0 or AudioServer.is_bus_mute(b) else sqrt(db_to_linear(AudioServer.get_bus_volume_db(b)))

## Moves the mixer from one place to the next. k: 0..1.
static func blend(from: Dictionary, to: Dictionary, k: float) -> void:
	for n in ROOMY:
		var r: AudioEffectReverb = _effect(n, "AudioEffectReverb")
		r.room_size = lerpf(from.room, to.room, k)
		r.damping = lerpf(from.damp, to.damp, k)
		r.wet = lerpf(from.wet, to.wet, k)
	var a: float = from.muffle if from.muffle > 0.0 else 20000.0
	var z: float = to.muffle if to.muffle > 0.0 else 20000.0
	for n in OUTSIDE:
		var b := AudioServer.get_bus_index(n)
		for i in AudioServer.get_bus_effect_count(b):
			var f := AudioServer.get_bus_effect(b, i) as AudioEffectLowPassFilter
			if f:
				f.cutoff_hz = exp(lerpf(log(a), log(z), k))
				AudioServer.set_bus_effect_enabled(b, i, f.cutoff_hz < 18000.0)
