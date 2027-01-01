extends RefCounted
## A street for the tests of what people do there: a floor, a wall, somebody who walks up and down, and you.

const T := preload("res://tests/t.gd")

class Stack extends Node:
	func top() -> Node:
		return null

class Main extends Node3D:
	var player: Player
	var life: StreetLife
	var stack := Stack.new()
	var town: Node3D
	var weather: Weather
	var trip: Viewing
	var shop: Shop
	var told: Array = []
	func hud_call(method: String, args: Array) -> void:
		told.append([method, args])

var main: Main
var crowd: Crowd
var ground: StaticBody3D

static func tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree

func wait(s: float) -> void:
	await tree().create_timer(s).timeout

func box(size: Vector3, at: Vector3) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = 1
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	b.add_child(c)
	b.position = at
	main.add_child(b)
	return b

func open() -> void:
	main = Main.new()
	tree().root.add_child(main)
	main.add_child(main.stack)
	ground = box(Vector3(60, 1, 60), Vector3(0, -0.5, 0))
	main.life = StreetLife.new()
	main.life.main = main
	main.add_child(main.life)
	crowd = main.life.crowd
	crowd.walk(PackedVector3Array([Vector3(-20, 0, 0), Vector3(20, 0, 0)]), {"id": "greg_tillman", "at": 0.5, "speed": 1.2, "side": 0.0})
	main.player = (load("res://player/player.tscn") as PackedScene).instantiate()
	main.add_child(main.player)
	main.player.cam.make_current()
	for i in 3:
		await tree().physics_frame

## You stand in front of somebody, looking at the chest.
func face(at: Vector3, far := 0.9) -> void:
	main.player.place(Transform3D(Basis.IDENTITY, at + Vector3(0, 0.02, far)))
	main.player.face(at + Vector3.UP * 1.3)
	for i in 3:
		await tree().physics_frame

func close() -> void:
	main.queue_free()
	await tree().process_frame
