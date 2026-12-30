class_name SimFaults
extends RefCounted
## What can be wrong with a car, how it shows, and what you can do to find out.
## Faults are never shown directly. They give off symptoms, and a symptom can have several causes.

## cost   part price at `parts` 1            hours  labour to fit it
## scare  how far beyond the repair bill it drags the price down
## signs  {symptom: chance}                  1 means always, so when it is missing the fault is ruled out
## ad     how a seller words it when they are half honest
## benign causes a symptom but is not worth money. The false alarm.
static var FAULTS: Dictionary = _finish_faults({
	"headGasket": {"name": "Blown head gasket", "part": "Head gasket set", "sys": "engine", "spot": "engine", "cost": 380, "hours": 5, "scare": 1.9, "odds": 7,
		"signs": {"whiteSmoke": 1, "mayoCap": 0.75, "lowCoolant": 0.8, "hotGauge": 0.6}, "ad": "Uses a little water."},
	"rings": {"name": "Worn piston rings", "part": "Ring and bearing kit", "sys": "engine", "spot": "engine", "cost": 780, "hours": 8, "scare": 1.7, "odds": 5,
		"signs": {"blueSmoke": 1, "downOnPower": 0.6}, "ad": "Uses a little oil. They all do that."},
	"valveSeals": {"name": "Hard valve stem seals", "part": "Valve seal set", "sys": "engine", "spot": "engine", "cost": 90, "hours": 3, "scare": 1.7, "odds": 7,
		"signs": {"blueSmoke": 1}, "ad": "Puff of smoke when cold. They all do that."},
	"burntValve": {"name": "Burnt exhaust valve", "part": "Valve and lapping kit", "sys": "engine", "spot": "engine", "cost": 340, "hours": 5, "scare": 1.7, "odds": 4,
		"signs": {"roughIdle": 1, "downOnPower": 0.8}, "ad": "Could do with a tune-up."},
	"bigEnd": {"name": "Knocking rod bearings", "part": "Bottom-end rebuild", "sys": "engine", "spot": "engine", "cost": 900, "hours": 9, "scare": 1.7, "odds": 3,
		"signs": {"knock": 1}, "ad": "Engine has some character."},
	"tappets": {"name": "Noisy lifters", "part": "Shims and gasket", "sys": "engine", "spot": "engine", "cost": 40, "hours": 2, "scare": 1.4, "odds": 6,
		"signs": {"tick": 1}, "ad": "A bit of lifter tick, very normal."},
	"rockerGasket": {"name": "Leaking valve cover gasket", "part": "Valve cover gasket", "sys": "engine", "spot": "engine", "cost": 22, "hours": 1, "scare": 1.6, "odds": 9,
		"signs": {"oilyBlock": 1, "oilPuddle": 0.6}, "ad": "Marks its territory."},
	"rearMain": {"name": "Leaking rear main seal", "part": "Rear main seal", "sys": "engine", "spot": "under", "cost": 190, "hours": 6, "scare": 1.6, "odds": 5,
		"signs": {"oilPuddle": 1, "oilyBlock": 0.3}, "ad": "Small drip, nothing serious."},
	"radiator": {"name": "Corroded radiator", "part": "Radiator", "sys": "cooling", "spot": "radiator", "cost": 130, "hours": 2, "scare": 1.5, "odds": 7,
		"signs": {"lowCoolant": 1, "greenPuddle": 0.8, "hotGauge": 0.7}, "ad": "Best to top it up before long trips."},
	"waterPump": {"name": "Failing water pump", "part": "Water pump", "sys": "cooling", "spot": "belt", "cost": 110, "hours": 2.5, "scare": 1.5, "odds": 5,
		"signs": {"squeal": 0.7, "greenPuddle": 0.8, "hotGauge": 0.8}, "ad": "Needs a small job on the cooling."},
	"thermostat": {"name": "Stuck thermostat", "part": "Thermostat", "sys": "cooling", "spot": "radiator", "cost": 24, "hours": 1, "scare": 2, "odds": 6,
		"signs": {"hotGauge": 1}, "ad": "Gauge reads high but it is only the gauge."},
	"belt": {"name": "Glazed fan belt", "part": "Fan belt", "sys": "engine", "spot": "belt", "cost": 18, "hours": 0.5, "scare": 1.8, "odds": 8,
		"signs": {"squeal": 1, "batteryLight": 0.3}, "ad": "Squeaks when damp."},
	"plugs": {"name": "Fouled plugs and leads", "part": "Plugs and leads", "sys": "ignition", "spot": "engine", "cost": 36, "hours": 1, "scare": 1.8, "odds": 9,
		"signs": {"roughIdle": 1, "downOnPower": 0.4}, "ad": "Could do with a service."},
	"vacuumLeak": {"name": "Split vacuum hose", "part": "Vacuum hose", "sys": "fuel", "spot": "intake", "cost": 12, "hours": 1, "scare": 2, "odds": 6,
		"signs": {"roughIdle": 1}, "ad": "Idles a bit high, or low, depending."},
	"fuelling": {"name": "Worn carb or injectors", "part": "Fuel system rebuild", "sys": "fuel", "spot": "intake", "cost": 240, "hours": 3, "scare": 1.5, "odds": 5,
		"signs": {"blackSmoke": 1, "downOnPower": 0.5}, "ad": "Enjoys a drink."},
	"airFilter": {"name": "Blocked air filter", "part": "Air filter", "sys": "fuel", "spot": "intake", "cost": 14, "hours": 0.5, "scare": 1.6, "odds": 7,
		"signs": {"blackSmoke": 1}, "ad": "Due a service."},
	"battery": {"name": "Tired battery", "part": "Battery", "sys": "electric", "spot": "battery", "cost": 75, "hours": 0.5, "scare": 1.3, "odds": 9,
		"signs": {"slowCrank": 1}, "ad": "Has been standing a while."},
	"starter": {"name": "Dying starter motor", "part": "Starter motor", "sys": "electric", "spot": "engine", "cost": 130, "hours": 2, "scare": 1.4, "odds": 5,
		"signs": {"slowCrank": 1}, "ad": "Starts second or third time, every time."},
	"alternator": {"name": "Dead alternator", "part": "Alternator", "sys": "electric", "spot": "belt", "cost": 160, "hours": 2, "scare": 1.4, "odds": 5,
		"signs": {"batteryLight": 1, "slowCrank": 0.5}, "ad": "Battery light is a bulb fault."},
	"fuse": {"name": "Blown fuse", "part": "Box of fuses", "sys": "electric", "spot": "dash", "cost": 4, "hours": 0.5, "scare": 2.5, "odds": 6,
		"signs": {"deadElectrics": 1}, "ad": "Windows work when they feel like it."},
	"loom": {"name": "Chafed wiring harness", "part": "Wiring harness", "sys": "electric", "spot": "dash", "cost": 390, "hours": 6, "scare": 1.7, "odds": 4,
		"signs": {"deadElectrics": 1, "batteryLight": 0.3}, "ad": "Some electrics need looking at."},
	"clutch": {"name": "Slipping clutch", "part": "Clutch kit", "sys": "drivetrain", "spot": "under", "cost": 260, "hours": 5, "scare": 1.6, "odds": 7,
		"signs": {"clutchSlip": 1}, "ad": "High biting point."},
	"synchro": {"name": "Worn synchromesh", "part": "Transmission rebuild", "sys": "drivetrain", "spot": "under", "cost": 480, "hours": 7, "scare": 1.6, "odds": 5,
		"signs": {"crunch": 1}, "ad": "You get used to second gear."},
	"clutchCable": {"name": "Stretched clutch cable", "part": "Clutch cable", "sys": "drivetrain", "spot": "under", "cost": 28, "hours": 1, "scare": 1.8, "odds": 6,
		"signs": {"crunch": 1}, "ad": "Shifter needs a firm hand."},
	"discs": {"name": "Warped brake rotors", "part": "Rotors and pads", "sys": "brakes", "spot": "wheelFL", "cost": 120, "hours": 2, "scare": 1.5, "odds": 8,
		"signs": {"judder": 1, "scoredDisc": 0.7}, "ad": "Brakes work, they just let you know."},
	"caliper": {"name": "Seized brake caliper", "part": "Brake caliper", "sys": "brakes", "spot": "wheelFR", "cost": 110, "hours": 1.5, "scare": 1.6, "odds": 6,
		"signs": {"brakePull": 1, "scoredDisc": 0.5}, "ad": "Pulls up nicely. Mostly left."},
	"bearing": {"name": "Worn wheel bearing", "part": "Wheel bearing", "sys": "chassis", "spot": "wheelRL", "cost": 70, "hours": 2, "scare": 1.5, "odds": 6,
		"signs": {"hum": 1}, "ad": "Bit of road noise."},
	"tires": {"name": "Bald tires", "part": "Set of tires", "sys": "chassis", "spot": "wheelRR", "cost": 220, "hours": 1, "scare": 1.2, "odds": 8,
		"signs": {"baldTires": 1, "hum": 0.4}, "ad": "Tires have a few months in them."},
	"alignment": {"name": "Wheels out of line", "part": "Four-wheel alignment", "sys": "chassis", "spot": "wheelFR", "cost": 60, "hours": 1, "scare": 1.6, "odds": 7,
		"signs": {"drifts": 1, "unevenTire": 0.9}, "ad": "Tracks slightly left, good for errands."},
	"shocks": {"name": "Blown shock absorbers", "part": "Set of shocks", "sys": "chassis", "spot": "wheelRL", "cost": 180, "hours": 3, "scare": 1.4, "odds": 7,
		"signs": {"bouncy": 1, "unevenTire": 0.4}, "ad": "Very comfortable ride."},
	"bushes": {"name": "Worn suspension bushings", "part": "Bushing kit", "sys": "chassis", "spot": "wheelFL", "cost": 75, "hours": 3, "scare": 1.5, "odds": 7,
		"signs": {"clonk": 1}, "ad": "A rattle I never found."},
	"exhaust": {"name": "Rusted-through exhaust", "part": "Exhaust system", "sys": "exhaust", "spot": "exhaust", "cost": 140, "hours": 1.5, "scare": 1.4, "odds": 8,
		"signs": {"blowing": 1, "clonk": 0.3}, "ad": "Sports exhaust, unintentionally."},
	"manifold": {"name": "Cracked manifold", "part": "Exhaust manifold", "sys": "exhaust", "spot": "engine", "cost": 170, "hours": 4, "scare": 1.5, "odds": 4,
		"signs": {"blowing": 0.7, "tick": 1}, "ad": "Sounds sporty."},
	"screenSeal": {"name": "Leaking windshield seal", "part": "Windshield seal", "sys": "cabin", "spot": "dash", "cost": 38, "hours": 1.5, "scare": 1.6, "odds": 6,
		"signs": {"dampCarpet": 1}, "ad": "Smells a little lived in."},
	"heaterCore": {"name": "Split heater core", "part": "Heater core", "sys": "cabin", "spot": "dash", "cost": 190, "hours": 5, "scare": 1.5, "odds": 4,
		"signs": {"dampCarpet": 1, "lowCoolant": 0.4}, "ad": "Heater bypassed for summer."},
	"seats": {"name": "Torn seats", "part": "Retrimmed seats", "sys": "cabin", "spot": "cabin", "cost": 150, "hours": 1.5, "scare": 1.3, "odds": 7,
		"signs": {"tornSeats": 1}, "ad": "Interior honest for the year."},
	"frameRot": {"name": "Rotten chassis rail", "part": "Plate, weld and seal", "sys": "structure", "spot": "under", "cost": 380, "hours": 7, "scare": 1.9, "odds": 6,
		"signs": {"rottenRail": 1}, "ad": "Will need welding at some point, as will we all."},
	"bentFrame": {"name": "Bent frame from a crash", "part": "Jig and pull", "sys": "structure", "spot": "under", "cost": 980, "hours": 9, "scare": 1.9, "odds": 4,
		"signs": {"panelGap": 1, "paintMismatch": 0.85, "drifts": 0.7, "unevenTire": 0.5}, "ad": "Small bump, professionally sorted."},
	"clocked": {"name": "Wound-back odometer", "part": null, "sys": "history", "spot": "dash", "cost": 0, "hours": 0, "scare": 1, "odds": 5, "fixable": false,
		"signs": {"wornPedals": 1}, "ad": "Low mileage for the year!"},

	# Benign causes
	"condensation": {"name": "Cold-morning condensation", "sys": "none", "spot": "exhaust", "benign": true, "odds": 9, "signs": {"whiteSmoke": 1}},
	"shortTrips": {"name": "Short trips, never warmed up", "sys": "none", "spot": "engine", "benign": true, "odds": 5, "signs": {"mayoCap": 1}},
	"heatShield": {"name": "Loose heat shield", "part": "Hose clamp", "sys": "exhaust", "spot": "exhaust", "cost": 3, "hours": 0.5, "scare": 1, "benign": true, "odds": 7,
		"signs": {"knock": 1}},
	"respray": {"name": "Honest panel respray", "sys": "none", "spot": "body", "benign": true, "odds": 6, "signs": {"paintMismatch": 1}},
	"hardLife": {"name": "Previous owner wore boots", "sys": "none", "spot": "dash", "benign": true, "odds": 4, "signs": {"wornPedals": 1}},
	"sloppyFit": {"name": "Badly hung panel", "part": "Shims and patience", "sys": "none", "spot": "body", "cost": 2, "hours": 1, "scare": 1, "benign": true, "odds": 5,
		"signs": {"panelGap": 1}},
})

