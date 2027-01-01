class_name ChatterLines
extends RefCounted
## What people in the street say, and when. One line each, dry, about cars more often than not. {car} is the model next to you, {color} its color,
## {rank} what they call you. Nobody knows more than what can be seen from the sidewalk. {sold} is a car you sold and {buyer} who has it now: what they say about
## those is true (`Album.talk`), and whoever listens hears of trouble before it is at the door.

const LINES := {
	"cars": [
		"That car's got more filler than a cheap sandwich.", "My mechanic told me to turn the radio up.", "Nice car. Does it come with wheels?", "I had a car once. Now I have knees.",
		"They told me it only leaks when it's parked.", "Mine starts every time. Stopping is the interesting part.", "If it rattles, it's still attached. That's my rule.", "I don't check the oil. We respect each other's privacy.",
		"I bought a car with one careful owner. The other six were less careful.", "My brakes squeal so people know I'm trying.", "The warning light went out by itself. I'm choosing to be happy.",
		"I paid extra for the sunroof. It turned out to be rust.", "My car has two temperatures. July and no.", "You can't lose the keys if you never take them out. Or the car, sadly.",
		"It said \"drives well\" in the ad. It didn't say where.", "There are three pedals and I have opinions about all of them.", "I washed mine last year. It lost its structure.",
		"A good used car smells of nothing. Be careful of pine trees.", "My cousin fixed my gearbox with a spoon. We eat with our hands now.", "Low mileage, they told me. The number, not the car.",
		"I like a car with a past. I just don't want to pay for it.", "Every noise has a price. I've stopped listening.", "Is it an oil leak or a rust treatment? Think positive."],
	"odd": [
		"I'm not lost. I'm walking the long way on purpose.", "I counted the seagulls. There's one too many.", "I left the house for milk. That was Tuesday.", "Don't mind me, I'm late for something I forgot.",
		"I used to have a hobby. Then I got a driveway.", "Somebody waved at me earlier. I waved back. Neither of us knew.", "My neighbor owns a leaf blower. I own patience.", "I'm on a diet. I walk past the bakery twice.",
		"Do I know you? No? Good, that saves time.", "I came out to clear my head. It took four minutes.", "That bench is wet. Don't ask how I know.", "I have a very good reason for this hat. I'm just not wearing it.",
		"My doctor said to talk to more people. That's one.", "I've been thinking about soup all day.", "If anybody asks, I was at the harbor. I wasn't. But it sounds better."],
	"garage": [
		"You're the one with the garage. I thought it was abandoned. No offense.", "I hear hammering from your place. Is that repair or mood?", "My cat sleeps on your roof. I hope that's fine. It's not up to me.", "The last tenant fixed boats in there. Mostly by selling them.",
		"Does that shutter of yours ever sound healthy?", "You work late. I know because I also don't sleep.", "One day you should paint that building. Start with the rust, it's holding things up.", "I like the smell in front of your garage. Don't tell my dentist."],
	"rico": [
		"Rico said this was a one-owner car. I was the fourth.", "I bought a car from Rico once. I still wave at the tow truck.", "Rico's cars always shine. So do puddles.", "Rico smiled at me yesterday. I checked my wallet.",
		"Across the road they say \"lightly used\". So is a trampoline.", "Rico told me the smell would go. The smell told me something else.", "You and Rico on one street. I should sell popcorn.", "Rico offered me a warranty. It was a handshake. A quick one.",
		"I asked Rico about the mileage. Rico asked me about the weather.", "They polish the tires over at Rico's. I'd start with the engine."],
	"rain": [
		"Lovely weather, if you're a gasket.", "Rain finds every hole. Ask my car.", "I'm not wet. I'm rust-testing.", "They said light showers. I'd like a word with light.", "Good day to look for leaks. They come to you.", "My wipers do one side. I drive on that side."],
	"sun": [
		"Too nice a day to be honest about cars.", "Sun's out. Every scratch in town is out with it.", "In this light even my car looks paid for.", "Look at that sky. Not a single repair in it."],
	"morning": [
		"Morning. I haven't decided about it yet.", "It's early. My car agrees, it's still asleep.", "Coffee first. Opinions later."],
	"evening": [
		"Careful after dark. Every car looks better then.", "Never buy a car in the evening. I have two.", "One of my headlights works. I call it mood lighting.", "Long day? Mine had a lunch in it, so I can't complain."],
	"rust": [
		"That {car} has rust. I'd call it texture if you're selling.", "Is that {car} brown, or is that just the news coming through?", "Don't lean on the {car}. One of you will regret it.", "A bit of rust on that {car}. It's how you know it's real metal.",
		"I can see through that {car}. Not everywhere. Yet."],
	"dirt": [
		"Is there a {car} under that dirt?", "Somebody wrote \"wash me\" on a {car} once. The dirt was older than the word.", "You could plant tomatoes on that {car}.", "Wash that {car} and you'll find a color. Maybe two."],
	"clean": [
		"That {car} is so clean I don't trust it.", "Shiny {car}. What did it do?", "I can see my face in that {car}. Bad news for both of us."],
	"color": [
		"A {color} {car}. Somebody chose that. On purpose. Sober.", "My uncle had a {color} one of those. It was a different car, but still.", "{color} suits that {car}. It distracts from the rest."],
	"car": [
		"Is that a {car}? My aunt had one. We don't talk about my aunt.", "Ah, a {car}. They don't make them like that anymore. There was a meeting.", "I learned to drive in a {car}. The hedge remembers.", "That {car} has a nice face. I'd still ask it questions.",
		"I know a man who swears by the {car}. Mostly he swears."],
	"yours": [
		"What do you want for the {car}? No reason. I'm just nosy.", "So the {car} is yours? I won't say anything.", "You're selling the {car}? I'd buy it, but I've met cars.", "Put a bow on that {car}. People stop looking underneath."],
	"theirs": [
		"Thinking about that {car}? Look under it. Then look at the seller.", "They want how much for the {car}? With the car or without?", "Kick a tire on that {car}. It tells you nothing, but you look the part.", "I heard that {car} start this morning. It took most of the morning."],
	"word_good": [
		"I saw that {sold} you sold {buyer}. It went past without a sound. I nearly missed it.", "{buyer} gave me a lift in that {sold}. Everything worked. I had nothing to say.", "Somebody asked me where {buyer} got that {sold}. I pointed at you.",
		"{buyer} still has that {sold} of yours. And still smiles. I checked twice.", "That {sold} you sold {buyer} starts on the first try. It wakes nobody. It's eerie.", "{buyer} washed that {sold} on Sunday. You don't wash what you regret."],
	"word_trouble": [
		"I saw {buyer} under the hood of that {sold} you sold. There was pointing.", "That {sold} you sold {buyer} has a new noise. So has {buyer}.", "I walked past {buyer} and that {sold}. One of them was steaming.",
		"{buyer} asked me where you live. It was about the {sold}. I said \"who?\"", "{buyer} looked at that {sold} for an hour last night. Not the good kind of looking.", "I'd put some money aside. {buyer} has been saying \"{sold}\" through the teeth."],
	"word_paid": [
		"{buyer} says you gave money back for that {sold}. A car dealer! I had to sit down.", "You paid {buyer} back. That gets around. In the good way.", "So you made it right about the {sold}. My father would have sold you his car."],
	"word_early": [
		"{buyer} says you rang first about the {sold}. Who does that? Keep doing that.", "You rang {buyer} before {buyer} rang you. People talk about it at the bakery.", "I heard about you and that {sold}. Paid before anybody shouted. Strange town."],
	"word_refused": [
		"{buyer} told the whole bakery about that {sold}. There was a line.", "I wouldn't ask {buyer} for kind words. Or about the {sold}.", "\"Sold as seen\", you told {buyer}. People here see very well."],
	"word_court": [
		"You and {buyer} in court over a {sold}. I'd have paid to watch.", "The judge drives a {sold} too. Did nobody tell you?", "I read about you and {buyer}. Page four, under the tides."],
	"liked": [
		"People say you're honest. In your trade! They sounded worried.", "My sister bought from you and still talks to me. Well done.", "You're the dealer who tells people what's wrong. Bold.", "I've heard good things about you. Two. But good ones."],
	"disliked": [
		"I've heard about you. I'll keep my hands in my pockets.", "You're the car dealer? I'll stand over here, thanks.", "They have a word for you at the bakery. It isn't bread.", "I'd buy a car from you. In about nine years."],
	"rank": [
		"\"{rank}\", that's what they call you. I'd put it on the sign.", "So this is the {rank}. I expected somebody taller. Or shorter."],
	"poor": [
		"You look like somebody who counts coins twice. No shame in it.", "Business slow? You've got the walk for it.", "I'd lend you ten, but I'd want to see it again.", "Chin up. Everybody's broke until Friday."],
	"rich": [
		"You're doing well. Your shoes haven't heard yet.", "They say you've got money now. Is it heavy?", "All that money and you still walk? I respect that.", "Buy yourself something nice. Something that starts."],
	"sore": [
		"Keep your hands where I can see them.", "You again. My jaw remembers you.", "I'm only talking to you from over here.", "I told everybody about that punch. I won, in my version.", "Are we friends now, or is that still your fist?"],
	"up": [
		"Hey! I was using that face!", "Was that a punch or a sales pitch?", "I've had softer landings off a barstool.", "What was that for? I only looked at you!", "I just ironed this!", "That's going in my diary. In red.", "My own mother hits harder. Lovely woman.",
		"Next time, just say no thank you.", "Lovely. Now I know what the pavement thinks.", "I lay down on purpose. I was tired.", "You could have asked me to move!", "One star. Would not walk here again."],
	"talking": [
		"Whoa! We were having a conversation!", "Finish my sentence, not my nose!", "I had a better line coming. You don't get it now."],
	"business": [
		"Easy! Business first, boxing later.", "Is that how you say hello?", "Missed. Shall we go on being adults?", "No, no, no. We haggle with words here.", "I have sold cars to worse people. Not many.", "Put that away. It isn't worth anything as a trade-in.",
		"I saw that coming since breakfast.", "Do that again and the price stays exactly the same. I'm a professional."],
	"wall": ["Ow.", "Ow. That was a wall.", "Ow. It didn't even flinch.", "Ow. My good hand."],
}
## How often each kind comes up when it fits. What belongs to the moment comes up more often than what always fits.
const OFTEN := {"cars": 7.0, "odd": 4.0, "garage": 2.0, "rico": 2.5, "rain": 5.0, "sun": 1.2, "morning": 2.0, "evening": 2.5, "rust": 4.0, "dirt": 4.0, "clean": 3.0, "color": 1.5, "car": 3.0, "yours": 2.5, "theirs": 4.0, "liked": 2.5, "disliked": 3.0, "rank": 0.8, "poor": 2.5,
	"rich": 2.5, "sore": 40.0,
	"word_good": 4.0, "word_trouble": 9.0, "word_paid": 4.0, "word_early": 4.0, "word_refused": 5.0, "word_court": 5.0}
