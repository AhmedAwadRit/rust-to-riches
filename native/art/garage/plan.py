"""Where everything is. Blender axes: x right (Godot +X, east), y to the back wall (Godot -Z), z up. The road is at -y.
Origin here = middle of the building. garage.tscn shifts it by (0, 0, -5), so there the origin is the floor at the shutter line, middle of the front wall."""
XO, YO = 7.8, 5.0; XI, YI = XO - .215, YO - .215   # brick: outer and inner faces
BRICK = 1.2; EAVES = 4.75; SLOPE = .2126           # roof sheet height at the outer face of the eaves wall, rise per meter
SHUT = [(-5.2, 3.3), (-.8, 3.3), (3.6, 3.3)]; SHUT_H = 3.4   # bay pitch 4.4, wide enough for a two-post lift
DOOR = (6.45, .92, 2.08)                           # personnel door: center x, width, height
FRAMES = [-7.49, -3.0, 1.4, 5.62, 7.49]
OFF_X, OFF_Y, OFF_Z = 4.3, 1.4, 2.42               # office: left wall, front wall, ceiling
WIN_BACK = [(-5.3, 1.7), (-.8, 1.7), (2.85, 1.7)]; WIN_Z = (2.46, 3.46)   # high windows, center x and width
WIN_LEFT = [(2.4, 1.7)]                            # on the left wall, center y; that wall opens up when the annex comes
WIN_OFF = (3.15, 1.15, 1.22, 2.16)                 # right wall: center y, width, bottom, top
RAILS = (2.36, 3.56, 4.6)
GUTTER = (-4.24, -4.02)                            # channel drain across the shutters
DRAIN = (-2.05, -1.55)
def roof_z(y): return EAVES + (YO - abs(y)) * SLOPE  # height of the roof sheets
def steel_z(y): return roof_z(y) - .125              # top of the rafters
SKY_X = [(-1.65, -.1), (3.0, 3.8)]                 # rooflights, the front and back slope use the same x
