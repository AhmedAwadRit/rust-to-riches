class_name Shop
extends Viewing
## A day at the garage: your cars in their bays and on the row outside, what happens when you touch things, and what every screen here does.

signal go(where: String, d: Dictionary)      ## visit {id}, auction {}

const PAINTS := {"The color it has": "", "Signal red": "#b3322a", "Harbor blue": "#2f6f9f", "Cream": "#e8e2d2", "Bottle green": "#2f5a43", "Mustard": "#d9a531", "Graphite": "#2b3036", "Silver": "#a9aeb2", "White": "#edece8"}
const BODY_TOOLS := {"wash": ["Pressure washer", "pressure_washer", "Dirt hides rust. Start here."], "grind": ["Grinder", "grinder", "Takes rust and paint down to clean metal."], "sand": ["Sanding block", "sanding_block", "Flattens filler and primer. The paint goes on smoother."],
	"fill": ["Filler", "filler", "Fills what the grinder left. A magnet will know."], "prime": ["Primer", "primer", "Seals bare metal. Skip it and rust comes back."], "spray": ["Spray gun", "spray_gun", "Covers anything. Anything at all."],
	"polish": ["Polish", "polish", "Shine. It is not a repair, but it sells like one."], "dent": ["Dent puller", "dent_puller", "Hold it on a dent until it pops."]}
## What holding the button does with it.
const WITH := {"wash": "Hold to wash", "grind": "Hold to grind", "sand": "Hold to sand", "fill": "Hold to fill", "prime": "Hold to prime", "spray": "Hold to paint", "polish": "Hold to polish", "dent": "Hold on a dent of"}
## What the kid can finish for you, in the rules' words.
## What runs out of an engine: name, icon, price of a fill, the puddle it makes (Leak), its color in the pan.
const FLUIDS := {"oil": ["Engine oil", "engine_oil", 22, "oilPuddle", Color("0b0806")], "coolant": ["Coolant", "cooling", 14, "greenPuddle", Color("1f5a2b")]}
const KID := {"wash": "washer", "grind": "grinder", "prime": "primer", "spray": "paint"}

var cars := {}                 ## id: Car
var repair := Repair.new()
var hood_lamp := HoodLamp.new()
var _unwritten := 0.0           ## seconds since the work on the cars was last saved by itself
var bodywork := Bodywork.new()
var lifting := Lifting.new()
var photos := Photos.new()
var album := Album.new()
var rico := RicoLot.new()
var people := Customers.new()
var phone := OfficePhone.new()
var _letters := false
var _tool_in_hand := false
var _spray := ""
var _spills: Array = []                  ## [day, puddle]: mopped up overnight

func open() -> void:
	hood_lamp.garage = main.garage
	if not Game.extra.has("lessons"): # tools somebody already owns need no lesson
		Game.extra.lessons = Lessons.known()
	hood_lamp.cars = func() -> Array: return cars.values()
	add_child(hood_lamp)
	phone.garage = main.garage
	add_child(phone)
	add_child(repair)
	add_child(bodywork)
	add_child(lifting)
	rico.main = main
	add_child(rico)
	photos.main = main
	add_child(photos)
	album.main = main
	album.photos = photos
	add_child(album)
	photos.taken.connect(func(id: String) -> void:
		var s: Node = main.stack.find_screen("computer")
		if s:
			s.call("photo_came", id))
	lifting.hud.connect(main.hud_call)
	lifting.garage = main.garage
	people.main = main
	people.shop = self
	add_child(people)
	bodywork.player = main.player
	bodywork.cars = func() -> Array: return cars.values().filter(func(c: Car) -> bool: return c.car.get("status", "bay") == "bay")
	bodywork.state_changed.connect(_body_note)
	bodywork.used.connect(func(t: String, _pct: float) -> void:
		_tried(t)
		_tried({"grind": "sander", "sand": "sander", "prime": "booth", "spray": "booth"}.get(t, "")))
	bodywork.dent_out.connect(_tried.bind("dent"))
	checked.connect(func(_c: Car, id: String, _r: Dictionary) -> void: _tried(str(SimFaults.CHECKS.get(id, {}).get("tool", id))))
	magnet.done.connect(func(_c: Car) -> void: _tried("magnet"))
	repair.finished.connect(_repaired)
	repair.found.connect(func(r: Dictionary) -> void:
		if not Guide.simple():
			findings(r)
			return
		for f: String in r.get("proven", []): # what it was not is no news for somebody who clicks what glows
			Game.tell("Found it: %s." % SimFaults.FAULTS[f].name.to_lower(), "good"))
	repair.ran_out.connect(_ran_out)
	repair.cured.connect(func(f: String, _p: String) -> void: Game.tell("%s: done. Check it again to be sure." % SimFaults.FAULTS[f].part, "good"))
	repair.work.hover_changed.connect(func(i: Dictionary) -> void: main.hud_call("work_hover", [Guide.explain(repair, i)]))
	repair.work.advisor = func() -> Dictionary:
		var n := next_step()
		n.say = Guide.words(n.say + (" " + n.how if n.get("how", "") else ""))
		return n
	repair.work.hands.lacks = func(fid: String) -> String: return Toolkit.lacks(repair.work.tools, repair.work.asm.fasteners[fid])
	repair.work.hands.asked.connect(_hands_ask)
	repair.work.tool_changed.connect(func(i: Dictionary) -> void: main.hud_call("tool", [i]))
	repair.work.turning.connect(func(i: Dictionary) -> void:
		main.hud_call("fastener", [i])
		var asm := repair.work.asm
		var of: String = asm.fasteners.get(i.get("id", ""), {}).get("part", "") if asm else ""
		if of and i.get("loosen", false) and asm.holds_wet(of) and not asm.state.pan:
			tip("pan", asm.about(of, "The {name} {is} full of %s. Put the drain pan under the car before {they} come{s} off: %s." % [asm.wet(of), key("tool_wheel")]))
		_tried(_trying if _trying in ["sockets_full", "bits"] else str({"impact_wrench": "airTools"}.get(repair.work.tool, repair.work.tool))))
	people.sold.connect(func(s: Dictionary) -> void:
		main.hands(false)
		main.stack.show_screen("sale_summary", s))
	album.open()
	var gift := Lifeline.revive(Game.g)
	place_cars()
	tree_exiting.connect(_put_away)
	_light()
	_guide()
	Game.changed.connect(_light)
	Settings.changed.connect(_setting)
	if Game.g.over == "broke":
		_broke.call_deferred()
	elif gift:
		_back_in_business.call_deferred(gift)
	else:
		hints.call_deferred()

func _exit_tree() -> void:
	super()
	for c: Car in cars.values():
		if is_instance_valid(c):
			c.queue_free()
	for p: Variant in people.people.values():
		if is_instance_valid(p):
			p.queue_free()

func may_pause() -> bool:
	return super() or repair.work.active

func remember() -> void:
	for c: Car in cars.values():
		c.remember()
		_note_open(c)

func _note_open(c: Car) -> void:
	c.extra.open = {"lids": c.hinges.keys().filter(c.is_open), "windows": SeatControls.down(c)}

## What the hands do is written down every two minutes: bolts, parts, paint. Deals, repairs and nights are saved at once anyway.
func _process(dt: float) -> void:
	super(dt)
	_lead_the_hand(dt)
	if _look_again == 0.2 and main.stack.top() == null:
		if not (main.tutorial and main.tutorial.on):
			_keep_trying()
			_show_spot()
		if repair.work.active:
			_show_step()
		elif not busy:
			_goals()
	_unwritten += dt
	if _unwritten < 120.0 or busy or main.trip or driver.active:
		return
	if cars.values().any(func(c: Car) -> bool: return c.surface and c.surface.in_use()):
		return # the picture may stand still for a tenth of a second, and not with the spray gun in hand
	write_down()

func write_down() -> void:
	_unwritten = 0.0
	for c: Car in cars.values():
		c.remember(true)
		_note_open(c)
	Game.save()

func _light() -> void:
	if main.garage and Game.active():
		main.set_hour(Facts.clock(Game.g))

## One thing worth knowing, once.
func hints() -> void:
	var g := Game.g
	if Game.free: # nobody has shown you round here
		if g.cars:
			_stand_by(cars[g.cars[0].id])
		_say_next(Guide.home(self))
	elif g.rival.eye:
		tip("rival", "Someone opened a lot across the road. Rico Valdane buys from the same paper as you. The car Rico wants is marked, and it is gone tomorrow unless you buy it today.")
	elif g.orders:
		tip("orders", "Somebody wants a particular car. Pick up the phone in the office, or look at the car orders on the computer. They say what has to be right, and they do not mind the rest.")
	elif g.stats.sold and g.notes.values().any(func(n: Dictionary) -> bool: return not n.habits.is_empty()):
		tip("notebook", "Every kind of car has its own usual faults. The ones you have proven are in your notebook, and you will see them again.")
	elif g.stats.sold == 1:
		tip("tools", "That was your first flip. Look at the tool catalog next: a tool finds the expensive faults before you have paid for them.")
	elif g.cars:
		tip("toolbox", "Your tools are always with you: %s opens the toolbox. Washing comes first, because dirt hides rust." % key("tool_wheel"))

