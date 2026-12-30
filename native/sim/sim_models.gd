class_name SimModels
extends RefCounted
## The cars. `clean` is what a tidy, sorted, average-mileage one sells for. `parts` scales part prices.
## `weak` faults turn up far more often than usual, `solid` ones hardly ever.

const MODELS := {
	"pico": {"id": "pico", "make": "Fazzari", "name": "Pico", "kind": "City hatch", "years": [1986, 1996], "clean": 3100, "parts": 0.65, "engine": "i4", "tier": 0,
		"rustProne": 1.25, "tags": ["small", "cheap"], "note": "Forty-five horsepower and a parking space anywhere. Rusts if you say \"rain\" near it.",
		"weak": ["frameRot", "clutchCable", "waterPump"], "solid": ["rings", "bigEnd", "loom"], "colors": ["#c8443a", "#e9e4d6", "#3f7fae", "#e0b13a", "#5b8f6a"]},
	"loaf": {"id": "loaf", "make": "Kasai", "name": "Loaf", "kind": "Micro van", "years": [1988, 1999], "clean": 4300, "parts": 0.7, "engine": "i4", "tier": 0,
		"rustProne": 1, "tags": ["small", "work"], "note": "A bread box with a clutch. Tradespeople fight over straight ones.",
		"weak": ["clutch", "alternator", "exhaust"], "solid": ["headGasket", "bentFrame"], "colors": ["#eceae2", "#8fb7c4", "#d9d2a8", "#4b6f7f"]},
	"wagon": {"id": "wagon", "make": "Vollmer", "name": "240 Wagon", "kind": "Wagon", "years": [1983, 1993], "clean": 5600, "parts": 0.85, "engine": "i4", "tier": 1,
		"rustProne": 0.75, "tags": ["family", "work"], "note": "Built like a filing cabinet. Will do 300,000 miles if someone changed the oil.",
		"weak": ["loom", "heaterCore", "bushes"], "solid": ["rings", "bigEnd", "headGasket"], "colors": ["#7c2f34", "#2f4a63", "#d8d3c4", "#53604a", "#a99a78"]},
	"hauler": {"id": "hauler", "make": "Stallard", "name": "Hauler", "kind": "Pickup", "years": [1982, 1997], "clean": 7200, "parts": 0.9, "engine": "v8", "tier": 1,
		"rustProne": 1.1, "tags": ["work"], "note": "The bed has carried everything except good intentions.", "weak": ["manifold", "rearMain", "seats"],
		"solid": ["synchro", "clutch"], "colors": ["#2e5f8a", "#a33a2c", "#e6e2d8", "#3e5a48", "#b48a4e"]},
	"sedan": {"id": "sedan", "make": "Bremer", "name": "320", "kind": "Sedan", "years": [1984, 1994], "clean": 8200, "parts": 1.2, "engine": "i4", "tier": 1,
		"rustProne": 0.95, "tags": ["family", "fast"], "note": "Everybody wanted one. Everybody then paid for one twice.",
		"weak": ["waterPump", "bushes", "tappets"], "solid": ["frameRot", "starter"], "colors": ["#20262c", "#a8adb0", "#8d2a2a", "#28527a", "#e8e6de"]},
	"sprint": {"id": "sprint", "make": "Kasai", "name": "Sprint GT", "kind": "Coupe", "years": [1989, 1998], "clean": 12800, "parts": 1.05, "engine": "i4", "tier": 2,
		"rustProne": 1.1, "tags": ["fast"], "note": "Light, square and sideways. Finding one nobody has crashed is the whole job.",
		"weak": ["bentFrame", "clutch", "alignment"], "solid": ["loom", "waterPump"], "colors": ["#e9e7df", "#c33b2e", "#2b2f36", "#d7b23c", "#3a7a78"]},
	"brute": {"id": "brute", "make": "Stallard", "name": "Brute", "kind": "Muscle coupe", "years": [1968, 1974], "clean": 27500, "parts": 1.45, "engine": "v8",
		"tier": 3, "rustProne": 1.2, "tags": ["fast", "classic"], "note": "Seven litres to do the work of two. Nobody has ever minded.",
		"weak": ["fuelling", "discs", "frameRot"], "solid": ["bigEnd", "headGasket"], "colors": ["#c9601f", "#1f2a36", "#8e1f24", "#3d6b45", "#d8c23a"]},
	"cuneo": {"id": "cuneo", "make": "Fazzari", "name": "Cuneo", "kind": "Supercar", "years": [1981, 1989], "clean": 98000, "parts": 4.2, "engine": "v8", "tier": 4,
		"rustProne": 1.3, "tags": ["fast", "classic"], "note": "The poster on the wall. The bills are on the other side of the poster.",
		"weak": ["clutch", "loom", "fuelling"], "solid": ["discs", "exhaust"], "colors": ["#c4231f", "#e6c02e", "#efece4", "#20242a"]},
	"nonna": {"id": "nonna", "make": "Fazzari", "name": "Nonna", "kind": "Rear-engined runabout", "years": [1963, 1974], "clean": 3700, "parts": 0.6, "engine": "i2",
		"tier": 0, "rustProne": 1.3, "tags": ["small", "cheap", "classic"],
		"note": "Three generations learned to drive in one of these. The engine is in the back, next to the groceries.",
		"weak": ["frameRot", "starter", "burntValve"], "solid": ["loom", "alternator"], "colors": ["#a9c6c2", "#e8dcb8", "#c9553d", "#6f8f5a", "#d9d5cc"]},
	"magpie": {"id": "magpie", "make": "Hobday", "name": "Magpie", "kind": "Soft-top roadster", "years": [1966, 1979], "clean": 9600, "parts": 0.95, "engine": "i4",
		"tier": 1, "rustProne": 1.2, "tags": ["fast", "classic"], "note": "Weatherproof in the sense that the weather comes in and stays in.",
		"weak": ["screenSeal", "loom", "frameRot"], "solid": ["bigEnd", "caliper"], "colors": ["#1f4a36", "#b3272a", "#e6dfc8", "#2c4f7c", "#d79a2b"]},
	"quarry": {"id": "quarry", "make": "Stallard", "name": "Quarry", "kind": "Off-roader", "years": [1981, 1995], "clean": 11400, "parts": 1, "engine": "i4", "tier": 2,
		"rustProne": 1.05, "tags": ["work", "family"], "note": "Goes anywhere, at the speed of somebody walking there.", "weak": ["bearing", "synchro", "bushes"],
		"solid": ["headGasket", "rings", "bigEnd"], "colors": ["#8c8a5c", "#d8cfae", "#4d5f6b", "#7a3b2c", "#3f5a43"]},
	"kanzler": {"id": "kanzler", "make": "Bremer", "name": "Kanzler", "kind": "Luxury sedan", "years": [1979, 1991], "clean": 15800, "parts": 2.3, "engine": "v8",
		"tier": 2, "rustProne": 0.8, "tags": ["family"], "note": "Cost a house when it was new. The spare parts never got the news.",
		"weak": ["shocks", "loom", "alternator"], "solid": ["frameRot", "clutch"], "colors": ["#1c2127", "#8d949a", "#2f3b52", "#5b2430", "#b9b098"]},
	"goshawk": {"id": "goshawk", "make": "Hobday", "name": "Goshawk", "kind": "Grand tourer", "years": [1967, 1975], "clean": 46000, "parts": 2.2, "engine": "i6",
		"tier": 3, "rustProne": 1.25, "tags": ["fast", "classic"], "note": "Half of it is hood. The other half is apologizing for the hood.",
		"weak": ["headGasket", "radiator", "seats"], "solid": ["synchro", "bentFrame"], "colors": ["#5d6f79", "#8c1c20", "#1e3a2c", "#e4dcc6", "#23262b"]},
}
static var LIST: Array = MODELS.values()

static func full_name(car: Dictionary) -> String:
	var m: Dictionary = MODELS[car.model]
	return "%s %s" % [m.make, m.name]

## "1989 Fazzari Pico"
static func label(car: Dictionary) -> String:
	return "%d %s" % [car.year, full_name(car)]
