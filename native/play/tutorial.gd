class_name Tutorial
extends Node
## Your first flip: one car, bought, repaired and sold, with somebody at your side. Every step waits until you have done it and looks at the
## game itself to see that, so there is no other truth to get out of step with. Game.extra.tutorial: {on, step, car, rust, done}

const STAGES: Array[String] = ["Getting around", "What the screen tells you", "Your tools", "Finding a car", "Looking it over", "Talking money", "Paying for it", "Getting to work", "Your first repair", "Rust and paint", "Selling it", "What you made", "What comes next"]
const WALK := "{key:move_forward+move_left+move_back+move_right}"
const FAULT := "rockerGasket"
## [id, stage, what to do, how]
const STEPS: Array = [
	["look", 0, "This is your garage. Look around.", ""],
	["walk", 0, "Walk a few steps with %s." % WALK, ""],
	["run", 0, "Now run: {key:sprint} while you walk.", ""],
	["crouch", 0, "Crouch with {key:crouch}, then stand up again.", "You will need it to look under a car."],
	["inside", 0, "Go into the garage, through the open gate.", "Follow the blue mark. If you turn away from it, an arrow shows where it is."],
	["door", 0, "Open the office door. Look at it and press {key:interact}.", "It is the same key for everything you can use. The words in the middle of the screen say what it will do."],
	["money", 1, "This is your money. It is always up here, and every dollar that comes or goes is written under it. Press {key:use} to go on.", "Below it: the day and the time. Only business takes time, your own work does not."],
	["keys", 1, "This list shows the keys that do something where you are. Put it away with {key:legend}, then bring it back.", "It changes with what you do. You can also switch it off in the settings."],
	["hint", 1, "Do you ever wonder what comes next? Press {key:next_job}.", "It looks at your garage and your car and tells you the next step, now and in every career."],
	["pause", 1, "{key:cancel} stops the game. Open the menu, then close it again.", "Save, settings, your books and the mechanic's handbook are in there."],
	["tools", 2, "Press {key:tool_wheel} to open your tools.", ""],
	["tools_walk", 2, "Leave the tools open and walk a few steps with %s." % WALK, "Your feet stay free while you choose. Close it with {key:tool_wheel} or {key:cancel}."],
	["magnet", 2, "Choose the fridge magnet. It is marked.", "It sticks to steel and falls off filler. That tells you where somebody has hidden rust."],
	["empty", 2, "Put it away: open the tools again and take your bare hands.", "You only have what you own. Everything else is in the tool catalog, for later."],
	["torch", 2, "Dark corner? Switch on your flashlight with {key:flashlight}.", ""],
	["computer", 3, "Use the computer in the office. That is where you find cars.", "Look at it and press {key:interact}."],
	["ad", 3, "Open the ad of the Pico, the good first car, and go and see it.", "The ad says what they ask, how far it has gone, and what they want you to know. What is wrong with it you find out there."],
	["panels", 4, "Walk up to the car, look at its side and press {key:interact}.", "Look as long as you like, it costs nothing. What you find makes the car cheaper."],
	["hood", 4, "Now the engine. Look at the front of the car and press {key:interact}.", "Orange is a suspicion: a sign that can have more than one cause. Red is proof."],
	["wheels", 4, "Look at a wheel and press {key:interact}.", "Nobody can argue with a bald tire."],
	["card", 4, "Press {key:notebook} next to the car. This is all you know about it.", "Suspected, proven, and what it takes off the price. It also says what you should pay at most."],
	["talk", 5, "Talk to {who}.", "{who} asks {ask}. You have {cash}, and you need some of it for parts and paint."],
	["argue", 5, "Say what you found: choose \"{card}\".", "With proof they have to come down. With a suspicion they may wave it away, and that costs patience."],
	["offer", 5, "Now make an offer below what they want.", "Move the price and press the button. A very low one makes them angry."],
	["deal", 5, "Go on until you agree. Come up a little, or say nothing and wait.", "The bar shows their patience. When it is empty they leave, but not today."],
	["pay", 6, "Read the sum before you pay. Then pay.", "Talk to {who} again if you closed it."],
	["home", 6, "You are taking it home.", ""],
	["work", 7, "Your car leaks oil at the top of the engine. Look at the engine and press {key:interact} to mend it.", "It needs a new gasket: a thin seal that keeps the oil in."],
	["repair", 8, "", ""],
	["test", 8, "Done. Now see if it worked: sit in the car, start the engine with {key:inspect} and listen.", "A repair is not finished before you have tried it."],
	["out", 8, "It runs, and the leak is gone. Get out with {key:interact}.", ""],
	["wash", 9, "Wash the car. Take the pressure washer from your tools and hold {key:use} on the dirt.", "Dirt hides rust. Go over it in long strokes."],
	["box", 9, "Somebody left a box in the back. Open the {lid} and see.", ""],
	["grind", 9, "Grind the brown spots until they are bright metal. Take the grinder.", "The ring shows where it works. The words by the tool say how much is left."],
	["fill", 9, "The grinder leaves hollows. Put filler on a bare spot.", "Only a little. A magnet falls off filler, and some buyers bring one."],
	["sand", 9, "Sand the filler flat with the sanding block.", "On rough filler paint looks like the moon."],
	["prime", 9, "Spray primer on the bare metal.", "Without it the rust is back in a few days."],
	["spray", 9, "Now paint over the primer with the spray gun. It has the color of the car in it.", "Keep it moving."],
	["sign", 10, "Good enough to sell. Look at the side of the car, press {key:interact} and choose Sell.", ""],
	["list", 10, "Choose what you tell buyers, set a price and put the car on the row.", "Say what you know: the tires are bald. It costs a little now. If you keep quiet, somebody comes back angry."],
	["night", 10, "Buyers come in the morning. Close up for the night at the side door.", ""],
	["meet", 10, "{buyer} is here about your car. Go and talk to them.", ""],
	["sell", 10, "Answer what they say and agree on a price.", "Now you are the one who has to stay calm. Come down slowly, or let them wait."],
	["sum", 11, "This is what the car cost you and what it brought. Read it, then close it.", "What the buyer paid is not what you made. Everything you put into the car comes off first."],
	["catalog", 12, "Open the filing cabinet in the office: the tool catalog.", "Every tool there lets you take on faults you had to leave alone until now."],
	["end", 12, "", ""],
]
## What you can take in your hand in a step. The first is the one that is marked.
const TOOLS := {"magnet": ["magnet"], "empty": ["hand"], "tools_walk": ["magnet"], "tools": ["magnet"], "wash": ["body:wash"], "grind": ["body:grind"], "fill": ["body:fill"], "sand": ["body:sand"], "prime": ["body:prime"], "spray": ["body:spray"]}
const SPOTS := {"money": "money", "keys": "keys", "hint": "objective"}
const WHY := {"magnet": "It tells you where the paint hides filler.", "empty": "Nothing in your hands.", "wash": "Dirt first.", "grind": "Takes the rust down to metal.", "fill": "Fills the hollow.", "sand": "Makes it flat.", "prime": "Keeps the rust away.", "spray": "The color goes on last."}

