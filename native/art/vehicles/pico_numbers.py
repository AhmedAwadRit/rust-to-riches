"""The Fazzari Pico in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Nothing from Blender in here: the picture and data scripts read it too."""
# wheels
YF, YR = 1.18, -1.18                 # axles
TRACK_F, TRACK_R = .668, .670        # half
WR, WZ = .2735, .2735                # tire radius (155/70 R 13), height of the hub
TIRE_W, RIM_R = .155, .1660          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .322, .286, 2.35                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .347, .345                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .655, -.530                 # door gap, front and rear
PILLAR = .24                         # y where the A pillar meets the roof
HZ0 = .537                           # hatch gap, lower edge
LAMPS = (.487, .6235), (.640, .622)  # holes in the lamp panel: head lamp, indicator (x, z)
# driver
DX = -.340                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .262, .792), (0, -.905, .425)      # steering wheel, axis toward the driver
EYE = (-.340, -.170, 1.130)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .842, .872), (0, -1.425, 1.368)
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=1.797, slam=1.612, axle_f=YF, fire=.800, heel=-.600, back=-.975, axle_r=YR, tail=-1.700,        # y: nose, radiator, axle, bulkhead, front edge of the rear seat pan, rear seat back, axle, tail
    rail=.400, wall=.497, track=.669, floor_x=.630, side=.772,                                            # x: frame rail, inner fender, wheel middle, edge of the floor, widest point of the side
    hub=WZ, shelf=.735, floor=.197, waist=.905, roof=1.400, slam_z=.688,                                  # z: hub, shelf beside the strut tower, floor, window line, roof, top of the slam panel
    door_f=YD, door_r=YE, sill=.262,                                                                      # door gap: front, rear, lower edge
    cowl=.852, hood_x=.720,                                                                               # hood: rear edge in the middle, half width
    hatch_x=.585, hatch_lo=HZ0, hatch_hi=1.355,                                                           # hatch: half width, lower and upper edge of the gap
    roof_f=.268, roof_r=-1.392, roof_x=.548)                                                              # headliner: front, rear, half width
PLACE = {}                           # object name -> point its anchor goes to, where the fitted place is not good: {'part_battery': (.343, .906, .612)}
