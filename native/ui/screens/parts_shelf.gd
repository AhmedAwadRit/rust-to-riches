extends Screen
## Parts you have bought and not fitted yet.
## data: parts [{id, name, icon, grade, for (the car), fits (the car you are working on), why}], car
## actions: take {id}, catalog, back

func build() -> void:
	var c := page(0.66 if tight() else 0.5)
	c.add_child(heading("Parts shelf", "New parts wait here until you fit them." if data.get("parts", []) else ""))
	var l := Kit.col([], 4)
	for p: Dictionary in data.get("parts", []):
		var ok: bool = p.get("fits", true)
		var b := Kit.line_button(Kit.row([Kit.icon(p.get("icon", "parts"), 40, Look.IVORY if ok else Look.SILVER), Kit.col([Kit.text(p.name, "Strong", null if ok else Look.SILVER, true), Kit.text("%s, for the %s" % [p.get("grade", ""), p.get("for", "")], "Small", null, true)], 2), Kit.text("" if ok else p.get("why", "Not for this car"), "Small")], Look.S3), func() -> void:
			if ok:
				do("take", {"id": p.id})
			else:
				Look.sound("ui_refuse")
				do("refused", {}), "take " + p.id)
		l.add_child(b)
	if data.get("parts", []).is_empty():
		Kit.add(c, [Look.S3, Kit.empty("The shelf is empty", "Order what the car needs. It is here before you have wiped your hands."), Kit.grow()])
	else:
		c.add_child(Kit.tall(Kit.scroll(l)))
	c.add_child(Kit.row([Kit.button("Order parts", do.bind("catalog", {}), "Plain" if data.get("parts", []) else "Go", "", "catalog"), Kit.button("Back", back, "Plain" if data.get("parts", []).is_empty() else "Quiet", "", "back")]))