var main: Node
var on := true
var id := ""
var _at := 0
var _mem := {}               ## what this step has seen so far
var _wrong := ""
var _wrong_for := 0.0
var _tick := 0.0             ## the step is done and says so for a moment
var _n := {}                 ## the guide's step while you stand over the engine
var _told := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS

func state() -> Dictionary:
	return Game.extra.tutorial

## At the start of the career, or where you left off.
func begin() -> void:
	Settings.set_value("gameplay", "legend", true)
	var s: String = state().get("step", "")
	_go(s if _index(s) >= 0 else "look")
	if _at <= _index("inside"):
		main.player.place(Transform3D(Basis.IDENTITY, Where.grounded(main.get_world_3d(), Transform3D(Basis.IDENTITY, Vector3(-2.0, 0.3, 9.5))).origin + Vector3.UP * 0.05))
	_mend()

static func _index(step: String) -> int:
	return STEPS.find_custom(func(s: Array) -> bool: return s[0] == step)

func past(step: String) -> bool:
	return _at >= _index(step)

## The fault the first repair is about, while it is about it.
func fault() -> String:
	return FAULT if on and id in ["work", "repair"] else ""

func _go(step: String) -> void:
	id = step
	_at = _index(step)
	_mem = {}
	_wrong = ""
	_n = {}
	if state().get("step", "") != step:
		state().step = step
		if main.trip == null:
			Game.soon()
	if main.is_inside_tree():
		_enter()

