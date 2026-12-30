class_name Facts
## Turns the dictionaries of the rules into what the screens show. Nothing here changes anything.

static func money(v: float) -> String:
	return SimHaggle.money(v)

static func hours(v: float) -> String:
	var m := roundi(v * 60.0)
	return "%d min" % m if m < 60 else "%d h" % (m / 60) if m % 60 < 5 else "%d h %02d" % [m / 60, m % 60]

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
		out.append(["Nothing wrong there. That rules out %s." % ", ".join(c.slice(0, 3).map(func(f: String) -> String: return SimFaults.FAULTS[f].name.to_lower())) if c else "Nothing odd there.", "good" if c else "info"])
	return out

static func rent_line() -> String:
	var g := Game.g
	if g.ownsLot:
		return "You own the place."
	var left: int = SimGame.RENT_EVERY - (int(g.day) - 1) % SimGame.RENT_EVERY
	return "Rent, %s, is due %s." % [money(SimGame.bay_info(g).rent), "tomorrow" if left == 1 else "in %d days" % left]

static func morning(r: Dictionary) -> Array:
	var out: Array = [[Game.g.news.text, "info"]]
	if r.get("rent"):
		out.append(["Rent paid: %s" % money(r.rent), "warn"])
	if r.get("seized"):
		out.append(["You could not cover the rent. The landlord took the %s." % r.seized, "bad"])
	for id: String in r.get("bubbled", []):
		out.append(["Rust is coming back through under fresh paint.", "bad"])
	if Game.g.visits.size() > 0:
		out.append(["%d %s here to look at a car." % [Game.g.visits.size(), "person is" if Game.g.visits.size() == 1 else "people are"], "good"])
	return out

static func clipboard(car: Dictionary, _o := {}) -> Dictionary:
	return {"title": SimModels.label(car)}

static func computer() -> Dictionary:
	return {}

static func notebook() -> Dictionary:
	return {}
