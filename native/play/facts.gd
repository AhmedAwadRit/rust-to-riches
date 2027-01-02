class_name Facts
## Turns the dictionaries of the rules into what the screens show. Nothing here changes anything.
## Which fields a screen takes stands at the top of its own script in ui/screens/.

const AREA_CHECK := {"hood": "a look under the hood", "under": "a look underneath", "wheels": "a look at the wheels", "cabin": "a look inside", "start": "the engine running", "panels": "a walk round it"}
const HOW := {"hood": "Open the hood", "under": "Look underneath", "wheels": "Check the wheels", "cabin": "Sit inside", "start": "Start it up", "panels": "Walk round it", "compression": "Test the compression",
	"stethoscope": "Listen with the stethoscope", "multimeter": "Probe the electrics", "ramps": "Put it on the ramps", "scanner": "Plug in the analyser", "floorIt": "Floor it on a straight road",
	"gears": "Run through the gears", "brakeHard": "Brake hard", "handsOff": "Let go of the wheel", "potholes": "Drive over something rough"}
const SYSTEMS := [["engine", "Engine"], ["cooling", "Cooling"], ["ignition", "Ignition"], ["fuel", "Fuel"], ["electric", "Electrics"], ["drivetrain", "Clutch and gears"], ["brakes", "Brakes"],
	["chassis", "Steering, suspension"], ["exhaust", "Exhaust"], ["structure", "Chassis"], ["cabin", "Inside"]]
const GRADES := {"scrap": ["From the junkyard", "Less than half the price, but one in four is as worn as your old one."], "new": ["New", "What most people fit. Keep the receipt."], "oem": ["From the maker", "Costs the most, goes in easily, and buyers ask for it."]}
const RIVAL_MOOD := {"feud": "Rico wants you gone, and will pay to make it happen.", "sore": "Rico is annoyed with you, and watches what you go to see.",
	"cool": "Rico buys from the same paper, paints things and sells them. Fast.", "friend": "You two are getting along. Rico passes on a tip now and then."}

# ---------- words ----------

static func money(v: float) -> String:
	return SimHaggle.money(v)

static func hours(v: float) -> String:
	var m := roundi(v * 60.0)
	return "%d min" % m if m < 60 else "%d h" % (m / 60) if m % 60 < 5 else "%d h %02d" % [m / 60, m % 60]

static func miles(v: float) -> String:
	var s := str(int(v))
	return s if s.length() < 4 else s.left(-3) + "," + s.right(3)

static func first(name_: String) -> String:
	return name_.get_slice(" ", 0)

static func low(fault: String) -> String:
	return String(SimFaults.FAULTS[fault].name).to_lower()

static func listed(a: Array) -> String:
	return "".join(a) if a.size() < 2 else "%s and %s" % [", ".join(a.slice(0, -1)), a[-1]]

static func up(s: String) -> String:
	return s.left(1).to_upper() + s.substr(1)

static func short_name(car: Dictionary) -> String:
	return SimModels.MODELS[car.model].name

static func in_days(n: int) -> String:
	return "today" if n <= 0 else "tomorrow" if n == 1 else "in %d days" % n

## The clock follows what you did, not the time you spent thinking: eight in the morning plus the hours used.
static func clock(g: Dictionary) -> float:
	return 8.0 + clampf(g.used, 0.0, 12.0)

static func clock_text(g: Dictionary) -> String:
	var h := clock(g)
	var m := int(roundf(h * 60.0 / 5.0) * 5.0)
	return "%d:%02d %s" % [(m / 60 + 11) % 12 + 1, m % 60, "am" if m < 720 else "pm"]

static func miles_line(car: Dictionary) -> String:
	if car.known.get("miles", false) and car.signs.has("clocked"):
		return "%s real miles" % miles(car.trueMiles)
	return "%s miles" % miles(car.miles)

# ---------- finding out ----------

## What a look turned up: [[words, kind]].
static func findings(r: Dictionary) -> Array:
	var out: Array = []
	for s: String in r.get("seen", []):
		var bad: bool = r.proven.any(func(f: String) -> bool: return SimFaults.FAULTS[f].signs.has(s) and not SimFaults.FAULTS[f].benign)
		out.append([SimFaults.SYMPTOMS[s].name, "bad" if bad else "warn"])
	for f: String in r.get("proven", []):
		var x: Dictionary = SimFaults.FAULTS[f]
		if not r.get("seen", []).any(func(s: String) -> bool: return x.signs.has(s)):
			out.append(["%s. Harmless." % x.name, "good"] if x.benign else ["Proven: %s" % x.name.to_lower(), "bad"])
	if out.is_empty():
		var c: Array = r.get("cleared", [])
		if Guide.simple(): # the clipboard has the rest
			return [["Nothing wrong there.", "good"]]
		out.append(["Nothing wrong there. That rules out %s." % listed(c.slice(0, 3).map(low)) if c else "Nothing odd there.", "good" if c else "info"])
	return out

