class_name Toolkit
## What you own to work on cars with, what a car would need that you do not have, and where to get it.
## The rules know the diagnostic tools, the engine's toolbox knows wrenches and jacks; the body tools are kept here.

## What everybody starts with, what lies in the trunk of the first car, and what the catalog sells.
const START: Array[String] = ["wash", "sand"]
const KIT: Array[String] = ["grind", "fill", "prime", "spray"]
const BUY := {
	"dent": {"id": "dent", "name": "Dent puller", "price": 85, "icon": "dent_puller", "about": "Pulls a dent back out until it pops. Filler only hides one, and a magnet finds it."},
	"polish": {"id": "polish", "name": "Polishing machine", "price": 120, "icon": "polish", "about": "Brings the shine back into tired paint. Not a repair, but it sells like one."},
}
## With one button for everything nothing gets stuck, rounds off or snaps, and every bolt ends up as tight as it should be: nobody needs these then.
const ONLY_BY_HAND: Array[String] = ["breaker_bar", "torque_wrench", "filter_wrench", "extractor_set", "penetrating_oil", "torch"]
## What a purchase makes possible, one line each.
const UNLOCKS := {
	"multimeter": "Settles a slow start or a battery light: battery, alternator, starter or wiring.",
	"stethoscope": "Settles knocks, ticks and squeals: you hear which part it is.",
	"compression": "Settles smoke and rough engines: head gasket, rings or valves.",
	"ramps": "The car goes up: wheels, brakes, exhaust, clutch and frame. You also see leaks from below.",
	"scanner": "Settles fuel, spark and heat faults, and reads the true mileage.",
	"airTools": "Bolts run out in one go, however tight they are.",
	"sander": "The grinder and the sanding block take off twice as much with every stroke.",
	"booth": "Primer and paint cover twice as fast, and the finish is worth more to a buyer.",
	"breaker_bar": "Moves the bolts that laugh at a ratchet.",
	"torque_wrench": "Clicks when a bolt is right. Head gaskets and wheels hold better.",
	"filter_wrench": "Oil filters that somebody did up far too tight.",
	"extractor_set": "Gets out rounded and snapped bolts, so an old engine cannot stop you.",
	"penetrating_oil": "Rusty bolts let go instead of snapping.",
	"torch": "Heat for the bolts that oil alone does not free.",
	"engine_hoist": "The engine comes out: pistons, bearings, rear seal, clutch from the front.",
	"engine_stand": "The engine turns to any side at the height of your eyes.",
	"sockets_full": "Every bolt size from 8 to 27 mm. Many cars have sizes the starter tin lacks.",
	"bits": "Torx and Allen heads, mostly on German and newer cars.",
	"dent": "Dents come out for good, and the car is worth it.",
	"polish": "Shine on old paint without spraying the car.",
}

# ---------- body tools ----------

## Careers from before the tools had to be bought keep all of them.
static func body() -> Array:
	return Game.extra.get("body_tools", START + KIT + BUY.keys()) if not Game.free else START + KIT + BUY.keys()

static func has(tool: String) -> bool:
	return body().has(tool)

## A new career: the hose and a sanding block. The rest comes with the first car.
static func begin() -> void:
	Game.extra.body_tools = START.duplicate()

static func give(tools: Array) -> void:
	var have := body().duplicate()
	for t: String in tools:
		if not have.has(t):
			have.append(t)
	Game.extra.body_tools = have
	Game.soon()

static func buy(tool: String) -> Dictionary:
	var t: Dictionary = BUY[tool]
	if has(tool):
		return {"ok": false, "why": "You own one."}
	if Game.g.cash < t.price:
		return {"ok": false, "why": "It costs %s. You have %s." % [Facts.money(t.price), Facts.money(Game.g.cash)]}
	SimGame.spend(Game.g, t.price, t.name)
	give([tool])
	return {"ok": true, "why": ""}

# ---------- what a job asks for ----------

## What a tool or a set is called, and what it costs: {id, name, price}. `id` as in the catalog.
static func item(id: String) -> Dictionary:
	if BUY.has(id):
		return BUY[id]
	if SimFaults.TOOLS.has(id):
		return {"id": id, "name": "Ramps, jack and stands" if id == "ramps" else SimFaults.TOOLS[id].name, "price": SimFaults.TOOLS[id].cost}
	var t: Dictionary = MechTools.set_data(id) if MechTools.tool_data(id).is_empty() else MechTools.tool_data(id)
	return {"id": id, "name": t.get("name", id), "price": int(t.get("price", 0))}

## "a 12 mm socket", "a slotted screwdriver": what turns this fastener, whether you have it or not.
static func wants(f: Dictionary, s := {}) -> String:
	if s.get("state", "ok") in ["snapped", "stripped", "rounded"]:
		return "extractor and thread set"
	match f.get("head", "hex"):
		"slotted": return "slotted screwdriver"
		"phillips": return "Phillips screwdriver"
		"hand": return "oil filter wrench" if f.get("type", "") == "filter" else "your bare hands"
		"torx", "allen": return "ratchet with a %s bit" % MechTools.size_text(f)
	return "ratchet with a %s mm socket" % MechTools.num(f.get("size", 0))

## The tool to buy for a fastener that nothing in the box turns, or "".
static func lacks(box: MechTools, f: Dictionary, s := {"state": "ok"}) -> String:
	for id: String in box.owned:
		if MechTools.tool_data(id).get("kind", "") == "driver" and box.fits(id, f, s, true).ok:
			return ""
	if s.get("state", "ok") in ["snapped", "stripped", "rounded"]:
		return "extractor_set"
	match f.get("head", "hex"):
		"torx", "allen": return "bits"
		"hand": return "" if Guide.simple() else "filter_wrench"
		"hex": return "sockets_full"
	return ""

## What you would have to buy before you could mend this fault with your own hands: ids for `item`, [] when you have all it takes.
static func needs(asm: Assembly, box: MechTools, fault: String) -> Array[String]:
	var out: Array[String] = []
	if asm == null:
		return out
	var add := func(id: String) -> void:
		if id != "" and not (box.owns("jack_stands") or box.owns("lift") if id == "ramps" else box.owns(id)) and not out.has(id):
			out.append(id)
	for part: String in asm.cure_parts(fault):
		for p: String in [part] + asm.before(part):
			match asm.parts[p].get("where", "bay"):
				"wheel", "under": # the catalog sells the jack only together with the stands
					add.call("ramps")
				"stand":
					add.call("engine_hoist")
			for fid: String in asm.ps(p).fasteners:
				add.call(lacks(box, asm.fasteners[fid]))
	return out

## "ramps, jack and stands ($220) and engine hoist ($280)"
static func priced(ids: Array) -> String:
	return Facts.listed(ids.map(func(id: String) -> String: return "%s (%s)" % [MechTools.lower(item(id).name), Facts.money(item(id).price)]))
