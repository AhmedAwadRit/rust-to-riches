extends RefCounted
## Every sound in the table loads, plays, can be heard, does not clip and is not too long. The players and the engine do what they say.

const T := preload("res://tests/t.gd")
const Player := preload("res://audio/sfx.gd")
const USED := ["tool_ratchet", "tool_impact", "tool_screwdriver", "bolt_crack", "bolt_spin", "bolt_snap", "bolt_round", "part_off", "part_seat", "part_down", "ui_move", "ui_select",
	"ui_back", "ui_confirm", "ui_refuse", "ui_notify", "hood_open", "hood_close", "door_open", "door_close", "shutter_loop", "switch", "cash"]

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

## Decodes with Godot's own mixer, so this hears what the player hears, compression included. x: peak, y: rms, z: last sample.
func _hear(s: AudioStream, seconds: float, stride := 1) -> Vector3:
	var p := s.instantiate_playback()
	p.start(0.0)
	var peak := 0.0
	var sum := 0.0
	var last := 0.0
	var n := 0
	var left := int(minf(seconds, s.get_length()) * 44100.0)
	while left > 0:
		var block := p.mix_audio(1.0, mini(left, 8192))
		if block.is_empty():
			break
		for i in range(0, block.size(), stride):
			var a := maxf(absf(block[i].x), absf(block[i].y))
			peak = maxf(peak, a)
			sum += a * a
			last = a
			n += 1
		left -= block.size()
	return Vector3(peak, sqrt(sum / maxi(n, 1)), last)

func test_table_is_complete() -> void:
	var t := SoundBank.table()
	T.check(t.size() > 120, "the table has %d sounds" % t.size())
	for id: String in USED:
		T.check(t.has(id), "%s is used by other code" % id)
	for id: String in t:
		var e: Dictionary = t[id]
		T.check(e.bus in AudioBuses.NAMES, "%s: bus %s" % [id, e.bus])
		T.check(e.db <= 0.0 and e.db > -40.0, "%s: level %s" % [id, e.db])
		T.check(e.far == 0.0 or e.far > e.near, "%s: far beyond near" % id)
		for k in ["start", "stop"]:
			T.check(not e.has(k) or t.has(e[k]), "%s: %s sound exists" % [id, k])
		for v: Dictionary in e.get("events", []):
			T.check(t.has(v.id), "%s: event %s exists" % [id, v.id])
	for surface in ["concrete", "oily", "metal", "wood", "asphalt", "grass"]:
		for gait in ["walk", "run", "crouch"]:
			T.check(t.has("step_%s_%s" % [surface, gait]), "steps: %s %s" % [surface, gait])

func test_every_sound_can_be_heard() -> void:
	var t := SoundBank.table()
	for id: String in t:
		var e: Dictionary = t[id]
		for f: String in e.files:
			var s := SoundBank.stream(f)
			if not T.check(s != null, "%s loads" % f):
				continue
			T.check(s.get_length() > 0.005 and s.get_length() <= e.max_s * 1.02, "%s: %.2f s, at most %.2f" % [f, s.get_length(), e.max_s])
			var h := _hear(s, 3.0, 1 if s.get_length() < 1.0 else 3)
			T.check(h.x > 0.05, "%s is silent (peak %.3f)" % [f, h.x])
			T.check(h.y > 0.003, "%s is too quiet (rms %.4f)" % [f, h.y])
			T.check(h.x < 0.985, "%s clips (peak %.3f)" % [f, h.x])
			if e.get("loop", false):
				T.check(s.loop if s is AudioStreamOggVorbis else s.loop_mode == AudioStreamWAV.LOOP_FORWARD, "%s loops" % f)
			else:
				T.check(s is AudioStreamWAV and s.loop_mode == AudioStreamWAV.LOOP_DISABLED, "%s does not loop" % f)
				if s.get_length() < 3.0:
					T.check(h.z < 0.03, "%s ends in a click (%.3f)" % [f, h.z])

