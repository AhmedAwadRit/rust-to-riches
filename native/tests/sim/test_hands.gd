extends RefCounted
## What the hands-on layer asks of the rules, which the browser game never had: parts paid for before they are fitted, time that has
## passed already, and faults you find by taking things apart.

const T := preload("res://tests/t.gd")

## A garage with one car in it that has these faults.
func _garage(faults: Array, model := "pico") -> Dictionary:
	var g := SimGame.new_game(7)
	var car := SimCar.create(SimRng.make(7), model, "mine", 0.5)
	car.signs = {}
	for f: String in faults:
		car.signs[f] = SimFaults.FAULTS[f].signs.keys()
	g.cars.append(car)
	return g

func test_a_part_paid_for_earlier() -> void:
	var g := _garage(["belt"])
	var car: Dictionary = g.cars[0]
	g.cash = 0
	car.spent = 40 # the shop added it when the part was bought
	var lines: int = g.ledger.size()
	var res := SimGame.fit_part(g, car, "belt", "oem", 1.0, {"cost": 40})
	T.check(res.ok and res.cost == 40, "fitted with an empty wallet")
	T.check(g.cash == 0 and g.ledger.size() == lines, "no money moved")
	T.check(car.spent == 40, "and it is not counted twice against the profit, spent is %s" % car.spent)
	T.check(car.receipts.size() == 1 and car.receipts[0].bonus == SimGame.receipt_for(car, "belt", "oem", 40), "the receipt is worth what was paid")
	T.near(g.used, SimGame.fit_hours("belt", "oem", 1.0, g), "without done.hours it takes the usual time")

func test_time_that_has_passed_already() -> void:
	var g := _garage(["belt"])
	var car: Dictionary = g.cars[0]
	g.used = 10.0
	T.check(not SimGame.fit_part(g, car, "belt", "new", 1.0, {"cost": 40}).ok, "the day is over and the work is not done")
	T.check(car.signs.has("belt") and not car.receipts, "so nothing happened")
	var res := SimGame.fit_part(g, car, "belt", "new", 1.0, {"cost": 40, "hours": 0.25})
	T.check(res.ok, "the work is done, so the clock does not matter")
	T.near(g.used, 10.25, "the hours given are the hours added")
	T.near(car.hours, 0.25, "to the car as well")
	T.near(res.over, 0.25, "and it says how far past closing that is")

func test_time_without_cost_still_costs_money() -> void:
	var g := _garage(["belt"])
	var car: Dictionary = g.cars[0]
	var price := SimCar.part_cost(car, "belt", "new")
	g.cash = price - 1
	T.check(not SimGame.fit_part(g, car, "belt", "new", 1.0, {"hours": 0.0}).ok, "one short")
	g.cash = price
	T.check(SimGame.fit_part(g, car, "belt", "new", 1.0, {"hours": 0.0}).ok and g.cash == 0 and car.spent == price, "paid in full")
	T.check(g.used == 0, "no time at all when no time is given")

func test_done_changes_no_dice() -> void:
	# The same throw decides whether the part is a dud, however it was paid for.
	for seed_value in 40:
		var a := _garage(["belt", "rings"])
		a.rng = seed_value * 7919
		var b := a.duplicate(true)
		SimGame.fit_part(a, a.cars[0], "belt", "scrap", 0.5)
		SimGame.fit_part(b, b.cars[0], "belt", "scrap", 0.5, {"cost": 5, "hours": 0.1})
		if not T.check(a.rng == b.rng and a.cars[0].signs == b.cars[0].signs, "seed %d came out differently" % seed_value):
			return

func test_new_parts_fitted_by_hand_are_good() -> void:
	for seed_value in 300:
		var g := _garage(["belt"])
		g.rng = seed_value * 7919
		SimGame.fit_part(g, g.cars[0], "belt", "new", 0.8, {"cost": 5, "hours": 0.1})
		if not T.check(g.cars[0].signs.is_empty(), "seed %d: the new belt was no good" % seed_value):
			return

func test_found() -> void:
	var g := _garage(["headGasket", "belt"])
	var car: Dictionary = g.cars[0]
	car.known.cleared = ["headGasket"]
	car.known.proven = ["rings"] # wrong, and about to be put right
	var res := SimGame.found(g, car, ["headGasket", "plugs", "no such thing"], ["rings", "belt", "no such thing"])
	T.check(res.ok and res.seen == [], "answers like a check")
	T.check(res.proven == ["headGasket"], "proves what is there, and only that: %s" % [res.proven])
	T.check(res.cleared == ["rings"], "clears what is not, and only that: %s" % [res.cleared])
	T.check(car.known.proven == ["headGasket"] and car.known.cleared == ["rings"], "nothing is in both lists: %s %s" % [car.known.proven, car.known.cleared])
	var again := SimGame.found(g, car, ["headGasket"], ["rings"])
	T.check(again.proven == [] and again.cleared == [] and again.learned == [], "the second look says nothing new")

func test_found_fills_the_notebook() -> void:
	for model: String in SimModels.MODELS:
		var weak: String = SimModels.MODELS[model].weak[0]
		var g := _garage([weak], model)
		var res := SimGame.found(g, g.cars[0], [weak], [])
		T.check(res.learned == [weak] and SimNotebook.habits(g, model) == [weak], "%s: %s goes in the notebook, got %s" % [model, weak, res.learned])
