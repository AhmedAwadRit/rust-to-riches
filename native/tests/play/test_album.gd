extends RefCounted
## The two pictures of every car you flip: written, found again, thrown away in time, and hung on the board in the office.

const T := preload("res://tests/t.gd")

func _im(c: Color) -> Image:
	var i := Image.create(516, 344, false, Image.FORMAT_RGB8)
	i.fill(c)
	return i

func _career(free := false) -> Album:
	Game.new_career("The album", {"seed": 4, "tutorial": false, "free": free})
	Game.id = "album_test"
	return Album.new()

func _car(seed_: int) -> Dictionary:
	var c: Dictionary = SimCar.create(SimRng.make(seed_), "pico", "check", 0.5)
	SimGame.buy(Game.g, {"car": c, "sellerName": "the check"}, 300)
	return c

## As at a real sale, without anybody walking about.
func _flip(a: Album, c: Dictionary, price: float, who := "Dana") -> Dictionary:
	var b := a._book()
	b.n = int(b.n) + 1
	b.open[c.id] = b.n
	a.keep(b.n, "a", _im(Color.DARK_RED))
	a.keep(b.n, "b", _im(Color.SKY_BLUE))
	Game.g.cars.erase(c)
	return a.sold(c, {"car": "1987 Pico", "buyer": who, "price": price, "profit": price - 300.0})

## Not into the bin of whoever runs this.
func _clean() -> void:
	var f := "%s/album_test_photos" % Saves.folder
	for p in DirAccess.get_files_at(f):
		DirAccess.remove_absolute(f + "/" + p)
	DirAccess.remove_absolute(f)
	for p: String in ["album_test.json", "album_test.json.bak"]:
		DirAccess.remove_absolute(Saves.folder + "/" + p)

func _files(a: Album) -> PackedStringArray:
	return DirAccess.get_files_at(a._folder())

func test_both_pictures_are_kept() -> void:
	var a := _career()
	var s := _flip(a, _car(1), 900.0)
	T.check(s.before is Texture2D and s.after is Texture2D, "the sale screen gets both")
	T.check(Saves.read(Game.id).native.album.sold.size() == 1, "the sale is in the saved career")
	T.check(_files(a).size() == 2, "two files: %s" % _files(a))
	# a new day: everything out of the files
	a.free()
	T.check(Game.load_career("album_test"), "the career loads")
	a = Album.new()
	a.tidy()
	var p: Dictionary = a.pages()[0]
	T.check(p.before != null and p.after != null, "both are found again")
	if p.before and p.after:
		T.check(p.before.get_image().get_pixel(200, 100).r > 0.4 and p.after.get_image().get_pixel(200, 100).b > 0.8, "and not mixed up")
	T.check(p.profit == 600.0 and p.spent == 300.0 and p.price == 900.0, "what it made: %s" % p)
	a.free()
	Saves.remove("album_test")
	T.check(not DirAccess.dir_exists_absolute("%s/album_test_photos" % Saves.folder), "they go with the career")

func test_the_same_car_twice() -> void:
	var a := _career()
	var c := _car(2)
	_flip(a, c, 700.0)
	Game.g.cars.append(c) # Rico had it, and you bought it back
	_flip(a, c, 1100.0)
	T.check(a.pages().size() == 2 and a.pages()[0].n != a.pages()[1].n and a.pages()[0].price == 1100.0, "two pages, the newest first")
	T.check(_files(a).size() == 4, "no picture lost")
	a.free()
	_clean()

func test_pictures_nobody_needs_go() -> void:
	var a := _career()
	var c := _car(3)
	a._book().n = 5
	a._book().open[c.id] = 5
	a.keep(5, "a", _im(Color.GRAY))
	a.keep(77, "a", _im(Color.GRAY)) # left behind by a career that had the same number
	a.tidy()
	T.check(Array(_files(a)) == ["5_a.jpg"], "only the one of the car that is here: %s" % _files(a))
	Game.g.cars.clear() # scrapped
	a.tidy()
	T.check(_files(a).is_empty() and a._book().open.is_empty(), "and none once it is gone")
	for i in Album.MOST + 3:
		_flip(a, _car(10 + i), 400.0)
	T.check(a.pages().size() == Album.MOST and _files(a).size() == Album.MOST * 2, "not more than %d cars: %d, %d files" % [Album.MOST, a.pages().size(), _files(a).size()])
	a.free()
	_clean()

func test_free_play_writes_nothing() -> void:
	var a := _career(true)
	var s := _flip(a, _car(4), 900.0)
	T.check(s.before is Texture2D and a._folder() == "", "pictures yes, files no")
	a.free()

