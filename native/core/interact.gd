class_name Interact
## How the hands find things. A thing you can use is a node in the group `interact` with metadata `kind` and `label`.
## It may also have methods: `prompt(player) -> Dictionary`, `interact(player)`, `interact_alt(player)`.
## Metadata `ask` (player) -> Dictionary and `act` () do the same for a node somebody else made.
## Without any of them, the `Game` autoload hears about it by `kind`.

const REACH := 2.1
const MASK := 0b1111011 # world, interact, props, vehicle, parts, people

## The usable node that owns this collider, or null.
static func owner_of(hit: Node) -> Node:
	var n := hit
	while n != null and not (n is Window):
		if n.is_in_group("interact"):
			return n
		n = n.get_parent()
	return null

## What the prompt should say: {verb, name, detail, action, hold, blocked}
static func prompt_for(n: Node, player: Node) -> Dictionary:
	var p := {"verb": n.get_meta("verb", "Use"), "name": n.get_meta("label", ""), "detail": n.get_meta("detail", ""), "action": "interact", "hold": 0.0, "blocked": ""}
	if n.has_method("prompt"):
		p.merge(n.call("prompt", player), true)
	if n.has_meta("ask"):
		p.merge(n.get_meta("ask").call(player), true)
	return p

static func mark(n: Node, kind: String, label: String, verb := "Use") -> void:
	n.add_to_group("interact")
	n.set_meta("kind", kind)
	n.set_meta("label", label)
	n.set_meta("verb", verb)
