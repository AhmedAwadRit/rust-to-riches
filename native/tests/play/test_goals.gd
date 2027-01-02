extends RefCounted
## Something to aim for after the first sale: reached once, paid once, and always three to go for.

const T := preload("res://tests/t.gd")

func _career(sold := 1) -> Node:
	var game: Node = (Engine.get_main_loop() as SceneTree).root.get_node("Game")
	game.new_career("Test", {"seed": 7, "tutorial": false})
	game.g.stats.sold = sold
	return game

func test_they_begin_with_the_first_sale() -> void:
	var game := _career(0)
	T.check(not Goals.on() and Goals.next().is_empty() and Goals.reached().is_empty(), "nothing before that: the first flip has a list of its own")
	T.check(not Goals.page().started and Goals.page().rows.size() == Goals.ALL.size(), "and the page says when they begin")
	game.g.stats.sold = 1
	var n := Goals.next()
	T.check(n.size() == 3 and n[0].now and n[0].how != "" and not n[1].now and n[1].how == "", "three, and how the first one goes: %s" % [n])
	T.check(n[0].text == "Sell 3 cars (1 of 3)", n[0].text)
	game.close()
	game.new_career("Free", {"seed": 7, "free": true})
	game.g.stats.sold = 4
	T.check(not Goals.on() and Goals.reached().is_empty(), "not in the free workshop")
	game.close()

func test_reached_once_and_paid_once() -> void:
	var game := _career()
	var g: Dictionary = game.g
	var cash: float = g.cash
	T.check(Goals.reached().is_empty() and g.cash == cash, "nothing for a new garage")
	g.stats.sold = 3
	var got := Goals.reached()
	T.check(got.size() == 1 and got[0].id == "three" and g.cash == cash + 150.0, "three cars: %s, %s" % [got, g.cash])
	T.check(g.ledger[-1].why == "Goal reached" and g.ledger[-1].amount == 150, "in the books: %s" % [g.ledger[-1]])
	T.check(Goals.reached().is_empty() and g.cash == cash + 150.0, "not twice")
	T.check(Goals.next().all(func(x: Dictionary) -> bool: return not x.text.begins_with("Sell 3 cars (")), "and gone from the list")
	Goals.count("auction")
	Goals.count("rico")
	T.check(Goals.reached().map(func(x: Dictionary) -> String: return x.id) == ["auction", "rico"], "what the rules do not count")
	game.close()

func test_all_of_them_can_be_reached() -> void:
	var game := _career()
	var g: Dictionary = game.g
	Goals.reached()
	g.stats.merge({"sold": 20, "honest": 8, "orders": 2, "best": {"profit": 6000, "name": "1969 Hobday Goshawk"}}, true)
	g.bay = 3
	g.tools.append("compression_tester")
	g.ownsLot = true
	for m: String in SimModels.MODELS:
		g.notes[m] = {"sold": 1, "profit": 10, "habits": []}
	Goals.count("auction")
	Goals.count("rico")
	var ids: Array = Goals.reached().map(func(x: Dictionary) -> String: return x.id)
	T.check(ids.size() == Goals.ALL.size(), "every one: missing %s" % [Goals.ALL.filter(func(x: Dictionary) -> bool: return not ids.has(x.id)).map(func(x: Dictionary) -> String: return x.id)])
	T.check(Goals.next().is_empty() and Goals.page().rows.all(func(r: Dictionary) -> bool: return r.done), "and the list is empty then")
	T.check(Goals.ALL.filter(func(x: Dictionary) -> bool: return x.id == "all")[0].of == SimModels.MODELS.size(), "as many as there are models")
	game.close()

## What you did before there were goals counts, and brings no money.
func test_an_old_career() -> void:
	var game := _career(12)
	var cash: float = game.g.cash
	T.check(Goals.reached().is_empty() and game.g.cash == cash, "no rain of money")
	T.check(Goals.done("three") and Goals.done("ten") and not Goals.done("bay"), "but it is done")
	game.close()

## A real sale through the rules fills the counts the goals read.
func test_a_sale_counts() -> void:
	var game := _career(0)
	var g: Dictionary = game.g
	var c: Dictionary = SimCar.create(SimRng.make(5), "goshawk", "own1", 0.5)
	c.merge({"paid": 4000.0, "spent": 0.0, "status": "sale"}, true)
	g.cars.append(c)
	SimGame.sell(g, c, 9500, {"who": "Somebody"})
	T.check(Goals.sold_models() == ["goshawk"], "the notebook knows the model: %s" % [Goals.sold_models()])
	var ids: Array = Goals.reached().map(func(x: Dictionary) -> String: return x.id)
	T.check(ids.has("thousand") and ids.has("five") and ids.has("classic"), "one good sale can reach three: %s" % [ids])
	game.close()
