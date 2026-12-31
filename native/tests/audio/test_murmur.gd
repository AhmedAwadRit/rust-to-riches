extends RefCounted
## People murmur in a voice of their own, as long as the mouth moves, one at a time.

const T := preload("res://tests/t.gd")
const Player := preload("res://audio/sfx.gd")
const Murmur := preload("res://audio/murmur.gd")
const LINE := "I had it since new, and it never let me down."
const ASK := "I had it since new, and it never let you down?"

class Somebody extends Node3D:
	var id := ""
	func head_point() -> Vector3:
		return global_position + Vector3(0, 1.6, 0)

var s: Node
var a: Somebody
var b: Somebody
var cam: Camera3D

func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func _open() -> void:
	s = Player.new()
	_tree().root.add_child(s)
	cam = Camera3D.new()
	_tree().root.add_child(cam)
	cam.global_position = Vector3(0, 1.6, 1.45)
	cam.make_current()
	a = Somebody.new()
	a.id = "greg_tillman"
	b = Somebody.new()
	b.id = "hana"
	for n: Node in [a, b]:
		_tree().root.add_child(n)

func _shut() -> void:
	for n: Node in [s, cam, a, b]:
		if is_instance_valid(n):
			n.queue_free()
	await _tree().process_frame

func _until(f: Callable, most: float) -> bool:
	var end := Time.get_ticks_msec() + int(most * 1000.0)
	while not f.call() and Time.get_ticks_msec() < end:
		await _tree().process_frame
	return f.call()

func _rms(x: PackedFloat32Array, from: float, to: float) -> float:
	var sum := 0.0
	var i := maxi(int(from * Murmur.RATE), 0)
	var end := mini(int(to * Murmur.RATE), x.size())
	for j in range(i, end):
		sum += x[j] * x[j]
	return sqrt(sum / maxi(end - i, 1))

func _cast() -> Array:
	var out: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/cast.json")) as Dictionary).who.values()
	return out

func test_the_game_and_the_measured_model_are_the_same() -> void:
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://tests/audio/murmur_reference.json")):
		var x := Murmur.murmur(c.voice, c.line, c.sec, c.mood, int(c.seed))
		T.check(x.size() == int(c.size), "%s: %d samples, not %d" % [c.who, x.size(), c.size])
		var worst := 0.0
		for i in c.samples.size():
			worst = maxf(worst, absf(x[i * int(c.every)] - c.samples[i]))
		T.check(worst < 0.002, "%s sounds as measured, off by %.4f" % [c.who, worst])

func test_everybody_keeps_one_voice() -> void:
	var seen := {}
	for id: String in _cast():
		var v := Murmur.voice_of(id)
		T.check(Murmur._voices.has(id), "%s has a voice" % id)
		T.check(v.pitch >= 85.0 and v.pitch <= 240.0, "%s speaks at %.0f Hz" % [id, v.pitch])
		T.check(not seen.has(str(v)), "%s sounds like nobody else" % id)
		seen[str(v)] = true
		if id != "rico_valdane":
			T.check(v.tempo < Murmur.voice_of("rico_valdane").tempo and v.bright < Murmur.voice_of("rico_valdane").bright, "Rico is quicker and brighter than %s" % id)
	T.check(Murmur.voice_of("nobody at all") == Murmur.voice_of("nobody at all"), "a stranger keeps a voice too")
	var one := Murmur.murmur(Murmur.voice_of("hana"), LINE, 1.0, "", 5)
	T.check(one == Murmur.murmur(Murmur.voice_of("hana"), LINE, 1.0, "", 5), "the same line sounds the same")

func test_as_long_as_the_mouth() -> void:
	for sec: float in [0.9, 1.4, 2.0, 2.6]:
		for id: String in ["greg_tillman", "hana", "walt_hennigan"]:
			for mood: String in ["", "angry"]:
				var x := Murmur.murmur(Murmur.voice_of(id), LINE, sec, mood, 3)
				T.check(x.size() == int(sec * Murmur.RATE), "%.1f s are %d samples" % [sec, x.size()])
				T.check(_rms(x, sec - 0.30, sec) > 0.01 and absf(x[-1]) < 0.02, "%s talks to the end of %.1f s and closes the mouth" % [id, sec])

