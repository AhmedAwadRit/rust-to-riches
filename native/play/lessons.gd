class_name Lessons
## The mechanic's handbook: one page for every kind of tool, shown when you buy the first one, and kept to look up.
## Game.extra.lessons: {tool: 1 when you have had the page, 2 when you have used it}

const WHEEL := ["tool_wheel", "Open the tools"]
const USE := ["use", "Hold it and work"]
const PAGES := {
	"wrench": ["Sockets and screwdrivers", "ratchet", ["A bolt with six corners wants a socket of its own size. The words beside a bolt say which one.", "Undo first, then pull the part out. Going back on, start every bolt before you tighten one.",
		"A size too large rounds the corners off. Then only an extractor helps."], [WHEEL, USE, ["rotate_part", "Undo or do up"], ["size_up", "Next larger socket"], ["next_job", "Show the next bolt"]]],
	"wash": ["Pressure washer", "pressure_washer", ["Takes the dirt off and shows what is under it. It costs nothing.", "Works on the whole body, from a few steps away. Go over it in long strokes.", "Do it first: rust under dirt is easy to miss."], [WHEEL, USE]],
	"grind": ["Grinder", "grinder", ["Takes rust and paint down to bright metal.", "Works on brown spots and on old filler. Stay on the spot until no brown is left.", "Bare metal rusts again within days. Prime it before you go home."], [WHEEL, USE]],
	"sand": ["Sanding block", "sanding_block", ["Makes filler and primer flat, so that the paint lies smooth.", "Use it after the filler and before the primer.", "It is too slow for rust. That is what the grinder is for."], [WHEEL, USE]],
	"fill": ["Filler", "filler", ["Fills the hollow the rust or a dent has left.", "Put it on bare metal, then sand it flat, then prime it.", "A magnet does not hold on filler. Buyers who bring one will ask."], [WHEEL, USE]],
	"prime": ["Primer", "primer", ["Seals bare metal, so that rust does not come back.", "Spray until the bright metal is an even grey.", "It costs a little for every spot, so stay on the bare places."], [WHEEL, USE]],
	"spray": ["Spray gun", "spray_gun", ["Paints whatever you point it at. Choose the color the car has, or a new one for all of it.", "Keep it moving. Too much in one place runs.", "Paint over rust looks fine for a week."], [WHEEL, USE]],
	"magnet": ["Fridge magnet", "magnet", ["It sticks to steel and falls off filler.", "Slide it along the doors and fenders of a car before you buy it.", "Where it falls off, somebody has hidden something."], [WHEEL]],
	"dent": ["Dent puller", "dent_puller", ["Pulls a dent out until the panel pops back.", "Stand close, point at the middle of the dent and hold. You hear it when it is done.", "It does nothing on a flat panel."], [WHEEL, USE]],
	"polish": ["Polishing machine", "polish", ["Brings back the shine of tired paint.", "Works on old and new paint. Move in slow circles.", "It does not cover scratches down to the metal, and does nothing for rust."], [WHEEL, USE]],
	"multimeter": ["Multimeter", "multimeter", ["Tells the battery from the alternator, the starter and the wiring.", "Use it when a car starts slowly or the battery light stays on. Stand next to the car and take it from the tools.", "Hold the two probes where the card shows, and read the number before you decide."], [WHEEL, USE, ["cancel", "Put it away"]]],
	"stethoscope": ["Mechanic's stethoscope", "stethoscope", ["You hear which part makes the noise.", "Use it for knocks, ticks and squeals, with the engine running. Put the tip on one part after another.", "The loudest place is the right one. Belts and fans turn: keep to the housings."], [WHEEL, USE, ["cancel", "Put it away"]]],
	"compression": ["Compression tester", "compression_tester", ["Measures how well every cylinder holds pressure.", "Use it for smoke and for an engine that runs rough. All four numbers alike is good. One low number is a valve, two next to each other the head gasket.", "Do every cylinder before you believe one number."], [WHEEL, USE, ["cancel", "Put it away"]]],
	"ramps": ["Ramps, jack and stands", "jack", ["The car goes up, so that you can take off wheels and work from below.", "Stand next to a car in its bay and choose Jack and stands. Then look at a wheel, or at the underside, and press {key:interact} to work there.", "Let it down before you try to drive or sell it."], [WHEEL]],
	"scanner": ["Engine analyser", "diagnostic_scanner", ["Finds faults in fuel, spark and temperature, and reads the true mileage.", "Use it when an engine smokes black, idles badly or runs hot.", "It names a system. Look at the part itself before you pay for a new one."], [WHEEL, USE, ["cancel", "Put it away"]]],
	"airTools": ["Air tools", "impact_wrench", ["Runs bolts out in one go.", "Hold it on the bolt until it is out. It fits every bolt your sockets fit.", "It does not know when to stop. Do bolts up with the ratchet."], [WHEEL, USE]],
	"sander": ["Belt sander", "grinder", ["Your grinder and your sanding block take off twice as much with every stroke.", "There is nothing to pick up: it works whenever you grind or sand.", "Go lighter near edges. Paint is gone twice as fast too."], [WHEEL]],
	"booth": ["Spray booth", "spray_gun", ["Primer and paint cover twice as fast, and the finish is worth more.", "It works whenever you spray in the garage.", "Cars you painted before do not get better by it."], [WHEEL]],
	"breaker_bar": ["Breaker bar", "breaker_bar", ["A long handle for bolts that do not move with the ratchet.", "Break the bolt loose with it, then go on with the ratchet.", "On a rusty bolt it can snap the head off. Oil it first."], [WHEEL, USE]],
	"torque_wrench": ["Torque wrench", "torque_wrench", ["Clicks when a bolt is exactly tight enough.", "Use it last, on everything that goes back on. Cylinder heads and wheels are fussy about it.", "It only does bolts up. Never undo one with it."], [WHEEL, USE]],
	"filter_wrench": ["Oil filter wrench", "filter_wrench", ["Grips an oil filter that no hand can move.", "Put it on the filter and turn.", "Do the new filter up by hand."], [WHEEL, USE]],
	"extractor_set": ["Extractor and thread set", "extractor_set", ["Gets out bolts that have lost their head or their corners.", "Take the part off first, then use it on what is left in the hole.", "The thread it cuts is as good as new, but the bolt is gone. A new one comes with it."], [WHEEL, USE]],
	"penetrating_oil": ["Penetrating oil", "penetrating_oil", ["Creeps into rusty threads, so that they let go.", "Hold it on a rusty bolt, wait a moment, then try the ratchet again.", "One can lasts for about forty bolts."], [WHEEL, USE]],
	"torch": ["Propane torch", "torch", ["Heats a bolt until it lets go.", "Use it when oil alone is not enough, and turn the bolt while it is hot.", "Never near fuel lines. There, give the oil more time."], [WHEEL, USE]],
	"engine_hoist": ["Engine hoist", "engine_hoist", ["Lifts the whole engine out of the car.", "First everything that ties it to the car comes off. The hint key shows what is still on. Then stand next to the car and choose Engine hoist.", "With the engine out, look at it like any other: open it up and work."], [WHEEL, ["inspect", "Turn the engine on its stand"]]],
	"engine_stand": ["Engine stand", "engine_stand", ["Holds the engine at the height of your eyes and turns it round.", "It is used by itself when you lift an engine out.", "Turn it with empty hands."], [["inspect", "Hold it and turn the engine"]]],
	"sockets_full": ["Socket set, 8 to 27 mm", "ratchet", ["Every size a car can have.", "The words beside a bolt say which one it wants.", "The next size up seems to fit and rounds the corners off."], [["size_up", "Next larger socket"], ["size_down", "Next smaller socket"]]],
	"bits": ["Torx and Allen bits", "ratchet", ["For bolts with a star or a six-sided hole in the head.", "They go on the ratchet by themselves.", "Clean the hole first. A bit that sits crooked slips."], [WHEEL, USE]],
}
## Where these are used: with a car next to you, in the same way as in the shop at home.
## The same pages for somebody who works with one button, where the work is another.
const SIMPLE := {
	"wrench": ["Taking a car apart", "ratchet", ["Click what glows. Its screws turn out and the part comes off. One more click puts it back on, or the new one in its place.", "Not sure what the car needs? Stand next to it and press {key:next_job}. It begins the next step.", "The right tool is always in your hand, and nothing can break."], [["use", "Click what glows"], ["alt", "Hold and look round"], ["next_job", "Show me what comes next"]]],
	"airTools": ["Air tools", "impact_wrench", ["Screws come out twice as fast.", "There is nothing to pick up: it is in your hand whenever you take something off.", "It is loud. The neighbors know when you are at work."], [["use", "Click what glows"]]],
	"engine_hoist": ["Engine hoist", "engine_hoist", ["Lifts the whole engine out of the car.", "When a repair needs it, the engine bay tells you. Click, and it is lifted out.", "With the engine out, look at it like any other: click what glows."], [["use", "Click what glows"], ["inspect", "Turn the engine on its stand"]]],
	"multimeter": ["Multimeter", "multimeter", ["Tells you what is broken: the battery, the starter, the alternator or the wiring.", "Use it when a car starts slowly or the battery light stays on.", "Click where it says so. What it found goes on the card of the car by itself."], [["use", "Click where it says so"], ["next_job", "Begin the next step"], ["cancel", "Put it away"]]],
	"stethoscope": ["Mechanic's stethoscope", "stethoscope", ["Finds the part that makes the noise.", "Use it when an engine knocks, ticks or squeals.", "Click where it says so, and listen. What it found goes on the card of the car by itself."], [["use", "Click where it says so"], ["next_job", "Begin the next step"], ["cancel", "Put it away"]]],
	"compression": ["Compression tester", "compression_tester", ["Tells you if the inside of an engine is healthy.", "Use it when a car smokes or runs rough.", "Click where it says so. What it found goes on the card of the car by itself."], [["use", "Click where it says so"], ["next_job", "Begin the next step"], ["cancel", "Put it away"]]],
	"scanner": ["Engine analyser", "diagnostic_scanner", ["Finds faults in fuel, spark and temperature, and tells you how far the car has really driven.", "Use it when an engine smokes black, runs badly or gets hot.", "Click where it says so. What it found goes on the card of the car by itself."], [["use", "Click where it says so"], ["next_job", "Begin the next step"], ["cancel", "Put it away"]]],
	"ramps": ["Ramps, jack and stands", "jack", ["The car goes up, so that you can change wheels and work from below.", "Stand next to the car and press {key:next_job}. When something needs it, the car goes up by itself.", "It comes down again when the work is done."], [["next_job", "Begin the next step"], ["tool_wheel", "Open the tools"]]],
	"sockets_full": ["Socket set, 8 to 27 mm", "ratchet", ["Every size a car can have.", "The right one is on the ratchet by itself.", "With it you can take on cylinder heads, hubs and the whole engine."], [["use", "Click what glows"]]],
	"bits": ["Torx and Allen bits", "ratchet", ["For screws with a star or a six-sided hole in the head.", "They go on the ratchet by themselves.", "Brake calipers and some covers need them."], [["use", "Click what glows"]]],
}
const START: Array[String] = ["wrench", "magnet", "wash", "sand"]

