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
	var verb: String = n.get_meta("verb", "Use")
	var p := {"verb": VERBS.get(verb, verb), "name": n.get_meta("label", "") if n.get_meta("kind", "") in NAMED else in_a_sentence(n.get_meta("label", "")), "detail": n.get_meta("detail", ""), "action": "interact", "hold": 0.0, "blocked": ""}
	if n.has_method("prompt"):
		p.merge(n.call("prompt", player), true)
	if n.has_meta("ask"):
		p.merge(n.get_meta("ask").call(player), true)
	return p

const NAMED := ["person", "passer", "car"] ## these have names of their own
const VERBS := {"Wash hands": "Wash your hands at", "Take keys": "Take keys from", "Go home": "Go home through"}

## Things are labeled like signs: "Tool catalog". In a prompt that reads "Look through the tool catalog".
static func in_a_sentence(label: String) -> String:
	if label == "" or label[0] == label[0].to_lower():
		return label
	var l := label[0].to_lower() + label.substr(1)
	return l if l.begins_with("the ") or l[-1].is_valid_int() else "the " + l

static func mark(n: Node, kind: String, label: String, verb := "Use") -> void:
	n.add_to_group("interact")
	n.set_meta("kind", kind)
	n.set_meta("label", label)
	n.set_meta("verb", verb)
