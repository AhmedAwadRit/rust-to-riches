extends RefCounted
## Believable things to show in every screen. Doubles as an example of the data each screen takes.

const STATES := {
	"new_career": ["empty", "named"],
	"load_career": ["list", "empty", "deleting", "import", "import_failed"],
	"loading": ["day", "place"],
	"credits": ["all"],
	"clipboard": ["seller", "mine", "order", "new", "not_for_sale", "bare"],
	"negotiation": ["buy", "start", "too_much", "poor", "buy_deal", "buy_dead", "sell", "raised", "rival", "sell_deal"],
	"sell": ["price", "clean", "listed", "waiting"],
	"auction": ["look", "bid", "twice", "mine", "lost", "won"],
	"orders": ["both", "offer", "none"],
	"notebook": ["pages", "known", "empty"],
	"album": ["pages", "trouble", "settled", "no_pictures", "empty"],
	"upgrades": ["tools", "garage", "expand"],
	"finances": ["books", "first", "short"],
	"goals": ["some", "start"],
	"computer": ["ads", "auction", "too_late", "mail", "orders", "parts", "upgrades", "empty"],
	"parts_catalog": ["proven", "poor"],
	"parts_shelf": ["parts", "empty"],
	"repair_result": ["good", "bad"],
	"receipt": ["parts", "tool"],
	"sale_summary": ["honest", "quiet", "loss"],
	"slip": ["buy", "tight", "paid"],
	"handbook": ["lessons", "empty"],
	"game_over": ["broke", "yours"],
	"letter": ["customer", "court", "landlord", "thanks"],
	"toolbox": ["tools", "sockets", "many", "shop", "pages"],
	"title": ["menu", "empty", "splash"],
	"settings": ["display", "graphics", "sound", "controls", "gameplay", "listening", "conflict", "keep"],
	"pause": ["career", "busy", "free"],
	"pick_car": ["cars"],
	"confirm": ["delete", "keep", "message"],
	"hud": ["look", "blocked", "bolt", "over", "seized", "business", "workshop", "first_day", "goals", "talk", "tags", "part", "wrong_tool", "lesson", "wrong", "done", "table", "keys", "spot", "screen", "marks"],
}

## Something of the size of a photo.
static func _shade(a: Color, b: Color) -> Texture2D:
	var t := GradientTexture2D.new()
	t.gradient = Gradient.new()
	t.gradient.colors = PackedColorArray([a, b])
	t.width = 516
	t.height = 344
	t.fill_to = Vector2(1, 1)
	return t

