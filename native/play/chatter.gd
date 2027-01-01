class_name Chatter
extends Node
## A word with somebody in the street. They stop, turn to you, say one line in a bubble over their head and walk on. It costs nothing while nobody
## talks. Sellers, buyers and everybody else you do business with have words of their own and never get here.

const PATIENCE := 4          ## lines in one go, then they have to be somewhere
const AWAY := 5.0            ## meters. Whoever walks off has finished the talk

var life: StreetLife
var lines := ChatterLines.new()
var with: Crowd.Walker       ## who is talking to you, or null
var said := ""               ## the last line, for the tests
var _bubble: Bubble
var _speaker: Node3D
var _left := 0.0             ## seconds until they walk on
var _again := 0.0            ## seconds until they would say another one
var _count := 0
var _show := 0.0

## The balloon: paper, a tail, and the text of the game's own font. It sits on the screen, so it can be read from anywhere, and stays inside the picture.
class Bubble extends Control:
	var text := Label.new()
	var tail := Vector2.ZERO

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		text.mouse_filter = MOUSE_FILTER_IGNORE
		text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		text.add_theme_font_override("font", Look.font("strong"))
		text.add_theme_font_size_override("font_size", Look.T_LEAD)
		text.add_theme_color_override("font_color", Look.INK)
		add_child(text)

	func write(s: String) -> void:
		var f := Look.font("strong")
		var wide := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, Look.T_LEAD).x + 4.0
		if wide > 400.0:
			wide = minf(wide / ceilf(wide / 400.0) * 1.16 + 10.0, 420.0) # lines of about the same length
		var room := Vector2(wide, f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_CENTER, wide, Look.T_LEAD).y)
		text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		text.custom_minimum_size = Vector2(wide, 0)
		text.text = s
		text.position = Vector2(20, 12)
		text.size = room
		size = room + Vector2(40, 24)
		queue_redraw()
		pivot_offset = Vector2(size.x * 0.5, size.y)

	## Over the point `p` of the picture.
	func put(p: Vector2) -> void:
		var room := get_viewport_rect().size
		position = Vector2(clampf(p.x - size.x * 0.5, 16.0, room.x - size.x - 16.0), clampf(p.y - size.y - 22.0, 84.0, room.y - size.y - 140.0))
		var to := p - position
		if to != tail:
			tail = to
			queue_redraw()

	func _draw() -> void:
		var x := clampf(tail.x, 26.0, size.x - 26.0)
		var y := clampf(tail.y, size.y + 6.0, size.y + 24.0)
		var b := StyleBoxFlat.new()
		b.set_corner_radius_all(14)
		b.shadow_color = Color(0, 0, 0, 0.28)
		b.shadow_size = 7
		b.bg_color = Look.PAPER
		draw_style_box(b, Rect2(Vector2.ZERO, size))
		draw_colored_polygon(PackedVector2Array([Vector2(x - 11, size.y - 1), Vector2(x + 11, size.y - 1), Vector2(clampf(tail.x, x - 16, x + 16), y)]), Look.PAPER)

func _ready() -> void:
	name = "chatter"
	set_process(false)
	var l := CanvasLayer.new()
	l.layer = 4 # under the HUD
	add_child(l)
	_bubble = Bubble.new()
	_bubble.visible = false
	l.add_child(_bubble)

# ---------- a talk ----------

func ask(w: Crowd.Walker) -> Dictionary:
	return {"verb": "Talk to", "blocked": "Not now" if with == w and _count >= PATIENCE else ""}

## E on somebody who passes by.
func talk(w: Crowd.Walker) -> void:
	if w.tumble or w.off or with == w and (_again > 0.0 or _count >= PATIENCE):
		return
	if with and with != w:
		done()
	var eyes := get_viewport().get_camera_3d()
	if eyes == null:
		return
	if with != w:
		with = w
		_count = 0
		life.crowd.stop(w, eyes)
	_count += 1
	var c := around(w)
	var mood: String = "annoyed" if w.hits > 0 else ["happy", "neutral", "happy", "thinking"].pick_random()
	speak(w.body, lines.pick(ChatterLines.fitting(c), c), mood)
	if lines.kind == "word_trouble":
		(life.main.get("shop") as Shop).album.heard(c.n)
	_again = 0.9
	_left = _show + 0.5