func _enter() -> void:
	main.hud_call("spotlight", [SPOTS.get(id, ""), ""])
	match id:
		"meet":
			_visitor()
		"end":
			_finish.call_deferred()

# ---------- the car it is about ----------

func shop() -> Shop:
	return main.shop

## Your car, once you have it.
func mine() -> Car:
	return shop().cars.values()[0] if shop() and shop().cars else null

func visit() -> Visit:
	return main.trip as Visit

func _starter() -> Dictionary:
	for l: Dictionary in Game.g.listings:
		if l.get("starter", false) and not l.dead:
			return l
	return {}

## Whatever happened, there is a way on from here: the ad is in the paper, somebody comes for the car, and a step whose ground is gone starts over.
func _mend() -> void:
	var g := Game.g
	var home: bool = main.trip == null
	var own: bool = g.cars.size() > 0
	if g.stats.sold > 0: # the car is gone because it was sold
		return
	if home and not own and _at < _index("home") and _starter().is_empty():
		g.listings.push_front(SimGame.with_rng(g, func(r: SimRng) -> Dictionary: return SimGame._starter_listing(g, r)))
	if home and not own and past("panels") and not past("sum"):
		_go("computer")
	elif home and own and _at < _index("work"):
		_go("work")
	elif own and past("test") and _at < _index("night") and g.cars[0].get("status") == "sale" and id != "list":
		_go("night")
	elif own and id in ["meet", "sell"] and g.visits.is_empty() and not shop().people.talk.active and not shop().busy:
		_go("night")
	elif own and id == "night" and g.cars[0].get("status") != "sale":
		_go("sign")
	elif id in ["repair", "test"] and own and past("test") and SimCar.has_fault(g.cars[0], FAULT):
		_go("work")
	if home and not own and not past("sum") and Game.hours_left() < SimGame.VISIT_HOURS:
		g.used = 0.0 # the day may be over, the lesson is not
	if id in ["meet", "sell"] and Game.hours_left() < SimGame.BUYER_HOURS:
		g.used = 0.0

## Somebody comes for the first car, on the first morning.
func _visitor() -> void:
	var g := Game.g
	if g.visits or g.cars.is_empty():
		return
	var car: Dictionary = g.cars[0]
	for i in 200:
		SimGame.with_rng(g, func(r: SimRng) -> Variant:
			SimGame._roll_visits(g, r)
			return null)
		if g.visits.any(func(v: Dictionary) -> bool: return v.max >= car.price * 0.9):
			break
	if g.visits.is_empty():
		var b: Dictionary = SimPeople.BUYERS.values()[0]
		g.visits = [{"id": SimGame._uid(g, "v"), "carId": car.id, "buyer": b.id, "name": b.names[0], "price": car.price, "max": car.price * 0.95, "findings": []}]
	g.visits = [g.visits[0]]
	g.visits[0].max = maxf(g.visits[0].max, car.price * 0.9)
	shop().people.arrive()

# ---------- what you see ----------

func _words(t: String) -> String:
	var g := Game.g
	var l: Dictionary = visit().l if visit() else {}
	var c := mine()
	return t.format({"who": Facts.first(l.get("sellerName", "the seller")), "ask": Facts.money(l.get("ask", 0)), "cash": Facts.money(g.cash), "buyer": g.visits[0].name if g.visits else "Somebody", "lid": str(c.hinges[_lid(c)].get_meta("label", "trunk")) if c and _lid(c) else "trunk", "card": _card()})

func _card() -> String:
	if visit() == null:
		return ""
	var c := SimPlay.cards(Game.g, visit().l.car)
	return c[0].get("label", "Bald tires") if c else "Bald tires"