## What it taught you about this kind of car.
static func learned(g: Dictionary, car: Dictionary, ids: Array) -> Array:
	var out := ids.map(func(f: String) -> Array: return ["In your notebook: %s is common on a %s." % [low(f), short_name(car)], "note"])
	if ids and SimNotebook.mastered(g, car.model):
		out.append(["You know the %s now. Every check on one takes a minute less." % short_name(car), "note"])
	return out

static func notes(g: Dictionary, car: Dictionary, may_drive := true) -> Array:
	var out: Array = []
	for s: Dictionary in SimNotebook.spots(g, car):
		var c: Variant = SimNotebook.next_check(g, car, s.id, may_drive) if s.state == "unknown" else null
		out.append({"name": s.name, "state": s.state, "how": HOW.get(c, "Look at it") if c else "You cannot drive it here" if not may_drive and s.checks else "You would need a tool for that"})
	return out

static func _need_line(n: Dictionary) -> Dictionary:
	var why: String = n.why
	if n.state == "unknown":
		var by := []
		for c: String in n.checks:
			var w: String = AREA_CHECK.get(c, "a test drive")
			if not by.has(w):
				by.append(w)
		why = "Needs %s" % listed(by) if by else "Needs the magnet" if n.id == "paint" else "Not checked yet"
	elif n.state == "doubt":
		why = "%s, and you do not know why" % up(n.why.to_lower())
	return {"name": n.name, "state": n.state, "why": why}

## The most it is worth paying, or 0 when it costs more to put right than it brings.
static func _most(g: Dictionary, car: Dictionary) -> float:
	var v := SimPlay.break_even(g, car)
	return float(SimCar.round_money(v)) if v >= 5.0 else 0.0

## Everything you know about one car. o: mine, listing, can_talk, may_drive
static func clipboard(car: Dictionary, o := {}) -> Dictionary:
	var g := Game.g
	var k: Dictionary = car.known
	var l: Dictionary = o.get("listing", {})
	var mine: bool = o.get("mine", false)
	var sus := SimCar.suspicions(car)
	var habits := SimNotebook.habits(g, car.model)
	var proven: Array = []
	var fine: Array = []
	var looked: Array = [] # and found nothing
	for f: String in k.proven:
		var x: Dictionary = SimFaults.FAULTS[f]
		if x.benign:
			fine.append("%s, harmless" % x.name)
		else:
			proven.append({"name": x.name, "off": SimCar.fault_drop(car, f), "cost": SimCar.part_cost(car, f) if x.fixable else 0, "hours": x.hours})
	var suspected: Array = sus.map(func(s: Dictionary) -> Dictionary:
		var all: Array = SimFaults.SYMPTOMS[s.symptom].causes.map(func(c: String) -> Dictionary: return {"name": SimFaults.FAULTS[c].name, "out": k.cleared.has(c), "usual": habits.has(c)})
		all.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.usual) - int(a.out) * 2 > int(b.usual) - int(b.out) * 2)
		return {"name": SimFaults.SYMPTOMS[s.symptom].name, "off": SimCar.suspicion_drop(car, s.symptom), "causes": all})
	for c: String in k.checks:
		if SimFaults.CHECKS[c].has("shows") and not SimFaults.CHECKS[c].shows.any(func(s: String) -> bool: return k.seen.has(s)):
			var n: String = SimFaults.CHECKS[c].name
			looked.append(n.left(1).to_lower() + n.substr(1))
	var fitted: Array = []
	for f: String in k.fitted:
		if not k.proven.has(f) and not sus.any(func(s: Dictionary) -> bool: return s.causes.has(f)):
			var src: String = k.fitted[f].source
			fitted.append({"name": SimFaults.FAULTS[f].part, "grade": GRADES[src][0], "receipt": src != "scrap"})
	var b := SimPlay.bill(car)
	var d := {
		"title": SimModels.label(car), "miles": miles_line(car), "mine": mine, "proven": proven, "suspected": suspected, "fine": fine, "looked": looked, "fitted": fitted,
		"body": SimCar.body_lines(car, k.magnet).filter(func(x: Dictionary) -> bool: return x.amount < 0).map(func(x: Dictionary) -> Dictionary: return {"name": x.label, "off": -x.amount}),
		"value": SimPlay.fetch(g, car) if mine else SimGame.resale(g, car), "bill": b, "spent": car.get("paid", 0) + car.get("spent", 0),
		"notes": notes(g, car, o.get("may_drive", true)), "notes_title": "Your notes on the %s" % short_name(car), "can_talk": o.get("can_talk", false),
	}
	if not mine:
		d.most = _most(g, car)
		d.leave = o.get("leave", false)
	if l.get("left") != null and not mine:
		d.minutes = l.left
	for x: Dictionary in SimOrders.taken(g):
		if SimOrders.fits(x, car):
			d.order = {"id": x.id, "name": "%s's list, %s when it is right, %s" % [first(x.name), money(x.pay), in_days(SimOrders.days_left(g, x))], "lines": SimOrders.needs(x, car).map(_need_line)}
			break
	return d