func _guide() -> void:
	if Game.free or repair.work.active or main.tutorial and main.tutorial.on:
		main.hud_call("checklist", [[], ""])
	elif Goals.on():
		main.hud_call("checklist", [Goals.next() if Settings.get_value("gameplay", "goals", true) and not main.trip and not _tool_in_hand else [], "Goals"])
	else:
		main.hud_call("checklist", [Facts.first_day(Game.g), "Your first flip"])

func _setting(_section: String, key: String) -> void:
	if key == "goals":
		_guide()

## You have reached something: say so, and show what comes next.
func _goals() -> void:
	if _tool_in_hand != (bodywork.tool != ""): # the corner is full enough then
		_tool_in_hand = not _tool_in_hand
		_guide()
	var got := Goals.reached()
	for x: Dictionary in got:
		Game.tell("Goal reached: %s.%s" % [x.text, " %s for you." % Facts.money(x.pays) if x.pays else ""], "good")
	if got:
		Sfx.play("cash")
		_guide()
		Game.save()

# ---------- cars ----------

func row_place(slot_: int) -> Transform3D:
	var id := "sale_%d" % (slot_ % 4 + 1)
	return Where.grounded(main.get_world_3d(), Where.spot(id) if Where.has(id) else Transform3D(Basis(Vector3.UP, PI), Vector3(13.5 + (slot_ % 4) * 5.0, 0, 4)))

func home_of(c: Dictionary) -> Transform3D:
	if c.get("slot") == null:
		SimPlay.take_slot(Game.g, c)
	if c.get("status", "bay") == "sale":
		return row_place(int(c.slot))
	var i := int(c.slot) % 4 + 1
	return main.spot("bay_%d" % i, Transform3D(Basis(Vector3.UP, PI), Vector3(-10.9 if i == 4 else -4.4 + (i - 1) * 4.4, 0, -4.6)))

## Jack, stands and hoist. `what` as in Lifting: up, down, out, in. `then`: a part you go on with. You stand in front of it afterwards.
func lift(what: String, c: Car = null, then := "") -> void:
	c = c if c else nearest()
	if c == null:
		Game.tell("Stand next to a car first.", "warn")
		return
	lifting.tools = Repair.toolbox()
	var why := "It is outside. Bring it in first." if c.car.get("status") == "sale" else lifting.refusal(what, c)
	if why:
		Game.tell(why, "warn")
		return
	busy = true
	focus = c
	_hands_empty()
	main.hands(false)
	match what:
		"up": await lifting.up(c, main.player.cam)
		"down": await lifting.down(c, main.player.cam)
		"out": await lifting.engine_out(c, main.player.cam)
		"in": await lifting.engine_in(c, main.player.cam)
	if then and is_instance_valid(c) and c.engine and c.engine.part_nodes.has(then): # or your eyes would have to go right over the car to the other side
		var at := c.engine.part_center(then)
		main.player.place(_beside(c, at))
		await get_tree().physics_frame
		await get_tree().physics_frame
		main.player.face(at)
	await lifting.done(main.player.cam)
	_tried({"up": "ramps", "out": "engine_hoist"}.get(what, ""))
	busy = false
	if not is_instance_valid(c): # sold or gone with its garage while your eyes were on the way back
		return
	c.remember()
	main.hands(true)

## Not on its wheels, or not all there: why it cannot drive or be sold, or "".
func grounded_by(c: Car) -> String:
	if c.asm == null and c.left_open():
		c.add_engine()
	if c.asm == null:
		return ""
	if c.asm.state.get("engine_out", false):
		return "The engine is not in it"
	if c.asm.state.get("raised", "") != "":
		return "It is up on stands"
	return "It is missing a wheel" if Lifting.missing(c) else String(c.asm.ready().why).trim_suffix(".")

## Asked when it is sold: the faults your own work will turn into in the first days on the road.
func will_come_undone(c: Car) -> Array[String]:
	if c.asm == null and c.worked_on():
		c.add_engine()
	return c.asm.come_undone(10) if c.asm else ([] as Array[String])

## The worst of what you left half done up, if you sell it like this. False: you would rather do it again.
func _sell_it_loose(c: Car) -> bool:
	var worst := {}
	for r: Dictionary in c.asm.risks() if c.asm else []:
		if r.fault != "" and r.chance >= 0.25 and r.chance > worst.get("chance", 0.0):
			worst = r
	return worst.is_empty() or await main.stack.ask({"title": "Sell it like this?", "text": "%s It holds for now. When it works loose, the new owner comes back and wants money, and they can see that it was you." % worst.why, "yes": "Sell it anyway", "no": "I will do it again", "danger": true})

func place_cars() -> void:
	var g := Game.g
	_clear_bays()
	_mop()
	var have := {}
	for c: Dictionary in g.cars:
		have[c.id] = true
		if not cars.has(c.id):
			cars[c.id] = _bring(c)
		var n: Car = cars[c.id]
		n.park(true)
		n.stop_engine()
		var home := home_of(c)
		if not n.global_transform.is_equal_approx(home):
			n.global_transform = home
			if c.get("status", "bay") != "sale":
				if n.extra.get("mech", {}).get("lift", {}):
					n.add_engine()
				lifting.restore(n)
			else:
				n.set_meta("ground", home)
		n.reset_physics_interpolation()
		n.drip(float(g.day - int(n.extra.get_or_add("since", g.day))))
	for id: String in cars.keys():
		if not have.has(id):
			cars[id].remember() # Rico may have it, and then your work on it is there to see
			cars[id].queue_free()
			cars.erase(id)
	# Forget the bolts and the paint of cars that are gone for good. One that Rico bought may come back.
	for l: Dictionary in g.rival.lot:
		have[l.car.id] = true
	for id: String in Game.extra.cars.keys():
		if not have.has(id):
			Game.extra.cars.erase(id)
	hood_lamp.check()
	people.arrive()
	rico.refresh()
	for c: Car in cars.values():
		if c.asm and c.car.get("status", "bay") == "sale":
			c.asm.pan_under(false)
	_place_pan()
	album.found(cars.values()) # most have their picture from where you found them

## The last tenant's boat things stand where you have no bay yet. Up to 0.2.7 they stayed there, with your car in the middle of them.
func _clear_bays() -> void:
	var room := main.garage as Garage
	if room and room.junk_bay_2 != (Game.g.bay < 1):
		room.junk_bay_2 = Game.g.bay < 1
	if room and room.junk_bay_3 != (Game.g.bay < 2):
		room.junk_bay_3 = Game.g.bay < 2
	if room and room.yard_built != (Game.g.bay >= 3):
		room.yard_built = Game.g.bay >= 3

func _bring(c: Dictionary) -> Car:
	var n := Car.make(c, Game.extra_of(c))
	n.process_mode = Node.PROCESS_MODE_PAUSABLE
	main.add_child(n)
	if c.get("status", "bay") != "sale":
		n.add_engine() # now, while the screen is dark, and not when the hood goes up
	n.ask = _car_prompt
	n.act = _car_use
	n.lid_moved.connect(func(id: String, open: bool) -> void: hood_lamp.follow(n, id, open))
	if n.extra.has("open"): # whoever stops with the hood up finds it up
		for id: String in n.extra.open.lids:
			n.set_open(id, true, true)
		SeatControls.put(n, n.extra.open.windows)
		n.extra.erase("open") # it may come back another day by another way
	if c.body.get("map") == null:
		c.body.metrics = n.surface.measure()
		c.body.map = "native"
	elif n.surface:
		n.surface.measure_later() # up to 0.2.7 nobody wrote down what your own work had changed
	return n

func all_cars() -> Array:
	return cars.values()

func ask_rules(car: Car, id: String) -> Dictionary:
	return Game.untimed(func() -> Dictionary: return SimGame.check_own(Game.g, car.car, id))

func cost(_car: Car, _id: String) -> String:
	return ""

func refusal(car: Car, id: String) -> String:
	return unable(car, id)

func unable(car: Car, id: String) -> String:
	return car.key().why if id in ["start", "stethoscope", "scanner"] and not car.engine_on else ""

func may_test_drive(car: Car) -> bool:
	return main.has_town() and grounded_by(car) == ""

func clipboard_options(_car: Car) -> Dictionary:
	return {"mine": true}

func _car_prompt(car: Car, zone: String) -> Dictionary:
	if car.car.get("status") == "sale":
		var n: int = Game.g.visits.filter(func(v: Dictionary) -> bool: return v.carId == car.car.id).size()
		return {"verb": "Change the sign on", "name": "the %s" % Facts.short_name(car.car), "detail": "Up for %s. %s" % [Facts.money(car.car.price), "Somebody is here about it" if n else "Buyers come overnight"]}
	if bodywork._on: # nothing stands in the middle of what you are doing
		return {"quiet": true}
	if zone == "engine" and car.car.known.checks.has("hood"):
		return {"verb": "Work on", "name": "the engine"}
	if bodywork.tool:
		return {"verb": WITH[bodywork.tool], "name": "the %s" % Facts.short_name(car.car), "action": "use"}
	if _works_at(car, zone):
		return {"verb": "Work on", "name": "this wheel" if zone.begins_with("wheel_") else "the underside"}
	var p: Dictionary = super(car, zone)
	if zone == "cabin" and main.has_town() and p.get("detail", "") and grounded_by(car):
		p.detail = "It stays here. %s." % grounded_by(car)
	elif zone != "cabin" and not zone.begins_with("wheel_") and zone != "under" and car.car.known.checks.has("panels"):
		p.detail = "What is wrong, what it is worth, and selling it"
	return p

