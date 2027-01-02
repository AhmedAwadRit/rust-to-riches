extends Screen
## Talking money with somebody. They stand in the world, you see their face; this is only the strip under them.
## data for both: role ("buy" or "sell"), name, title, line (what they just said, "" for silence), temper, max_temper, theirs, lo, hi, offer (where your marker starts), offers [your past numbers],
##   car, over (null, "deal", "dead"), price (when it is a deal), note (why the last thing you tried did not work)
## buying: cash, most (above this you work for free), room (false: no free bay), cards [{id, kind (proven, suspect, habit), label, played}]
## selling: sticker (what the ad says), paid, spent, raised {label, rival (it is about Rico's car)}, replies [own, explain, deny, tell, papers], off (about what admitting it costs)
## actions: offer {price}, silence, walk, card {id}, reply {how}, done (after it is over)

const REPLY := {
	"own": ["Take something off for it", ""],
	"explain": ["Show them it is harmless", "You have proof. It costs you nothing."],
	"deny": ["\u201cThey all do that\u201d", "A lie. It may come back."],
	"tell": ["Tell them what is wrong with that one", "You have seen it too. Rico will hear about it."],
	"papers": ["Show your receipts", "Good parts, on paper."],
}

var _scale: PriceScale
var _go: Button
var _take: Button ## their number, without moving anything
var _hint: Label
var _mine := NAN
var _last_offers := -1

func open(d := {}) -> void:
	_mine = d.get("offer", NAN)
	super(d)

func refresh(d := {}) -> void:
	# Your marker stays where you left it.
	super(d)

func build() -> void:
	var buy: bool = data.get("role", "buy") == "buy"
	var over: Variant = data.get("over")
	var c := band()
	var who := Kit.col([Kit.text(data.get("name", ""), "Sub"), Kit.text(data.get("title", ""), "Small")], 0)
	var top := Kit.row([who], Look.S4)
	if over == null:
		var t: int = data.get("temper", 1)
		var patience := Kit.col([Kit.text("Patience", "Small"), Pips.make(maxi(0, t), data.get("max_temper", 5))], 4)
		patience.size_flags_horizontal = SIZE_SHRINK_END
		top.add_child(patience)
	c.add_child(top)
	var line: String = data.get("line", "") if data.get("line") else ""
	var say := Kit.text("\u201c%s\u201d" % line if line and line != "..." else "They look at you and wait." if line == "..." else "", "Lead", Look.IVORY if line and line != "..." else Look.SILVER, true)
	say.custom_minimum_size.y = 40
	c.add_child(say)
	if over != null:
		_ended(c, buy, over == "deal")
		return
	var raised: Variant = data.get("raised")
	if raised:
		_answers(c, raised)
		return
	if is_nan(_mine):
		_mine = data.get("theirs", 0) * 0.65 if buy else data.get("sticker", 0)
	var marks: Array = [{"at": data.get("theirs", 0), "text": "They want" if buy else "They offer", "kind": "them"}]
	for o: float in data.get("offers", []):
		marks.append({"at": o, "kind": "past"})
	if buy and data.get("most", 0) > 0:
		marks.append({"at": data.most, "text": "Worth it up to", "kind": "limit", "tone": "good" if data.most >= data.get("theirs", 0) else "bad"})
	elif not buy:
		marks.append({"at": data.get("paid", 0) + data.get("spent", 0), "text": "It cost you", "kind": "limit"})
	_scale = PriceScale.make(data.get("lo", 0), data.get("hi", 1000), clampf(_mine, data.get("lo", 0), data.get("hi", 1000)), marks)
	if buy and data.has("cash"):
		_scale.limit = data.cash
	_scale.moved.connect(func(v: float) -> void:
		_mine = v
		_words())
	c.add_child(_scale)
	_hint = Kit.text("", "Small", null, true)
	_hint.size_flags_vertical = SIZE_SHRINK_CENTER
	_go = Kit.button("", _offer, "Go", "", "offer")
	_go.custom_minimum_size.x = 220
	_take = Kit.button("", func() -> void: do("offer", {"price": float(data.get("theirs", 0))}), "Plain", "handshake", "take")
	var r := Kit.row([_go, _take, Kit.button("Say nothing", do.bind("silence", {}), "Plain", "silence", "silence"), Kit.button("Walk away", do.bind("walk", {}), "Plain", "leave", "walk")], Look.S2)
	var cards: Array = data.get("cards", [])
	var on_table: Array = []
	if cards.is_empty():
		c.add_child(Kit.row([r, _hint], Look.S4))
		if buy:
			c.add_child(Kit.text("You have nothing to argue with. Look the car over first and you will.", "Small"))
	else:
		c.add_child(Kit.row([r, _hint], Look.S4))
		var more: bool = cards.any(func(k: Dictionary) -> bool: return not k.get("played", false))
		if buy and data.has("most") and data.get("theirs", 0) > data.most:
			c.add_child(Kit.text("For %s you would lose money on this car. %s, or walk away." % [Look.money(data.theirs), "Tell them what you found" if more else "Offer less"], "Small", Look.RED_TEXT, true))
		else:
			c.add_child(Kit.text("You have told them everything." if not more else "Tell them what you found. It brings the price down." if buy else "Tell them about it.", "Small"))
		var flow := HFlowContainer.new()
		flow.add_theme_constant_override("h_separation", 8)
		flow.add_theme_constant_override("v_separation", 8)
		for k: Dictionary in cards:
			var habit: bool = k.kind == "habit"
			var b := Kit.button("They all go there: %s" % str(k.label).to_lower() if habit else k.label, do.bind("card", {"id": k.id}), "Plain", {"proven": "proven", "suspect": "suspected", "habit": "speech"}[k.kind], "card " + k.id)
			b.set_meta("tell", {"proven": "Proof. It counts in full.", "suspect": "Only a suspicion. They may wave it away, and that costs patience.", "habit": "A bluff. You have not looked, and they may know it. You get one."}[k.kind])
			b.add_theme_font_size_override("font_size", 24)
			b.focus_entered.connect(func() -> void: _hint.text = b.get_meta("tell"))
			b.focus_exited.connect(_words)
			Kit.off(b, k.get("played", false))
			flow.add_child(b)
			on_table.append(b)
		c.add_child(flow)
	_words()
	Kit.arrows([[_scale], r.get_children(), on_table])