## What you notice, where, and which check shows it. `causes` is filled in from the faults.
static var SYMPTOMS: Dictionary = _finish_symptoms({
	"whiteSmoke": {"name": "White smoke at the exhaust", "short": "White smoke", "check": "start", "spot": "exhaust"},
	"blueSmoke": {"name": "Blue smoke when revved", "short": "Blue smoke", "check": "start", "spot": "exhaust"},
	"blackSmoke": {"name": "Black, sooty smoke", "short": "Black smoke", "check": "start", "spot": "exhaust"},
	"knock": {"name": "Metallic knocking from low down", "short": "Knocking", "check": "start", "spot": "engine"},
	"tick": {"name": "Fast ticking that follows the revs", "short": "Ticking", "check": "start", "spot": "engine"},
	"squeal": {"name": "Squeal from the belt end", "short": "Belt squeal", "check": "start", "spot": "belt"},
	"roughIdle": {"name": "Lumpy, uneven idle", "short": "Rough idle", "check": "start", "spot": "engine"},
	"slowCrank": {"name": "Slow, tired cranking", "short": "Slow start", "check": "start", "spot": "battery"},
	"batteryLight": {"name": "Battery light stays on", "short": "Battery light", "check": "start", "spot": "dash"},
	"blowing": {"name": "Exhaust blowing loudly", "short": "Loud exhaust", "check": "start", "spot": "exhaust"},
	"mayoCap": {"name": "Creamy sludge under the oil cap", "short": "Creamy oil cap", "check": "hood", "spot": "engine"},
	"lowCoolant": {"name": "Coolant tank nearly empty", "short": "Low coolant", "check": "hood", "spot": "radiator"},
	"oilyBlock": {"name": "Engine block wet with oil", "short": "Oily block", "check": "hood", "spot": "engine"},
	"greenPuddle": {"name": "Green puddle under the nose", "short": "Green puddle", "check": "under", "spot": "radiator"},
	"oilPuddle": {"name": "Fresh oil on the ground", "short": "Oil puddle", "check": "under", "spot": "under"},
	"rottenRail": {"name": "Screwdriver goes through the chassis rail", "short": "Soft chassis rail", "check": "under", "spot": "under"},
	"unevenTire": {"name": "Tires worn on one edge only", "short": "Uneven tire wear", "check": "wheels", "spot": "wheelFR"},
	"baldTires": {"name": "No tread left", "short": "Bald tires", "check": "wheels", "spot": "wheelRR"},
	"scoredDisc": {"name": "Deep grooves in the brake rotor", "short": "Scored rotor", "check": "wheels", "spot": "wheelFL"},
	"panelGap": {"name": "Panel gaps do not line up", "short": "Crooked gaps", "check": "panels", "spot": "body"},
	"paintMismatch": {"name": "One panel is a different shade", "short": "Mismatched paint", "check": "panels", "spot": "body"},
	"dampCarpet": {"name": "Carpet is soaking wet", "short": "Wet carpet", "check": "cabin", "spot": "dash"},
	"wornPedals": {"name": "Pedals worn smooth, odometer says low", "short": "Worn pedals", "check": "cabin", "spot": "dash"},
	"tornSeats": {"name": "Seats split at the seams", "short": "Torn seats", "check": "cabin", "spot": "cabin"},
	"deadElectrics": {"name": "Windows and radio are dead", "short": "Dead electrics", "check": "cabin", "spot": "dash"},
	"downOnPower": {"name": "Struggles to pull", "short": "Down on power", "check": "floorIt", "spot": "engine"},
	"clutchSlip": {"name": "Revs climb, speed does not", "short": "Clutch slip", "check": "floorIt", "spot": "under"},
	"crunch": {"name": "Crunch going into second", "short": "Gear crunch", "check": "gears", "spot": "under"},
	"judder": {"name": "Wheel shakes under braking", "short": "Brake judder", "check": "brakeHard", "spot": "wheelFL"},
	"brakePull": {"name": "Lunges to one side under braking", "short": "Pulls when braking", "check": "brakeHard", "spot": "wheelFR"},
	"drifts": {"name": "Wanders off line with hands off", "short": "Drifts to one side", "check": "handsOff", "spot": "wheelFR"},
	"hum": {"name": "Droning hum that rises with speed", "short": "Wheel hum", "check": "handsOff", "spot": "wheelRL"},
	"bouncy": {"name": "Keeps bouncing after a bump", "short": "Bouncy ride", "check": "potholes", "spot": "wheelRL"},
	"clonk": {"name": "Clonk over every bump", "short": "Suspension clonk", "check": "potholes", "spot": "wheelFL"},
	"hotGauge": {"name": "Temperature gauge climbs into red", "short": "Runs hot", "check": "floorIt", "spot": "radiator"},
})