func _lid(c: Car) -> String:
	for l: String in ["hatch", "trunk", "tailgate"]:
		if c.hinges.has(l) and l != c.engine_lid():
			return l
	return ""

func _show() -> void:
	var s: Array = STEPS[_at]
	var text: String = s[2]
	var how: String = s[3]
	if id == "look":
		how = "Tilt the right stick." if Settings.pad else "Move the mouse."
	elif id == "keys" and Settings.pad:
		text = "This list shows the buttons that do something where you are. Hold {key:next_job} for a moment to put it away, and once more to bring it back."
	elif id == "repair":
		text = _n.get("say", "Go back to the engine. Look at it and press {key:interact}.")
		how = _n.get("how", "")
		if not shop().repair.work.active and Guide.simple():
			text = "Go back to the engine. Look at it and press {key:interact}."
			how = ""
		if _n.get("do", "") == "tool" and not how.contains("{key:"):
			how += " Press {key:tool_wheel}: it is marked."
	elif id in ["pay"] and main.stack.top() == null and visit() and not visit().busy:
		text = "You shook hands. Talk to {who} once more to pay."
	elif id == "ad" and main.stack.find_screen("computer") == null:
		text = "Use the computer again and open the ad of the Pico."
	elif id in ["argue", "offer", "deal"] and visit() and not visit().talk.active:
		text = "Talk to {who} again."
	elif id == "tools_walk" and main.stack.find_screen("toolbox") == null:
		text = "Open the tools again with {key:tool_wheel}, leave them open and walk a few steps."
	elif TOOLS.has(id) and id not in ["magnet", "empty", "tools", "tools_walk"] and shop() and shop().bodywork.tool == String(TOOLS[id][0]).trim_prefix("body:"):
		how = "Hold {key:use} on it. " + how
	main.hud_call("objective", [{"title": STAGES[s[1]], "step": s[1] + 1, "of": STAGES.size(), "text": _words(text), "how": _words(how), "part": _part(), "wrong": _wrong, "done": _tick > 0.0}])
	if shop().repair.work.active:
		return # there the garage points at the part itself
	var at := _where()
	main.hud_call("pointer", [{"world": at, "text": "", "color": "blue", "far": true} if at.is_finite() and _tick <= 0.0 and main.stack.top() == null else {}])

## How far you are in this part of it.
func _part() -> float:
	var of := STEPS.filter(func(s: Array) -> bool: return s[1] == STEPS[_at][1])
	var k: float = of.find(STEPS[_at])
	return clampf((k + (1.0 if _tick > 0.0 else clampf(_mem.get("part", 0.0), 0.0, 1.0))) / of.size(), 0.0, 1.0)

## The place it happens at.
func _where() -> Vector3:
	var c := mine()
	var v := visit()
	match id:
		"inside": return Vector3(-5.2, 1.4, -1.5)
		"door": return shop().thing("door")
		"computer", "ad": return shop().thing("computer")
		"panels", "card": return v.car.at_spot("body") if v else Vector3.INF
		"hood": return v.car.at_spot("engine") + Vector3.UP * 0.4 if v else Vector3.INF
		"wheels": return v.car.at_spot("wheel_fl") if v else Vector3.INF
		"talk", "argue", "offer", "deal", "pay": return v.who.global_position + Vector3.UP * 1.95 if v and is_instance_valid(v.who) and not v.talk.active else Vector3.INF
		"work", "repair": return c.at_spot("engine") + Vector3.UP * 0.4 if c else Vector3.INF
		"test": return c.at_spot("cabin") if c and not shop().driver.active else Vector3.INF
		"wash", "grind", "prime", "spray" when c and shop().bodywork.tool == id: return shop().bodywork.todo(c)
		"wash", "sign": return c.at_spot("body") if c and shop().bodywork.tool == "" else Vector3.INF
		"box": return c.to_global(c.hinges[_lid(c)].shut_box(c).get_center()) if c and _lid(c) else Vector3.INF
		"night": return shop().thing("personnel_door")
		"meet":
			var p: Node3D = shop().people.people.get(Game.g.visits[0].id) if Game.g.visits else null
			return p.global_position + Vector3.UP * 1.95 if is_instance_valid(p) else Vector3.INF
		"catalog": return shop().thing("filing_cabinet") if shop().thing("filing_cabinet").is_finite() else shop().thing("catalog")
	return Vector3.INF

