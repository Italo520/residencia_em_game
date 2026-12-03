@tool
extends Node2D

@export_enum("back", "front") var part: String = "back":
	set(value):
		part = value
		queue_redraw()


func _draw() -> void:
	var outline := Color(0.14, 0.1, 0.08, 1.0)
	if part == "back":
		# Dark room interior + subtle window frame backing
		draw_rect(Rect2(-34.0, -34.0, 68.0, 54.0), Color(0.16, 0.13, 0.22, 1.0))
		draw_rect(Rect2(-28.0, -28.0, 56.0, 44.0), Color(0.09, 0.08, 0.14, 1.0))
		return

	# Front window frame, shutters and sill (z_index = 1 over character waist)
	var wood := Color(0.62, 0.38, 0.2, 1.0)
	var wood_light := Color(0.76, 0.5, 0.28, 1.0)

	# Side shutters
	for side in [-1.0, 1.0]:
		var sx := -42.0 if side < 0.0 else 30.0
		draw_rect(Rect2(sx, -34.0, 12.0, 54.0), outline)
		draw_rect(Rect2(sx + 2.0, -32.0, 8.0, 50.0), wood)

	# Top lintel
	draw_rect(Rect2(-36.0, -38.0, 72.0, 8.0), outline)
	draw_rect(Rect2(-34.0, -36.0, 68.0, 4.0), wood_light)

	# Side vertical trims
	draw_rect(Rect2(-34.0, -32.0, 4.0, 50.0), outline)
	draw_rect(Rect2(30.0, -32.0, 4.0, 50.0), outline)

	# Bottom window sill covering character waist
	draw_rect(Rect2(-42.0, 16.0, 84.0, 14.0), outline)
	draw_rect(Rect2(-40.0, 18.0, 80.0, 10.0), wood)
	draw_rect(Rect2(-40.0, 18.0, 80.0, 4.0), wood_light)