func _car_use(car: Car, zone: String) -> void:
	if busy or talking():
		return
	focus = car
	if car.car.get("status") == "sale":
		_show("sell", Facts.sell(car.car))
	elif zone == "engine" and car.car.known.checks.has("hood"):
		work_on(car)
	elif _works_at(car, zone):
		var p := _part_at(car, zone)
		work_on(car, p)
		if not _bad_parts(car).has(p):
			repair.work.no_goal()
	else:
		await super(car, zone)

## On stands, a wheel and the underside are places to begin as well, once you have had a look at them.
func _works_at(car: Car, zone: String) -> bool:
	if car.asm == null or car.asm.state.get("raised", "") == "" or car.asm.state.get("engine_out", false):
		return false
	return car.car.known.checks.has("wheels") and zone.begins_with("wheel_") or car.car.known.checks.has("under") and zone == "under"

## What has to come off for the faults you know of.
func _bad_parts(car: Car) -> Array:
	var bad := []
	for f: String in car.car.known.proven:
		if SimCar.has_fault(car.car, f):
			bad.append_array(car.asm.cure_parts(f))
	return bad

## The part to begin with there: the one you know to be bad, or else whatever is nearest.
func _part_at(car: Car, zone: String) -> String:
	var bad := _bad_parts(car)
	var at := car.at_spot(zone)
	var best := ""
	var least := INF
	for p: String in car.asm.part_ids:
		if car.asm.parts[p].get("where", "bay") != ("wheel" if zone.begins_with("wheel_") else "under"):
			continue
		var d: float = car.engine.part_center(p).distance_to(at) - (1000.0 if bad.has(p) else 0.0)
		if d < least:
			least = d
			best = p
	return best

## What to do next on the car under your hands. The first flip stays with one fault.
func next_step() -> Dictionary:
	return Guide.engine(repair, main.tutorial.fault() if main.tutorial else "")

var _step_was := 0

## With help: the next step stands on the screen and its bolts are lit. Without: only when you ask.
func _show_step() -> void:
	var w := repair.work
	var teaching: bool = main.tutorial != null and main.tutorial.on
	if not teaching and Guide.level() != "guided" and not w.simple():
		if _step_was:
			_step_was = 0
			w.view.mark({})
			main.hud_call("objective", [{}])
		return
	var at := w.hands.place() if w.simple() and not w.hands.at_work() and w.hands.n.get("do", "") != "buy_tool" and not w.hands.aim.get("lit", false) and w.is_processing() else Vector3.INF
	main.hud_call("pointer", [{"world": at, "text": "Click here", "color": "blue"} if at.is_finite() else {}])
	if w.doing != WorkMode.Doing.NOTHING or w.inspect_open or w.hands.at_work():
		return
	var n := next_step()
	w.view.mark(Guide.lights(w.asm, n, teaching))
	if teaching:
		main.tutorial.working(n)
	elif [n.say, n.get("how", "")].hash() != _step_was:
		_step_was = [n.say, n.get("how", "")].hash()
		main.hud_call("objective", [{"title": "Next on the %s" % Facts.short_name(repair.car.car), "text": n.say, "how": n.get("how", "")}])

## What two hands cannot do alone, while one button does everything: money, the jack and the hoist.
func _hands_ask(n: Dictionary) -> void:
	var w := repair.work
	var c := repair.car
	match n.do:
		"pan":
			for x: Car in cars.values():
				if x.asm:
					x.asm.pan_under(x == c)
			_place_pan()
		"fill":
			fill_up(c, n.fluid)
		"buy_part":
			if main.refused("order", {"part": "part:" + n.part, "grade": "new"}):
				return
			var name_: String = c.asm.set_name_of(n.parts)
			if await _may_pay("New %s" % name_, n.price, "" if not n.has("fault") or Guide.pays(c.car, n.fault) else "This repair costs more than it adds to the price of the car."):
				var r := {}
				for p: String in n.parts:
					r = repair.buy(c, p, "new")
				_said(r, "%s: yours." % Facts.up(name_), "cash")
				if r.ok and not c.asm.is_on(n.part):
					w.hands.start(n.part, false)
			elif n.has("fault"):
				Guide.not_now(c.car, n.fault)
		"buy_tool":
			if main.refused("catalog"):
				return
			if await _may_pay(Facts.up(Toolkit.item(n.buy).name), Toolkit.item(n.buy).price):
				_said(_get_tool(n.buy), "%s: yours." % Toolkit.item(n.buy).name, "cash")
				_new_wrench()
			elif n.has("fault"):
				Guide.not_now(c.car, n.fault)
		"reach":
			await _move_car(c, n.part, ["up"])
		"hoist_out":
			await _move_car(c, n.part, ["down", "out"])
		"hoist_in":
			await _move_car(c, n.part, ["down", "in"])
		"done":
			var up: bool = c.asm.state.raised != ""
			w.leave()
			if up:
				await lift("down", c)
			if not (main.tutorial and main.tutorial.on):
				_say_next(Guide.home(self))

func _may_pay(what: String, price: int, why := "") -> bool:
	repair.work.hold_on(true)
	main.hands(false)
	var yes := false
	var text := "%sIt costs %s. You have %s." % [why + "\n\n" if why else "", Facts.money(price), Facts.money(Game.g.cash)]
	if price > Game.g.cash:
		await main.stack.ask({"title": what, "text": text, "yes": "All right", "no": ""})
	else:
		yes = await main.stack.ask({"title": what, "text": text, "yes": "Buy it for %s" % Facts.money(price), "no": "Not now"})
	back_to_hands()
	return yes

## A tool by the name the guide has for it, from whichever shelf of the catalog it is on.
func _get_tool(id: String) -> Dictionary:
	if SimFaults.TOOLS.has(id):
		return SimGame.buy_tool(Game.g, id)
	if Toolkit.BUY.has(id):
		return Toolkit.buy(id)
	var box := Repair.toolbox()
	var q := box.quote(id)
	if q.ok:
		SimGame.spend(Game.g, q.price, Toolkit.item(id).name)
		box.own(id)
		Repair.keep(box)
		Game.soon()
	return q

## Up on stands, back down, the engine out or in: then on with the part it was for.
func _move_car(c: Car, part: String, how: Array) -> void:
	repair.work.leave()
	for what: String in how:
		if what == "down" and c.asm.state.raised == "":
			continue
		await lift(what, c, part if what == "up" else "")
		if not is_instance_valid(c):
			return
	work_on(c, part)

func hint() -> void:
	var n := Guide.home(self)
	main.hud_call("hush", []) # whoever asks wants one answer, not that and three old ones
	if n.do == "pick":
		return pick_car()
	if _by_key(n) and nearest() == n.car:
		if await _do_it(n):
			return
		if bodywork.tool != n.tool:
			pick("body:" + n.tool)
		_led = n.tool
		n.how = "Here is the %s. Hold {key:use} on the car." % String(Bodywork.NAMES[n.tool]).to_lower()
	elif _by_key(n):
		n.how = BESIDE
	_point(n)

## In front of it, looking at it.
func _stand_by(car: Car) -> void:
	main.player.place(_beside(car, car.to_global(Vector3(-car.size.x * 0.5, 0.7, -car.size.z * 0.3))))
	main.player.face(car.global_position + Vector3.UP * 0.7)

## The free workshop: any car you like.
func pick_car() -> void:
	main.hands(false)
	main.stack.show_screen("pick_car", Playground.page(true))

func _another(model: String, state: String) -> void:
	var out := Playground.goes(Game.g)
	if out and not await main.stack.ask({"title": "Every bay is full", "text": "The %s goes to make room for it." % Facts.short_name(out), "yes": "Fine", "no": "Leave it"}):
		return
	busy = true
	back_to_hands()
	main.hands(false)
	_hands_empty()
	await main.fade(true)
	var c := Playground.add(Game.g, model, state)
	place_cars()
	_stand_by(cars[c.id])
	await main.fade(false)
	busy = false
	main.hands(true)
	_say_next(Guide.home(self))

## Only tells what comes next. Nothing begins without a key.
func _say_next(n: Dictionary) -> void:
	if _by_key(n):
		n.how = "Press {key:next_job} and it begins." if nearest() == n.car else BESIDE
	_point(n)

const BESIDE := "Stand next to the car and press {key:next_job}."

func _point(n: Dictionary) -> void:
	if n.do == "body" and n.get("car") and n.tool in ["wash", "grind", "prime", "spray"]: # the very spot, not only the car
		var c: Car = n.car
		c.surface.nearest_left(n.tool, main.player.cam.global_position, func(d: Dictionary) -> void: show_hint(n, d.get("at", _place_of(n))))
		return
	if n.do == "body" and n.get("car") and n.tool == "dent":
		show_hint(n, bodywork.todo(n.car, "dent"))
		return
	show_hint(n, _place_of(n))