## Plays the long beds and songs across their loop point, as the game will decode them. An encoder can spoil the last samples, and then they tick.
func test_long_loops_close_without_a_tick() -> void:
	var t := SoundBank.table()
	for id: String in t:
		for f: String in t[id].files:
			if not f.ends_with(".ogg"):
				continue
			var s := SoundBank.stream(f) as AudioStreamOggVorbis
			if not T.check(s != null, "%s loads" % f):
				continue
			var p := s.instantiate_playback()
			p.start(s.get_length() - 0.5)
			var x := p.mix_audio(1.0, 44100) # half a second on each side
			T.check(p.get_loop_count() == 1, "%s came round %d times" % [f, p.get_loop_count()])
			var steps := PackedFloat32Array()
			for i in range(1, x.size()):
				steps.append(absf(x[i].x + x[i].y - x[i - 1].x - x[i - 1].y))
			var at := roundi(0.5 * AudioServer.get_mix_rate())
			var worst := 0.0
			for i in range(maxi(at - 200, 0), mini(at + 200, steps.size())):
				worst = maxf(worst, steps[i])
			steps.sort()
			var usual := steps[int(steps.size() * 0.99)]
			T.check(worst < usual * 3.0, "%s ticks where it loops: a step %.1f times the usual" % [f, worst / maxf(usual, 1e-6)])
			if OS.has_environment("RTR_SEAMS"):
				print("seam %s %.2f" % [f, worst / maxf(usual, 1e-6)])

func test_engine_loops_are_whole_cycles() -> void:
	var info := EngineVoice.info()
	for kind: String in info.kinds:
		for layer: String in info.kinds[kind]:
			for r: float in info.kinds[kind][layer]:
				var id := "%s_%s_%d" % [kind, layer, r]
				var s := SoundBank.stream("engine/%s.wav" % id) as AudioStreamWAV
				if not T.check(s != null, "%s loads" % id):
					continue
				T.check(info.level.has(id), "%s has a level" % id)
				var h := _hear(s, 1.0, 5)
				T.check(h.x > 0.1 and h.x < 0.985, "%s: peak %.3f" % [id, h.x])
				if not layer.begins_with("crank"):
					var turns := s.get_length() * s.mix_rate / 44100.0 * r / 120.0
					T.near(turns, roundf(turns), "%s holds whole cycles" % id, 0.002)

func test_no_variation_twice_in_a_row() -> void:
	for id in ["tool_ratchet", "bolt_drop", "step_concrete_walk", "ui_select"]:
		var last: AudioStream = null
		for i in 60:
			var s := SoundBank.pick(id)
			T.check(s != last, "%s repeats itself" % id)
			last = s

func _sfx() -> Node:
	var s: Node = Player.new()
	_tree().root.add_child(s)
	return s

func test_players() -> void:
	var s := _sfx()
	for bus in AudioBuses.NAMES:
		T.check(AudioServer.get_bus_index(bus) > 0, "bus %s" % bus)
	T.check(s.play("bolt_crack", Vector3(1, 0, 0)) > 0.1, "a known sound plays")
	T.check(s.play("no_such_sound") == 0.0, "an unknown one does not")
	OS.delay_msec(40) # a slow frame is still one frame
	T.check(s.play("bolt_crack", Vector3(1, 0, 0)) == 0.0, "twice in one frame is once")
	for i in 80:
		s.play(["bolt_drop", "clip", "cash", "coins", "paper", "stamp", "pen"][i % 7], Vector3(i, 0, 0))
		s._when.clear()
	T.check(s.get_node("World").get_child_count() <= 28, "voices are pooled: %d" % s.get_node("World").get_child_count())
	var h: int = s.loop("grinder_free", Vector3.ZERO)
	T.check(h > 0 and s.playing(h), "a loop has a handle")
	s.swap(h, "grinder_loop")
	T.check(s._loops[h].id == "grinder_loop", "swap keeps the handle")
	for i in 30:
		s._process(0.05)
	T.near(s._loops[h].gain, 1.0, "it fades in")
	s.stop(h)
	T.check(not s.playing(h), "and stops")
	for i in 10:
		s._process(0.05)
	T.check(s._leaving.is_empty(), "nothing hangs on")
	s.footstep("oily_concrete", 1.0)
	s.footstep("wood", "crouch")
	s.ambience("garage_night")
	s.ambience("harbor", 0.1)
	for i in 80:
		s._process(0.05)
	T.check(s._place.id == "harbor" and s._leaving.is_empty(), "places crossfade")
	s.set_bus_volume("Tools", 0.5)
	T.near(s.get_bus_volume("Tools"), 0.5, "volume reads back", 0.01)
	s.set_bus_volume("Tools", 0.0)
	T.check(AudioServer.is_bus_mute(AudioServer.get_bus_index("Tools")), "zero is silence")
	s.set_bus_volume("Tools", 1.0)
	s.space("garage", 0.01)
	s.queue_free()
	await _tree().process_frame