# ---------- the office ----------

static func rent_line() -> String:
	var g := Game.g
	return "You own the place." if g.ownsLot else "Rent, %s, is due %s." % [money(SimGame.bay_info(g).rent), in_days(rent_days(g))]

static func rent_days(g: Dictionary) -> int:
	return SimGame.RENT_EVERY - (int(g.day) - 1) % SimGame.RENT_EVERY

static func _ad(g: Dictionary, l: Dictionary) -> Dictionary:
	var rico: bool = l.get("rico", false)
	var text: Array = l.ad.duplicate()
	if SimGame.first_flip(g) and l.get("starter", false):
		text.push_front("(A good first car.)")
	if l.get("seen", false):
		text.append("You have been to see this one.")
	for o: Dictionary in SimOrders.taken(g):
		if SimOrders.fits(o, l.car):
			text.append("%s wants one of these." % first(o.name))
	var h := SimNotebook.habits(g, l.car.model)
	if h:
		text.append("Your notes: %s." % listed(h.map(low)))
	if g.rival.eye == l.id:
		text.append("Rico wants this one. It is gone tomorrow.")
	if l.get("tip"):
		text.append("Rico says: %s." % low(l.tip))
	if rico and l.car.get("paid", 0) > 0:
		text.append("You used to own it.")
	elif rico and l.get("before"):
		text.append("You saw it before the paint.")
	var need := SimGame.RIVAL_HOURS if rico else SimGame.VISIT_HOURS
	var why := "Rico is not talking to you today." if l.get("cold") == g.day else "" if Game.hours_left() >= need else "Too late today. It takes %s." % hours(need)
	return {"id": l.id, "title": SimModels.label(l.car), "miles": l.car.miles, "ask": l.ask, "seller": SimRival.RIVAL if rico else l.sellerName, "text": " ".join(text), "days": maxi(1, int(l.get("days", 1))), "rico": rico, "hours": need, "why": why}

static func ads(g: Dictionary) -> Array:
	var learning := SimGame.first_flip(g) != null
	var a: Array = g.listings.duplicate()
	a.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return (0.0 if learning and x.get("starter", false) else float(x.ask)) < (0.0 if learning and y.get("starter", false) else float(y.ask)))
	if SimRival.arrived(g) and not g.rival.shut:
		var r: Array = g.rival.lot.duplicate()
		r.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.ask < y.ask)
		a.append_array(r)
	return a.map(func(l: Dictionary) -> Dictionary: return _ad(g, l))

static func mail(g: Dictionary) -> Array:
	return g.mail.map(func(c: Dictionary) -> Dictionary:
		return {"id": c.id, "from": c.name, "subject": "The %s you sold me" % c.car, "kind": "refund", "refund": c.refund, "text": "%s. %s" % [c.label, "You knew about it. I can tell." if c.knew else "Maybe you did not know either, but it was your car on Tuesday."]})

static func computer(tab := "ads") -> Dictionary:
	var g := Game.g
	var n := SimGame.auction_in(g)
	var d := {"tab": tab, "day": g.day, "clock": clock_text(g), "hours_left": Game.hours_left(), "cash": g.cash, "ads": ads(g), "mail": mail(g), "orders": SimOrders.offers(g).size() + SimOrders.taken(g).size(),
		"orders_new": SimOrders.offers(g).size(), "news": "%s %s" % [g.news.text, "Car auction today." if n == 0 else "Car auction %s." % in_days(n)]}
	if g.auction:
		var open: Array = g.auction.lots.filter(func(l: Dictionary) -> bool: return not l.done)
		var late: bool = not g.auction.entered and Game.hours_left() < SimGame.AUCTION_HOURS
		d.auction = {"text": "Car auction today: %s." % listed(open.map(func(l: Dictionary) -> String: return SimModels.label(l.car))), "hours": 0 if g.auction.entered else SimGame.AUCTION_HOURS, "why": "All sold." if open.is_empty() else "Too late today. It takes %s." % hours(SimGame.AUCTION_HOURS) if late else ""}
		if open.is_empty():
			d.erase("auction")
	return d

static func notebook(model := "") -> Dictionary:
	var g := Game.g
	var pages: Array = []
	for m: Dictionary in SimModels.LIST:
		var p: Variant = g.notes.get(m.id)
		if p == null:
			continue
		pages.append({"model": m.id, "name": m.name, "make": m.make, "kind": m.kind, "line": m.note, "price": m.clean, "sold": p.get("sold", 0), "best": p.get("best", 0), "slots": m.weak.size(),
			"habits": p.habits.map(func(f: String) -> Dictionary: return {"name": SimFaults.FAULTS[f].name, "how": _shown_by(f)})})
	return {"pages": pages, "model": model, "total": SimModels.LIST.size()}