const REMEMBER := 25

var kind := ""               ## of the last line
var _decks := {}             ## kind: what has not been said yet, shuffled
var _last: Array[String] = []
var _r := RandomNumberGenerator.new()

func _init(seed_ := 0) -> void:
	if seed_:
		_r.seed = seed_
	else:
		_r.randomize()

## A line of one of these kinds, with the words of `c` put in. It is none of the last ones, as far as there is another.
func pick(kinds: Array, c := {}) -> String:
	var fresh := kinds.filter(func(k: String) -> bool: return LINES[k].any(func(l: String) -> bool: return not l in _last))
	if fresh:
		kinds = fresh
	var all := 0.0
	for k: String in kinds:
		all += OFTEN.get(k, 1.0)
	var x := _r.randf() * all
	kind = kinds[0]
	for k: String in kinds:
		kind = k
		x -= OFTEN.get(k, 1.0)
		if x <= 0.0:
			break
	return fill(_draw(kind), c)

func _draw(kind: String) -> String:
	for again in 2:
		var deck: Array = _decks.get(kind, [])
		for i in deck.size():
			if not deck[i] in _last:
				var line: String = deck.pop_at(i)
				return _said(line)
		deck = LINES[kind].duplicate()
		for i in range(deck.size() - 1, 0, -1):
			var k := _r.randi_range(0, i)
			var y: String = deck[i]
			deck[i] = deck[k]
			deck[k] = y
		_decks[kind] = deck
	# Everything of a small kind was said just now: the one that is longest ago.
	var oldest: String = LINES[kind][0]
	for l: String in LINES[kind]:
		if _last.find(l) < _last.find(oldest):
			oldest = l
	(_decks[kind] as Array).erase(oldest)
	return _said(oldest)