## The hint key: the step once more, and where it is.
func again() -> void:
	if id == "hint":
		_mem.asked = true
		return
	main.hud_call("toast", [Guide.words(_words(_n.get("say", STEPS[_at][2]) if id == "repair" else STEPS[_at][2])), "note", 7.0])
	Sfx.play("ui_move")

## From the garage, a few times a second while you stand over the engine.
func working(n: Dictionary) -> void:
	_n = n

# ---------- keeping you out of trouble ----------

func _say_no(why: String) -> bool:
	_wrong = why
	_wrong_for = 6.0
	Sfx.play("ui_refuse")
	return true

## Is this in the way of the lesson right now? Says so, and why.
func refuses(what: String, d := {}) -> bool:
	match what:
		"computer":
			return not past("computer") and _say_no("The computer comes in a minute. First this.")
		"visit":
			return Game.g.listings.any(func(l: Dictionary) -> bool: return l.id == d.id and not l.get("starter", false)) and _say_no("Not that one yet. The first car is the Pico: cheap, honest, and you have the tools for it.") or past("work") and _say_no("One car at a time. Finish this one first.")
		"auction", "orders":
			return _say_no("That is for later. Sell your first car, then look at this.")
		"catalog":
			return not past("catalog") and _say_no("You need no other tools for this car. The catalog comes at the end.")
		"end_day":
			return id != "night" and _say_no("Not yet. The night is for when the car is up for sale." if _at < _index("night") else "Somebody is here about the car.")
		"leave":
			return _say_no("Stay. This is a good first car, and you have not agreed yet.")
		"walk":
			return _say_no("Walking away can work, but not today. Make an offer, or wait.")
		"order":
			var c := mine()
			var want: Array = c.asm.cure_parts(FAULT).map(func(p: String) -> String: return "part:" + p) if c and c.asm else []
			if id == "repair" and want.has(d.part):
				return d.grade == "scrap" and _say_no("Not a used one. A gasket seals once.")
			return _say_no("You do not need that now. Look for the valve cover gasket." if id == "repair" else "You do not need any parts right now.")
		"list":
			if not past("sign"):
				return _say_no("Not in this state. First the repair, then the paint, then the sale.")
			var fair := SimGame.asking(Game.g, d.car, d.told)
			return d.price > fair * 1.3 and _say_no("Nobody comes for that price. Try about %s." % Facts.money(SimCar.round_money(fair * 1.1)))
		"scrap":
			return _say_no("It is worth more than its metal. Finish it.")
		"unlist":
			return _say_no("Leave it out there. The buyers are on their way.")
		"work":
			return not id in ["work", "repair"] and _say_no("The engine is done. Look at what is written here.")
		"tools":
			return not past("tools") and _say_no("Your tools come in a minute. First this.")
	return false

## Only what this step needs, and that marked.
func pick_tools(d: Dictionary) -> Dictionary:
	if not on:
		return d
	var want: Array = TOOLS.get(id, [])
	var out := d.duplicate()
	out.tools = d.tools.filter(func(t: Dictionary) -> bool: return t.id == "hand" or want.has(t.id)).map(func(t: Dictionary) -> Dictionary:
		var x := t.duplicate()
		if want and t.id == want[0]:
			x.mark = true
			x.why = WHY.get(id, "")
			if id == "spray": # the color it has, no choice to get lost in
				x.erase("sizes")
				x.erase("swatches")
		return x)
	out.erase("more")
	return out

# ---------- has it been done ----------

func _process(dt: float) -> void:
	if not on or main.mode != 2 or main.player == null or shop() == null: # 2: somebody plays
		return
	var c := mine()
	if c and c.asm and not c.asm.state.get("easy", false): # a snapped bolt needs a tool nobody has on the first day
		c.asm.make_easy()
	if _wrong:
		_wrong_for -= dt
		if _wrong_for <= 0.0:
			_wrong = ""
	if _tick > 0.0:
		_tick -= dt
		if _tick <= 0.0:
			_go(STEPS[_at + 1][0])
	else:
		_keep_going()
		if _done(dt):
			_tick = 0.9
			_wrong = ""
			main.hud_call("spotlight", ["", ""])
		elif not main.stack.find_screen("loading") and not get_tree().paused:
			_mend()
	_show()