static func of(screen: String, state: String) -> Dictionary:
	match screen:
		"title":
			var save := {"name": "Kowalski's Garage", "day": 12, "cash": 4310, "cars": 2}
			return {"save": {} if state == "empty" else save, "version": "0.1.0", "intro": state == "splash", "settled": state == "splash", "has_saves": state != "empty"}
		"settings":
			return {"tab": {"listening": "controls", "conflict": "controls", "keep": "display"}.get(state, state)}
		"pick_car":
			return Playground.page()
		"new_career":
			return {"name": "Kowalski's Garage" if state == "named" else "", "money": 1500, "options": [
				{"id": "wrench", "name": "Working a bolt", "values": [["Turn it yourself", "manual"], ["Hold to turn", "assisted"]], "value": "manual", "about": "Turn it yourself: move the mouse or stick the way your hand would go. You can change this at any time."},
				{"id": "hints", "name": "First week hints", "values": [["Off", false], ["On", true]], "value": true, "about": "Tells you what to do next until you have sold your first car."}]}
		"load_career":
			if state == "empty":
				return {"saves": []}
			if state.begins_with("import"):
				return {"saves": [], "import_help": true, "import_note": "That is not a whole save. Copy it again with the line above." if state == "import_failed" else ""}
			var now := int(Time.get_unix_time_from_system())
			return {"current": "c1", "saves": [{"id": "c1", "name": "Kowalski's Garage", "day": 12, "cash": 4310, "cars": 2, "played": 15200, "saved_at": now - 300, "broken": false},
				{"id": "c2", "name": "Second Chance Motors", "day": 48, "cash": 61250, "cars": 3, "played": 71000, "saved_at": now - 86400 * 3, "broken": false},
				{"id": "c3", "name": "The Rusty Nut", "day": 3, "cash": -120, "cars": 1, "played": 1900, "saved_at": now - 86400 * 30, "broken": false},
				{"id": "c4", "name": "Old Harbor Autos", "day": 0, "cash": 0, "cars": 0, "played": 0, "saved_at": 0, "broken": true}]}
		"loading":
			return {"title": "Day 13", "text": "Fuel jumps nine cents. Small cars gone by lunchtime."} if state == "day" else {"title": "Harbor Street", "text": "Eleven minutes across town.", "progress": 0.6}
		"toolbox":
			var t := [["hand", "Bare hands", "Free, and always where you left them."], ["ratchet", "Socket ratchet", "Fast, and strong enough for most things."], ["breaker_bar", "Breaker bar", "A long arm for the ones that will not move."],
				["torque_wrench", "Torque wrench", "Clicks when it is right. Never lend it to anyone."], ["screwdriver_slotted", "Slotted screwdriver", "Also a chisel, a lever and a paint stirrer."], ["screwdriver_phillips", "Phillips screwdriver", "Lean on it, or it climbs out."],
				["pliers", "Locking pliers", "Holds what nothing else will, and leaves marks."], ["penetrating_oil", "Penetrating oil", ""], ["torch", "Propane torch", "Hot metal lets go. So does anything rubber nearby."]]
			if state == "many":
				t += [["impact_wrench", "Impact wrench", "Air, noise, and no idea when to stop."], ["filter_wrench", "Oil filter wrench", ""], ["extractor_set", "Extractor and thread set", ""], ["multimeter", "Multimeter", ""], ["stethoscope", "Mechanic's stethoscope", ""], ["compression_tester", "Compression tester", ""]]
			if state in ["shop", "pages"]:
				t = [["hand", "Bare hands", "Free, and always where you left them."], ["magnet", "Fridge magnet", "Sticks to steel. Does not stick to filler."], ["multimeter", "Multimeter", ""], ["stethoscope", "Mechanic's stethoscope", ""], ["compression_tester", "Compression tester", ""], ["ramps", "Portable ramps", ""], ["diagnostic_scanner", "Engine analyser", ""],
					["pressure_washer", "Pressure washer", "Dirt hides rust. Start here."], ["grinder", "Grinder", "Takes rust and paint down to clean metal."], ["sanding_block", "Sanding block", ""], ["filler", "Filler", "Fills what the grinder left. A magnet will know."], ["primer", "Primer", ""], ["spray_gun", "Spray gun", ""], ["polish", "Polish", ""], ["dent_puller", "Dent puller", ""], ["person", "Pay the kid to finish", "$35 for the rest of it."]]
				var paints := {"The color it has": "", "Signal red": "#b3322a", "Harbor blue": "#2f6f9f", "Cream": "#e8e2d2", "Bottle green": "#2f5a43", "Mustard": "#d9a531", "Graphite": "#2b3036", "Silver": "#a9aeb2", "White": "#edece8"}
				var shop: Array = t.map(func(x: Array) -> Dictionary: return {"id": x[0], "name": x[1], "about": x[2]})
				shop[12].merge({"sizes": paints.keys(), "swatches": paints.values(), "size": "Mustard"})
				if state == "pages":
					shop.append_array([{"id": "ratchet", "name": "Socket ratchet", "about": ""}, {"id": "pliers", "name": "Locking pliers", "about": ""}])
					shop.push_front(shop.pop_at(12))
				return {"title": "Toolbox", "tools": shop, "current": "spray_gun"}
			var l := t.map(func(x: Array) -> Dictionary: return {"id": x[0], "name": x[1], "about": x[2]})
			l[7].left = 31
			for i in [1, 2, 3]:
				l[i].sizes = ["10 mm", "13 mm", "17 mm", "19 mm", "21 mm"]
				l[i].size = "13 mm"
			if state == "many":
				l[3].merge({"mark": true, "why": "The head bolts need 45 Nm"})
				l.append({"id": "lift", "name": "Two-post lift", "about": "", "locked": true})
			return {"title": "Toolbox", "tools": l, "current": "ratchet" if state != "tools" else "hand", "more": {"text": "More tools in the shop catalog", "action": "catalog"} if state != "sockets" else {}}
		"pause":
			var d := {"name": "Kowalski's Garage", "day": 12, "cash": 4310, "hours_left": 6.5, "saved_ago": 250, "tutorial": "Play the tutorial again" if state == "career" else ""}
			if state == "busy":
				d.merge({"can_save": false, "why_not": "Finish with the seller first."})
			d.free = state == "free"
			return d
		"confirm":
			if state == "delete":
				return {"title": "Delete Kowalski's Garage?", "text": "Day 12, $4,310 and two cars. The file goes to the Recycle Bin.", "yes": "Delete it", "no": "Keep it", "danger": true}
			if state == "message":
				return {"title": "Rico bought it", "text": "While you were thinking it over, Rico Valdane paid the asking price. The ad is gone.", "yes": "Fine", "no": ""}
			return {"title": "Keep this?", "text": "If the picture is wrong, wait. It goes back by itself.", "yes": "Keep it", "no": "Go back", "seconds": 10.0, "wait_text": "Goes back in %d"}
		"clipboard":
			return _clipboard(state)
		"negotiation":
			return _talk(state)
		"sell":
			var d := {"title": "1987 Fazzari Pico", "paid": 900, "spent": 268, "lo": 1200, "hi": 3300, "price": 2450, "scrap": 310, "told": ["clutchCable"],
				"faults": [{"id": "clutchCable", "name": "Stretched clutch cable", "off": 90}, {"id": "frameRot", "name": "Rotten chassis rail", "off": 720}, {"id": "hidden", "name": "Rust under the paint", "off": 410}],
				"verdict": func(price: float, told: Array) -> String: return "About right for what people will see." if price < 2600 - told.size() * 100 else "Ambitious. Leaves room to come down, if anyone shows up."}
			d.work = [{"name": "Grind off the rust and paint it", "cost": 24.0, "hours": 2.4, "gain": 610}, {"name": "Stretched clutch cable", "cost": 27.0, "hours": 1.0, "gain": 170}, {"name": "Wash it", "cost": 0.0, "hours": 0.4, "gain": 90}, {"name": "Rotten chassis rail", "cost": 480.0, "hours": 6.0, "gain": 430}]
			d.done = 3350
			if state == "clean":
				d.faults = []
				d.work = []
			if state in ["listed", "waiting"]:
				d.listed = true
				d.visits = [] if state == "listed" else [{"id": "v1", "name": "Priya Lindholm", "title": "First car", "note": "Brought a friend who knows about cars"}, {"id": "v2", "name": "Walt Bergen", "title": "Retired mechanic", "note": "Has been under it already"}]
			return d
		"auction":
			return _auction(state)
		"orders":
			var a := {"id": "o1", "name": "Marguerite Osei", "title": "Bakery", "model": "Kasai Loaf", "says": "Bread goes out at five in the morning. It has to start, and it has to stop.", "minds": "It is dark at five. Nobody will see the rust.",
				"needs": ["Electrics", "Brakes"], "miles": "", "pay": 2900, "deposit": 290, "days": 10, "until": 3, "asked": false}
			var b := {"id": "o2", "name": "Desmond Achterberg", "title": "Driving school", "model": "Fazzari Pico", "says": "My students are hard on a clutch, and I like to have brakes.", "minds": "Dents are part of the job. They will add more.", "pay": 2050, "deposit": 205, "due": 4, "tries": 1,
				"lines": [{"name": "Clutch and gears", "state": "bad", "why": "Stretched clutch cable"}, {"name": "Brakes", "state": "unknown", "why": ""}], "cars": [{"id": "c3", "title": "1987 Pico"}]}
			return {"offers": [], "taken": []} if state == "none" else {"offers": [a], "taken": [b] if state == "both" else []}
		"album":
			if state == "empty":
				return {"pages": []}
			var sold: Array = [["1987 Pico", 812.0, 2100.0, 3, "Dana Okafor"], ["1991 240 Wagon", -140.0, 3300.0, 0, "Oleander Featherstonehaugh"], ["1979 Hauler", 2310.0, 9400.0, 12, "Ray Voss"]]
			return {"pages": sold.map(func(x: Array) -> Dictionary:
				var p := {"n": 9 - sold.find(x), "name": x[0], "day": 14 - sold.find(x) * 4, "had": x[3], "buyer": x[4], "price": x[2], "spent": x[2] - x[1], "profit": x[1]}
				p.went = {"state": "good", "text": "No complaints so far."}
				if state == "trouble":
					p.went = {"state": "trouble", "cost": 96, "who": "Dana", "text": "People say Dana is not happy with it. Ring now and it costs you $96. If you wait, Dana will come and ask for more."}
				elif state == "settled":
					p.merge({"back_paid": 96.0, "profit": x[1] - 96.0, "went": {"state": "early", "text": "Dana had found this: worn clutch. You rang first and paid $96, and that was that."}}, true)
				if state != "no_pictures":
					p.merge({"before": _shade(Color("5c5347"), Color("8a7c68")), "after": _shade(Color("2f6a8f"), Color("b9d3e0"))})
				return p)}
		"notebook":
			if state == "empty":
				return {"pages": []}
			return {"total": 13, "model": "wagon" if state == "known" else "pico", "pages": [
				{"model": "pico", "name": "Pico", "make": "Fazzari", "kind": "City hatch", "line": "Fits anywhere, including between two trucks", "price": 3100, "sold": 4, "best": 1240, "habits": [{"name": "Stretched clutch cable", "how": "Run through the gears"}, {"name": "Rotten chassis rail", "how": "Crawl underneath"}]},
				{"model": "loaf", "name": "Loaf", "make": "Kasai", "kind": "Micro van", "line": "Named by somebody honest", "price": 4300, "habits": []},
				{"model": "wagon", "name": "240 Wagon", "make": "Vollmer", "kind": "Family wagon", "line": "Will outlive the dog, and the next dog", "price": 5600, "sold": 7, "best": 2310, "habits": [{"name": "Chafed wiring harness", "how": "Sit inside"}, {"name": "Split heater core", "how": "Sit inside"}, {"name": "Worn suspension bushings", "how": "Hit the potholes"}]},
				{"model": "hauler", "name": "Hauler", "make": "Stallard", "kind": "Pickup", "line": "Has carried worse than you", "price": 7200, "sold": 1, "best": -140, "habits": [{"name": "Leaking rear main seal", "how": "Crawl underneath"}]}]}
		"upgrades":
			return {"tab": "garage" if state == "expand" else state, "cash": 11600 if state == "expand" else 1310, "lot_price": 100000, "tools": [
				{"id": "multimeter", "name": "Multimeter", "about": "Tells a dead battery from a dead alternator, starter or harness.", "price": 60, "owned": true},
				{"id": "stethoscope", "name": "Mechanic's stethoscope", "about": "Pins a noise to one part. Knock, tick, squeal or hum.", "price": 95},
				{"id": "compression_tester", "name": "Compression tester", "about": "Settles what the smoke means. The most profitable thing you will buy.", "price": 140},
				{"id": "torque_wrench", "name": "Torque wrench", "about": "Clicks when it is right. Never lend it to anyone.", "price": 85, "owned": true},
				{"id": "floor_jack", "name": "Floor jack", "about": "Lifts a corner. Does not promise to hold it.", "price": 130},
				{"id": "engine_stand", "name": "Engine stand", "about": "Holds the engine at the height of your eyes instead of your ankles.", "price": 110, "needs": "Needs an engine hoist first"},
				{"id": "analyser", "name": "Engine analyser", "about": "Fuel, spark and temperature faults, plus the true mileage.", "price": 380},
				{"id": "impact_wrench", "name": "Air tools", "about": "The impact wrench spins a bolt out in a second and gets rusty ones moving. It does not know how tight is right, so finish with the torque wrench or you will snap one.", "price": 850},
				{"id": "booth", "name": "Spray booth", "about": "Paint and primer in half the time, and a finish worth more.", "price": 2400}],
				"bays": [{"name": "One bay", "bays": 1, "rent": 260, "owned": true}, {"name": "Two bays", "bays": 2, "rent": 420, "price": 2800, "now": true}, {"name": "Three bays", "bays": 3, "rent": 650, "price": 9000, "next": true}, {"name": "Four bays and a showroom window", "bays": 4, "rent": 1100, "price": 26000}]}
		"goals":
			var rows: Array = []
			for i in Goals.ALL.size():
				var x: Dictionary = Goals.ALL[i]
				var is_done: bool = state == "some" and i in [0, 1, 2, 4, 5]
				rows.append({"text": x.text, "how": x.how, "done": is_done, "now": state == "some" and i in [3, 6, 7], "far": {3: "1 of 3", 7: "3 of 5", 9: "4 of 10", 13: "3 of 13"}.get(i, "") if state == "some" else "", "pays": x.pays})
			return {"rows": rows, "started": state == "some"}
		"finances":
			if state == "first":
				return {"cash": 1500, "rent": 260, "rent_days": 6, "rank": "Tire kicker", "next_rank": {"name": "Driveway dealer", "profit": 2500}, "name_word": "Nobody knows you", "ledger": []}
			var d := {"cash": 4310 if state == "books" else 120, "rent": 420, "rent_days": 2 if state == "books" else 1, "rank": "Driveway dealer", "next_rank": {"name": "Known at the auction", "profit": 9000}, "name_word": "Decent", "profit": 5230, "sold": 6, "best": {"name": "1991 Wagon", "profit": 2310}, "secrets": 3,
				"cars": [{"title": "1987 Pico", "paid": 900, "spent": 268, "value": 2380}, {"title": "1985 Loaf", "paid": 1450, "spent": 0, "value": 1210}],
				"ledger": [{"day": 12, "clock": "2:30 pm", "why": "Sold 1991 Vollmer 240 Wagon", "car": "", "amount": 4650, "balance": 4310}, {"day": 12, "clock": "10:05 am", "why": "Clutch cable", "car": "1987 Pico", "amount": -28, "balance": -340}, {"day": 11, "clock": "4:15 pm", "why": "Bought 1985 Kasai Loaf", "car": "", "amount": -1450, "balance": -312}, {"day": 9, "why": "Bolts and seals", "amount": -14}, {"day": 9, "why": "Torque wrench", "amount": -85}, {"day": 8, "why": "Rent", "amount": -420}, {"day": 8, "why": "Refunded Priya Lindholm", "amount": -310}, {"day": 6, "why": "Sold 1983 Fazzari Pico", "amount": 1780}, {"day": 5, "why": "Primer and paint", "amount": -96}, {"day": 3, "why": "Bought 1983 Fazzari Pico", "amount": -540}]}
			return d
		"computer":
			var d := {"tab": state, "day": 12, "clock": "9:30 am", "news": "Salt trucks out early. Everybody checking their wheel arches.", "hours_left": 8, "orders": 1, "cash": 4310, "ads": [
				{"id": "l1", "title": "1987 Fazzari Pico", "miles": 141200, "ask": 1350, "seller": "Dana Okafor", "text": "Runs. Moving on Friday and it is not coming. Shifter needs a firm hand.", "days": 2, "hours": 2},
				{"id": "l2", "title": "1991 Vollmer 240 Wagon", "miles": 168000, "ask": 3100, "seller": "Father Anselm", "text": "Uses a little water. A good car for a patient person.", "days": 3, "hours": 2},
				{"id": "l3", "title": "1984 Stallard Hauler", "miles": 203500, "ask": 2650, "seller": "Bo Pettersen", "text": "Bed is straight, the rest is honest. Small drip, nothing serious.", "days": 1, "hours": 2},
				{"id": "l4", "title": "1989 Bremer 320", "miles": 97400, "ask": 5400, "seller": "Valdane Motors", "text": "Looks like new from here.", "rico": true, "hours": 1},
				{"id": "l5", "title": "1993 Kasai Sprint GT", "miles": 88000, "ask": 8900, "seller": "Theo Marsh", "text": "Never raced. Never raced on a track.", "days": 4, "hours": 2, "why": "Too late in the day. Try them in the morning."}],
				"mail": [{"id": "k1", "from": "Priya Lindholm", "subject": "The Pico you sold me", "text": "The clutch cable went on Tuesday, in the middle of the bridge. I asked you about the gears and you said they all do that. I want my money back for the repair.", "kind": "refund", "refund": 310},
					{"id": "k2", "from": "Gus Ferrante, auctions", "subject": "Four cars on Friday", "text": "Four lots this time and one of them is good. I will not tell you which. Doors at ten.", "kind": "info"}]}
			if state in ["auction", "too_late"]:
				d.merge({"tab": "ads", "auction": {"text": "Car auction today: 1989 Bremer 320, 1985 Kasai Loaf, 1972 Fazzari Nonna and 1984 Stallard Hauler.", "hours": 4, "why": "Too late today. It takes 4 hours." if state == "too_late" else ""}}, true)
			if state == "empty":
				d.merge({"tab": "ads", "ads": [], "mail": [], "orders": 0}, true)
			return d
		"parts_catalog":
			var grades := func(cost: float, h: float) -> Array: return [{"id": "scrap", "name": "Junkyard", "price": roundf(cost * 0.4), "hours": h + 1, "note": "Cheap. One in four is as bad as yours."}, {"id": "new", "name": "Aftermarket", "price": cost, "hours": h, "note": "Fine. Nobody will ask."}, {"id": "oem", "name": "Factory part", "price": roundf(cost * 1.65), "hours": h, "note": "Comes with a receipt buyers will pay for."}]
			return {"car": "1987 Pico", "cash": 4310 if state == "proven" else 95, "systems": [["engine", "Engine"], ["cooling", "Cooling"], ["fuel", "Fuel"], ["electric", "Electrics"], ["drivetrain", "Clutch and gears"], ["brakes", "Brakes"], ["chassis", "Suspension"], ["exhaust", "Exhaust"]], "parts": [
				{"id": "p1", "name": "Valve cover gasket", "system": "engine", "state": "proven", "note": "You proved this one: oil down the back of the block.", "grades": grades.call(22, 1)},
				{"id": "p2", "name": "Head gasket set", "system": "engine", "state": "suspected", "note": "It could be this. White smoke has another cause too.", "grades": grades.call(380, 5)},
				{"id": "p3", "name": "Valve seal set", "system": "engine", "grades": grades.call(90, 3)}, {"id": "p4", "name": "Shims and gasket", "system": "engine", "grades": grades.call(40, 2)}, {"id": "p5", "name": "Fan belt", "system": "engine", "fitted": true, "grades": grades.call(18, 0.5)},
				{"id": "p6", "name": "Radiator", "system": "cooling", "grades": grades.call(130, 2)}]}
		"parts_shelf":
			return {"car": "1987 Pico", "parts": [] if state == "empty" else [{"id": "b1", "name": "Valve cover gasket", "icon": "engine", "grade": "Aftermarket", "for": "1987 Pico"}, {"id": "b2", "name": "Clutch cable", "icon": "drivetrain", "grade": "Factory part", "for": "1987 Pico"}, {"id": "b3", "name": "Thermostat", "icon": "cooling", "grade": "Junkyard", "for": "1985 Loaf", "fits": false}]}
		"repair_result":
			if state == "bad":
				return {"good": false, "part": "Valve seal set", "car": "1987 Pico", "cost": 36, "hours": 4, "lines": [{"text": "The new seals are as hard as the old ones", "state": "bad"}, {"text": "It still smokes blue when you rev it", "state": "bad"}], "next": [{"name": "Blue smoke", "state": "suspected"}]}
			return {"good": true, "part": "Valve cover gasket", "car": "1987 Pico", "cost": 36, "hours": 0.8, "receipt": 27, "lines": [{"text": "Dry all the way round", "state": "good"}, {"text": "Every bolt at the right torque", "state": "good"}], "next": [{"name": "Stretched clutch cable", "state": "proven"}, {"name": "White smoke", "state": "suspected"}]}
		"receipt":
			if state == "tool":
				return {"shop": "Halvorsen Tools", "address": "Out of the van, 555-0142", "day": 12, "lines": [["Compression tester", 140]], "total": 140, "cash": 1170, "note": "No returns once it is oily."}
			return {"shop": "Careen Auto Parts", "address": "9 Dock Road, 555-0117", "day": 12, "lines": [["Valve cover gasket, factory", 36], ["Clutch cable", 28], ["Bolts, M6, bag of ten", 4]], "total": 68, "cash": 4242, "note": "Keep this. Buyers like paper."}
		"sale_summary":
			if state == "loss":
				return {"car": "1984 Hauler", "buyer": "Walt Bergen", "revenue": 2100, "lines": [["Bought for", -1900], ["Bringing it home, fees", 0], ["Parts", -340]], "profit": -140, "secrets": 0, "name_word": "Decent"}
			var d := {"car": "1987 Pico", "buyer": "Priya Lindholm", "revenue": 2300, "lines": [["Bought for", -900], ["Bringing it home, fees", 0], ["Parts", -186], ["Paint and material", -62], ["Help from the kid", -20]], "profit": 1132, "secrets": 0, "name_word": "Trusted", "thanks": "It is so small. I love it.", "best": true, "rank": "Driveway dealer"}
			if state == "honest":
				d.merge({"before": _shade(Color("5c5347"), Color("8a7c68")), "after": _shade(Color("2f6a8f"), Color("b9d3e0"))})
			if state == "quiet":
				d.merge({"secrets": 2, "best": false, "rank": "", "left": {"gain": 920, "cost": 174.0}}, true)
			return d
		"slip":
			if state == "paid":
				return {"title": "The Pico is yours", "about": "1987 Fazzari Pico, from Dana Okafor", "rows": [["The car", 650]], "before": 1500, "total": 650, "after": 850, "receipt": true, "next": "The Pico stands in your first bay. Go home and open the hood with {key:interact}."}
			if state == "tight":
				return {"title": "Buy the compression tester?", "rows": [["Compression tester", 140], ["Regular customer", -10]], "before": 190, "yes": "Pay $130", "no": "Not yet"}
			return {"title": "Buy the Pico?", "about": "1987 Fazzari Pico, from Dana Okafor", "rows": [["The car", 650], ["Towing it home", 45]], "before": 1500, "total": 695, "after": 805, "yes": "Pay $695", "no": "Not yet"}
		"handbook":
			if state == "empty":
				return {"lessons": []}
			return {"current": "bolts", "lessons": [
				{"id": "tools", "name": "The toolbox", "icon": "toolbox", "done": true, "lines": ["Press {key:tool_wheel} and point at a tool."]},
				{"id": "bolts", "name": "Bolts and sockets", "icon": "ratchet", "done": true, "again": true, "lines": ["The size of a bolt is the size of its head in millimeters. A 13 mm bolt needs a 13 mm socket.", "Take the ratchet out of the toolbox with {key:tool_wheel}, then change the socket with {key:size_up} and {key:size_down}.", "Hold {key:use} on the bolt and turn. Counterclockwise is out."], "keys": [["use", "Hold it and turn the bolt"], ["size_up", "Bigger socket"], ["size_down", "Smaller socket"], ["rotate_part", "Undo, or do up"]]},
				{"id": "torque", "name": "How tight is right", "icon": "torque_wrench", "lines": ["Too loose and it leaks. Too tight and the thread is gone."]},
				{"id": "price", "name": "Talking about the price", "icon": "handshake", "lines": ["Everything you find is a reason to pay less."]}]}
		"game_over":
			var d := {"kind": state, "name": "Kowalski's Garage", "day": 23 if state == "broke" else 142, "profit": 1180 if state == "broke" else 153400, "sold": 4 if state == "broke" else 71, "best": {"name": "1987 Pico" if state == "broke" else "1969 Cuneo", "profit": 940 if state == "broke" else 38200}, "secrets": 5, "rank": "Tire kicker" if state == "broke" else "Rust baron"}
			return d
		"letter":
			match state:
				"court":
					return {"kind": "court", "from": "Careen small claims court", "address": "Room 4, Harbor Street", "date": "Day 31", "title": "Judgment for Priya Lindholm", "text": "The court finds that you knew about the chassis rail and did not say so.\nYou owe the claimant the repair and a third more.", "refund": 975, "sign": "J. Abernathy, clerk"}
				"landlord":
					return {"kind": "landlord", "from": "Tidewater Property", "address": "PO Box 12, Careen", "date": "Day 21", "title": "The rent", "text": "You could not cover the rent, so we have taken the 1985 Loaf from the lot. That settles it for this week.", "sign": "M. Tidewater"}
				"thanks":
					return {"kind": "thanks", "from": "Marguerite Osei", "address": "Osei's Bakery", "date": "Day 26", "title": "It started every morning", "text": "Three weeks of five in the morning and not one complaint from it. I told the florist about you.", "sign": "Marguerite"}
			return {"id": "k1", "kind": "customer", "from": "Priya Lindholm", "address": "", "date": "Day 19", "title": "About the Pico you sold me", "text": "The clutch cable went on Tuesday, in the middle of the bridge.\nI asked you about the gears and you said they all do that. They do not all do that.", "refund": 310, "sign": "Priya"}
	return {}