## One button for everything: is this something the hint key begins when you stand next to the car?
func _by_key(n: Dictionary) -> bool:
	if not Guide.simple() or not n.get("car"):
		return false
	match n.do:
		"body", "engine", "again", "magnet", "buy_tool", "fill", "sell": return true
		"check", "try": return not SimFaults.CHECKS[n.check].get("drive", false) or may_test_drive(n.car)
		"buy_part": return n.has("fault")
	return false

## Begins it. False: that was only a tool for the hand, and there is more to say.
func _do_it(n: Dictionary) -> bool:
	var c: Car = n.car
	match n.do:
		"body": return false
		"sell":
			if main.refused("sell"):
				return true
			begin_step()
			focus = c
			main.hands(false)
			main.stack.show_screen("sell", Facts.sell(c.car))
			return true
		"fill":
			fill_up(c, n.fluid)
			return true
		"magnet":
			pick("magnet")
			n.how = "Here it is. Slide it along the paint."
			_point(n)
			return true
		"check", "try":
			if SimFaults.CHECKS[n.check].get("drive", false): # the road is yours
				begin_step()
				sit(c)
				return true
			if main.tutorial and main.tutorial.on or n.check in Meters.KINDS:
				begin_step(Guide.CHECK_SAY[n.check] % Facts.short_name(c.car))
				await check(c, n.check)
			else:
				await look_on(c, func() -> Dictionary:
					var m := Guide.home(self)
					return m if m.get("car") == c else {})
			if main.player.enabled:
				_say_next(Guide.home(self))
			return true
		"engine", "again":
			var part: String = n.get("part", c.asm.cure_parts(n.fault)[0] if n.has("fault") else "")
			begin_step()
			if part and c.asm.parts[part].get("where", "bay") in ["wheel", "under"] and c.asm.state.get("raised", "") == "":
				await lift("up", c, part)
				if not is_instance_valid(c) or c.asm.state.get("raised", "") == "":
					return true
			work_on(c, part)
			return true
		"buy_tool":
			var t := Toolkit.item(n.buy)
			if await _may_pay(Facts.up(t.name), t.price, n.say.replace(" (%s)" % Facts.money(t.price), "")):
				begin_step()
				_said(_get_tool(n.buy), "%s: yours." % Facts.up(t.name), "cash")
				var next := Guide.home(self)
				if next.do == "body" and next.get("car") == c and next.tool == n.buy: # you bought it to use it
					await hint()
					return true
			else:
				Guide.not_now(c.car, n.buy)
			_say_next(Guide.home(self))
			return true
	var hands: bool = Repair.BY_HAND.has(n.fault)
	var cost := SimCar.part_cost(c.car, n.fault, "new")
	var d := {"title": SimFaults.FAULTS[n.fault].name, "text": "%s\n\nIt costs %s. You have %s." % [Guide.HAND_SAY[Repair.BY_HAND[n.fault]] if hands else "The new part is fitted right away.", Facts.money(cost), Facts.money(Game.g.cash)]}
	d.merge({"yes": "All right", "no": ""} if cost > Game.g.cash else {"yes": "Do it for %s" % Facts.money(cost), "no": "Not now"})
	main.hands(false)
	var yes: bool = await main.stack.ask(d)
	back_to_hands()
	if yes and cost <= Game.g.cash:
		begin_step()
		focus = c
		await _order("job:" + n.fault, "new")
	else:
		Guide.not_now(c.car, n.fault)
		_say_next(Guide.home(self))
	return true

## Where in the garage a step of the guide happens.
func _place_of(n: Dictionary) -> Vector3:
	match "" if _by_key(n) else n.do:
		"ads", "buy_part", "letter", "auction": return thing("computer")
		"order", "deliver": return thing("phone")
		"buy_tool": return thing("catalog")
		"night": return thing("personnel_door")
		"meet":
			var p: Node3D = people.people.get(Game.g.visits[0].id)
			return p.global_position + Vector3.UP * 1.9 if p else Vector3.INF
	var c: Car = n.get("car")
	if c == null:
		return Vector3.INF
	if n.has("zone"):
		return c.at_spot(n.zone)
	return c.at_spot({"hood": "engine", "wheels": "wheel_fl", "under": "under", "cabin": "cabin", "start": "cabin"}.get(n.get("check", ""), "engine" if n.do in ["engine", "again"] else "body"))

## The middle of the thing of this kind in the garage.
func thing(kind: String) -> Vector3:
	for n: Node in get_tree().get_nodes_in_group("interact"):
		if n is Node3D and n.get_meta("kind", "") == kind and main.garage.is_ancestor_of(n):
			for m: MeshInstance3D in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
				return m.global_transform * m.get_aabb().get_center()
			return (n as Node3D).global_position
	return Vector3.INF

func talking() -> bool:
	return people.talk.active

func work_on(car: Car, part := "") -> void:
	if main.refused("work"):
		return
	focus = car
	_hands_empty()
	main.hands(false)
	repair.work.hands.strict = main.tutorial != null and main.tutorial.on
	if not repair.begin(car, main.player, part):
		main.hands(true)
	_step_was = 0
	_guide()

func _repaired() -> void:
	main.player.cam.make_current()
	main.hud_call("keys", [])
	main.hud_call("tool", [{}])
	main.hud_call("fastener", [{}])
	main.hud_call("work_hover", [{}])
	main.hud_call("pointer", [{}])
	if _step_was:
		_step_was = 0
		main.hud_call("objective", [{}])
	main.hands(true)
	_guide()

func _free_the_hands() -> void:
	_hands_empty()

func _hands_empty() -> void:
	magnet.on = false
	bodywork.tool = ""
	main.hud_call("tool", [{}])

# ---------- tools ----------

func tools() -> Array:
	var out := super()
	for id: String in BODY_TOOLS:
		if not Toolkit.has(id):
			continue
		var t: Array = BODY_TOOLS[id]
		var d := {"id": "body:" + id, "name": t[0], "icon": t[1], "about": t[2], "group": "Body"}
		if id == "spray":
			d.sizes = PAINTS.keys()
			d.swatches = PAINTS.values()
		out.append(d)
	var c0 := nearest()
	if c0 and c0.car.get("status") != "sale":
		var box := Repair.toolbox()
		var up: bool = c0.asm != null and c0.asm.state.get("raised", "") != ""
		var gone: bool = c0.asm != null and c0.asm.state.get("engine_out", false)
		var name_ := Facts.short_name(c0.car)
		if up or box.owns("floor_jack") or box.owns("lift"):
			out.append({"id": "lift:down" if up else "lift:up", "name": "Let the car down" if up else "Jack and stands", "icon": "jack", "group": "Lifting", "about": "Put the %s back on its wheels." % name_ if up else "Get the %s off the ground, one corner at a time." % name_})
		if gone or not up and box.owns("engine_hoist"):
			out.append({"id": "lift:in" if gone else "lift:out", "name": "Engine back in" if gone else "Engine hoist", "icon": "engine_hoist", "group": "Lifting", "about": "Hang it on the hoist and lower it into the %s." % name_ if gone else "Everything that ties the engine to the car comes off first."})
		out.append_array(_wet_tools(c0))
	if bodywork.tool and KID.has(bodywork.tool) and nearest():
		var c := nearest()
		var left := c.surface.left(bodywork.tool)
		if left > 1.0:
			var q := SimGame.helper_quote(Game.g, c.car, KID[bodywork.tool], left)
			out.append({"id": "kid", "name": "Pay the kid to finish", "icon": "person", "about": "%s, with paint and wages, for the rest of it." % Facts.money(q.cost)})
	return out

func in_hand() -> String:
	return bodywork.tool if bodywork.tool else super()

const MORE := {"text": "More tools in the catalog", "action": "catalog"}

func open_tools() -> void:
	show_tools({"title": "Toolbox", "tools": tools(), "current": "magnet" if magnet.on else "body:" + bodywork.tool if bodywork.tool else "hand", "more": {} if Game.free else MORE})

## The wrenches, while you stand over an engine. The one the next bolt wants is marked, with the size it needs.
func open_wrenches() -> void:
	var w := repair.work
	var n := next_step()
	var list: Array = []
	var sizes := w.tools.sizes()
	for id in w.tools.owned:
		var t := MechTools.tool_data(id)
		if not t.kind in ["driver", "treat", "clean"] or t.has("uses") and w.tools.uses.get(id, 0) <= 0:
			continue
		var d := {"id": "work:" + id, "name": t.name, "icon": t.get("icon", id), "about": t.about}
		if t.get("group", "") == "socket":
			d.sizes = sizes.map(func(s: float) -> String: return MechTools.num(s) + " mm")
			d.size = MechTools.num(w.socket) + " mm"
		if n.get("tool", "") == id and n.get("bolt", "") != "" and Guide.level() != "expert":
			d.mark = true
			d.why = "The next bolt wants the %s." % Toolkit.wants(w.asm.fasteners[n.bolt], w.asm.fs(n.bolt))
			if d.has("sizes") and n.socket > 0.0:
				d.size = MechTools.num(n.socket) + " mm"
		list.append(d)
	list.append_array(_wet_tools(repair.car, n.get("fluid", "")))
	w.hold_on(true)
	main.stack.show_screen("toolbox", {"title": "Wrenches", "tools": list, "current": "work:" + w.tool, "more": {} if Game.free else MORE})

