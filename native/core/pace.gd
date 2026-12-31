class_name Pace
extends RefCounted
## Keeps the game at 60 pictures a second. A warm graphics card needs up to 40 % longer for the same picture than a cold one: then the world is
## drawn a little smaller, before you feel it, and larger again when there is time to spare. Words and buttons always stay sharp.
## Settings feeds it once a second; without a picture of its own it can be tested with numbers.

const STEPS := [1.0, 0.9, 0.8, 0.7]
const GOAL := 60.0
const SLOW := 0.93     ## below this share of the goal for WAIT seconds the picture gets smaller
const ROOM := 0.85     ## and larger again when even then the card would only be busy this share of the time
const WAIT := 2
const PATIENCE := 8
const BURNED := 90     ## seconds without another try after a larger picture was too much

var step := 0
var _slow := 0
var _easy := 0
var _since := 0        ## seconds since the last step up
var _not_before := 0
var _went_up := false

## One second of play: pictures shown, and what the card needed for one, in ms. `goal` is less than 60 when the monitor or the player wants less.
## True when `step` changed.
func second(shown: float, card_ms: float, goal := GOAL) -> bool:
	_since += 1
	_not_before = maxi(0, _not_before - 1)
	var budget := 1000.0 / goal
	if shown < goal * SLOW and card_ms > budget * 0.92: # when the processor is the slow one, a smaller picture does not help
		_easy = 0
		_slow += 1
		if _slow >= WAIT and step < STEPS.size() - 1:
			if _went_up and _since < 20:
				_not_before = BURNED
			_went_up = false
			_slow = 0
			step += 1
			return true
		return false
	_slow = 0
	if step > 0 and _not_before == 0:
		var larger: float = card_ms * (0.55 + 0.45 * pow(STEPS[step - 1] / STEPS[step], 2.0)) # measured: only half of the work grows with the picture
		_easy = _easy + 1 if larger < budget * ROOM else 0
		if _easy >= PATIENCE:
			_easy = 0
			_since = 0
			_went_up = true
			step -= 1
			return true
	return false

func again() -> void:
	step = 0
	_slow = 0
	_easy = 0
	_not_before = 0
	_went_up = false
