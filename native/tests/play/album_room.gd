extends Node3D
## An office with nothing but the board, for test_album.gd.

var garage := Node3D.new()

func _init() -> void:
	var office := Node3D.new()
	office.name = "office_things"
	var board := Node3D.new()
	board.name = "notice_board"
	office.add_child(board)
	garage.add_child(office)
	add_child(garage)