func test_the_melody_of_a_sentence() -> void:
	for id: String in ["greg_tillman", "hana", "rico_valdane"]:
		var v := Murmur.voice_of(id)
		var ends := {}
		for text: String in [LINE, ASK]:
			var c := Murmur.plan(text, 2.3, v, "", Murmur.Dice.new(4))
			var hz: Murmur.Track = c.hz
			ends[text] = hz.v[-1] / v.pitch
			T.check(c.clauses.size() == 2 and c.clauses[0][1] == ",", "two halves with a comma: %s" % [c.clauses])
			for q: Vector2 in c.syllables:
				T.check(q.y > 0.0899 and q.y < 0.2201, "a syllable of %.0f ms" % (q.y * 1000.0))
		T.check(ends[LINE] < 0.85, "%s: a statement falls, to %.2f" % [id, ends[LINE]])
		T.check(ends[ASK] > 1.2, "%s: a question rises, to %.2f" % [id, ends[ASK]])
	var c := Murmur.plan(LINE, 2.3, Murmur.voice_of("hana"), "", Murmur.Dice.new(4))
	var first: int = 0
	for i in c.syllables.size() - 1:
		if c.syllables[i + 1].x - c.syllables[i].x - c.syllables[i].y > 0.1:
			first = i
	var gap: float = c.syllables[first].x + c.syllables[first].y
	var x := Murmur.murmur(Murmur.voice_of("hana"), LINE, 2.3, "", 4)
	T.check(_rms(x, gap + 0.04, gap + 0.12) < _rms(x, 0.0, 2.3) * 0.06, "a comma is a pause")
	T.check(Murmur.clauses("$4,200, from the garage.")[0] == [4, ","], "a comma inside a number is not: %s" % [Murmur.clauses("$4,200, from the garage.")])

func test_angry_is_shorter_and_harder() -> void:
	var v := Murmur.voice_of("greg_tillman")
	var calm := Murmur.plan(LINE, 2.3, v, "", Murmur.Dice.new(4))
	var angry := Murmur.plan(LINE, 2.3, v, "angry", Murmur.Dice.new(4))
	T.check(angry.syllables.size() > calm.syllables.size(), "%d syllables against %d" % [angry.syllables.size(), calm.syllables.size()])

func test_nobody_is_too_loud() -> void:
	var low := 9.0
	var high := 0.0
	var peak := 0.0
	var i := 0
	for id: String in _cast():
		i += 1
		var x := Murmur.murmur(Murmur.voice_of(id), LINE, 1.2, ["", "angry", "happy", "annoyed", "shocked"][i % 5], i)
		var r := _rms(x, 0.0, 1.2)
		low = minf(low, r)
		high = maxf(high, r)
		for q in x:
			peak = maxf(peak, absf(q))
	T.check(peak < 0.87, "no clipping: the highest peak is %.2f" % peak)
	T.check(linear_to_db(high / low) < 4.0, "everybody is as loud as the others: %.1f dB apart" % linear_to_db(high / low))