## Nobody walks out on you in your first talk.
func _keep_going() -> void:
	var h: Dictionary = visit().talk.h if visit() and visit().talk.active else shop().people.talk.h if shop().people.talk.active else {}
	if h and not h.over and h.temper < 3:
		h.temper = 3

func _looked(check: String) -> bool:
	return visit() != null and visit().l.car.known.checks.has(check) and not visit().busy

func _grown(key: String, by: float, want: float) -> bool:
	_mem[key] = float(_mem.get(key, 0.0)) + by
	_mem.part = _mem[key] / want
	return _mem[key] >= want

func _done(dt: float) -> bool:
	var p: Player = main.player
	var g := Game.g
	var c := mine()
	var top: String = main.stack.top().get_meta("id", "") if main.stack.top() else ""
	match id:
		"look":
			var y := p.rotation.y + p.head.rotation.x
			var by := absf(angle_difference(_mem.get("yaw", y), y))
			_mem.yaw = y
			return _grown("turned", by, 1.2)
		"walk", "run", "tools_walk":
			var q := Vector2(p.global_position.x, p.global_position.z)
			var by: float = q.distance_to(_mem.get("was", q))
			_mem.was = q
			if by > 1.0 or id == "run" and not p.running or id == "tools_walk" and top != "toolbox":
				by = 0.0
			return _grown("way", by, {"walk": 2.5, "run": 4.0, "tools_walk": 1.2}[id])
		"crouch":
			if p.crouching:
				_mem.low = true
				_mem.part = 0.5
			return _mem.get("low", false) and not p.crouching
		"inside": return p.global_position.z < -1.0 and absf(p.global_position.x) < 9.0
		"door": return main.garage.is_on("office_door")
		"money": return _seen() and Input.is_action_just_pressed("use") and top == ""
		"keys":
			if not Settings.get_value("gameplay", "legend", true):
				_mem.off = true
				_mem.part = 0.5
			return _mem.get("off", false) and Settings.get_value("gameplay", "legend", true)
		"hint": return _mem.get("asked", false)
		"pause":
			if top == "pause":
				_mem.open = true
				_mem.part = 0.5
			return _mem.get("open", false) and top == ""
		"tools": return top == "toolbox"
		"magnet": return shop().magnet.on
		"empty": return not shop().magnet.on and top == ""
		"torch": return p.torch.visible
		"computer": return top == "computer"
		"ad": return visit() != null and not main.stack.find_screen("loading") and p.enabled
		"panels", "hood", "wheels": return _looked(id)
		"card":
			if top == "clipboard":
				_mem.open = true
			return _mem.get("open", false)
		"talk": return visit() != null and visit().talk.active and top == "negotiation"
		"argue": return visit() != null and visit().talk.active and (visit().talk.h.played.size() > 0 or visit().talk.h.over)
		"offer": return visit() != null and visit().talk.active and (visit().talk.h.offers.size() > 0 or visit().talk.h.over)
		"deal": return visit() != null and visit().talk.h.get("over") == "deal"
		"pay": return g.cars.size() > 0
		"home": return main.trip == null and p.enabled and c != null and top == ""
		"work": return shop().repair.work.active
		"repair": return _repaired(c)
		"test": return c != null and c.car.known.checks.has("start") and not SimCar.has_fault(c.car, FAULT)
		"out": return not shop().driver.active and p.enabled
		"wash": return _worn(c, "dirt", 0.12, 0.75) # one side of the car: enough to know how it goes
		"box":
			if _lid(c) != "" and not c.is_open(_lid(c)):
				return false
			Toolkit.give(Toolkit.KIT)
			for t in Toolkit.START + Toolkit.KIT:
				Lessons.used(t)
			Game.tell("Grinder, filler, primer and a spray gun. They are yours now.", "good")
			Sfx.play("ui_confirm")
			return true
		"grind": return _worn(c, "rust", 0.012, 0.7)
		"fill", "sand": return _used(c, 1.2)
		"prime": return _used(c, 1.0) and _worn(c, "bare", 0.012, 0.6)
		"spray": return _used(c, 1.0) and _worn(c, "primer", 0.012, 0.6)
		"sign": return top == "sell"
		"list": return c != null and c.car.get("status") == "sale" and not shop().busy and top == ""
		"night": return g.day > int(_mem.get_or_add("day", g.day)) and not shop().busy
		"meet": return shop().people.talk.active
		"sell": return g.stats.sold > 0 and (top == "sale_summary" or top == "" and p.enabled and not shop().busy) # or it was closed right after the sale and loaded again
		"sum": return top == "" and not shop().busy
		"catalog":
			if top == "upgrades":
				_mem.open = true
				_mem.part = 0.5
			return _mem.get("open", false) and top == ""
	return false

