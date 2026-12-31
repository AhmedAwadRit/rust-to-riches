class_name Weather
extends Node3D
## What the weather is, and everything that has to know.
##
## The plan of a day comes from the career's seed and the day's number alone, so a save needs no field for it and the same day always has
## the same weather:  Weather.at(g.seed, g.day, 11.5) -> {sky, cloud, dark, rain, wet}
## Of every eight days five are clear, two are overcast and one has rain. In the first week it rains on day 4 or 5, so everybody sees it early.
##
## The node in main.gd passes it on: light and sky to the garage (which lights the town too), wet ground to the town.

signal changed          ## the clock moved, or somebody set other weather

enum { CLEAR, OVERCAST, RAIN }

const RAINS := true     ## false: days with rain are only overcast, and nothing of the rain is ever drawn. The one switch for all of it
const BAG := [CLEAR, CLEAR, CLEAR, CLEAR, CLEAR, OVERCAST, OVERCAST, RAIN]
const APRON := preload("res://assets/town/materials/town_ground.tres")
const SOAKS := 0.4      ## hours of rain until the ground is as wet as it gets
const DRIES := 3.0      ## hours until it is dry again
const FINE := {"sky": CLEAR, "cloud": 0.0, "dark": 0.0, "rain": 0.0, "wet": 0.0}

# ---------- the plan ----------

## The days come out of a bag of eight. That keeps the shares, and nobody waits three weeks for rain.
static func sky_of(seed_: int, day: int) -> int:
	var i := maxi(day, 1) - 1
	var r := _dice(seed_, i / 8, 0x5bd1e995)
	if i >= 8:
		return r.shuffle(BAG)[i % 8]
	var first := [CLEAR, CLEAR, CLEAR] # nobody's first days are gray
	var rest: Array = r.shuffle([CLEAR, CLEAR, OVERCAST, OVERCAST])
	rest.insert(r.whole(0, 1), RAIN)
	return (first + rest)[i]

## from, to: the hours it rains, 0 and 0 if it does not. much: how hard, 0 to 1.
static func plan(seed_: int, day: int) -> Dictionary:
	var sky := sky_of(seed_, day)
	if sky == RAIN and not RAINS:
		sky = OVERCAST
	var r := _dice(seed_, day, 0x1b873593)
	var out := {"sky": sky, "from": 0.0, "to": 0.0, "much": 0.0, "thick": r.between(0.9, 1.0), "shower": r.between(0.0, TAU)}
	if sky == RAIN:
		# A morning or an afternoon of it. One in three starts late and is still falling when the lamps come on. The first one everybody sees.
		var late := r.chance(0.34) and day > 8
		out.from = r.between(14.5, 16.0) if late else r.between(8.8, 11.5) if day > 8 else r.between(9.0, 9.6)
		out.to = out.from + r.between(3.5, 5.5)
		out.much = r.between(0.65, 1.0)
	return out

## The weather at an hour. cloud: how much of the sky is shut. dark: how much light the clouds swallow. rain: how hard it falls. wet: the ground.
static func at(seed_: int, day: int, hour: float) -> Dictionary:
	var p := plan(seed_, day)
	match p.sky:
		CLEAR:
			return FINE.duplicate()
		OVERCAST:
			return {"sky": OVERCAST, "cloud": p.thick, "dark": 0.12, "rain": 0.0, "wet": 0.0}
	var on := smoothstep(p.from, p.from + 0.25, hour) * (1.0 - smoothstep(p.to - 0.35, p.to, hour))
	var swell := 0.80 + 0.20 * sin(hour * 3.1 + p.shower)
	# It draws in from early on, and breaks up in the two hours after the last drop.
	var cloud := lerpf(0.55, 1.0, smoothstep(p.from - 1.6, p.from - 0.4, hour)) * lerpf(1.0, 0.3, smoothstep(p.to + 0.1, p.to + 1.6, hour))
	var dark := lerpf(0.0, 0.85, smoothstep(p.from - 1.0, p.from + 0.1, hour)) * (1.0 - smoothstep(p.to - 0.3, p.to + 1.0, hour))
	var wet := clampf((hour - p.from) / SOAKS, 0.0, 1.0) if hour <= p.to else clampf(1.0 - (hour - p.to) / DRIES, 0.0, 1.0)
	return {"sky": RAIN, "cloud": cloud, "dark": dark, "rain": on * p.much * swell, "wet": wet}

static func _dice(seed_: int, n: int, salt: int) -> SimRng:
	var r := SimRng.make(seed_ ^ (n * 0x9e3779b1) ^ salt)
	r.next()
	return r

