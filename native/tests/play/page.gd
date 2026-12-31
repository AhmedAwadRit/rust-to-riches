extends SceneTree
## The pictures for the web page: gd_copy.sh <mirror> -s res://tests/play/page.gd -- <folder> [model:paint:condition ...]

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	root.add_child((load("res://tests/play/page_steps.gd") as GDScript).new())