## Things you can do to a car to learn about it. `min` is minutes of the seller's patience.
## Tools prove or clear certain faults outright, which looking cannot do. `shows` is filled in from the symptoms.
static var CHECKS: Dictionary = _finish_checks({
	"panels": {"name": "Walk round it", "min": 2, "where": "body", "hint": "Panel gaps, paint shades"},
	"hood": {"name": "Open the hood", "min": 3, "where": "engine", "hint": "Oil cap, coolant, leaks"},
	"wheels": {"name": "Check the wheels", "min": 3, "where": "wheel", "hint": "Tires and brake rotors"},
	"cabin": {"name": "Sit inside", "min": 3, "where": "cabin", "hint": "Carpets, pedals, switches"},
	"start": {"name": "Start it up", "min": 4, "where": "cabin", "hint": "Listen, and watch the exhaust"},
	"under": {"name": "Crawl underneath", "min": 5, "where": "under", "hint": "Puddles and the chassis"},
	"floorIt": {"name": "Floor it", "min": 4, "drive": true, "hint": "Power, clutch, temperature"},
	"gears": {"name": "Run through the gears", "min": 3, "drive": true, "hint": "Transmission"},
	"brakeHard": {"name": "Brake hard", "min": 3, "drive": true, "hint": "Rotors and calipers"},
	"handsOff": {"name": "Hands off the wheel", "min": 3, "drive": true, "hint": "Alignment, bearings"},
	"potholes": {"name": "Hit the potholes", "min": 3, "drive": true, "hint": "Shocks, bushings"},
	"compression": {"name": "Compression test", "min": 8, "tool": "compression", "where": "engine", "hint": "Settles most smoke arguments",
		"settles": ["headGasket", "rings", "burntValve", "valveSeals", "condensation"]},
	"stethoscope": {"name": "Listen with the stethoscope", "min": 5, "tool": "stethoscope", "where": "engine", "hint": "Finds which bit is making the noise",
		"settles": ["bigEnd", "tappets", "heatShield", "manifold", "belt", "waterPump", "bearing"]},
	"multimeter": {"name": "Probe the electrics", "min": 4, "tool": "multimeter", "where": "battery", "hint": "Battery, alternator, starter, wiring",
		"settles": ["battery", "alternator", "starter", "fuse", "loom"]},
	"ramps": {"name": "Get it up on ramps", "min": 7, "tool": "ramps", "where": "under", "hint": "See the whole underside properly",
		"settles": ["bentFrame", "sloppyFit", "rearMain", "rockerGasket", "radiator", "exhaust", "bushes", "clutchCable", "synchro", "respray", "shocks", "alignment"]},
	"scanner": {"name": "Plug in the analyser", "min": 4, "tool": "scanner", "where": "dash", "hint": "Fuel, ignition and temperature faults",
		"settles": ["plugs", "vacuumLeak", "fuelling", "airFilter", "thermostat", "heaterCore", "screenSeal", "clocked", "hardLife", "shortTrips"]},
})