static func _clipboard(state: String) -> Dictionary:
	if state == "bare":
		return {"title": "1987 Fazzari Pico", "mine": true}
	if state == "new":
		return {"title": "1987 Fazzari Pico", "miles": "141,200 miles", "minutes": 30, "value": 2900, "bill": {"lo": 0, "hi": 0, "hlo": 0, "hhi": 0}, "most": 2900}
	var d := {"title": "1987 Fazzari Pico", "miles": "141,200 miles", "minutes": 11, "notes_title": "Your notes on the Pico",
		"notes": [{"name": "Stretched clutch cable", "state": "bad"}, {"name": "Rotten chassis rail", "state": "unknown", "how": "Crawl underneath"}],
		"proven": [{"name": "Stretched clutch cable", "off": 90, "cost": 28, "hours": 1}, {"name": "Leaking valve cover gasket", "off": 70, "cost": 22, "hours": 1}],
		"suspected": [{"name": "White smoke", "off": 310, "causes": [{"name": "Blown head gasket"}, {"name": "Cold-morning condensation", "out": true}]}, {"name": "Rough idle", "off": 60, "causes": [{"name": "Fouled plugs and leads", "usual": true}, {"name": "Split vacuum hose"}, {"name": "Burnt exhaust valve"}]}],
		"body": [{"name": "Visible rust", "off": 240}, {"name": "Dents", "off": 60}], "fine": ["Worn door hinge, harmless"], "looked": ["walk round it", "sit inside", "crawl underneath", "start it up", "hit the potholes"], "value": 2270, "bill": {"lo": 98, "hi": 812, "hlo": 3.5, "hhi": 10}, "most": 1560}
	if state == "not_for_sale":
		d.why_sell = "The engine is on the stand. Nobody buys half a car."
	if state in ["mine", "order", "not_for_sale"]:
		d.erase("minutes")
		d.erase("most")
		d.merge({"mine": true, "spent": 968, "fitted": [{"name": "Fan belt", "grade": "Aftermarket", "receipt": true}]})
	if state == "order":
		d.order = {"name": "Desmond Achterberg", "lines": [{"name": "Clutch and gears", "state": "bad", "why": "Stretched clutch cable"}, {"name": "Brakes", "state": "ok"}]}
	return d

