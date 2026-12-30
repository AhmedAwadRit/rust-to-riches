extends Node
## Stands in for the Settings autoload when a test runs on its own.

var values := {}

func get_value(section: String, key: String, fallback: Variant = null) -> Variant:
	return values.get(section, {}).get(key, fallback)