func test_the_board() -> void:
	var a := _career()
	var main := Node3D.new()
	main.set_script(load("res://tests/play/album_room.gd"))
	(Engine.get_main_loop() as SceneTree).root.add_child(main)
	a.main = main
	main.add_child(a)
	a.open()
	T.check(a._prints.is_empty() and a._board().is_in_group("interact"), "an empty board, and you can look at it")
	for i in Album.HANG + 2:
		_flip(a, _car(40 + i), 250.0 + i * 50.0)
	T.check(a._prints.size() == Album.HANG, "the last %d hang: %d" % [Album.HANG, a._prints.size()])
	for p in a._prints:
		T.check(absf(p.position.x) + Album.PRINT.x * 0.5 < 0.5 and absf(p.position.y) + Album.PRINT.y * 0.5 < 0.33, "on the board, not on its frame: %s" % p.position)
	T.check("$" in (a._prints[0].find_children("*", "Label3D", true, false)[0] as Label3D).text, "with what it made")
	# another career in the same garage
	a.free()
	a = _career()
	a.main = main
	main.add_child(a)
	a.open()
	await (Engine.get_main_loop() as SceneTree).process_frame
	T.check(a._face.get_child_count() == 0, "the photos of the other career are gone: %d" % a._face.get_child_count())
	_flip(a, _car(90), 900.0)
	T.check(a._prints.size() == 1 and a._face.get_child_count() == 1, "and its own hang there")
	main.free()
	_clean()

## Sold with a fault you kept quiet about. What the town says about it is true, and who listens can ring first.
func test_what_people_say_about_cars_you_sold() -> void:
	var a := _career()
	var g := Game.g
	_flip(a, _car(11), 900.0)
	T.check(a.talk() == {}, "on the same day nobody has anything to say")
	g.day += 2
	T.check(a.talk().word == "good", "two days later all is well")
	T.check(a.pages()[0].went.text == "No complaints so far.", "says the album")
	var c := _car(12)
	g.comebacks.append({"id": "k77", "day": int(g.day) + 5, "name": "Milo Petrescu", "car": SimModels.label(c), "fault": "clutch", "label": "Worn clutch", "knew": true, "refund": 200})
	_flip(a, c, 700.0, "Milo Petrescu")
	g.day += 1
	for i in 5:
		T.check(a.talk() == {"word": "trouble", "buyer": "Milo", "sold": "Pico", "n": 2}, "news goes first")
	T.check(not a.pages()[0].went.has("cost"), "the album does not know what you have not heard")
	a.heard(2)
	var w: Dictionary = a.pages()[0].went
	T.check([w.state, w.cost, w.who] == ["trouble", SimCar.round_money(140.0), "Milo"], "now it does, and you can ring")
	g.cash = 50.0
	T.check(not a.ring(2) and g.comebacks.size() == 1, "not without money")
	g.cash = 1000.0
	var rep: float = g.rep
	var made: float = a.pages()[0].profit
	T.check(a.ring(2) and g.comebacks.is_empty() and is_equal_approx(g.cash, 1000.0 - w.cost) and g.rep > rep, "paid, nobody comes, and your name is the better for it")
	var p: Dictionary = a.pages()[0]
	T.check(p.went.state == "early" and "worn clutch" in p.went.text and is_equal_approx(p.profit, made - w.cost), "the album counts it: %s" % p.went.text)
	T.check(not a.ring(2), "once is enough")
	# the other way: you wait for the letter
	c = _car(13)
	g.comebacks.append({"id": "k78", "day": int(g.day) + 1, "name": "Ruth Adeyemi", "car": SimModels.label(c), "fault": "clutch", "label": "Worn clutch", "knew": false, "refund": 200})
	_flip(a, c, 700.0, "Ruth Adeyemi")
	SimGame.end_day(g)
	T.check(a.state(a._entry(3)) == "waiting", "the letter is there")
	T.check(a.talk().word != "trouble", "nobody gossips about what you know")
	a.settled("k78", "refused", "Worn clutch")
	T.check("sold as seen" in a.pages()[0].went.text, a.pages()[0].went.text)
	for how: String in ["good", "trouble", "paid", "early", "refused", "court"]:
		var l := ChatterLines.new(3)
		for i in 12:
			var line := l.pick(["word_" + how], {"buyer": "Milo", "sold": "Pico"})
			T.check(not "{" in line and ("Milo" in line or "Pico" in line), "%s: %s" % [how, line])
	a.free()
	_clean()