static func _shown_by(f: String) -> String:
	var by := []
	for s: String in SimFaults.FAULTS[f].signs:
		var w := up(HOW.get(SimFaults.SYMPTOMS[s].check, ""))
		if w and not by.has(w):
			by.append(w)
	return ", or ".join(by.slice(0, 2).map(func(w: String) -> String: return w if w == by[0] else w.to_lower()))

static func orders() -> Dictionary:
	var g := Game.g
	var row := func(o: Dictionary) -> Dictionary:
		var c: Dictionary = SimOrders.CLIENTS[o.client]
		var d := {"id": o.id, "name": o.name, "title": c.title, "model": SimModels.full_name(o), "says": c.says, "minds": c.minds, "needs": o.needs.map(func(n: String) -> String: return SimOrders.AREAS[n].name),
			"miles": "Under %s miles" % miles(o.miles) if o.miles else "", "pay": o.pay, "deposit": o.deposit, "days": o.days, "asked": o.asked, "tries": o.tries}
		if o.taken:
			var fit: Array = g.cars.filter(func(car: Dictionary) -> bool: return SimOrders.fits(o, car))
			d.due = SimOrders.days_left(g, o)
			d.cars = fit.map(func(car: Dictionary) -> Dictionary: return {"id": car.id, "title": SimModels.label(car)})
			d.lines = SimOrders.needs(o, fit[0]).map(_need_line) if fit else SimOrders.lines(o).map(func(n: String) -> Dictionary: return {"name": SimOrders.AREAS[n].name, "state": "unknown", "why": "You have no car for this yet"})
		else:
			d.until = maxi(1, int(o.until) - int(g.day) + 1)
			# Can you get hold of one? Nobody should promise a car that costs five times what they have.
			var ads: Array = g.listings.filter(func(l: Dictionary) -> bool: return SimOrders.fits(o, l.car)).map(func(l: Dictionary) -> float: return l.ask)
			var have: bool = g.cars.any(func(c_: Dictionary) -> bool: return SimOrders.fits(o, c_))
			d.dear = not have and not ads.is_empty() and ads.min() * 0.8 > g.cash + o.deposit
			d.near = have or not ads.is_empty() and not d.dear
			d.where = "You have one in the garage." if have else ("None is in the paper today. You can wait and see: the offer stands for %d more days." % d.until if d.until > 1 else "None is in the paper today, and the offer ends tonight.") if ads.is_empty() else "The one in the paper costs %s, and you have %s." % [money(ads.min()), money(g.cash)] if d.dear else "One is in the paper for %s." % money(ads.min())
		return d
	return {"offers": SimOrders.offers(g).map(row), "taken": SimOrders.taken(g).map(row), "full": SimOrders.taken(g).size() >= SimOrders.TAKE_MAX}

static func next_rank(g: Dictionary) -> Dictionary:
	for r: Array in SimGame.RANKS:
		if r[0] > g.stats.profit:
			return {"name": r[1], "profit": r[0]}
	return {}

static func finances() -> Dictionary:
	var g := Game.g
	var d := {"cash": g.cash, "rent": 0 if g.ownsLot or Game.free else SimGame.bay_info(g).rent, "rent_days": rent_days(g), "owed": Lifeline.owed(), "owns": g.ownsLot, "rank": SimGame.rank_of(g), "next_rank": next_rank(g), "profit": g.stats.profit,
		"sold": g.stats.sold, "secrets": g.stats.lies, "name_word": SimPlay.rep_word(g),
		"cars": g.cars.map(func(c: Dictionary) -> Dictionary: return {"title": SimModels.label(c), "paid": c.get("paid", 0), "spent": c.get("spent", 0), "value": SimGame.asking(g, c, [])})}
	if g.stats.best:
		d.best = g.stats.best
	Game.keep_book()
	var rows: Array = Game.extra.book.rows
	# A career from before the cash book has only what the rules wrote down: no time, no balance.
	var older: Array = g.ledger.slice(0, maxi(0, g.ledger.size() - rows.filter(func(x: Dictionary) -> bool: return x.car == "").size())) if rows.size() < 60 else []
	var led: Array = older.slice(-60).map(func(x: Dictionary) -> Dictionary: return {"day": x.day, "why": x.get("why", x.get("text", "")), "amount": x.get("amount", 0)})
	led.append_array(rows.map(func(x: Dictionary) -> Dictionary: return {"day": x.day, "clock": x.clock, "why": x.why, "amount": x.amount, "balance": x.balance, "car": _car_name(x.car)}))
	led.reverse()
	d.ledger = led
	return d

static func _car_name(id: String) -> String:
	var c: Variant = SimMath.by_id(Game.g.cars, id) if id else null
	return SimModels.label(c) if c else ""

