"""The Kasai Loaf in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Nothing from Blender in here: the picture and data scripts read it too."""
# wheels
YF, YR = 1.075, -1.080               # axles
TRACK_F, TRACK_R = .612, .614        # half
WR, WZ = .256, .256                  # tire radius (145/70 R 12), height of the hub
TIRE_W, RIM_R = .145, .1545          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .300, .268, 2.35                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .325, .323                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .680, -.420                 # door gap, front and rear
PILLAR = .292                        # y where the A pillar meets the roof
HZ0 = .475                           # hatch gap, lower edge
LAMPS = (.478, .665), (.598, .650)   # holes in the lamp panel: head lamp, cable to the repeater on the fender (x, z)
BUMP = .060, .052                    # how far the bumpers stand out, front and rear
# driver: upright, high, close to the glass
DX = -.315                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .312, .968), (0, -.800, .600)      # steering wheel, axis toward the driver
EYE = (-.315, -.125, 1.345)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .930, .951), (0, -1.640, 1.808)
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=1.610, slam=1.475, axle_f=YF, fire=.755, heel=-.500, back=-.890, axle_r=YR, tail=-1.800,
    rail=.385, wall=.465, track=.612, floor_x=.570, side=.712,
    hub=WZ, shelf=.792, floor=.1795, waist=1.000, roof=1.848, slam_z=.750,
    door_f=YD, door_r=YE, sill=.255,
    cowl=.940, hood_x=.660,
    hatch_x=.575, hatch_lo=HZ0, hatch_hi=1.795,
    roof_f=.398, roof_r=-1.690, roof_x=.585)
_B = (-.308, 1.205, .615)             # battery: on a console over the gearbox, because the hood is too short to lift it out at the bulkhead
PLACE = {k: _B for k in ('part_battery', 'body_battery_tray', 'part_battery_clamp', 'part_battery_lead_neg', 'part_battery_lead_pos')}