## The parts store, by phone, with the car still open in front of you.
func call_store() -> void:
	repair.work.hold_on(true)
	focus = repair.car
	var n := next_step()
	var want: String = "part:" + n.part if n.do == "buy_part" else ""
	main.stack.show_screen("parts_catalog", Facts.parts(focus.car, focus, want))

func _unhandled_input(e: InputEvent) -> void:
	if repair.work.active and main.stack.top() == null and not busy:
		if e.is_action_pressed("tool_wheel"):
			get_viewport().set_input_as_handled()
			if repair.work.simple():
				Game.tell("The right tool comes by itself. Click what glows.", "info")
				return
			open_wrenches()
		elif e.is_action_pressed("notebook"):
			get_viewport().set_input_as_handled()
			call_store()
		return
	super(e)

func back_to_hands() -> void:
	if repair.work.active and repair.work.camera.current:
		if main.stack.top():
			main.stack.close_top()
		if main.stack.top() == null:
			repair.work.hold_on(false)
		return
	super()

## The drain pan, and what has run out. `next`: the one the guide asks for.
func _wet_tools(c: Car, next := "") -> Array:
	var in_: bool = c.asm != null and c.asm.state.pan
	var out: Array = [{"id": "pan:out" if in_ else "pan:in", "name": "Pan away" if in_ else "Drain pan", "icon": "drain_pan", "group": "Lifting",
		"about": "Take it out from under the %s." % Facts.short_name(c.car) if in_ else "Under the engine with it, before you open anything with oil or coolant in it."}]
	for f: String in FLUIDS if c.asm else {}:
		if float(c.asm.state.fluids.get(f, 1.0)) < 0.5:
			out.append({"id": "fluid:" + f, "name": FLUIDS[f][0], "icon": FLUIDS[f][1], "group": "Lifting", "mark": next == f, "why": "There is none in it." if next == f else "",
				"about": "Back in with what the pan has caught." if c.asm.has_caught(f) else "A new fill for %s." % Facts.money(FLUIDS[f][2])})
	return out

## The one drain pan goes under this car, or back to its place.
func pan(c: Car, under: bool) -> void:
	c.add_engine()
	if c.asm == null:
		return
	for x: Car in cars.values():
		if x.asm:
			x.asm.pan_under(under and x == c)
	_place_pan()
	Sfx.play("tool_put", c.to_global(Vector3(c.spots.engine.x, 0.1, c.spots.engine.z)))
	Game.tell("The pan is under the engine. Whatever runs out now stays off the floor." if under else "The pan is back in its corner.", "info")
	Game.soon()

func _place_pan() -> void:
	var n := main.garage.get_node_or_null("workshop/drain_pan") as Node3D
	if n == null:
		return
	if not n.has_meta("home"):
		n.set_meta("home", n.global_transform)
		var q := CylinderMesh.new()
		q.top_radius = 0.2
		q.bottom_radius = 0.2
		q.height = 0.004
		q.material = StandardMaterial3D.new()
		(q.material as StandardMaterial3D).roughness = 0.06
		var m := MeshInstance3D.new()
		m.name = "Caught"
		m.mesh = q
		m.position.y = 0.085
		n.add_child(m)
	var under: Array = cars.values().filter(func(c: Car) -> bool: return c.asm != null and c.asm.state.pan)
	var c: Car = under[0] if under else null
	n.global_transform = n.get_meta("home") if c == null else Transform3D(n.get_meta("home").basis, c.to_global(Vector3(c.spots.engine.x, 0, c.spots.engine.z)) * Vector3(1, 0, 1) + Vector3(0, n.get_meta("home").origin.y, 0))
	for s: CollisionShape3D in n.find_children("*", "CollisionShape3D", true, false):
		s.disabled = c != null # you reach past it
	var wet: Array = FLUIDS.keys().filter(func(f: String) -> bool: return c != null and c.asm.has_caught(f))
	var film := n.get_node("Caught") as MeshInstance3D
	film.visible = not wet.is_empty()
	if wet:
		((film.mesh as CylinderMesh).material as StandardMaterial3D).albedo_color = FLUIDS[wet[0]][4]

## It runs out of this part: into the pan, or over the floor, where it stays until tonight.
func _ran_out(part: String, fluid: String, caught: bool) -> void:
	var c := repair.car
	if caught:
		_place_pan()
		return
	var at := c.to_local(c.engine.seat_center(part)) if c.engine else Vector3(c.spots.engine)
	var p := Leak.make(FLUIDS[fluid][3], int(c.car.get("seed", 1)) + _spills.size(), 4.0, at.y)
	p.set_process(false) # it ran out in one go: nothing drips any more
	main.garage.add_child(p)
	p.global_position = c.to_global(at) * Vector3(1, 0, 1) + Vector3(0, c.global_position.y if c.asm.state.raised == "" else 0.0, 0)
	_spills.append([Game.g.day, p])
	var m := ((p.get_child(0) as MeshInstance3D).mesh as PlaneMesh).material as ShaderMaterial
	p.create_tween().tween_method(func(v: float) -> void: m.set_shader_parameter("reach", v), 0.08, 0.95, 4.0).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)

func _mop(all := false) -> void:
	for s: Array in _spills.duplicate():
		if all or s[0] != Game.g.day:
			s[1].queue_free()
			_spills.erase(s)

## The garage stays when this career goes.
func _put_away() -> void:
	_mop(true)
	var n := main.garage.get_node_or_null("workshop/drain_pan") as Node3D if is_instance_valid(main.garage) else null
	if n and n.has_meta("home"):
		n.global_transform = n.get_meta("home")
		(n.get_node("Caught") as Node3D).visible = false

func fill_up(c: Car, fluid: String) -> void:
	var can: Dictionary = c.asm.can_fill(fluid) if c.asm else {"ok": false, "why": "There is enough %s in it." % fluid}
	if not can.ok:
		Game.tell(can.why, "warn")
		return
	var free: bool = c.asm.has_caught(fluid)
	var price: int = 0 if free else FLUIDS[fluid][2]
	if price > Game.g.cash:
		Game.tell("It costs %s. You have %s." % [Facts.money(price), Facts.money(Game.g.cash)], "warn")
		return
	if price:
		SimGame.spend(Game.g, price, "%s for the %s" % [FLUIDS[fluid][0], Facts.short_name(c.car)])
		c.car.spent += price
		Game.charge(c.car, "parts", price)
	c.asm.fill(fluid)
	_place_pan()
	Sfx.play("oil_drain", c.to_global(c.spots.engine))
	Game.tell("The %s from the pan is back in it." % fluid if free else "New %s for %s. It is full again." % [fluid, Facts.money(price)], "good")
	Game.soon()

func pick(id: String, size := "") -> void:
	if id.begins_with("pan:") or id.begins_with("fluid:"):
		var at_it: Car = repair.car if repair.work.active else nearest()
		if at_it == null:
			Game.tell("Stand next to a car first.", "warn")
		elif id.begins_with("pan:"):
			pan(at_it, id == "pan:in")
		else:
			fill_up(at_it, id.trim_prefix("fluid:"))
		return
	if id.begins_with("work:"):
		repair.work.choose_tool(id.trim_prefix("work:"))
		if size:
			repair.work.choose_socket(size.to_float())
		return
	if id == "kid":
		await _kid()
		return
	bodywork.tool = ""
	if id.begins_with("lift:"):
		await lift(id.trim_prefix("lift:"))
		return
	if id.begins_with("body:"):
		magnet.on = false
		var t := id.trim_prefix("body:")
		_spray = PAINTS.get(size, "")
		var c := nearest()
		if t == "spray":
			var own: Variant = c.car.body.get("paint") if c else null # null on a car nobody has painted yet
			var hex: String = _spray if _spray else str(own) if own else str(c.car.color) if c else "#b3322a"
			bodywork.color = Color(hex)
			if c:
				c.car.body.paint = hex
		bodywork.tool = t
	else:
		await super(id)

var _led := ""      ## the tool in your hand was the right one for what comes next
var _rest := 0.0    ## seconds since you last worked with it

## One button for everything, on the metal too: once a tool has nothing left to do the next one is in your hand, and after the last one it is empty.
## A tool you chose for something else stays.
func _lead_the_hand(dt: float) -> void:
	var t := bodywork.tool
	if t == "" or not Guide.simple() or busy or main.tutorial and main.tutorial.on:
		return
	var c := nearest()
	if c == null or bodywork._on or main.stack.top() or not main.player.enabled:
		_rest = 0.0
		return
	_rest += dt
	if _rest < 0.8:
		return
	_rest = 0.0
	var n := Guide.body_step(c)
	if n.get("do", "") != "body": # a tool to buy is not a tool in the hand
		n = {}
	if n.get("tool", "") == t:
		_led = t
	elif _led == t:
		pick("body:" + n.tool if n else "hand")
		_led = n.get("tool", "")
		main.hud_call("hush", [])
		if n:
			Game.tell("Done. %s" % n.say, "good")
		else:
			Game.tell("Done. The tools are put away.", "good")
			_say_next(Guide.home(self))

