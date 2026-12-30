extends Node
## The career being played. Holds the dictionary of the rules, saves it, and passes on what the player touches.
## `g` is what the browser game also knew. `extra` is what only this version knows: bolts, paint, where things stand.

signal changed                              ## money, time, cars: whatever a screen may show
signal told(text: String, kind: String)     ## kind: info, good, warn, bad
signal used_thing(node: Node, player: Node)

var g := {}
var extra := {}
var id := ""
var title := ""
var free := false                           ## free workshop: no rent, no clock
var _dirty := false
var _since := 0.0

func active() -> bool:
	return not g.is_empty()

func new_career(name_: String, options := {}) -> void:
	id = Saves.new_id()
	title = name_.strip_edges() if name_.strip_edges() else "The garage"
	free = options.get("free", false)
	g = SimGame.new_game(int(options.get("seed", Time.get_unix_time_from_system())))
	extra = {"cars": {}, "played": 0.0, "free": free, "options": options.duplicate()}
	if free:
		g.cash = 250000.0
		for t: String in SimFaults.TOOLS:
			if not g.tools.has(t):
				g.tools.append(t)
		g.bay = SimGame.BAYS.size() - 1
		g.ownsLot = true      # nobody comes for the rent
	changed.emit()

## A garage copied out of the browser game becomes a new career. Answers "" or what is wrong with it.
func from_browser(text: String) -> String:
	var r := SimSave.from_browser(text)
	if not r.ok:
		return r.why
	id = Saves.new_id()
	title = "From the browser"
	free = false
	g = r.g
	extra = {"cars": {}, "played": 0.0, "free": false, "options": {}}
	save()
	changed.emit()
	return ""

func load_career(id_: String) -> bool:
	var d := Saves.read(id_)
	if d.is_empty():
		return false
	id = id_
	title = d.meta.get("name", "The garage")
	g = SimSave.open(d.g)
	extra = d.get("native", {})
	extra.merge({"cars": {}, "played": 0.0, "free": false})
	free = extra.free
	changed.emit()
	return true

## Saves at once. `soon()` waits for a quiet moment.
func save() -> bool:
	if not active():
		return false
	_dirty = false
	_since = 0.0
	if free:
		return true
	return Saves.write(id, {"name": title, "day": g.day, "cash": g.cash, "cars": g.cars.size(), "played": extra.played, "free": free}, g, extra)

func soon() -> void:
	_dirty = true
	if free:
		g.used = 0
	changed.emit()

## Seconds since it was last written, or -1.
func saved_ago() -> int:
	return int(_since)

func close() -> void:
	if active():
		save()
	g = {}
	extra = {}
	id = ""

func _process(dt: float) -> void:
	if active():
		extra.played += dt
		_since += dt
		if _dirty and _since > 20.0:
			save()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and active():
		save()

## What this version remembers about one car.
func extra_of(car: Dictionary) -> Dictionary:
	if not extra.cars.has(car.id):
		extra.cars[car.id] = {}
	return extra.cars[car.id]

func tell(text: String, kind := "info") -> void:
	if text:
		told.emit(text, kind)

func used(node: Node, player: Node) -> void:
	used_thing.emit(node, player)

func hours_left() -> float:
	return 99.0 if free else SimGame.hours_left(g)

## Work takes time off the day. The rules count in hours.
func spend_minutes(m: float) -> void:
	if not free:
		g.used += m / 60.0      # a long job runs past closing and eats into tomorrow
	changed.emit()