func _offer() -> void:
	if not _go.disabled:
		do("offer", {"price": _scale.value})

func _words() -> void:
	if not is_instance_valid(_go):
		return
	var buy: bool = data.get("role", "buy") == "buy"
	var v := _scale.value
	var theirs: float = data.get("theirs", 0)
	var agree := v >= theirs if buy else v <= theirs
	_go.text = ("Shake on %s" % Look.money(theirs)) if agree else ("Offer %s" if buy else "Ask %s") % Look.money(v)
	_take.visible = not agree and theirs > 0.0
	_take.text = ("Pay %s" if buy else "Take %s") % Look.money(theirs)
	Kit.off(_take, buy and (not data.get("room", true) or theirs > data.get("cash", INF)))
	var stop := ""
	var bad := false
	if buy:
		if not data.get("room", true):
			stop = "You have no free bay to put it in."
		elif minf(v, theirs) > data.get("cash", INF):
			stop = "You have %s." % Look.money(data.cash)
		elif data.has("most") and minf(v, theirs) > data.most:
			_hint.text = "%s more than it is worth to you." % Look.money(minf(v, theirs) - data.most) if data.most > 0 else "It costs more to put right than it brings."
			bad = true
		else:
			_hint.text = "%s under what they want." % Look.money(theirs - v) if not agree else "That is their price."
	else:
		var gain: float = maxf(v, theirs) - data.get("paid", 0) - data.get("spent", 0) if agree else v - data.get("paid", 0) - data.get("spent", 0)
		_hint.text = "%s %s on this car." % ["You make" if gain >= 0 else "You lose", Look.money(absf(gain))]
		bad = gain < 0
	if stop:
		_hint.text = stop
		bad = true
	elif data.get("note", "") and _scale.value == data.get("offer", -1):
		_hint.text = data.note
	Kit.off(_go, stop != "")
	_hint.add_theme_color_override("font_color", Look.RED_TEXT if bad else Look.SILVER)

func _answers(c: Control, raised: Dictionary) -> void:
	var about: String = "They have seen another one across the road" if raised.get("rival", false) else "They found: %s" % str(raised.label).to_lower()
	c.add_child(Kit.row([Kit.icon("eye", 28, Look.IVORY), Kit.text(about, "Strong", null, true)], 12))
	var r := Kit.row([], Look.S1)
	var first := true
	var all: Array = data.get("replies", ["own", "deny"]).duplicate()
	if all.has("explain"): # free, and it always works: that is the one to light
		all.erase("explain")
		all.push_front("explain")
	for how: String in all:
		var w: Array = REPLY[how]
		var sub: String = "Costs you about %s, and they like you for it." % Look.money(data.off) if how == "own" and data.get("off", 0) else "They like you for it." if how == "own" else w[1]
		var b := Kit.line_button(Kit.col([Kit.text(w[0], "Strong", null, true), Kit.text(sub, "Small", null, true)], 2), do.bind("reply", {"how": how}), how)
		if first:
			b.set_meta("first", true)
			first = false
		r.add_child(b)
	c.add_child(r)

func _ended(c: Control, buy: bool, deal: bool) -> void:
	var what := ""
	if deal:
		what = ("The %s is yours for %s." if buy else "You sold the %s for %s.") % [data.get("car", "car"), Look.money(data.get("price", 0))]
	else:
		what = "No deal. The %s." % ("ad is gone tomorrow" if buy else "car stays where it is")
	c.add_child(Kit.row([Kit.icon("handshake" if deal else "leave", 36, Look.GREEN if deal else Look.SILVER), Kit.text(what, "Sub", null, true)], Look.S2))
	c.add_child(Kit.row([Kit.button(("Take the keys" if buy else "Count the money") if deal else "Go back", do.bind("done", {}), "Go", "", "done")]))

func back() -> void:
	# Leaving has a button of its own. Escape only moves the light there.
	for b: Control in find_children("*", "Button", true, false):
		if b.get_meta("key", "") in ["walk", "done"]:
			b.grab_focus()