var _spotting := false

## "4% of the body still needs it": here.
func _show_spot() -> void:
	if repair.work.active or meters.busy or lifting.busy:
		_spotting = false
		return
	var at := bodywork.todo(nearest()) if Guide.simple() and bodywork.tool else Vector3.INF
	if at.is_finite():
		main.hud_call("pointer", [{"world": at, "text": "", "color": "blue", "far": true}])
	elif _spotting:
		main.hud_call("pointer", [{}])
	_spotting = at.is_finite()

func _body_note(i: Dictionary) -> void:
	if i.tool == "":
		main.hud_call("tool", [{}])
		return
	var t: Array = BODY_TOOLS[i.tool]
	var note: String = t[2]
	if i.left > 0.0:
		note = "%d%% of the body still needs it" % ceili(i.left)
	if i.cost > 0.5:
		note = note.trim_suffix(".") + ". %s for material so far" % Facts.money(i.cost)
	main.hud_call("tool", [{"id": t[1], "name": t[0], "note": note}])

func _kid() -> void:
	var c := nearest()
	var t := bodywork.tool
	if c == null or t == "":
		return
	var r: Dictionary = Game.untimed(func() -> Dictionary: return SimPlay.hire(Game.g, c.car, KID[t], c.surface.left(t)))
	if not r.ok:
		Game.tell(r.why, "warn")
		return
	Game.material("The kid and the material for the %s" % Facts.short_name(c.car), Facts.short_name(c.car))
	Game.keep_book()
	Game.charge(c.car, "help", r.cost)
	busy = true
	main.hands(false)
	await main.fade(true)
	c.surface.finish(t, c.surface.left(t) * r.share)
	c.car.body.metrics = c.surface.measure()
	Game.soon()
	await get_tree().create_timer(0.3).timeout
	await main.fade(false)
	busy = false
	main.hands(true)
	Game.tell("The kid did %s for %s." % ["the rest" if r.share > 0.99 else "what they could before closing", Facts.money(r.cost)], "good")

# ---------- things in the garage ----------

## The orders, and from now on you know who is asking: the hint key does not send you to the phone for them again.
func _heard() -> Dictionary:
	Game.extra.heard = SimOrders.offers(Game.g).map(func(o: Dictionary) -> String: return o.id)
	return Facts.orders()

func _computer(tab := "ads") -> void:
	var d := Facts.computer(tab)
	d.photos = photos
	_show("computer", d)
	var ads: Array = Game.g.listings + (Game.g.rival.lot if d.ads.any(func(a: Dictionary) -> bool: return a.rico) else [])
	photos.keep_only(ads)
	photos.want(ads)

func _used(n: Node, _player: Node) -> void:
	if busy or talking():
		return
	var kind: String = n.get_meta("kind", "")
	if main.refused({"catalog": "catalog", "tool_catalog": "catalog", "filing_cabinet": "catalog", "personnel_door": "end_day", "bed": "end_day", "sofa": "end_day", "phone": "orders", "computer": "computer"}.get(kind, "")):
		return
	match kind:
		"computer":
			_computer()
		"phone":
			phone.pick_up()
			if Game.g.orders:
				_show("orders", _heard())
			else:
				Game.tell("Nobody has called. People who want a certain car leave a message here.", "info")
		"notebook", "key_board":
			_show("notebook", Facts.notebook())
		"calendar":
			Game.tell("Day %d. %s" % [Game.g.day, Facts.rent_line()], "info")
		"tool_chest", "workbench":
			open_tools()
		"shelf", "parts_shelf":
			_show("parts_shelf", _shelf())
		"catalog", "tool_catalog", "filing_cabinet":
			_show("upgrades", Facts.upgrades())
		"notice_board":
			_show("album", {"pages": album.pages()})
		"ledger", "safe", "desk":
			_show("finances", Facts.finances())
		"personnel_door", "bed", "sofa":
			await ask_end_day()
		_:
			if not garage_can(n):
				Game.tell(String(n.get_meta("label", "Nothing to do here.")), "info")

func garage_can(n: Node) -> bool:
	return main.garage.has_method("use") and main.garage.call("use", n) != false

func _shelf() -> Dictionary:
	var out: Array = []
	for c: Dictionary in Game.g.cars:
		var node: Car = cars[c.id]
		var here: bool = c.get("status", "bay") != "sale"
		for x: Dictionary in Game.extra_of(c).get("shelf", []):
			node.add_engine()
			out.append({"id": "%s|%s" % [c.id, x.part], "name": Facts.up(node.asm.name_of(x.part)), "grade": Facts.GRADES[x.grade][0], "for": SimModels.label(c), "fits": here, "why": "" if here else "It is outside. Bring it in first."})
	return {"parts": out}

## To the car, on the side where the part is that you want to get at, with everything open that is over it.
func _to_the_car(car: Car, part: String) -> void:
	busy = true
	main.hands(false)
	await main.fade(true, 0.3)
	car.add_engine()
	if car.engine:
		car.open_for(part, true)
		var at: Vector3 = car.engine.part_center(part) if part else car.to_global(car.spots.engine)
		main.player.place(_beside(car, at))
		await get_tree().physics_frame
		await get_tree().physics_frame
		main.player.face(at)
	busy = false
	work_on(car, part)
	await main.fade(false, 0.35)

## A free place to stand at this point of the car, looking at it: the side it is on, or else around the car.
func _beside(car: Car, at: Vector3) -> Transform3D:
	var p := car.to_local(at)
	var side := -1.0 if p.x < 0.0 else 1.0
	var end := -1.0 if p.z < 0.0 else 1.0
	var along := clampf(p.z, -car.size.z * 0.4, car.size.z * 0.4)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = main.player.shape.shape
	q.exclude = [main.player.get_rid()]
	q.collision_mask = main.player.collision_mask
	var best := Transform3D.IDENTITY
	for x: Vector3 in [Vector3(side * (car.size.x * 0.5 + 0.5), 0, along), Vector3(-side * (car.size.x * 0.5 + 0.5), 0, along), Vector3(0, 0, end * (car.size.z * 0.5 + 0.5)), Vector3(side * (car.size.x * 0.5 + 0.5), 0, 0)]:
		var there := car.to_global(x)
		there.y = main.player.global_position.y
		var to := Vector3(at.x - there.x, 0, at.z - there.z)
		var t := Transform3D(Basis.looking_at(to if to.length() > 0.05 else Vector3.FORWARD), there)
		if best == Transform3D.IDENTITY:
			best = t
		q.transform = Transform3D(Basis.IDENTITY, there + Vector3.UP * 0.06) * main.player.shape.transform
		if main.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			return t
	return best

# ---------- what every screen here does ----------