## Somebody who has just been knocked over has something to say about it, and to you.
func offended(w: Crowd.Walker) -> void:
	var eyes := get_viewport().get_camera_3d()
	if eyes and eyes.global_position.distance_to(w.body.global_position) < 14.0:
		if with:
			done()
		with = w
		_count = PATIENCE
		life.crowd.stop(w, eyes)
		speak(w.body, lines.pick(["up"]), "angry")
		_left = _show + 0.4
	else:
		life.crowd.go_on(w)

## In the middle of a talk nobody goes down. They duck and are not amused.
func ducked(w: Crowd.Walker) -> void:
	w.body.act("duck", 0.9)
	_count = PATIENCE
	speak(w.body, lines.pick(["talking"]), "shocked")
	_left = _show + 0.3

## One line over somebody's head, with their voice.
func speak(who: Node3D, line: String, mood := "") -> void:
	said = line
	_speaker = who
	_show = 1.5 + line.length() * 0.05
	_left = _show
	if who is Actor:
		if mood:
			(who as Actor).mood(mood)
		(who as Actor).say(minf(_show - 0.6, line.length() * 0.052 + 0.3))
	Sfx.speak(who, minf(_show - 0.6, line.length() * 0.052 + 0.3), line)
	_bubble.write(line)
	_bubble.visible = false
	set_process(true)
	_process(0.0)

func done() -> void:
	if with:
		life.crowd.go_on(with)
	with = null
	hush()

func hush() -> void:
	_speaker = null
	_bubble.visible = false
	set_process(false)

func _process(dt: float) -> void:
	_show -= dt
	_left -= dt
	_again -= dt
	var cam := get_viewport().get_camera_3d()
	if cam == null or not is_instance_valid(_speaker) or not _speaker.is_inside_tree():
		done()
		return
	if with and (with.off or with.facing == null): # sent away, or on the ground
		with = null
	var far := cam.global_position.distance_to(_speaker.global_position)
	if with and (_left <= 0.0 or far > AWAY or with.facing != cam):
		done()
		return
	if with == null and (_show <= 0.0 or far > 9.0):
		hush()
		return
	var head: Vector3 = _speaker.call("head_point") + Vector3.UP * 0.2
	var screen: Node = life.main.get("stack") if life.main else null
	_bubble.visible = _show > 0.0 and not cam.is_position_behind(head) and (screen == null or screen.call("top") == null)
	if _bubble.visible:
		_bubble.scale = Vector2.ONE * clampf(1.12 - far * 0.07, 0.78, 1.0)
		_bubble.put(cam.unproject_position(head))

# ---------- what there is to talk about ----------

func around(w: Crowd.Walker) -> Dictionary:
	var out := {"sore": w.hits > 0}
	var main := life.main
	if main == null:
		return out
	if main.get("town"):
		out.hour = float(main.town.get("time_of_day"))
	var weather := main.get("weather") as Weather
	if weather:
		out.rain = weather.rain
		out.sunny = weather.rain <= 0.0 and float(weather.now.get("cloud", 0.0)) < 0.3 and out.get("hour", 12.0) > 8.0 and out.get("hour", 12.0) < 17.0
	if not Game.active():
		return out
	var g: Dictionary = Game.g
	out.merge({"rep": float(g.rep), "rank": SimGame.rank_of(g), "rico": SimRival.arrived(g)})
	if not Game.free:
		out.cash = float(g.cash)
	var shop := main.get("shop") as Shop
	if shop:
		out.merge(shop.album.talk())
	var place: Viewing = main.trip if main.get("trip") else shop
	var best: Car
	var near := 7.0
	for c: Car in place.all_cars() if place else []:
		var d := c.global_position.distance_to(w.body.global_position)
		if d < near and c.is_visible_in_tree():
			near = d
			best = c
	if best:
		var m: Dictionary = best.car.body.metrics if best.car.body.get("metrics") else {}
		out.merge({"car": Facts.short_name(best.car), "color": ChatterLines.color_word(Color(best.car.color)), "yours": main.get("trip") == null, "rust": float(m.get("rust", 0.0)), "dirt": float(m.get("dirt", 0.5))})
		if best.car.body.get("map") or best.car.body.get("paint"): # it may have been painted since
			out.erase("color")
	return out
