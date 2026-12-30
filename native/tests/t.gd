extends RefCounted
## What a test says. In a test script: const T := preload("res://tests/t.gd"), then T.check(1 + 1 == 2, "sums work").

static var checks := 0
static var failed: Array[String] = []

static func check(condition: bool, message: String) -> bool:
	checks += 1
	if not condition:
		failed.append(message)
	return condition

static func near(got: float, want: float, message: String, give := 1e-6) -> bool:
	return check(absf(got - want) <= give, "%s: got %s, want %s" % [message, got, want])