static func upgrades(tab := "tools") -> Dictionary:
	var g := Game.g
	var tools: Array = []
	for t: Dictionary in SimFaults.TOOLS.values():
		if t.cost:
			tools.append({"id": t.id, "name": "Ramps, jack and stands" if t.id == "ramps" else t.name, "about": "%s %s" % [t.note, Toolkit.UNLOCKS.get(t.id, "")] if not t.id in ["airTools", "sander", "booth"] else Toolkit.UNLOCKS[t.id], "price": t.cost, "owned": g.tools.has(t.id), "icon": {"compression": "compression_tester", "airTools": "impact_wrench", "booth": "spray_gun", "scanner": "diagnostic_scanner"}.get(t.id, t.id)})
	# Hand tools the rules of trade know nothing about. The two-post lift waits until somebody builds one.
	var box := Repair.toolbox()
	for id: String in MechTools.set_ids() + MechTools.ids():
		var t: Dictionary = MechTools.set_data(id) if MechTools.tool_data(id).is_empty() else MechTools.tool_data(id)
		if int(t.get("price", 0)) <= 0 or t.has("sim") or id in ["floor_jack", "lift"] or Guide.simple() and id in Toolkit.ONLY_BY_HAND and not box.owns(id):
			continue
		var q := box.quote(id)
		tools.append({"id": "hand:" + id, "name": t.name, "about": "%s %s" % [t.about, Toolkit.UNLOCKS.get(id, "")], "price": t.price, "owned": box.owns(id) and not t.has("uses"), "needs": "" if q.ok or box.owns(id) else q.why, "icon": "ratchet" if t.has("sizes") or t.has("heads") else id})
	for id: String in Toolkit.BUY:
		var t: Dictionary = Toolkit.BUY[id]
		tools.append({"id": "body:" + id, "name": t.name, "about": "%s %s" % [t.about, Toolkit.UNLOCKS[id]], "price": t.price, "owned": Toolkit.has(id), "icon": t.icon})
	var bays: Array = []
	for i in SimGame.BAYS.size():
		var b: Dictionary = SimGame.BAYS[i]
		bays.append({"name": bay_name(i), "about": "A roof on the side wall for the fourth car. Lights over the cars for sale, and usually one more buyer for each of them." if b.bays > 3 else "", "bays": b.bays, "rent": b.rent, "price": b.get("price", 0), "now": i == g.bay, "owned": i < g.bay, "next": i == g.bay + 1})
	return {"tab": tab, "cash": g.cash, "tools": tools, "bays": bays, "lot_price": SimGame.LOT_PRICE, "owns": g.ownsLot}

static func letter(g: Dictionary) -> Dictionary:
	var c: Dictionary = g.mail[0]
	return {"kind": "customer", "id": c.id, "from": c.name, "address": "Careen", "date": "Day %d" % g.day, "title": "About the %s" % c.car, "refund": c.refund, "sign": c.name,
		"text": "I bought the %s from you. Now this: %s.\n%s" % [c.car, c.label.to_lower(), "A mechanic looked at it and says somebody must have known. I think you did. I want this much of my money back, or we can let the court in the town hall look at it." if c.knew \
			else "Perhaps you did not know. It was still your car on Tuesday. I want this much of my money back."]}

static func court(name_: String, sum: float) -> Dictionary:
	return {"kind": "court", "from": "Careen small claims court", "address": "Town hall, side door", "date": "Day %d" % Game.g.day, "title": "%s against %s" % [name_, Game.title], "refund": sum,
		"text": "The court finds that the seller knew about the fault and did not say so.\nThe sum below has been taken from your account."}

static func over(kind: String) -> Dictionary:
	var g := Game.g
	return {"kind": kind, "name": Game.title, "day": g.day, "profit": g.stats.profit, "sold": g.stats.sold, "best": g.stats.best if g.stats.best else {}, "secrets": g.stats.lies, "rank": SimGame.rank_of(g)}

# ---------- selling ----------

## The rules call the last one a showroom window. What gets built is a roof and lights.
static func bay_name(i: int) -> String:
	return "Four bays and a lit sales row" if i == 3 else SimGame.BAYS[i].name

static func sell(car: Dictionary) -> Dictionary:
	var g := Game.g
	var known := SimGame.admissible(car)
	var told: Array = car.disclosed if car.get("disclosed") != null else known.map(func(a: Dictionary) -> String: return a.id)
	var fair := SimGame.asking(g, car, told)
	var top := SimGame.asking(g, car, [])
	var work := SimPlay.work_left(g, car)
	return {
		"title": SimModels.label(car), "paid": car.paid, "spent": car.spent, "lo": maxf(50.0, fair * 0.45), "hi": top * 1.5, "price": car.get("price") if car.get("status") == "sale" and car.get("price") else SimCar.round_money(fair * 1.05),
		"faults": known.map(func(a: Dictionary) -> Dictionary: return {"id": a.id, "name": a.label, "off": a.drop * 0.78}), "told": told, "scrap": SimGame.scrap_quote(car),
		"work": work.lines.map(func(l: Dictionary) -> Dictionary: return {"name": l.label, "cost": l.cost, "tool": Toolkit.item("dent").price if l.id == "dents" and not Toolkit.has("dent") else 0, "hours": l.hours, "gain": SimCar.round_money(maxf(l.gain, SimPlay.worth(g, car, l.id).gain) if SimFaults.FAULTS.has(l.id) else l.gain)}), "done": SimCar.round_money(work.done), "listed": car.get("status") == "sale",
		"verdict": func(price: float, told_: Array) -> String: return SimPlay.price_word(price, SimGame.asking(g, car, told_)),
		"visits": g.visits.filter(func(v: Dictionary) -> bool: return v.carId == car.id).map(func(v: Dictionary) -> Dictionary: return {"id": v.id, "name": v.name, "title": SimPeople.BUYERS[v.buyer].title, "note": "Meeting them takes an hour"}),
	}

