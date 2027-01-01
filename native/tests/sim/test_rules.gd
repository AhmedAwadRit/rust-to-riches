extends RefCounted
## The rules on their own: things that must hold for any car and any game. test_golden.gd checks them against the browser game.

const T := preload("res://tests/t.gd")

func test_new_game() -> void:
	var g := SimGame.new_game(42)
	T.check(g.listings.size() == 5, "five cars in the first paper")
	for i in 20:
		SimGame.end_day(g)
	T.check(g.day == 21, "twenty days went by")

## Cars somebody could buy, with everything that is wrong with them found out.
func _known(n: int) -> Array:
	var out := []
	for s in n:
		var g := SimGame.new_game(3000 + s)
		var r := SimRng.of({"rng": 9000 + s})
		var car: Dictionary = (SimGame._make_listing(g, r) if s % 3 else SimGame._starter_listing(g, r)).car
		car.known.proven = SimCar.real_faults(car)
		out.append([g, car])
	return out

func _all(car: Dictionary) -> Array:
	return SimGame.admissible(car).map(func(a: Dictionary) -> String: return a.id)

## In the browser game the last repair took the reason to trust you away with the fault, and the car was worth less for it.
func test_a_repair_never_lowers_the_price() -> void:
	var repairs := 0
	for x: Array in _known(120):
		var g: Dictionary = x[0]
		var car: Dictionary = x[1]
		for f: String in SimCar.real_faults(car):
			if not SimFaults.FAULTS[f].fixable:
				continue
			var before := SimGame.asking(g, car, _all(car))
			g.cash = 100000
			g.used = 0
			SimGame.fit_part(g, car, f, ["new", "oem", "scrap"][repairs % 3], 0.8, {"cost": SimCar.part_cost(car, f), "hours": 0.5})
			if SimCar.has_fault(car, f):
				continue # a bad one from the junkyard
			repairs += 1
			T.check(SimGame.asking(g, car, _all(car)) >= before - 0.01, "%s: %s put right, and it is worth %d less" % [car.model, f, before - SimGame.asking(g, car, _all(car))])
	T.check(repairs > 200, "%d repairs tried" % repairs)

## The list on the sale screen: what work would add, going by what you know.
func test_work_left() -> void:
	var g := SimGame.new_game(42)
	var car: Dictionary = SimGame._starter_listing(g, SimRng.of({"rng": 7})).car
	var before := var_to_str(car)
	var blind := SimPlay.work_left(g, car)
	T.check(not blind.lines.any(func(l: Dictionary) -> bool: return l.id == "tires"), "nothing about the tires before you have found them")
	T.check(blind.lines.any(func(l: Dictionary) -> bool: return l.id == "body") and blind.lines.any(func(l: Dictionary) -> bool: return l.id == "wash"), "rust and dirt are there to see")
	T.check(var_to_str(car) == before, "looking changes nothing on the car")
	car.known.proven = ["tires", "rockerGasket"]
	var w := SimPlay.work_left(g, car)
	var ids: Array = w.lines.map(func(l: Dictionary) -> String: return l.id)
	T.check("tires" in ids and "rockerGasket" in ids, "what you know of is on the list: %s" % [ids])
	for l: Dictionary in w.lines:
		T.check(l.gain > 0 and l.hours > 0 and l.cost >= 0, "%s: %s" % [l.id, l])
	T.check(w.done > w.now, "all of it done, it brings more: %d, not %d" % [w.done, w.now])
	# and it is true: do it, and the price goes there
	var tires: Dictionary = w.lines.filter(func(l: Dictionary) -> bool: return l.id == "tires")[0]
	SimGame.fit_part(g, car, "tires", "new", 0.6, {"cost": tires.cost, "hours": tires.hours})
	T.check(absf(SimGame.asking(g, car, _all(car)) - w.now - tires.gain) < 1.0, "new tires bring what the list said")
	car.body.metrics.dirt = 0.0
	T.check(not SimPlay.work_left(g, car).lines.any(func(l: Dictionary) -> bool: return l.id in ["wash", "tires"]), "what is done is off the list")

## What is wrong with a car has to matter on every car, or nobody needs to look.
func test_a_fault_matters_on_dear_cars_too() -> void:
	var real: Array = SimFaults.REAL.filter(func(f: Dictionary) -> bool: return f.id != "clocked")
	var least := 1.0
	for m: Dictionary in SimModels.LIST:
		var car := {"model": m.id, "year": m.years[0], "miles": 100000, "trueMiles": 100000}
		var sum := 0.0
		for f: Dictionary in real:
			var drop := SimCar.fault_drop(car, f.id)
			sum += drop
			T.check(drop < m.clean * 0.75, "%s on a %s takes %d of %d" % [f.id, m.id, drop, m.clean])
		var share: float = sum / real.size() / m.clean
		least = minf(least, share)
		T.check(share > 0.045 and share < 0.16, "%s: an average fault takes %.1f percent off" % [m.id, share * 100.0])
	print("  an average fault takes at least %.1f percent off" % (least * 100.0))

## The lit sales row of the last garage: one more buyer for each car, and never more than the three who have room next to it.
func test_a_lit_row_brings_buyers() -> void:
	var came := [0, 0]
	for s in 60:
		for more in 2:
			var g := SimGame.new_game(500 + s)
			var car: Dictionary = g.listings[0].car
			car.status = "sale"
			car.price = maxi(50, SimGame.asking(g, car, []) / 2)
			g.cars = [car]
			SimGame.end_day(g, Callable(), more)
			came[more] += g.visits.size()
			T.check(g.visits.size() <= 3, "three people at most")
	T.check(came[1] > came[0] * 1.3, "more people with the lights on: %d instead of %d" % [came[1], came[0]])