func on_screen(screen: String, id: String, d: Dictionary) -> void:
	var g := Game.g
	match [screen, id]:
		["negotiation", _]:
			await people.talk.act(id, d)
		["toolbox", "catalog"]:
			main.stack.close_top()
			main.stack.show_screen("upgrades", Facts.upgrades())
		["toolbox", "pick"]:
			back_to_hands()
			await pick(d.id, d.get("size", ""))
		["clipboard", "sell"]:
			main.stack.show_screen("sell", Facts.sell(focus.car), true)
		["clipboard", "work"]:
			main.stack.close_top()
			if focus.shut_over(): # you are wherever you were when you took the clipboard
				await _to_the_car(focus, "")
			else:
				work_on(focus)
		["clipboard", "parts"], ["parts_shelf", "catalog"]:
			if focus == null or not cars.values().has(focus):
				focus = nearest() if nearest() else cars.values()[0] if cars else null
			if focus:
				main.stack.show_screen("parts_catalog", Facts.parts(focus.car, focus), true)
			else:
				Game.tell("Parts are for a car. You have none yet.", "warn")
		["parts_catalog", "buy"]:
			if not main.refused("order", d):
				_order(d.part, d.grade)
		["parts_shelf", "take"]:
			var p: PackedStringArray = d.id.split("|")
			main.stack.close_top()
			await _to_the_car(cars[p[0]], p[1])
		["computer", "visit"] when main.refused("visit", d):
			pass
		["computer", "auction"] when main.refused("auction"):
			pass
		["computer", "orders"] when main.refused("orders"):
			pass
		["computer", "upgrades"] when main.refused("catalog"):
			pass
		["toolbox", "catalog"] when main.refused("catalog"):
			pass
		["sell", "list"] when main.refused("list", {"price": d.get("price", 0), "told": d.get("told", []), "car": focus.car}):
			pass
		["sell", "unlist"] when main.refused("unlist"):
			pass
		["sell", "scrap"] when main.refused("scrap"):
			pass
		["computer", "visit"]:
			photos.stop()
			main.stack.close_top()
			go.emit("visit", {"id": d.id})
		["computer", "auction"]:
			main.stack.close_top()
			go.emit("auction", {})
		["computer", "refund"], ["computer", "refuse"]:
			_answer(d.id, id == "refund")
			if main.stack.find_screen("computer"):
				_computer("mail" if g.mail else "ads")
		["computer", "orders"]:
			phone.hush()
			main.stack.show_screen("orders", _heard())
		["computer", "parts"]:
			focus = nearest() if nearest() else cars.values()[0] if cars else null
			if focus:
				main.stack.show_screen("parts_catalog", Facts.parts(focus.car, focus))
			else:
				Game.tell("Parts are for a car. You have none yet.", "warn")
		["computer", "upgrades"]:
			main.stack.show_screen("upgrades", Facts.upgrades())
		["orders", "take"]:
			var r: Dictionary = SimGame.take_order(g, d.id)
			_said(r, "%s is counting on you. Cars that fit are marked in the paper." % Facts.first(r.order.name) if r.ok else "", "cash")
			_orders()
		["orders", "more"]:
			var r: Dictionary = SimGame.ask_more(g, d.id)
			if r.ok:
				var who := Facts.first(r.order.name)
				_said(r, {"more": "%s will pay %s." % [who, Facts.money(r.order.pay)], "same": "%s said what it is worth to them, and meant it." % who, "gone": "%s hung up." % who}[r.result], "cash" if r.result == "more" else "phone_down", {"more": "good", "same": "warn", "gone": "bad"}[r.result])
			else:
				_said(r, "")
			_orders()
		["orders", "drop"]:
			var o: Variant = SimMath.by_id(g.orders, d.id)
			if o and await main.stack.ask({"title": "Tell %s you cannot do it?" % Facts.first(o.name), "text": "The %s deposit goes back, and they will remember." % Facts.money(o.deposit), "yes": "Tell them", "no": "Keep the order", "danger": true}):
				SimGame.drop_order(g, d.id)
				Game.tell("%s has the deposit back." % Facts.first(o.name), "warn")
			_orders()
		["orders", "deliver"]:
			await _deliver(d.id, d.car)
		["sell", "list"]:
			if grounded_by(focus):
				Game.tell("%s. Nobody buys that." % grounded_by(focus), "warn")
				return
			if not await _sell_it_loose(focus):
				return
			SimGame.list_for_sale(g, focus.car, d.price, d.told)
			back_to_hands()
			await _move_cars("Out on the row for %s. Buyers come in the morning." % Facts.money(d.price))
		["sell", "unlist"]:
			SimGame.unlist(g, focus.car)
			back_to_hands()
			await _move_cars("Back inside.")
		["sell", "scrap"]:
			var c := focus.car
			if await main.stack.ask({"title": "Scrap the %s?" % Facts.short_name(c), "text": "The yard pays %s. It comes back as cubes." % Facts.money(SimGame.scrap_quote(c)), "yes": "Scrap it", "no": "Keep it", "danger": true}):
				var v: int = SimGame.scrap_car(g, c)
				Lifeline.settle(g)
				Sfx.play("cash")
				back_to_hands()
				await _move_cars("The yard paid %s." % Facts.money(v))
		["sell", "meet"]:
			back_to_hands()
			await people.meet(d.id)
		["upgrades", "buy"] when String(d.id).begins_with("hand:"):
			var id_: String = String(d.id).trim_prefix("hand:")
			var box := Repair.toolbox()
			var q := box.quote(id_)
			var called: String = MechTools.set_data(id_).get("name", MechTools.tool_data(id_).get("name", ""))
			if q.ok and q.price > g.cash:
				q = {"ok": false, "why": "It costs %s. You have %s." % [Facts.money(q.price), Facts.money(g.cash)]}
			if q.ok:
				SimGame.spend(g, q.price, called)
				box.own(id_)
				Repair.keep(box)
				_new_wrench()
				Game.soon()
			_said(q, "%s: yours." % called, "cash")
			main.stack.refresh("upgrades", Facts.upgrades("tools"))
			if q.ok:
				await _lesson(id_)
		["upgrades", "buy"] when String(d.id).begins_with("body:"):
			var t := String(d.id).trim_prefix("body:")
			var r := Toolkit.buy(t)
			_said(r, "%s: yours." % Toolkit.item(t).name, "cash")
			main.stack.refresh("upgrades", Facts.upgrades("tools"))
			if r.ok:
				await _lesson(t)
		["upgrades", "buy"]:
			var r: Dictionary = SimGame.buy_tool(g, d.id)
			_said(r, "%s: yours." % SimFaults.TOOLS[d.id].name, "cash")
			if r.ok:
				_new_wrench()
			main.stack.refresh("upgrades", Facts.upgrades("tools"))
			if r.ok:
				await _lesson(d.id)
		["upgrades", "bay"]:
			var r: Dictionary = SimGame.upgrade_bay(g)
			_clear_bays()
			_said(r, "%s. %s More room for more trouble." % [Facts.bay_name(g.bay), "The old boat things are gone." if g.bay < 3 else "The side roof is up, and there are lights over the cars for sale."], "cash")
			main.stack.refresh("upgrades", Facts.upgrades("garage"))
		["upgrades", "buy_lot"]:
			var r: Dictionary = SimGame.buy_lot(g)
			_said(r, "", "cash")
			if r.ok:
				main.stack.close_all()
				main.stack.show_screen("game_over", Facts.over("yours"))
		["album", "ring"]:
			await _ring(d.n)
		["letter", _]:
			_letter(id, d)
		["sale_summary", _], ["receipt", _], ["repair_result", _]:
			back_to_hands()
			_guide()
			if g.over == "broke":
				_broke()
		["pick_car", "take"]:
			await _another(d.model, d.state)
		["game_over", "go_on"]:
			back_to_hands()
		_:
			if id in ["back", "close"]:
				back_to_hands()
	Game.soon()

## Bought while the car is open in front of you: it goes straight into the box you work from.
func _new_wrench() -> void:
	if repair.work.active:
		var box := Repair.toolbox()
		repair.tools.owned = box.owned
		repair.tools.sets = box.sets
		repair.tools.uses = box.uses

## A new kind of tool comes with one page on how to use it, once. Afterwards it stays in the handbook. Then you try it on a car, if one is here for it.
func _lesson(id: String) -> void:
	if Lessons.first_time(id):
		main.stack.show_screen("handbook", Lessons.book(id))
		_new = id

var _new := ""                 ## had its page, and wants to be tried
var _trying := ""
var _tried_for := 0.0          ## seconds the tick stays

func try_tool(id: String) -> void:
	_trying = id if Lessons.first_go(id, self) else ""

## This tool has just done something.
func _tried(id: String) -> void:
	if id != _trying or _tried_for > 0.0:
		return
	Lessons.used(id)
	_tried_for = 2.5
	Game.soon()

func _keep_trying() -> void:
	if _new != "" and main.stack.top() == null and not busy:
		try_tool(_new)
		_new = ""
	if _trying == "" or repair.work.active and _tried_for <= 0.0 and Guide.level() == "guided":
		return
	var d := Lessons.first_go(_trying, self)
	if _tried_for > 0.0:
		_tried_for -= 0.2
		d = {"title": "New tool: %s" % Lessons.PAGES[_trying][0], "text": "That is how it works. You can read it again in the handbook.", "done": true} if _tried_for > 0.0 else {}
	if d.is_empty():
		_trying = ""
	for k: String in ["text", "how"]:
		if d.has(k):
			d[k] = Guide.words(d[k])
	main.hud_call("objective", [d])

func _said(r: Dictionary, text: String, sound := "", kind := "good") -> void:
	if r.ok:
		Game.tell(text, kind)
		if sound:
			Sfx.play(sound)
	else:
		Game.tell(r.why, "warn")
		Sfx.play("ui_refuse")

func _orders() -> void:
	if main.stack.find_screen("orders"):
		if Game.g.orders:
			main.stack.refresh("orders", _heard())
		else:
			main.stack.close_top()
			back_to_hands()

func _order(part: String, grade: String) -> void:
	var node := focus
	var r: Dictionary
	if part.begins_with("part:"):
		var p := part.trim_prefix("part:")
		r = repair.buy(node, p, grade)
		_said(r, node.asm.about(p, "The {name} {is} on the shelf. Take the old part off first.") if r.get("waiting", false) else "On the bench, next to the engine." , "cash")
	elif Repair.BY_HAND.has(part.trim_prefix("job:")):
		await set_right(node, part.trim_prefix("job:"))
		return
	else:
		var f := part.trim_prefix("job:")
		r = repair.job(node, f, grade)
		_said(r, "%s fitted for %s. Check it again to be sure." % [SimFaults.FAULTS[f].part, Facts.money(r.cost)] if r.ok else "", "register")
	main.stack.refresh("parts_catalog", Facts.parts(node.car, node, part))