static func sold(car: Dictionary, who: String, price: float, r: Dictionary, thanks := "", rank_before := "") -> Dictionary:
	var g := Game.g
	var rank := SimGame.rank_of(g)
	var s: Variant = car.get("disclosed")
	var d := {"car": SimModels.label(car), "buyer": who, "price": price, "paid": car.paid, "parts": car.spent, "hours": car.hours, "profit": r.profit, "secrets": r.secrets, "told": s.size() if s else 0,
		"best": g.stats.best != null and g.stats.sold > 1 and SimMath.js_round(r.profit) == g.stats.best.profit, "rank": rank if rank != rank_before else "", "name_word": SimPlay.rep_word(g), "thanks": thanks}
	d.revenue = price
	d.lines = reckoning(car, price, r.profit)
	if thanks == "": # an order pays what was agreed, whatever else you do to the car
		var gain := 0.0
		var cost := 0.0
		for l: Dictionary in SimPlay.work_left(g, car).lines:
			if l.gain > l.cost:
				gain += l.gain
				cost += l.cost
		if gain - cost > maxf(100.0, price * 0.1):
			d.left = {"gain": SimCar.round_money(gain), "cost": cost}
	return d

## Where the money of a car went, line by line. The lines add up to the profit, whatever was not written down.
static func reckoning(car: Dictionary, price: float, profit: float) -> Array:
	var costs: Dictionary = Game.extra_of(car).get("costs", {})
	var out: Array = [["You bought it for", -float(car.paid)], ["Bringing it home, fees", 0.0]]
	var rest: float = car.spent
	for k: Array in [["parts", "Parts, bolts and seals"], ["material", "Filler, primer and paint"], ["help", "The kid's wages and material"]]:
		var v := float(costs.get(k[0], 0.0))
		if v >= 0.5:
			out.append([k[1], -v])
			rest -= v
	if absf(rest) >= 1.0:
		out.append(["Other work on it", -rest])
	var odd: float = profit - (price - float(car.paid) - float(car.spent))
	if absf(odd) >= 1.0:
		out.append(["Deposit you had before" if odd > 0.0 else "Taken off", odd])
	return out

# ---------- talking money ----------

## `h` is the talk, `car` the car, `offer` where your marker stands, `note` why the last thing you tried did not work.
static func talk(h: Dictionary, car: Dictionary, offer: float, note := "") -> Dictionary:
	var g := Game.g
	var p := SimPlay.person_of(h)
	var r := SimPlay.offer_range(h)
	var d := {"role": h.role, "name": h.who, "title": p.title, "line": h.line, "temper": h.temper, "max_temper": h.maxTemper, "theirs": h.theirs, "lo": r.lo, "hi": r.hi, "offer": clampf(offer, r.lo, r.hi), "offers": h.offers,
		"car": short_name(car), "over": h.over if h.over else null, "price": h.get("price", 0), "note": note, "cash": g.cash,
		"raised": null} # said out loud: a screen keeps what nobody takes back, and the question they just had would stay there for ever
	if h.role == "buy":
		d.most = _most(g, car)
		d.room = SimGame.has_room(g)
		d.cards = SimPlay.cards(g, car).map(func(c: Dictionary) -> Dictionary: return {"id": c.id, "kind": c.kind if c.kind in ["suspect", "habit"] else "proven", "label": c.label, "played": h.played.has(c.id) or (c.kind == "habit" and h.get("bluffed", false))})
	else:
		d.sticker = h.sticker
		d.paid = car.paid
		d.spent = car.spent
		var f: Variant = h.raised
		if f:
			d.raised = {"label": f.label, "rival": f.get("rival") != null}
			d.replies = SimPlay.replies(g, h, car)
			d.off = f.drop * 0.6
	return d

# ---------- parts ----------

const YOURSELF := {"sloppyFit": "Undo it, lever it until the gap is even, do it up. On a bent frame it will not come right.",
	"alignment": "The price rents the gauge and the ramps. On a bent frame the thread ends too early.",
	"frameRot": "The price is steel, wire, gas and sealer. Grind it bright, weld a plate over it, seal it.",
	"bentFrame": "The price rents the tower and the chain. Pull it past zero, hammer the crease, let go, read."}

