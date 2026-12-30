"""The Bremer 320 in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Nothing from Blender in here: the picture and data scripts read it too."""
LAYOUT = 'rwd'; RWD = dict(rear='arms', brake='drum')
TUNNEL = dict(h=((-.66, .150), (.10, .155), (.50, .215), (.80, .250)), w=(.115, .155))          # places in the Pico, heights above the floor
WELL = (.130, -1.812)                # middle of the spare wheel well
FUEL = (-1.680, .745)               # middle of the filler flap (y, z)
DOORS, LID = 4, 'trunk'              # two doors and a hatch without these
# wheels
YF, YR = 1.35, -1.22                 # axles
TRACK_F, TRACK_R = .712, .714        # half
WR, WZ = .2980, .2980                # tire radius (185/65 R 14), height of the hub
TIRE_W, RIM_R = .183, .1917          # tire width, radius of the bead seat
RIM = 'cast'; COWL_CORNERS = (.797, .862)          # cast wheels with the badge on the cap; plastic pieces in the lower corners of the windshield
ARCH_R, ARCH_Z, ARCH_N = .345, .312, 2.55                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .372, .370                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .660, -.400                 # front door gap, front and rear; the rear door starts at YE
YR2 = -1.040                         # rear edge of the rear door at the window line
PILLAR = .24                         # y where the A pillar meets the roof
HZ0 = .537                           # hatch gap, not used here
LAMPS = (.530, .652), (.695, .652)   # holes in the lamp panel: head lamp, indicator (x, z)
# driver
DX = -.365                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .275, .792), (0, -.905, .425)      # steering wheel, axis toward the driver
EYE = (-.365, -.185, 1.120)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .842, .872), (0, -1.500, .885)   # the second one turns the trunk lid here
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=2.110, slam=1.925, axle_f=YF, fire=.800, heel=-.620, back=-1.020, axle_r=YR, tail=-2.210,       # y: nose, radiator, axle, bulkhead, front edge of the rear seat pan, rear seat back, axle, tail
    rail=.425, wall=.530, track=.712, floor_x=.675, side=.830,                                            # x: frame rail, inner fender, wheel middle, edge of the floor, widest point of the side
    hub=WZ, shelf=.748, floor=.197, waist=.905, roof=1.383, slam_z=.714,                                  # z: hub, shelf beside the strut tower, floor, window line, roof, top of the slam panel
    door_f=YD, door_r=YE, sill=.262,                                                                      # door gap: front, rear, lower edge
    cowl=.852, hood_x=.775,                                                                               # hood: rear edge in the middle, half width
    hatch_x=.620, hatch_lo=HZ0, hatch_hi=1.340,                                                           # hatch, not used here
    roof_f=.268, roof_r=-1.020, roof_x=.605)                                                              # headliner: front, rear, half width
PLACE = dict(part_radiator=(0, 1.925, .3145))