func _said(line: String) -> String:
	_last.erase(line)
	_last.append(line)
	if _last.size() > REMEMBER:
		_last.pop_front()
	return line

static func fill(line: String, c: Dictionary) -> String:
	line = line.format(c)
	for x: String in ["orange", "olive"]:
		line = line.replace("A " + x, "An " + x).replace(" a " + x, " an " + x)
	return line.left(1).to_upper() + line.substr(1)

## What fits: `c` is {car, color, rust, dirt, yours, rico, rain, hour, rep, cash, rank, sore, word, buyer, sold}, whatever of it is known.
static func fitting(c: Dictionary) -> Array:
	var out := ["cars", "odd", "garage"]
	if c.get("sore", false):
		out.append("sore")
	if c.get("rico", false):
		out.append("rico")
	if c.get("word", ""):
		out.append("word_" + c.word)
	if c.get("rain", 0.0) > 0.12:
		out.append("rain")
	elif c.get("sunny", false):
		out.append("sun")
	var hour: float = c.get("hour", 12.0)
	if hour < 9.5:
		out.append("morning")
	elif hour > 18.0:
		out.append("evening")
	if c.get("car", ""):
		out.append_array(["car", "yours" if c.get("yours", false) else "theirs"])
		if c.get("color", ""):
			out.append("color")
		if c.get("rust", 0.0) > 0.035:
			out.append("rust")
		if c.get("dirt", 0.0) > 0.4:
			out.append("dirt")
		elif c.get("dirt", 1.0) < 0.08 and c.get("rust", 0.0) < 0.02:
			out.append("clean")
	var rep: float = c.get("rep", 40.0)
	if rep >= 62.0:
		out.append("liked")
	elif rep <= 24.0:
		out.append("disliked")
	if c.get("rank", ""):
		out.append("rank")
	var cash: float = c.get("cash", 1000.0)
	if cash < 200.0:
		out.append("poor")
	elif cash > 12000.0:
		out.append("rich")
	return out

## One word for a color of paint, as somebody in the street would say it.
static func color_word(c: Color) -> String:
	if c.s < 0.16:
		return "white" if c.v > 0.82 else "gray" if c.v > 0.35 else "black"
	if c.v < 0.22:
		return "black"
	var h := c.h * 360.0
	if h < 14.0 or h > 342.0:
		return "red" if c.v > 0.62 else "dark red"
	if h < 42.0:
		return "beige" if c.s < 0.32 else "orange" if c.v > 0.7 else "brown"
	if h < 68.0:
		return "cream" if c.s < 0.3 else "yellow" if c.v > 0.7 else "olive"
	if h < 170.0:
		return "green" if c.v > 0.42 else "dark green"
	if h < 262.0:
		return "blue" if c.v > 0.42 else "dark blue"
	return "purple"
