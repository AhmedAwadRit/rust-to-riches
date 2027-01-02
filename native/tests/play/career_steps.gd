extends Node
## Plays the real game by itself, through the same prompts and screens a player uses: a first flip, an order, an auction, nights and Rico.
##   gd.sh --headless -s res://tests/play/career.gd            (add  -- <folder>  without --headless to take pictures, only=order,auction for some of it)

const MAIN := "res://main/main.tscn"
var main: Node
var game: Node
var bad: Array[String] = []
var good := 0
var out := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_go.call_deferred()

func ok(yes: bool, what: String) -> void:
	if yes:
		good += 1
		print("  ok   ", what)
	else:
		bad.append(what)
		print("  FAIL ", what)

func sec(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

## Waits until something is true, but not for ever.
func until(f: Callable, what: String, most := 25.0) -> bool:
	var t := Time.get_ticks_msec()
	while not f.call():
		await get_tree().process_frame
		if Time.get_ticks_msec() - t > most * 1000.0:
			ok(false, "waited %d s for: %s" % [most, what])
			return false
	return true

func shot(name_: String) -> void:
	if out == "":
		return
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_png(out.path_join(name_ + ".png"))

func top() -> String:
	var s: Node = main.stack.top()
	return String(s.name).to_lower() if s else ""

func has(id: String) -> bool:
	return main.stack.find_screen(id) != null

func act(screen: String, id: String, d := {}) -> void:
	await main._on_action(screen, id, d)

## A question is open: press yes or no.
func asked() -> Screen:
	for n: Node in main.stack.get_children():
		if n is Screen and not n.closing and n.data.has("yes"):
			return n
	return null

func answer(yes: bool) -> void:
	if asked():
		asked().do("yes" if yes else "no")
		return
	ok(false, "a question to answer")

func free_hands() -> bool:
	return main.player != null and main.player.enabled

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var parts: Array = []
	for x: String in a:
		if x.begins_with("only="):
			parts = x.trim_prefix("only=").split(",")
		else:
			out = x
			DirAccess.make_dir_recursive_absolute(out)
	Engine.time_scale = 3.0
	get_node("/root/Saves").set("folder", "user://test_saves_career_%d" % OS.get_process_id())
	main = (load(MAIN) as PackedScene).instantiate()
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	game = get_node("/root/Game")
	await until(func() -> bool: return main.mode == 1, "the title", 240)
	await sec(1.0)
	await shot("title")
	print("- a new career")
	await act("title", "new_career")
	ok(has("new_career"), "the new career screen opens")
	await act("new_career", "start", {"name": "Test garage", "seed": 7})
	await until(free_hands, "walking in the garage", 40)
	ok(game.g.day == 1 and game.g.cars.is_empty(), "day one, no cars")
	await shot("garage")
	for part: String in ["first_flip", "order", "auction", "letters", "nights", "saves"]:
		if parts.is_empty() or part in parts:
			await call("_" + part)
	print("career: %d good, %d bad" % [good, bad.size()])
	for b in bad:
		print("  BAD ", b)
	print("flow done")
	get_tree().quit(1 if bad else 0)

func use(kind: String) -> void:
	var n := Node3D.new()
	n.set_meta("kind", kind)
	main.add_child(n)
	main.shop._used(n, main.player)
	n.queue_free()

func _first_flip() -> void:
	var g: Dictionary = game.g
	print("- the first flip")
	use("computer")
	ok(has("computer"), "the computer opens")
	await sec(0.6)
	await shot("computer")
	var l: Dictionary = g.listings.filter(func(x: Dictionary) -> bool: return x.get("starter", false))[0]
	await act("computer", "visit", {"id": l.id})
	await until(func() -> bool: return main.trip != null and free_hands(), "arriving at the seller's", 40)
	var v: Node = main.trip
	ok(is_equal_approx(g.used, 2.0), "the drive took two hours")
	await sec(0.5)
	await shot("visit")
	var left: float = l.left
	v._car_use(v.car, "engine")
	await until(func() -> bool: return v.car.car.known.checks.has("hood") and free_hands(), "looking under the hood")
	ok(l.left == left, "a look costs no patience")
	for z: String in ["wheel_fl", "under", "body", "cabin"]:
		await v._car_use(v.car, z)
		await until(free_hands, "looking at " + z)
	ok(v.car.car.known.checks.size() >= 4, "every place on the car can be looked at (%s)" % ", ".join(v.car.car.known.checks))
	await shot("looked")
	v.clipboard(v.car)
	ok(has("clipboard"), "the clipboard opens")
	await sec(0.5)
	await shot("clipboard")
	await act("clipboard", "talk")
	ok(has("negotiation"), "talking money")
	await sec(0.9)
	await shot("talk")
	var h: Dictionary = v.talk.h
	for c: Dictionary in SimPlay.cards(g, v.car.car).slice(0, 2):
		if not h.over:
			await act("negotiation", "card", {"id": c.id})
	if not h.over:
		await act("negotiation", "silence")
	var n := 0
	while not h.over and n < 12:
		await act("negotiation", "offer", {"price": minf(h.theirs, g.cash) if n > 1 else SimPlay.first_offer(h) * 1.15})
		n += 1
	ok(h.over == "deal", "a deal for %s after %d offers (asked %s)" % [h.get("price"), n, l.ask])
	await sec(0.4)
	await shot("deal")
	await act("negotiation", "done")
	await until(func() -> bool:
		if asked(): # the sum before you pay, and the receipt at home
			asked().do("yes")
		return main.trip == null and free_hands() and asked() == null, "driving home", 40)
	ok(g.cars.size() == 1 and main.shop.cars.size() == 1, "the car stands in the garage")
	await shot("home")
	var car: Dictionary = g.cars[0]
	var node: Car = main.shop.cars[car.id]
	print("- work")
	await main.shop.check(node, "start")
	await until(free_hands, "listening to the engine")
	main.shop.sit(node)
	await until(func() -> bool: return main.shop.driver.active and not main.shop.busy, "sitting in it")
	await sec(0.5)
	await shot("seat")
	main.shop.driver.turn_key()
	await until(func() -> bool: return node.engine_on, "the engine catches")
	main.shop.driver.leave()
	await until(free_hands, "getting out")
	use("tool_chest")
	ok(has("toolbox"), "the toolbox opens")
	await sec(0.4)
	await shot("toolbox")
	await act("toolbox", "pick", {"id": "body:wash"})
	ok(main.shop.bodywork.tool == "wash" and free_hands(), "the washer is in your hands")
	node.surface.finish("wash")
	await act("toolbox", "pick", {"id": "hand"})
	main.shop.focus = node
	main.shop.clipboard(node)
	await act("clipboard", "parts")
	ok(has("parts_catalog"), "the parts catalog opens")
	await sec(0.4)
	await shot("parts")
	var real: Array = SimCar.real_faults(car).filter(func(f: String) -> bool: return SimFaults.FAULTS[f].fixable and SimCar.part_cost(car, f, "new") < g.cash)
	if real:
		var cash: float = g.cash
		await act("parts_catalog", "buy", {"part": "job:" + real[0], "grade": "new"})
		ok(g.cash < cash and car.known.fitted.has(real[0]), "%s fitted" % SimFaults.FAULTS[real[0]].part)
	await act("parts_catalog", "back")
	ok(free_hands(), "hands free after the catalog")
	print("- selling")
	main.shop.clipboard(node)
	await act("clipboard", "sell")
	ok(has("sell"), "the sign for the window")
	await sec(0.4)
	await shot("sell")
	var s := Facts.sell(car)
	await act("sell", "list", {"price": s.price * 0.8, "told": s.told})
	await until(free_hands, "moving it outside")
	ok(node.global_position.distance_to(Vector3(13.5 + 5.0 * int(car.slot), 0, 4)) < 0.6, "it stands on the row")
	await shot("row")
	for night in 6:
		await main.shop.end_day()
		if has("letter"):
			await act("letter", "later")
		if g.visits:
			break
	ok(not g.visits.is_empty(), "somebody came by day %d" % g.day)
	if g.visits.is_empty():
		return
	await shot("buyers")
	var visit: Dictionary = g.visits[0]
	main.shop.people.meet(visit.id)
	await until(func() -> bool: return has("negotiation"), "the buyer has looked around", 60)
	await sec(0.9)
	await shot("buyer_talk")
	h = main.shop.people.talk.h
	n = 0
	while not h.over and n < 14:
		if h.raised:
			await act("negotiation", "reply", {"how": "own"})
		else:
			await act("negotiation", "offer", {"price": h.theirs if n > 2 else h.sticker})
		n += 1
	await act("negotiation", "done")
	if h.over == "deal":
		await until(func() -> bool: return has("sale_summary"), "the summary", 40)
		await sec(0.5)
		await shot("sold")
		ok(g.stats.sold == 1 and g.cars.is_empty(), "sold for %s" % h.price)
		await act("sale_summary", "done")
	await until(free_hands, "hands free after the sale", 30)

func _give(model: String, state: float, seed_ := 5) -> Dictionary:
	var c: Dictionary = SimCar.create(SimRng.make(seed_), model, "test%d" % seed_, state)
	SimGame.buy(game.g, {"car": c, "sellerName": "a test"}, 100)
	SimPlay.take_slot(game.g, c)
	main.shop.place_cars()
	return c

func _order() -> void:
	print("- an order")
	var g: Dictionary = game.g
	g.cash += 5000
	var o: Variant
	for i in 40:
		o = SimGame.with_rng(g, func(r: SimRng) -> Variant: return SimOrders.new_order(g, r))
		if o:
			break
	if not o:
		ok(false, "an order to take")
		return
	if not g.orders.has(o):
		g.orders.append(o)
	use("phone")
	ok(has("orders"), "the orders open")
	await sec(0.4)
	await shot("orders")
	await act("orders", "take", {"id": o.id})
	ok(o.taken, "taken")
	await act("orders", "back")
	while g.cars:
		SimGame.scrap_car(g, g.cars[0])
	var c := _give(o.model, 1.0, 21)
	ok(main.shop.cars.size() == 1, "a car for it")
	g.used = 0.0
	main._on_action("orders", "deliver", {"id": o.id, "car": c.id})
	await sec(0.3)
	answer(true)
	await until(func() -> bool: return has("sale_summary") or asked() != null, "their answer", 60)
	await sec(0.4)
	await shot("delivered")
	if has("sale_summary"):
		await act("sale_summary", "done")
	else:
		answer(true)
	await until(free_hands, "hands free after the order", 30)
	ok(true, "the order was looked at")

func _auction() -> void:
	print("- the auction")
	var g: Dictionary = game.g
	while g.cars:
		SimGame.scrap_car(g, g.cars[0])
	main.shop.place_cars()
	g.cash = 30000.0
	for i in 14:
		if g.auction:
			break
		await main.shop.end_day()
		await _shut()
	ok(g.auction != null, "an auction on day %d" % g.day)
	if g.auction == null:
		return
	var had: Array = g.cars.map(func(c: Dictionary) -> String: return c.id)
	use("computer")
	ok(Facts.computer().has("auction"), "the computer says so")
	await act("computer", "auction")
	await until(func() -> bool: return main.trip != null and has("auction"), "the auction yard", 40)
	await sec(0.5)
	await shot("yard")
	var day: Node = main.trip
	await act("auction", "inspect", {"id": g.auction.lots[0].id})
	if Guide.simple(): # one click, and the eyes walk round it
		await sec(3.0)
		await shot("lot")
		await until(func() -> bool: return has("auction"), "all of it looked at, and the list again", 120)
	else:
		await until(free_hands, "walking round the yard", 10)
		await day._car_use(day.cars[0], "engine")
		await until(free_hands, "looking at a lot")
		day.yard()
	ok(g.auction.left == 20, "a look costs no minutes")
	for i in 4:
		var id: String = g.auction.lots[i].id
		await act("auction", "start", {"id": id})
		if i == 0:
			await sec(1.0)
			await shot("bidding")
		var t := Time.get_ticks_msec()
		while not day.over and Time.get_ticks_msec() - t < 90000:
			if i < 2 and day.a and day.a.high != "you" and SimAuction.next_price(day.a) < 14000 and SimGame.has_room(g):
				await act("auction", "bid")
			await sec(0.2)
			if i >= 2 and not day.a.get("pass", false):
				await act("auction", "pass")
		ok(not day.over.is_empty(), "lot %d went for %s to %s" % [i + 1, day.over.get("price"), day.over.get("to")])
		if i == 0:
			await shot("hammer")
		await act("auction", "next")
	await until(func() -> bool: return main.trip == null and free_hands(), "home from the auction", 40)
	ok(main.shop.cars.size() == g.cars.size(), "what you won is at home (%d)" % g.cars.size())
	ok(Goals.have("auction") == g.cars.filter(func(c: Dictionary) -> bool: return not had.has(c.id)).size(), "and it counts for the goal: %d" % Goals.have("auction"))

func _shut() -> void:
	for i in 6:
		if has("letter"):
			await act("letter", "later")
		elif has("game_over"):
			return
		else:
			break
	await until(free_hands, "the morning", 20)

func _letters() -> void:
	print("- a letter")
	var g: Dictionary = game.g
	g.mail.append({"id": "k99", "day": g.day, "name": "Ada Finch", "car": "test car", "fault": "knock", "label": "Knocking from below", "knew": true, "refund": 400})
	main.shop._letters = true
	main.hands(false)
	main.stack.show_screen("letter", Facts.letter(g))
	await sec(0.5)
	await shot("letter")
	var rep: float = g.rep
	await act("letter", "refuse", {"id": g.mail[0].id})
	ok(g.rep < rep, "refusing costs your name")
	if has("letter"):
		await shot("court")
		ok(true, "and they went to court")
		await act("letter", "done", {"id": ""})
	await _shut()

func _nights() -> void:
	print("- twenty nights")
	var g: Dictionary = game.g
	var d: int = g.day
	if g.cars.is_empty():
		_give("pico", 0.5, 33)
	for i in 20:
		await main.shop.end_day()
		await _shut()
		if g.over:
			break
	ok(g.day == d + 20 or g.over != null, "day %d" % g.day)
	ok(Facts.computer().ads.size() > 0, "cars in the paper")
	for t: String in ["ads", "mail"]:
		Facts.computer(t)
	Facts.finances()
	Facts.upgrades()
	Facts.notebook()
	Facts.orders()

## Where two careers first differ, or "". The last of 17 digits of a sum does not count: writing it down as text may change it.
func _differs(a: Variant, b: Variant, at := "") -> String:
	if a is float and b is float:
		return "" if absf(a - b) <= 1e-9 * maxf(1.0, absf(a)) else "%s was %s and is %s" % [at, a, b]
	if a is Dictionary and b is Dictionary:
		for k: String in a.merged(b):
			var d := _differs(a.get(k), b.get(k), at + "/" + k)
			if d:
				return d
		return ""
	if a is Array and b is Array and a.size() == b.size():
		for i: int in a.size():
			var d := _differs(a[i], b[i], "%s/%d" % [at, i])
			if d:
				return d
		return ""
	return "" if a == b else "%s was %s and is %s" % [at, str(a).left(80), str(b).left(80)]

func _saves() -> void:
	print("- saving and loading")
	var g: Dictionary = game.g
	main.shop.remember()
	ok(game.save(), "saved")
	var before := SimSave.to_text(g)
	var id: String = game.id
	await act("pause", "title")
	await until(func() -> bool: return main.mode == 1, "back at the title", 40)
	await sec(0.5)
	await act("title", "continue")
	await until(func() -> bool: return main.mode == 2 and (free_hands() or has("game_over")), "the career again", 40)
	var after := SimSave.to_text(game.g)
	var was: Dictionary = JSON.parse_string(before)
	var is_: Dictionary = JSON.parse_string(after)
	is_.tips = was.tips # coming home you may get another one
	var other := _differs(was, is_)
	ok(game.id == id and other == "", "exactly as it was" + (", but " + other if other else ""))
	await shot("again")
	await photos()
	get_node("/root/Saves").remove(id)

## Every car you sold has two pictures. They hang in the office, and looking at them opens the album.
func photos() -> void:
	var album: Album = main.shop.album
	var book: Dictionary = game.extra.get("album", {"sold": []})
	ok(book.sold.size() == game.g.stats.sold, "%d cars sold, %d in the album" % [game.g.stats.sold, book.sold.size()])
	if out:
		for f in DirAccess.get_files_at(album._folder()):
			DirAccess.copy_absolute(album._folder() + "/" + f, out.path_join("photo_" + f))
		ok(album.pages().all(func(p: Dictionary) -> bool: return p.before != null and p.after != null), "each with both pictures")
		ok(album._prints.size() == mini(book.sold.size(), Album.HANG), "%d hang on the board" % album._prints.size())
	var board := album._board()
	if out and book.sold: # a full board says more: what you sold hangs there again and again
		for i in Album.HANG - book.sold.size():
			book.sold.append(book.sold[0].duplicate())
			book.sold[-1].profit *= 1.0 - i * 0.35
		album.hang()
	main.player.place(Transform3D(Basis.IDENTITY, board.to_global(Vector3(0.0, -1.78, -0.95))))
	main.player.face(board.global_position)
	await sec(0.6)
	ok(main.player.looking_at == board or has("game_over"), "the hands find the board: %s" % main.player.looking_at)
	await shot("board")
	game.used(board, main.player)
	await sec(0.6)
	ok(has("album"), "the board opens the album")
	await shot("album")
	await act("album", "back")
	ok(not has("album"), "and it closes again")