static func _talk(state: String) -> Dictionary:
	if state in ["sell", "raised", "rival", "sell_deal"]:
		var d := {"role": "sell", "name": "Priya Lindholm", "title": "First car", "line": "It is so small. I love it. I have eighteen hundred.", "temper": 3, "max_temper": 4, "theirs": 1800, "lo": 1500, "hi": 2570, "offer": 2300, "offers": [2450], "sticker": 2450, "paid": 900, "spent": 268, "car": "1987 Pico"}
		if state == "raised":
			d.merge({"line": "My friend says it should not crunch like that.", "raised": {"label": "Gear crunch"}, "replies": ["own", "deny"], "off": 90}, true)
		elif state == "rival":
			d.merge({"line": "There is one just like it across the road, for less.", "raised": {"label": "Another Pico", "rival": true}, "replies": ["tell", "own", "papers"], "off": 200}, true)
		elif state == "sell_deal":
			d.merge({"over": "deal", "price": 2150, "line": "Deal. Which one is the clutch?"}, true)
		return d
	var d := {"role": "buy", "name": "Dana Okafor", "title": "Moving on Friday", "line": "Thirteen fifty. It is all in the ad.", "temper": 3, "max_temper": 4, "theirs": 1350, "lo": 270, "hi": 1430, "offer": 875, "offers": [], "cash": 1500, "most": 1120, "room": true, "car": "1987 Pico", "cards": []}
	if state == "start":
		return d
	d.merge({"line": "All right, all right. Eleven eighty. My sister said you would do this.", "theirs": 1180, "temper": 2, "offer": 975, "offers": [800, 900], "cards": [
		{"id": "a", "kind": "proven", "label": "Rotten chassis rail"}, {"id": "b", "kind": "proven", "label": "Visible rust", "played": true}, {"id": "c", "kind": "suspect", "label": "White smoke"}, {"id": "d", "kind": "suspect", "label": "Rough idle", "played": true}, {"id": "e", "kind": "habit", "label": "Stretched clutch cable"}]}, true)
	match state:
		"too_much":
			d.offer = 1175
		"poor":
			d.cash = 640
		"buy_deal":
			d.merge({"over": "deal", "price": 1000, "line": "Fine. Take it before I change my mind."}, true)
		"buy_dead":
			d.merge({"over": "dead", "line": "I have boxes to pack. Goodbye.", "temper": 0}, true)
	return d

