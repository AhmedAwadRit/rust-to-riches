extends RefCounted
## The picture gets smaller when the graphics card is too slow, and only then.

const T := preload("res://tests/t.gd")

func _play(p: Pace, seconds: int, full_ms: float, goal := 60.0) -> void:
	for i in seconds:
		var ms: float = full_ms * pow(Pace.STEPS[p.step], 2.0)
		p.second(minf(goal, 1000.0 / ms), ms, goal)

func test_a_fast_card_draws_in_full() -> void:
	var p := Pace.new()
	_play(p, 120, 12.0)
	T.check(p.step == 0, "nothing to do")

func test_a_warm_card_gets_help() -> void:
	var p := Pace.new()
	_play(p, 30, 24.0)
	T.check(1000.0 / (24.0 * pow(Pace.STEPS[p.step], 2.0)) >= 55.0, "60 again, at step %d" % p.step)
	T.check(p.step == 2, "and no smaller than needed, step %d" % p.step)
	_play(p, 60, 11.0)
	T.check(p.step == 0, "cool again, large again")

func test_the_processor_is_not_the_card() -> void:
	var p := Pace.new()
	for i in 60:
		p.second(35.0, 9.0)
	T.check(p.step == 0, "a smaller picture would not help")

func test_a_slow_monitor_is_no_reason() -> void:
	var p := Pace.new()
	for i in 60:
		p.second(30.0, 16.0, 30.0)
	T.check(p.step == 0, "30 is what was asked for")

func test_it_does_not_go_back_and_forth() -> void:
	var p := Pace.new()
	var changes := 0
	for i in 600:
		var ms: float = 21.0 * pow(Pace.STEPS[p.step], 2.0)
		if p.second(minf(60.0, 1000.0 / ms), ms):
			changes += 1
	T.check(p.step > 0 and changes <= 3, "%d changes in ten minutes, step %d" % [changes, p.step])

func test_what_was_measured_in_the_garage() -> void:
	var p := Pace.new()
	p.step = 3 # after a hard minute, and then the card has room again: 9.7 ms at 55 %, 13.5 ms at 79 %
	for i in 60:
		var ms: float = 6.0 + 7.5 * pow(Pace.STEPS[p.step], 2.0)
		p.second(60.0, ms)
	T.check(p.step == 0, "back to the full picture, step %d" % p.step)

func test_too_much_is_not_tried_all_the_time() -> void:
	var p := Pace.new()
	var changes := 0
	for i in 600: # the estimate says yes each time, the card says no
		var ms: float = [30.0, 9.0, 9.0, 9.0][p.step]
		if p.second(minf(60.0, 1000.0 / ms), ms):
			changes += 1
	T.check(changes <= 14, "%d changes in ten minutes" % changes)