const TOOLS := {
	"magnet": {"id": "magnet", "name": "Fridge magnet", "cost": 0, "note": "Sticks to steel. Does not stick to filler. Drag it over the paint."},
	"multimeter": {"id": "multimeter", "name": "Multimeter", "cost": 60, "note": "Tells a dead battery from a dead alternator, starter or harness."},
	"stethoscope": {"id": "stethoscope", "name": "Mechanic's stethoscope", "cost": 95, "note": "Pins a noise to one part. Knock, tick, squeal or hum."},
	"compression": {"id": "compression", "name": "Compression tester", "cost": 140, "note": "Settles what the smoke means. The most profitable thing you will buy."},
	"ramps": {"id": "ramps", "name": "Portable ramps", "cost": 220, "note": "See the frame, the transmission and every leak from below."},
	"scanner": {"id": "scanner", "name": "Engine analyser", "cost": 380, "note": "Fuel, spark and temperature faults, plus the true mileage."},
	"airTools": {"id": "airTools", "name": "Air tools", "cost": 850, "shop": true, "note": "Every repair takes a third less time."},
	"sander": {"id": "sander", "name": "Belt sander", "cost": 600, "shop": true, "note": "Grinds twice the area in the same hour."},
	"booth": {"id": "booth", "name": "Spray booth", "cost": 2400, "shop": true, "note": "Paint and primer in half the time, and a finish worth more."},
}

## Worth money, and not, in table order. The order matters: weighted picks walk down these.
static var REAL: Array = FAULTS.values().filter(func(f: Dictionary) -> bool: return not f.benign)
static var ALARMS: Array = FAULTS.values().filter(func(f: Dictionary) -> bool: return f.benign)

static func _finish_faults(all: Dictionary) -> Dictionary:
	for id: String in all:
		var f: Dictionary = all[id]
		f.id = id
		f.fixable = f.get("fixable", f.get("part") != null)
		f.benign = f.get("benign", false)
		for k: String in ["cost", "hours", "scare"]:
			f[k] = f.get(k, 0)
	return all

static func _finish_symptoms(all: Dictionary) -> Dictionary:
	for id: String in all:
		all[id].id = id
		all[id].causes = FAULTS.keys().filter(func(f: String) -> bool: return FAULTS[f].signs.has(id))
	return all

static func _finish_checks(all: Dictionary) -> Dictionary:
	for id: String in all:
		all[id].id = id
		all[id].shows = SYMPTOMS.keys().filter(func(s: String) -> bool: return SYMPTOMS[s].check == id)
	return all
