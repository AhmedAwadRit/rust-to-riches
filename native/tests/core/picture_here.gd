extends SceneTree
## Draws the picture the game tests itself with on this computer: ... -s res://tests/core/picture_here.gd --rendering-driver <d3d12, vulkan, opengl3>

func _initialize() -> void:
	_look.call_deferred()

func _look() -> void:
	var t := Time.get_ticks_msec()
	var right: bool = await PictureTest.right(root)
	print("%s: %s after %d ms" % [RenderingServer.get_current_rendering_driver_name(), "right" if right else "WRONG", Time.get_ticks_msec() - t])
	quit(0 if right else 1)