# ---------- what it does to the light ----------

## How much of the sun's own light gets through. Broken cloud lets nearly all of it pass, a shut sky nothing, and there are no soft halves in
## between: a faint sun with a sharp shadow is what no overcast day has.
static func sun_through(cloud: float) -> float:
	return 1.0 - smoothstep(0.38, 0.80, cloud)

## The color of a sky under cloud, for the same hour in clear air. Gray with a little blue by day; at night the clouds hold the light of the town.
static func gray(sky: Color, cloud: float, day: float) -> Color:
	var l := sky.r * 0.21 + sky.g * 0.72 + sky.b * 0.07
	var lid := Color(0.985, 1.0, 1.02) * l if day > 0.2 else (Color(0.985, 1.0, 1.02) * l).lerp(Color(1.16, 0.97, 0.76) * l, 1.0 - day * 5.0)
	return Color(sky.lerp(lid, minf(cloud * 1.1, 1.0)), 1.0)

## How bright the sky is under it, against clear air. White cloud is not darker than blue sky, only rain clouds are. At night they are brighter
## than a clear sky, because they throw the street lamps' light back.
static func dim(cloud: float, dark: float, day := 1.0) -> float:
	return lerpf(1.0, lerpf(1.9, lerpf(1.04, 0.64, dark), smoothstep(0.08, 0.25, day)), minf(cloud * 1.1, 1.0))

## town.sun_at() under cloud.
static func veil(s: Dictionary, cloud: float, dark: float) -> Dictionary:
	if cloud <= 0.0:
		return s
	var o := s.duplicate()
	o.strength = s.strength * sun_through(cloud)
	o.sky = gray(s.sky, cloud, s.day)
	o.day = s.day * dim(cloud, dark, s.day)
	o.night = smoothstep(0.50, 0.06, minf(o.day, s.day))
	return o

# ---------- telling everybody ----------

var main: Node                 ## has garage, town, and Game's career when one is open
var held := {}                 ## for pictures and tests: this weather, whatever the plan says. Weather.at's keys, only those you want
var now := FINE.duplicate()    ## what it is by the clock
var rain := 0.0                ## how hard it rains, eased over seconds
var wet := 0.0                 ## the ground, eased as well
var falling: Rain              ## what you see of it
var glass: WetGlass            ## and what it does to the windows you sit behind
var _day := 0
var _hour := 0.0
var _look := 0.0
var _drying := false           ## some car still has drops on it

func _init() -> void:
	name = "weather"

func _ready() -> void:
	if Sfx.has_method("weather"):
		Sfx.call("weather", self) # it listens to `rain` and `wet` from here on
	if DisplayServer.get_name() != "headless":
		falling = Rain.new()
		falling.weather = self
		add_child(falling)
		glass = WetGlass.new()
		glass.weather = self
		add_child(glass)
		var up := Umbrellas.new()
		up.weather = self
		add_child(up)

## The clock says so. Call it before garage and town get the hour: they light themselves by what is set here.
func tell(hour: float) -> void:
	var g: Dictionary = Game.g if Game.active() else {}
	_set_to(at(int(g.get("seed", 0)), int(g.day), hour) if g else FINE, g.get("day", 0) != _day)
	# The clock jumps over an hour of work, or a night: the drops on the cars live through that time as well.
	var hours := hour - _hour if g.get("day", 0) == _day else 24.0
	_day = g.get("day", 0)
	_hour = hour
	if falling and hours > 0.05:
		_cars(hours * 1200.0)

## Behind the loading picture everything rain needs is drawn once, or the first drop would stop the game: it rains on this car while it stands
## before the camera. null: that is over.
func rehearse(car: Car) -> void:
	if falling == null or not RAINS:
		return
	held = {"rain": 0.5, "wet": 1.0} if car else {}
	falling.rehearsing = car != null
	glass.rehearse(car)
	if car == null:
		_set_to(FINE, true)

## The title has no weather.
func clear() -> void:
	_day = 0
	_set_to(FINE, true)

func _set_to(w: Dictionary, at_once: bool) -> void:
	now = FINE.merged(w, true).merged(held, true)
	if at_once:
		rain = now.rain
		wet = now.wet
	for n: Node in [main.garage, main.town]:
		if n:
			n.set("lid", Vector2(now.cloud, now.dark))
	_soak()
	_look = 0.0
	main.set("_outdoors", -1.0) # the haze is worked out again
	changed.emit()

func _soak() -> void:
	if main.town:
		main.town.set("wet", wet)
		main.town.set("rain", rain)