static func _auction(state: String) -> Dictionary:
	if state == "look":
		return {"phase": "look", "cash": 4310, "minutes": 11, "lots": [{"id": "l1", "title": "1989 Bremer 320", "miles": "97,400 miles", "start": 1900, "seen": true, "most": 3150, "known": "Oily block. Panels are straight."}, {"id": "l2", "title": "1985 Kasai Loaf", "miles": "160,000 miles", "start": 600},
			{"id": "l3", "title": "1972 Fazzari Nonna", "miles": "54,000 miles", "start": 900, "done": "Rico", "price": 2150}, {"id": "l4", "title": "1984 Stallard Hauler", "miles": "203,500 miles", "start": 800, "done": "unsold", "price": 800}]}
	if state in ["lost", "won"]:
		return {"phase": "over", "title": "1989 Bremer 320", "won": state == "won", "to": "" if state == "won" else "Rico", "price": 2900, "had": ["Knocking rod bearings", "Rust under the paint"], "line": "Pay at the window. Mind the step."}
	var d := {"phase": "bid", "title": "1989 Bremer 320", "note": "Lot 2 of 4, 97,400 miles", "price": 2700, "high": "Rico Valdane", "count": 1, "next": 2800, "jump": 3100, "can": true, "most": 3150, "cash": 4310,
		"bidders": [{"id": "mech", "name": "Vic Sorensen", "about": "Knows engines. When Vic stops early, listen to it."}, {"id": "body", "name": "Inez Park", "about": "Runs a body shop. Does not care about engines.", "out": true}, {"id": "heart", "name": "Teo Varga", "about": "Wants anything fast or old, and hates losing."}, {"id": "rival", "name": "Rico Valdane", "about": "Looks at you before every bid."}],
		"proof": [{"id": "a", "label": "Oily block"}, {"id": "b", "label": "Mismatched panel", "told": true}]}
	if state == "twice":
		d.merge({"count": 2, "price": 3300, "next": 3550, "jump": 4050}, true)
	elif state == "mine":
		d.merge({"high": "you", "count": 1, "can": false, "why": "You are the high bidder. Wait for them.", "price": 2800}, true)
	return d