func test_engine_starts_runs_and_stops() -> void:
	for kind in ["i2", "i4", "i6", "v8"]:
		var v := EngineVoice.new()
		v.layout = kind
		_tree().root.add_child(v)
		var heard := [0, 0]
		v.caught.connect(func() -> void: heard[0] += 1)
		v.stopped.connect(func() -> void: heard[1] += 1)
		var wait := v.start()
		T.check(wait > 0.5 and wait < 1.5, "%s catches in %.2f s" % [kind, wait])
		for i in 200:
			v._process(0.02)
		T.check(v.state == EngineVoice.State.RUNNING and heard[0] == 1, "%s runs" % kind)
		T.near(v.current_rpm(), v.idle_rpm(), "%s idles" % kind, 40.0)
		v.rpm = 4200.0
		v.load = 1.0
		for i in 100:
			v._process(0.02)
		T.near(v.current_rpm(), 4200.0, "%s revs" % kind, 60.0)
		v.turn_off()
		for i in 40:
			v._process(0.02)
		T.check(v.state == EngineVoice.State.OFF and heard[1] == 1, "%s stops" % kind)
		v.queue_free()
	await _tree().process_frame

## Loudest thing that can be heard from an engine right now, starter included.
func _loudest(v: EngineVoice) -> float:
	var best := -99.0
	for id: String in v._steady:
		if v._steady[id].playing:
			best = maxf(best, v._steady[id].volume_db)
	for g: Dictionary in v._groups.values():
		if g.player.playing:
			for l: Dictionary in g.layers:
				for db: float in l.now:
					best = maxf(best, g.player.volume_db + db)
	return best

## From the starter to idle, and while a fault is repaired with the engine on, there is never a hole.
func test_engine_never_drops_out() -> void:
	for faults: Array in [[], ["battery"], ["bigEnd", "belt"]]:
		var v := EngineVoice.new()
		v.set_faults_from(faults)
		_tree().root.add_child(v)
		v.start()
		var quietest := 0.0
		var both := false
		for i in 260:
			v._process(0.02)
			if i > 5:
				quietest = minf(quietest, _loudest(v))
			for id: String in v._steady:
				both = both or (v.running() and "_crank" in id and v._steady[id].playing)
		T.check(v.state == EngineVoice.State.RUNNING, "%s runs" % [faults])
		T.check(quietest > -30.0, "%s drops to %.0f dB between key and idle" % [faults, quietest])
		T.check(both, "%s: the starter overlaps the engine" % [faults])
		var old: Array = v._groups.values().map(func(g: Dictionary) -> AudioStreamPlayer3D: return g.player)
		v.set_faults_from(["tappets"])
		T.check(old.all(func(p: AudioStreamPlayer3D) -> bool: return p.playing and not p.is_queued_for_deletion()), "%s: the old sound waits for the new" % [faults])
		T.check(_loudest(v) > -30.0, "%s: still there after a repair" % [faults])
		v.turn_off()
		for i in 60:
			v._process(0.02)
		v.start()
		v._process(0.02)
		v.turn_off()
		T.check(v._groups.values().all(func(g: Dictionary) -> bool: return not g.player.playing), "%s: nothing goes on after the key is let go" % [faults])
		v.queue_free()
	await _tree().process_frame

func test_every_audible_fault_has_a_noise() -> void:
	var v := EngineVoice.new()
	_tree().root.add_child(v)
	for symptom: String in EngineVoice.CAUSES:
		v.faults = [symptom] as Array[String]
		T.check(not v._on.is_empty(), "%s alone makes a noise" % symptom)
		for f: String in EngineVoice.CAUSES[symptom]:
			v.faults = [f] as Array[String]
			T.check(not v._on.is_empty(), "%s makes a noise" % f)
	v.faults = ["waterPump", "tick"] as Array[String]
	T.check(not v._on.has("squeal") and v._on.has("pump"), "a pump whose belt is quiet grumbles without squealing")
	v.faults = ["heatShield", "knock"] as Array[String]
	T.check(v._on.has("shield") and not v._on.has("knock"), "a loose shield is not a rod knock")
	v.faults = ["battery"] as Array[String]
	T.check(v.start() > 2.0, "a flat battery cranks for longer")
	v.queue_free()
	await _tree().process_frame