## Pages for what is owned already, for careers from before there was a handbook.
static func known() -> Dictionary:
	var out := {}
	for id: String in owned():
		out[id] = 2
	return out

static func owned() -> Array:
	var box := Repair.toolbox()
	return PAGES.keys().filter(func(id: String) -> bool:
		return id in ["wrench", "magnet"] or Toolkit.has(id) or Game.g.tools.has(id) or box.owns(id))

## True once for every tool: from then on it has had its page.
static func first_time(id: String) -> bool:
	var had: Dictionary = Game.extra.get_or_add("lessons", {})
	if not PAGES.has(id) or had.has(id):
		return false
	had[id] = 1
	return true

static func used(id: String) -> void:
	var had: Dictionary = Game.extra.get_or_add("lessons", {})
	if had.get(id, 0) != 2 and PAGES.has(id):
		had[id] = 2

static func page(id: String) -> Array:
	return SIMPLE[id] if Guide.simple() and SIMPLE.has(id) else PAGES[id]

## What the handbook screen shows. `current`: the page that is open.
static func book(current := "") -> Dictionary:
	var had: Dictionary = Game.extra.get("lessons", {})
	var list: Array = []
	for id: String in owned():
		var p := page(id)
		list.append({"id": id, "name": p[0], "icon": p[1], "done": had.get(id, 0) == 2, "lines": p[2].map(Guide.words), "keys": p[3], "again": not id in ["wrench", "sander", "booth", "engine_stand", "sockets_full", "bits"]})
	return {"lessons": list, "current": current if current else list[0].id if list else ""}

## The first go with a new tool: what to do now, or {} when there is nothing here to try it on.
static func first_go(id: String, shop: Shop) -> Dictionary:
	var c := shop.nearest()
	if c == null or c.car.get("status", "bay") == "sale":
		for x: Car in shop.cars.values():
			if x.car.get("status", "bay") != "sale":
				c = x
	if c == null or not PAGES.has(id):
		return {}
	var name_ := Facts.short_name(c.car)
	var text := "Stand next to the %s, press {key:tool_wheel} and take the %s." % [name_, MechTools.lower(PAGES[id][0])]
	if id == "dent" and not c.car.body.dents.any(func(d: Dictionary) -> bool: return d["out"] < 1):
		return {}
	return {"title": "New tool: %s" % PAGES[id][0], "text": text, "how": page(id)[2][1]}
