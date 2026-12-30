extends RefCounted
## Believable things to show in every screen. Doubles as an example of the data each screen takes.

const STATES := {
	"title": ["menu", "empty", "splash"],
	"settings": ["display", "graphics", "sound", "controls", "gameplay", "listening", "conflict", "keep"],
	"pause": ["career", "busy", "free"],
	"confirm": ["delete", "keep"],
	"hud": ["look", "blocked", "bolt", "over", "seized", "business", "first_day", "talk", "tags", "part", "wrong_tool"],
}

static func of(screen: String, state: String) -> Dictionary:
	match screen:
		"title":
			var save := {"name": "Kowalski's Garage", "day": 12, "cash": 4310, "cars": 2}
			return {"save": {} if state == "empty" else save, "version": "0.1.0", "intro": state == "splash", "settled": state == "splash", "has_saves": state != "empty"}
		"settings":
			return {"tab": {"listening": "controls", "conflict": "controls", "keep": "display"}.get(state, state)}
		"pause":
			var d := {"name": "Kowalski's Garage", "day": 12, "cash": 4310, "hours_left": 6.5, "saved_ago": 250}
			if state == "busy":
				d.merge({"can_save": false, "why_not": "Finish with the seller first."})
			d.free = state == "free"
			return d
		"confirm":
			if state == "delete":
				return {"title": "Delete Kowalski's Garage?", "text": "Day 12, $4,310 and two cars. The file goes to the Recycle Bin.", "yes": "Delete it", "no": "Keep it", "danger": true}
			return {"title": "Keep this?", "text": "If the picture is wrong, wait. It goes back by itself.", "yes": "Keep it", "no": "Go back", "seconds": 10.0, "wait_text": "Goes back in %d"}
	return {}

## Puts a screen into a state that only the player's hands can reach.
static func after(n: Node, screen: String, state: String) -> void:
	if screen == "settings":
		if state == "listening":
			n._start("move_left", false)
		elif state == "conflict":
			n._set_binding("move_left", false, ["key", KEY_E])
		elif state == "keep":
			n._ask = load("res://ui/screens/confirm.tscn").instantiate()
			n.add_child(n._ask)
			n._ask.open(of("confirm", "keep"))

static func hud(h: Node, state: String) -> void:
	h.money(4310)
	h.day({"day": 12, "hours_left": 6.5})
	match state:
		"look":
			h.prompt({"action": "interact", "verb": "Open", "name": "the hood", "detail": "Oil cap, coolant, leaks"})
		"blocked":
			h.prompt({"action": "use", "verb": "Take off", "name": "the valve cover", "blocked": "The air box is in the way"})
			h.tool({"id": "ratchet", "name": "Socket ratchet", "size": "10 mm", "loosen": true})
		"bolt":
			h.fastener({"size": "13 mm", "turn": 0.8, "tight": 0.62, "torque": 28, "target": 45, "loosen": false})
			h.tool({"id": "torque_wrench", "name": "Torque wrench", "size": "13 mm", "loosen": false})
		"over":
			h.fastener({"size": "T30", "turn": 1.0, "tight": 1.26, "torque": 57, "target": 45})
			h.toast("That is too much. The thread is giving way.", "bad")
		"seized":
			h.fastener({"size": "17 mm", "turn": 0.1, "tight": 0.5, "state": "seized", "loosen": true})
			h.prompt({"action": "alt", "verb": "spray", "name": "penetrating oil", "detail": "Then give it ten minutes", "hold": 1.0})
			h.hold(0.6)
		"business":
			h.money(5060)
			h.toast("Rent paid: $150", "warn")
			h.toast("In your notebook: a worn clutch cable is common on a Pico.", "note")
			h.toast("Rust is coming back through on the Hauler.", "bad")
			h.progress("Waiting for the paint to dry", 0.42)
		"first_day":
			h.day({"day": 1, "hours_left": 8.0})
			h.checklist([{"text": "Go and see a car", "done": true}, {"text": "Buy it for less than they ask", "now": true, "how": "Look it over first. Everything you find is a reason to pay less."}, {"text": "Fix it, or hide it"}, {"text": "Put it up for sale"}, {"text": "Agree on a price with a buyer"}], "Your first flip")
			h.prompt({"action": "interact", "verb": "Talk to", "name": "Dana Okafor", "detail": "24 minutes left"})
		"talk":
			h.say("Dana Okafor", "Sorry about the boxes. Take a look, but I have a truck coming at four and somebody has to be here to let them in.", 0)
		"tags":
			h.tags([{"screen": Vector2(760, 560), "text": "Oil puddle", "state": "suspected"}, {"screen": Vector2(1180, 700), "text": "Rusted-through exhaust", "state": "proven"}, {"screen": Vector2(1440, 620), "text": "Brakes are fine", "state": "fine"}