## The car you are driving or sitting in.
func _seat() -> Car:
	var d: Driver = (main.trip as Viewing).driver if main.trip else (main.shop as Viewing).driver if main.shop else null
	return d.car if d and d.active else null

func _process(dt: float) -> void:
	if rain != now.rain or wet != now.wet:
		rain = move_toward(rain, now.rain, dt * 0.4)
		wet = move_toward(wet, now.wet, dt * 0.25)
		_soak()
	_look -= dt
	if _look <= 0.0 and falling and (falling.visible or glass.car or _drying):
		_look = 0.25
		var c := _seat()
		if c != falling.car:
			falling.sit_in(c)
			glass.sit_in(c)
		_cars(0.25)
		if main.garage:
			falling.light((main.garage.get("_sky_color") as Color) * float(main.garage.get("_day")), main.town.get("night") if main.town else 0.0)

## Drops on the paint and the windows of every car that stands out in it. Under a roof they dry in two minutes.
func _cars(dt: float) -> void:
	_drying = false
	for c: Car in get_tree().get_nodes_in_group("cars"):
		var was: float = c.get_meta("rain", 0.0)
		var out := rain > 0.0 and falling.under_the_sky(c.global_position, c.size.y)
		var v := move_toward(was, minf(0.35 + rain * 0.6, 0.9), dt / 12.0) if out else move_toward(was, 0.0, dt / 120.0)
		_drying = _drying or v > 0.0
		if absf(v - float(c.get_meta("rain_shown", 0.0))) > 0.02 or v == 0.0 and was > 0.0:
			c.set_meta("rain_shown", v)
			if c.surface:
				c.surface.set_rain(v)
			for g: Node in c.model.find_children("glass_*", "MeshInstance3D", true, false):
				CarMaterials.tell(g, {"rain": v})
		c.set_meta("rain", v)

## The haze and the light out of the sky, on top of what main._air() has set for clear air. k: 0 in the garage, 1 outside.
func air(e: Environment, k: float) -> void:
	if e.has_meta("ssao"):
		e.ssao_intensity = e.get_meta("ssao")
	var shut: float = 1.0 - sun_through(now.cloud)
	var day: float = main.garage.get("_day") if main.garage else 1.0
	# What the garage's light grid keeps from the ground before the gates. Measured on pictures: with it the ground is as bright on both sides of
	# the grid's edge, under white cloud and in rain.
	APRON.set_shader_parameter("out_light", Vector3(0.97, 1.0, 1.04) * day * shut * lerpf(0.35, 0.64, k) * (0.39 + 0.46 * now.dark))
	if now.cloud <= 0.0:
		return
	# Clouds over the town at night glow from its lamps, and so does the haze below them.
	var dusk: float = shut * float(main.town.get("night") if main.town else 0.0)
	e.fog_light_color = e.fog_light_color.lerp(Color(1.0, 0.76, 0.56), dusk)
	e.fog_light_energy = maxf(e.fog_light_energy, 0.017 * dusk)
	if k < 1.0 and now.rain > 0.0:      # rain hangs before the open gate too, when you look out from inside
		e.fog_enabled = true
		e.fog_density = lerpf(0.0006, e.fog_density, k)
	if k <= 0.0:
		e.fog_density *= 1.0 + 3.2 * now.rain
		return
	e.fog_density *= 1.0 + 1.2 * shut + 3.2 * now.rain
	e.fog_height_density *= 1.0 + 1.5 * now.rain
	e.fog_aerial_perspective = lerpf(e.fog_aerial_perspective, 0.25, shut)
	e.fog_sun_scatter *= 1.0 - shut
	# No sun on the ground means nothing warm comes back from it, and light comes from all of the sky alike: more of it as one gray color, less of it
	# by direction.
	var flat := shut * smoothstep(0.08, 0.4, day)
	e.ambient_light_color = e.ambient_light_color.lerp((Color(0.97, 1.0, 1.04) * day * lerpf(1.45, 1.15, now.dark)).linear_to_srgb(), flat)
	e.ambient_light_sky_contribution = lerpf(e.ambient_light_sky_contribution, 0.5, flat)
	e.ambient_light_energy = lerpf(e.ambient_light_energy, 1.0, flat)
	# In the sun the shade between things is drawn on a tenth of the light. Under cloud there is only light out of the sky, and grass went black.
	if not e.has_meta("ssao"):
		e.set_meta("ssao", e.ssao_intensity)
	e.ssao_intensity = lerpf(e.get_meta("ssao"), 1.0, shut * k)