## Parts you fit with your own hands come from the engine's data. For the rest there is one line per fault, and the job is done in one go.
static func parts(car: Dictionary, node: Car, part := "", system := "") -> Dictionary:
	var g := Game.g
	var k: Dictionary = car.known
	var maybe := []
	for s: Dictionary in SimCar.suspicions(car):
		maybe.append_array(s.causes)
	var shelf: Array = Game.extra_of(car).get("shelf", [])
	var share: float = SimModels.MODELS[car.model].parts
	var rank := {"proven": 0, "suspected": 1, "": 2}
	var real := {}
	var out: Array = []
	var used := {}
	for f: Dictionary in SimFaults.FAULTS.values():
		var by_hand: Array = node.asm.cure_parts(f.id) if node and node.asm else []
		if not f.fixable: # what does no harm still scares buyers: a rattling heat shield, a crooked panel
			continue
		var sys: String = f.sys if f.sys != "none" else "structure"
		used[sys] = true
		var state := "proven" if k.proven.has(f.id) else "suspected" if maybe.has(f.id) else ""
		var note: String = {"proven": "It needs this: %s.", "suspected": "It may be this: %s.", "": "Cures %s."}[state] % low(f.id)
		for p: String in by_hand:
			if real.has(p):
				if rank[state] < rank[real[p].state]:
					real[p].state = state
					real[p].note = note
				continue
			var data: Dictionary = node.asm.parts[p]
			real[p] = {"id": "part:" + p, "name": up(node.asm.name_of(p)), "system": f.sys, "state": state, "note": note, "fitted": shelf.any(func(x: Dictionary) -> bool: return x.part == p),
				"grades": ["scrap", "new", "oem"].map(func(s: String) -> Dictionary: return {"id": s, "name": GRADES[s][0], "note": GRADES[s][1], "price": Assembly.price_of(data, s, share), "hours": SimGame.fit_hours(f.id, s, 0.6, g), "receipt": SimGame.receipt_for(car, f.id, s, Assembly.price_of(data, s, share))})}
			out.append(real[p])
		if Repair.BY_HAND.has(f.id):
			out.append({"id": "job:" + f.id, "name": f.part, "system": sys, "state": state, "note": note + " " + YOURSELF[f.id], "fitted": false, "yourself": true,
				"grades": [{"id": "new", "name": "Do it yourself", "note": "You start right away.", "price": SimCar.part_cost(car, f.id, "new"), "hours": SimGame.fit_hours(f.id, "new", 0.7, g), "receipt": 0 if f.benign else SimGame.receipt_for(car, f.id, "new", SimCar.part_cost(car, f.id, "new"))}]})
		elif by_hand.is_empty():
			out.append({"id": "job:" + f.id, "name": f.part, "system": f.sys, "state": state, "note": note + " You fit it right away.", "fitted": false,
				"grades": ["scrap", "new", "oem"].map(func(s: String) -> Dictionary: return {"id": s, "name": GRADES[s][0], "note": GRADES[s][1], "price": SimCar.part_cost(car, f.id, s), "hours": SimGame.fit_hours(f.id, s, 0.6, g), "receipt": SimGame.receipt_for(car, f.id, s, SimCar.part_cost(car, f.id, s))})})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return rank[a.state] < rank[b.state] if a.state != b.state else a.name < b.name)
	if part == "" and out and out[0].state == "proven":
		part = out[0].id
	return {"car": SimModels.label(car), "cash": g.cash, "systems": [["", "Everything"]] + SYSTEMS.filter(func(s: Array) -> bool: return used.has(s[0])), "system": system, "parts": out, "part": part}

# ---------- the morning ----------

static func morning(r: Dictionary) -> Array:
	var g := Game.g
	var out: Array = []
	if r.get("rent"):
		out.append(["Rent paid: %s" % money(r.rent), "warn"])
	if r.get("seized"):
		out.append(["You could not cover the rent. The landlord took the %s." % r.seized, "bad"])
	for id: String in r.get("bubbled", []):
		var c: Variant = SimMath.by_id(g.cars, id)
		out.append(["Rust is coming back through on the %s." % (short_name(c) if c else "car"), "bad"])
	if g.visits:
		out.append(["%d %s here to look at a car." % [g.visits.size(), "person is" if g.visits.size() == 1 else "people are"], "good"])
	if g.auction:
		out.append(["There is a car auction today.", "info"])
	out.append_array(_rico_news(r.get("rival")))
	out.append_array(_order_news(r.get("orders")))
	return out

static func _rico_news(n: Variant) -> Array:
	var out: Array = []
	if not n:
		return out
	if n.get("took"):
		out.append(["Rico bought the %s%s." % [n.took.name, " you went to see" if n.took.get("seen", false) else ""], "warn"])
	if n.get("sold") and n.sold.get("mine", false):
		out.append(["Rico sold your old %s for %s." % [n.sold.name, money(n.sold.price)], "info"])
	if n.get("tip"):
		out.append(["Rico called. The %s in the paper: %s." % [n.tip.name, low(n.tip.fault)], "good"])
	if n.get("closing"):
		out.append(["Rico cannot pay the rent. Valdane Motors is closing down, and everything is cheap.", "good"])
	if n.get("closed"):
		out.append(["Valdane Motors is closed. The paper is all yours for a while.", "good"])
	if n.get("back"):
		out.append(["Rico is back, with somebody else's money.", "warn"])
	return out

