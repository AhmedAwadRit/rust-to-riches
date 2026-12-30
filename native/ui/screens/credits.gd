extends Screen
## Who and what made this.
## data: sections [{title, lines [[what, who]]}] or nothing for the list below
## actions: back

const SECTIONS := [
	{"title": "Rust to Riches", "lines": [["A game by", "Ahmed Awad"], ["Made with", "Godot Engine, under the MIT license"], ["Models made in", "Blender"]]},
	{"title": "Typefaces", "lines": [["Hex Sign", "Drawn for this game"], ["Barlow Condensed", "The Barlow Project Authors"], ["Inter", "The Inter Project Authors"], ["IBM Plex Mono", "IBM Corp."], ["", "The last three are used under the SIL Open Font License 1.1."]]},
	{"title": "Surfaces", "lines": [["Poly Haven", "Jenelle van Heerden, Rob Tuytel, Dimitrios Savva, Rico Cilliers, Dario Barresi"], ["ambientCG", "Lennart Demes"], ["", "All of them gave their work away under CC0."]]},
]

func build() -> void:
	var c := page(0.78 if tight() else 0.6)
	c.add_child(heading("Credits"))
	var all := Kit.col([], 0)
	for s: Dictionary in data.get("sections", SECTIONS):
		Kit.add(all, [Look.S3, Kit.text(s.title, "Sub"), Look.S1])
		for l: Array in s.lines:
			if l[0] == "":
				all.add_child(Kit.text(l[1], "Body", Look.SILVER, true))
				continue
			var a := Kit.text(l[0], "Body", Look.SILVER, true)
			var b := Kit.text(l[1], "Body", Look.IVORY, true)
			a.size_flags_stretch_ratio = 0.5
			all.add_child(Kit.pad(Kit.row([a, b], Look.S3), 0, 5, 0, 5))
	Kit.add(c, [Kit.scroll(all), Kit.row([Kit.button("Back", back, "Plain", "", "back")])])