## Puts a screen into a state that only the player's hands can reach.
static func after(n: Node, screen: String, state: String) -> void:
	if screen == "load_career" and state == "deleting":
		n._delete(n.data.saves[1])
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
	h.day({"day": 12, "clock": "11:30 am", "hours_left": 6.5})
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
			h.day({"day": 12, "clock": "2:30 pm", "hours_left": 3.5})
			h.money(5060)
			h.toast("Rent paid: $150", "warn")
			h.toast("In your notebook: a worn clutch cable is common on a Pico.", "note")
			h.toast("Rust is coming back through on the Hauler.", "bad")
			h.progress("Waiting for the paint to dry", 0.42)
		"workshop":
			h.day({"day": 1, "hours_left": 99, "free": true})
		"first_day":
			h.day({"day": 1, "hours_left": 8.0})
			h.checklist([{"text": "Go and see a car", "done": true}, {"text": "Buy it for less than they ask", "now": true, "how": "Look it over first. Everything you find is a reason to pay less."}, {"text": "Fix it, or hide it"}, {"text": "Put it up for sale"}, {"text": "Agree on a price with a buyer"}], "Your first flip")
			h.prompt({"action": "interact", "verb": "Talk to", "name": "Dana Okafor", "detail": "24 minutes left"})
		"goals":
			h.day({"day": 6, "hours_left": 8.0})
			h.checklist([{"text": "Sell 3 cars with nothing to hide (1 of 3)", "now": true, "how": Goals.ALL[3].how}, {"text": "Win a car at the auction"}, {"text": "Sell 5 different models (3 of 5)"}], "Goals")
		"talk":
			h.say("Dana Okafor", "Sorry about the boxes. Take a look, but I have a truck coming at four and somebody has to be here to let them in.", 0)
		"tags":
			h.tags([{"screen": Vector2(760, 560), "text": "Oil puddle", "state": "suspected"}, {"screen": Vector2(1180, 700), "text": "Rusted-through exhaust", "state": "proven"}, {"screen": Vector2(1440, 620), "text": "Brakes are fine", "state": "fine"}])
		"part":
			h.tool({"id": "ratchet", "name": "Socket ratchet", "kind": "driver", "socket": 13.0, "loosen": true, "left": -1})
			h.work_hover({"kind": "fastener", "name": "head bolt", "size": "13 mm", "torque": 45.0, "order": 3, "can": true, "tool_ok": true, "tool_why": "", "verb": "Undo", "at": Vector2(900, 560)})
		"wrong_tool":
			h.tool({"id": "ratchet", "name": "Socket ratchet", "kind": "driver", "socket": 10.0, "loosen": true, "left": -1})
			h.work_hover({"kind": "part", "name": "valve cover", "size": "2.4 kg", "can": false, "why": "The air box is in the way.", "verb": "Take off", "at": Vector2(1000, 600)})
		"lesson":
			h.objective({"title": "Your first flip", "step": 3, "of": 13, "text": "Press {key:tool_wheel} and pick the socket ratchet.", "how": "The bolts on this cover are 13 mm. You can keep walking while the toolbox is open.", "part": 0.5})
			h.toast("Day 12. Nice weather for rust.", "note")
			h.keys(WALK)
			h.tool({"id": "ratchet", "name": "Socket ratchet", "size": "13 mm"})
			h.paid({"n": 1, "amount": -25, "why": "Battery", "car": "Pico"})
			h.paid({"n": 2, "amount": -0.2, "why": "Primer", "car": "Pico"})
			h.paid({"n": 3, "amount": 650, "why": "Sold the Pico to Priya Lindholm"})
			h.checklist([{"text": "Drive once round the block", "now": true}], "Your first flip")
		"wrong":
			h.objective({"title": "Your first flip", "step": 6, "of": 13, "text": "Undo the four bolts of the valve cover with {key:use}.", "part": 0.25, "wrong": "That is a 10 mm socket. These bolts are 13 mm: press {key:size_up}."})
			h.work_hover({"kind": "part", "name": "valve cover", "can": false, "why": "Four bolts still hold it.", "verb": "Take off", "at": Vector2(420, 260), "lines": [["Condition", "Leaking", "warn"], ["Fasteners left", "4", ""]]})
		"done":
			h.objective({"title": "Your first flip", "step": 6, "of": 13, "text": "The valve cover is off.", "done": true})
			h.spotlight("day", "The day ends at six. Rent is due every seventh day.")
		"table":
			h.keys(WORK, 0.0, true)
			h.tool({"id": "screwdriver_slotted", "name": "Slotted screwdriver"})
			h.work_hover({"kind": "fastener", "name": "valve cover bolt", "at": Vector2(980, 560), "can": true, "tool_ok": false, "tool_why": "A screwdriver does not hold a hex head.", "lines": [["Condition", "Damaged", "bad"], ["Fasteners left", "2", ""], ["Needs", "13 mm socket on the ratchet", ""], ["In your hand", "Slotted screwdriver", "bad"], ["Torque", "10 Nm", "good"]], "next": [["tool_wheel", "Pick the right tool"], ["next_job", "Show the next step"]]})
		"keys":
			h.keys(WALK)
			h.say("Dana Okafor", "Sorry about the boxes. Take a look, but I have a truck coming at four and somebody has to be here to let them in.", 0)
		"marks":
			var cam := Camera3D.new()
			h.root.add_child(cam)
			cam.make_current()
			h.keys(WALK)
			h.pointer({"world": Vector3(0, 0, -3), "text": "Open the hood", "color": "blue"})
			var more := [{"world": Vector3(-2, 0, -4), "text": "Ready", "color": "green"}, {"world": Vector3(2, 0.4, -4), "text": "The air box first", "color": "amber"}, {"world": Vector3(2, -0.8, -3), "text": "Snapped", "color": "red"},
				{"world": Vector3(-1.6, -1, -3), "text": "Look here", "color": "white"}, {"world": Vector3(9, 0, 4), "text": "Your computer", "color": "blue"}, {"world": Vector3(-14, 3, -6), "text": "Ready", "color": "green"}]
			for m: Dictionary in more:
				var p := Hud.Marks.Pointer.new()
				p.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
				p.info = m
				h.root.add_child(p)
		"spot":
			h.spotlight("money", "This is your money. Everything you buy comes off it.")
		"toolbox":
			h.objective({"title": "Your first flip", "step": 3, "of": 13, "text": "Press {key:tool_wheel} and pick the socket ratchet."})
			h.keys(WALK)
			h.tool({"id": "hand", "name": "Bare hands"})
		"screen":
			h.covered(true)
			h.objective({"title": "Your first flip", "step": 2, "of": 13, "text": "Choose the Pico and go to see it.", "how": "It is the cheapest car in the paper."})
			h.paid({"n": 1, "amount": -25, "why": "Battery", "car": "Pico"})
			h.toast("Saved.", "good")

const WALK := [["move_forward+move_left+move_back+move_right", "Walk"], ["interact", "Use what you look at"], ["tool_wheel", "Toolbox"], ["next_job", "Hint"], ["notebook", "Notebook"], ["legend", "Hide this list"]]
const WORK := [["use", "Hold it and turn the bolt"], ["alt", "Hold it and look round"], ["next_job", "Hint"], ["tool_wheel", "Toolbox"], ["size_up", "Bigger socket"], ["size_down", "Smaller socket"], ["rotate_part", "Undo, or do up"], ["interact", "Put it down"], ["inspect", "Look closely"], ["cancel", "Done here"]]
