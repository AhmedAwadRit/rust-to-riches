extends RefCounted
## The rules on their own: things that must hold for any car and any game. test_golden.gd checks them against the browser game.

const T := preload("res://tests/t.gd")

func test_new_game() -> void:
	var g := SimGame.new_game(42)
	T.check(g.listings.size() == 5, "five cars in the first paper")
	for i in 20:
		SimGame.end_day(g)
	T.check(g.day == 21, "twenty days went by")