func test_one_at_a_time() -> void:
	_open()
	a.global_position = Vector3(0, 0, 0)
	var began := Time.get_ticks_msec()
	s.speak(a, 1.5, LINE)
	T.check(await _until(func() -> bool: return s._talk._player.playing, 1.0), "somebody starts to talk")
	var late := Time.get_ticks_msec() - began
	T.check(late < 250, "%d ms after the mouth" % late)
	T.near(s._talk._player.stream.get_length(), 1.5, "as long as the mouth", 0.001)
	T.check(s._talk._player.global_position.is_equal_approx(a.head_point()), "from the head")
	s.speak(b, 1.2, ASK) # the other one takes the word
	T.check(s._talk.line.who == b, "the word goes to the other one")
	T.check(await _until(func() -> bool: return s._talk._player.playing and not s._talk._old.playing, 1.0), "the first one is silent, the second one talks")
	s.speak(a, 1.0, LINE) # and three times at once: only the last one counts
	s.speak(b, 1.0, LINE)
	s.speak(a, 1.0, LINE)
	T.check(await _until(func() -> bool: return s._talk._making.is_empty() and s._talk._player.playing and not s._talk._old.playing, 2.0), "one voice is left")
	T.check(s._talk.line != null and s._talk.line.who == a and s._talk._player.global_position.distance_to(a.head_point()) < 0.01, "the last one's")
	T.check(await _until(func() -> bool: return not s._talk.talking(), 2.0), "and it ends")
	s.speak(b, 2.0, LINE)
	await _until(func() -> bool: return s._talk._player.playing, 1.0)
	b.queue_free() # walks out of the world
	await _tree().process_frame
	await _tree().process_frame
	T.check(not s._talk.talking(), "nobody talks who is not there")
	await _shut()

func test_it_costs_nothing_a_frame() -> void:
	_open()
	s.speak(a, 2.6, LINE)
	var took: Array[int] = []
	while s._talk.talking() and took.size() < 2000:
		var t := Time.get_ticks_usec()
		s._talk._process(0.0)
		took.append(Time.get_ticks_usec() - t)
		await _tree().process_frame
	took.sort()
	var usual := took[took.size() / 2] # not the average: on a busy computer one interrupted frame outweighs all others
	T.check(usual < 300, "%d us in the usual frame" % usual)
	var t := Time.get_ticks_usec()
	Murmur.murmur(Murmur.voice_of("hana"), LINE, 2.6, "", 3)
	print("murmur: %d us in the usual frame, %d in 95 of 100, %d at most; a line of 2.6 s takes %.0f ms on its own thread" % [usual, took[int(took.size() * 0.95)], took[-1], (Time.get_ticks_usec() - t) / 1000.0])
	await _shut()

func test_the_chant() -> void:
	_open()
	for i in 5:
		s.chant(a, true)
		await _tree().process_frame
	T.check(s._talk._chant > 0 and s.playing(s._talk._chant), "the auctioneer chants")
	s.speak(b, 0.5, "$900")
	s.chant(a, true)
	await _tree().process_frame
	await _tree().process_frame
	T.check(s._talk._chant == 0, "and listens when somebody bids")
	await _until(func() -> bool:
		s.chant(a, true)
		return s._talk._chant > 0, 2.0)
	T.check(s._talk._chant > 0, "then goes on")
	s.chant(a, false)
	await _tree().process_frame
	await _tree().process_frame
	T.check(s._talk._chant == 0, "sold: silence")
	s.chant(a, true)
	await _until(func() -> bool: return s._talk._chant == 0, 0.2)
	await _tree().create_timer(0.5).timeout
	T.check(s._talk._chant == 0, "and if nobody calls any more, it stops by itself")
	await _shut()

## The real people of a negotiation, through the line in person.gd: two come together, one of them talks.
func test_a_couple_has_one_voice() -> void:
	var sfx := _tree().root.get_node("Sfx")
	var p := Person.new()
	p.set_person("Marta and Uncle Joe", {"hair": "bun"})
	_tree().root.add_child(p)
	await _tree().process_frame
	p.mood("angry")
	p.say(1.3, "What? For that wreck?")
	var talk: Node = sfx._talk
	T.check(talk.line != null and talk.line.who == p and is_equal_approx(talk.line.sec, p.body._talk), "as long as the mouth moves")
	T.check(p.friend != null and not p.friend.body.talking(), "the other one listens")
	var most := 0
	var end := Time.get_ticks_msec() + 3000
	while talk.talking() and Time.get_ticks_msec() < end:
		most = maxi(most, int(talk._player.playing) + int(talk._old.playing))
		await _tree().process_frame
	T.check(most == 1, "never two at once: %d" % most)
	T.check(not talk.talking(), "and then it is quiet")
	p.queue_free()
	await _tree().process_frame