## A panel to hang, wheels to set, a rail to weld, a frame to pull. You do it yourself, and what you learn on the way counts even when nothing comes right.
func set_right(c: Car, fault: String) -> void:
	var g := Game.g
	var kind: String = Repair.BY_HAND[fault]
	var cost := SimCar.part_cost(c.car, fault, "new")
	var why := meters.refusal(kind, c)
	if c.car.get("status") == "sale":
		why = "It is outside. Bring it in first."
	elif cost > g.cash:
		why = "It costs %s. You have %s." % [Facts.money(cost), Facts.money(g.cash)]
	if why:
		_said({"ok": false, "why": why}, "")
		return
	main.stack.close_all()
	busy = true
	focus = c
	_hands_empty()
	main.hands(false)
	Controls.mouse = Input.MOUSE_MODE_CAPTURED
	await main.fade(true, 0.3)
	var at := c.to_global(Vector3(c.size.x * 0.5, 0.75, -c.size.z * 0.32))
	main.player.place(_beside(c, at))
	await get_tree().physics_frame
	await get_tree().physics_frame
	main.player.face(at)
	main.fade(false, 0.35)
	if await meters.run(kind, c, main.player.cam):
		await _set_right(c, fault, cost, meters.result, meters.care)
	await meters.done(main.player.cam)
	Game.soon()
	busy = false
	main.hands(true)
	_guide()

func _set_right(c: Car, fault: String, cost: int, result: String, care: float) -> void:
	var g := Game.g
	var hours := 0.0 if Game.free else SimGame.fit_hours(fault, "new", care, g)
	var f: Dictionary = SimFaults.FAULTS[fault]
	if result == "right":
		SimGame.spend(g, cost, "%s for the %s" % [f.part, SimModels.MODELS[c.car.model].name])
		c.car.spent += cost
		Game.charge(c.car, "parts", cost)
		Game.untimed(func() -> void: SimGame.fit_part(g, c.car, fault, "new", care, {"cost": cost, "hours": hours}))
		if fault == "frameRot":
			c.extra.plated = care # the plates stay on it, for whoever looks underneath
		c.set_condition(c.signs(), int(c.car.get("seed", 1)))
		if c.asm:
			c.asm.set_faults(c.car.signs.keys())
		SimGame.found(g, c.car, [], [fault]) # you watched it come right
		Game.tell("%s for %s. That is in order now." % [Repair.DONE[fault], Facts.money(cost)], "good")
		Sfx.play("register")
		return
	# Nothing was set, so nothing is paid. But the car has told you something.
	c.car.hours += hours * 0.5
	var r: Dictionary = SimGame.found(g, c.car, ["bentFrame"] if result == "frame" else [], [fault])
	await findings(r)
	for line: Array in Facts.learned(g, c.car, r.get("learned", [])):
		Game.tell(line[0], line[1])

func _deliver(order: String, car_id: String) -> void:
	var g := Game.g
	var o: Dictionary = SimMath.by_id(g.orders, order)
	var car: Dictionary = SimMath.by_id(g.cars, car_id)
	if Game.hours_left() < SimOrders.ORDER_HOURS:
		Game.tell("Too late in the day. Try them in the morning.", "warn")
		return
	if cars.has(car_id) and grounded_by(cars[car_id]):
		Game.tell("%s. They will not take it like that." % grounded_by(cars[car_id]), "warn")
		return
	var rows := SimOrders.needs(o, car)
	var names := func(a: Array) -> String: return Facts.listed(a.map(func(n: Dictionary) -> String: return n.name.to_lower()))
	var bad := rows.filter(func(n: Dictionary) -> bool: return n.state == "bad")
	var unsure := rows.filter(func(n: Dictionary) -> bool: return n.state in ["unknown", "doubt"])
	if bad or unsure:
		var text: String = "You know this is not what they asked for: %s. They will probably notice. If they do not, they will later." % names.call(bad) if bad else "You have not settled everything on the list: %s. If it is wrong, they will probably find it." % names.call(unsure)
		if o.tries:
			text += "\nThey have sent it back once already. There is no third time."
		if not await main.stack.ask({"title": "Is it ready for %s?" % Facts.first(o.name), "text": text, "yes": "Hand it over anyway", "no": "Not yet", "danger": not bad.is_empty()}):
			return
	if cars.has(car_id) and not await _sell_it_loose(cars[car_id]):
		return
	main.stack.close_all()
	await people.hand_over(o, car)

## A short fade while the cars are moved around.
func _move_cars(text: String) -> void:
	busy = true
	main.hands(false)
	await main.fade(true, 0.35)
	place_cars()
	Game.save()
	await main.fade(false, 0.45)
	busy = false
	main.hands(true)
	_guide()
	Game.tell(text, "good")

# ---------- letters ----------

func _answer(id: String, pay: bool) -> void:
	var c: Dictionary = SimMath.by_id(Game.g.mail, id)
	var r: Dictionary = SimGame.answer_comeback(Game.g, id, pay)
	album.settled(id, "court" if r.has("court") else "paid" if pay else "refused", c.label, r.get("court", float(c.refund) if pay else 0.0))
	if r.has("court"):
		main.stack.show_screen("letter", Facts.court(c.name, r.court))
		Sfx.play("stamp")
	elif pay:
		Game.tell("%s has the money back." % Facts.first(c.name), "good")
	else:
		Game.tell("Sold as seen. %s will tell people." % Facts.first(c.name), "warn")

## Before they come to you. You only know of it because somebody in the street said so.
func _ring(n: int) -> void:
	var p: Dictionary = album.pages().filter(func(x: Dictionary) -> bool: return int(x.n) == n)[0]
	if not p.went.has("cost"):
		return
	var left: float = Game.g.cash - p.went.cost
	if left < 0.0:
		Game.tell("It costs %s. You have %s." % [Facts.money(p.went.cost), Facts.money(Game.g.cash)], "warn")
		return
	if await main.stack.ask({"title": "Ring %s and put it right?" % p.went.who, "text": "You pay %s for the %s. That leaves you %s. It is less than %s would ask for later, and people will hear of it." % [Facts.money(p.went.cost), p.short, Facts.money(left), p.went.who], "yes": "Ring and pay", "no": "Not now"}):
		Sfx.play("phone_pickup")
		album.ring(n) # the page says how it went
		main.stack.refresh("album", {"pages": album.pages()})

func _letter(id: String, d: Dictionary) -> void:
	main.stack.close_top()
	match id:
		"pay", "refuse":
			_answer(d.id, id == "pay")
			if main.stack.top():
				return
		"later":
			_letters = false
	if _letters and Game.g.mail:
		main.stack.show_screen("letter", Facts.letter(Game.g))
	else:
		_letters = false
		back_to_hands()

# ---------- closing up ----------

func ask_end_day() -> void:
	var left := Game.hours_left()
	if left > 1.0 and not Game.free:
		main.hands(false)
		var yes: bool = await main.stack.ask({"title": "Close up for the night?", "text": "There are %s left in the day. Buyers and news come in the morning." % Facts.hours(left), "yes": "Go home", "no": "Stay"})
		if not yes:
			main.hands(true)
			return
	await end_day()

func end_day() -> void:
	busy = true
	_hands_empty()
	main.hands(false)
	await main.fade(true)
	remember()
	var g := Game.g
	var undone: Array[Dictionary] = []
	for c: Dictionary in g.cars:
		var n: Car = cars.get(c.id)
		if n and n.asm:
			var worked_loose := n.asm.night().filter(func(r: Dictionary) -> bool: return SimGame.came_loose(g, c, r.fault))
			if worked_loose:
				undone.append(c)
				n.set_condition(n.signs(), int(c.get("seed", 1)))
				n.remember(true)
	var rust := func(car: Dictionary, chance: Variant) -> Variant:
		var n: Car = cars.get(car.id)
		if n == null:
			return null
		n.surface.night(g.day, chance)
		return n.surface.measure()
	var waits := Lifeline.wait_for_rent(g)
	var report: Dictionary = SimGame.end_day(g, rust, 1 if g.bay >= 3 else 0)
	var gift := Lifeline.morning(g)
	Game.changed.emit()
	main.stack.show_screen("loading", {"title": "Day %d" % g.day, "text": g.news.text})
	await main.fade(false, 0.3)
	place_cars()
	Game.save()
	await get_tree().create_timer(1.7).timeout
	await main.fade(true, 0.3)
	main.stack.close_all()
	main.player.place(main.spot("spawn_player", main.player.global_transform))
	await main.fade(false)
	busy = false
	if report.over:
		_broke()
		return
	if gift:
		await _gift(gift)
	if waits:
		report.rent = 0
		Game.tell("You could not pay all of the rent. The landlord waits for %s, and it comes off your next sale." % Facts.money(Lifeline.owed()), "warn")
	for line: Array in Facts.morning(report):
		Game.tell(line[0], line[1])
	if report.get("orders") and report.orders.get("fresh"):
		phone.ring()
	for c in undone:
		if g.cars.has(c):
			Game.tell("Something you put back on the %s has worked loose. Go over your own work." % Facts.short_name(c), "bad")
	_guide()
	if g.mail:
		_letters = true
		main.hands(false)
		main.stack.show_screen("letter", Facts.letter(g))
	else:
		main.hands(true)
		hints()

## Somebody left a car at the door.
func _gift(d: Dictionary) -> void:
	main.hands(false)
	await main.stack.ask(d.merged({"yes": "Thank you", "no": ""}))
	Game.save()

func _back_in_business(d: Dictionary) -> void:
	await _gift(d)
	main.hands(true)
	hints()

func _broke() -> void:
	main.hands(false)
	main.stack.show_screen("game_over", Facts.over("broke"))
