"""The Hobday Magpie in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Nothing from Blender in here: the picture and data scripts read it too."""
LAYOUT = 'rwd'                       # engine lengthwise in front, rear wheels driven
RWD = dict(rear='axle', brake='drum', engine=(-.022, 1.172, .338))      # live axle on links, drums behind
TUNNEL = dict(h=((-.66, .150), (.10, .155), (.50, .205), (.80, .245)), w=(.090, .119))
FUEL = -1.445, .612                  # middle of the filler cap (y, z)
LID = 'trunk'                        # a lid in the rear deck
CAP_BADGE = True                     # badge pressed into the caps of the steel wheels
# wheels
YF, YR = 1.140, -1.085               # axles
TRACK_F, TRACK_R = .628, .622        # half
WR, WZ = .289, .289                  # tire radius (155/80 R 13), height of the hub
TIRE_W, RIM_R = .157, .1660          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .330, .292, 2.10                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .350, .348                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .505, -.545                 # door gap, front and rear
PILLAR = .150                        # y where the windshield frame meets the top
HZ0 = .6000                          # not used: this car has no hatch
LAMPS = (.520, .600), (.300, .588)   # holes in the lamp panel: head lamp, cable to the parking lamp (x, z)
BUMP = .060, .055                    # how far the bumpers stand out, front and rear
# driver: low, legs forward
DX = -.325                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .080, .742), (0, -.930, .368)      # steering wheel, axis toward the driver
EYE = (DX, -.395, 1.020)             # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .742, .792), (0, -1.075, .800)
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=1.880, slam=1.690, axle_f=YF, fire=.612, heel=-.640, back=-.845, axle_r=YR, tail=-1.722,
    rail=.350, wall=.430, track=.630, floor_x=.585, side=.735,
    hub=WZ, shelf=.665, floor=.190, waist=.775, roof=1.190, slam_z=.632,
    door_f=YD, door_r=YE, sill=.245,
    cowl=.770, hood_x=.470,
    hatch_x=.480, hatch_lo=.600, hatch_hi=1.300,
    roof_f=.150, roof_r=-.780, roof_x=.480)
WELL = (-.165, -1.362)               # spare wheel: it lies on the trunk floor, there is no room for a well behind the axle
TOWER = .400, .682                  # top of the front struts (x, z): inside the hood opening, so its nut can be reached
PLACE = {}