## A press that began before the words were there does not count.
func _seen() -> bool:
	return Time.get_ticks_msec() - int(_mem.get_or_add("since", Time.get_ticks_msec())) > 400

func _repaired(c: Car) -> bool:
	if c == null or c.asm == null:
		return false
	var part: String = c.asm.cure_parts(FAULT)[0]
	var cured := not SimCar.has_fault(c.car, FAULT)
	if not cured:
		_mem.part = 0.7 if c.asm.ps(part).get("fresh", false) else 0.5 if not c.asm.is_on(part) else 0.1
		return false
	_mem.part = 0.85
	if not shop().repair.work.active:
		return Guide.after(c).do != "engine" and Guide.after(c).do != "again"
	return _n.has("do") and not _n.do in Guide.HANDS and shop().repair.work.view.held == ""

## Down to `enough`, or to this share of what it was when the step began: nobody has to find the last brown dot.
func _worn(c: Car, what: String, enough: float, share: float) -> bool:
	if c == null:
		return false
	var now: float = c.car.body.metrics[what]
	var kept: Dictionary = state().get_or_add("body", {})
	var first: float = maxf(kept.get_or_add(what, now), now)
	kept[what] = first
	var goal := maxf(enough, first * share)
	_mem.part = clampf((first - now) / maxf(0.0001, first - goal), 0.0, 1.0) if first > goal else 1.0
	return now <= goal or c.surface.cleared.has(id) # what is left then, no hand can get at

## The right tool has been at work for a few seconds.
func _used(c: Car, sec: float) -> bool:
	var b := shop().bodywork
	if b.tool == id and b._on and c and b.car == c:
		_mem.work = float(_mem.get("work", 0.0)) + get_process_delta_time()
	_mem.part = clampf(float(_mem.get("work", 0.0)) / sec, 0.0, 1.0)
	return _mem.get("work", 0.0) >= sec

# ---------- the end ----------

func _finish() -> void:
	on = false
	state().merge({"on": false, "done": true}, true)
	for f: String in ["objective", "pointer"]:
		main.hud_call(f, [{}])
	main.hud_call("spotlight", ["", ""])
	Settings.set_value("gameplay", "taught", true)
	for c: Car in shop().cars.values() if shop() else []:
		if c.asm:
			c.asm.make_easy(false)
	Settings.save()
	Game.save()
	main.hands(false)
	var profit: float = Game.g.stats.profit
	var text := "One car bought, repaired and sold, and %s. That is the whole trade.\n\nFrom here on it is your garage. Every tool you buy opens up new repairs, and with it comes one page on how to use it. More bays mean more cars at once. There are auctions, people who order a certain car, and before long somebody opens a lot across the road.\n\n{key:next_job} tells you the next step at any time." % ("%s earned" % Facts.money(profit) if profit > 0 else "%s paid for the lesson" % Facts.money(-profit))
	if Game.practice:
		await main.stack.ask({"title": "That was your first flip", "text": Guide.words(text), "yes": "Back to my own garage", "no": ""})
		main.end_practice()
		return
	await main.stack.ask({"title": "That was your first flip", "text": Guide.words(text), "yes": "To work", "no": ""})
	main.hands(true)
	shop()._guide()