static func _order_news(n: Variant) -> Array:
	var out: Array = []
	if not n:
		return out
	for m: Dictionary in n.missed:
		out.append(["%s never got that %s, and took back the %s deposit.%s" % [m.name, SimModels.full_name(m), money(m.deposit), " Rico had one." if m.rico else ""], "bad"])
	if n.fresh:
		out.append(["%s is looking for a %s." % [n.fresh.name, SimModels.full_name(n.fresh)], "good"])
	if n.soon:
		out.append(["%s needs that %s %s." % [first(n.soon.name), SimModels.full_name(n.soon), in_days(SimOrders.days_left(Game.g, n.soon))], "warn"])
	return out

## The list of your first flip, for the corner of the picture. Empty once you have sold a car.
static func first_day(g: Dictionary) -> Array:
	var f: Variant = SimGame.first_flip(g)
	if not f:
		return []
	var text := ["Go and see a car", "Buy it for less than they ask", "Fix it, or hide it", "Put it up for sale", "Agree on a price with a buyer"]
	var how := ["The ads are on the computer in the office." if g.listings.any(func(l: Dictionary) -> bool: return l.get("starter", false)) else "The ads are on the computer. Pick one you can afford.",
		"Look it over first. Everything you find is a reason to pay less.", _first_job(g), "Look at the car, open the clipboard and choose a price.",
		"Somebody is here about it. Talk to them." if g.visits else "Close up for the night at the side door. Buyers come in the morning."]
	var out: Array = []
	for i in text.size():
		out.append({"text": text[i], "done": bool(f.done[i]), "now": i == f.now, "how": how[i] if i == f.now else ""})
	return out

## What to do to your first car: the job that brings the most, if it is one you can see from where you stand.
static func _first_job(g: Dictionary) -> String:
	if g.cars:
		var l: Array = SimPlay.work_left(g, g.cars[0]).lines
		if l and l[0].id in ["body", "wash", "dents"]:
			return "%s: that adds about %s. The tools are on the wall." % [l[0].label, SimHaggle.money(SimCar.round_money(l[0].gain))]
	return "Open the hood, or take a tool from the wall."

# ---------- the auction ----------

static func auction_look(g: Dictionary) -> Dictionary:
	var a: Dictionary = g.auction
	return {"phase": "look", "cash": g.cash, "minutes": a.left, "lots": a.lots.map(func(l: Dictionary) -> Dictionary:
		var car: Dictionary = l.car
		var all: bool = Guide.LOOKS.all(func(c: String) -> bool: return car.known.checks.has(c))
		var known: Array = SimHaggle.evidence_cards(car).slice(0, 3).map(func(c: Dictionary) -> String: return c.label.to_lower())
		var seen := listed(known)
		var done: String = l.done if l.done else ""
		return {"id": l.id, "title": SimModels.label(car), "miles": miles_line(car), "start": l.start, "looked": car.known.checks.size(), "seen": all, "most": _most(g, car) if all else 0.0, "known": seen.left(1).to_upper() + seen.substr(1), "done": bidder(done) if SimAuction.BIDDERS.has(done) else "somebody" if done == "gone" else done, "price": l.price if l.price else 0})}

static func bidder(id: Variant) -> String:
	return SimAuction.BIDDERS[id].name if id != null and SimAuction.BIDDERS.has(id) else "you" if id == "you" else ""

static func auction_bid(g: Dictionary, a: Dictionary, line: String) -> Dictionary:
	var car: Dictionary = a.lot.car
	var next := SimAuction.next_price(a)
	var room := SimGame.has_room(g)
	var mine: bool = a.high == "you"
	return {"phase": "bid", "cash": g.cash, "title": SimModels.label(car), "note": "Lot %d of %d, %s miles" % [g.auction.lots.find(a.lot) + 1, g.auction.lots.size(), miles(car.miles)], "price": a.price, "high": bidder(a.high), "count": a.count, "next": next,
		"jump": SimAuction.jump_price(a), "can": room and not mine and next <= g.cash and not a.get("pass", false), "why": "No free bay to put it in." if not room else "You are winning." if mine else "You let this one go." if a.get("pass", false) else "You have %s." % money(g.cash),
		"most": _most(g, car), "seen": Guide.LOOKS.all(func(c: String) -> bool: return car.known.checks.has(c)), "line": line,
		"bidders": g.auction.crowd.map(func(id: String) -> Dictionary: return {"id": id, "name": bidder(id), "about": SimAuction.BIDDERS[id].tell, "out": a.out.has(id)}),
		"proof": SimHaggle.evidence_cards(car).filter(func(c: Dictionary) -> bool: return c.kind != "suspect").map(func(c: Dictionary) -> Dictionary: return {"id": c.id, "label": c.label, "told": a.told.has(c.id)})}
