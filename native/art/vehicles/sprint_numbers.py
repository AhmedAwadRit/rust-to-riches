"""The Kasai Sprint GT in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Nothing from Blender in here: the picture and data scripts read it too."""
LAYOUT = 'rwd'                       # engine lengthwise in front, rear wheels driven
RWD = dict(rear='axle', brake='disc', engine=(-.026, 1.262, .338))      # live axle on links, discs all round; the engine sits low, under a low hood
TUNNEL = dict(h=((-.66, .135), (.10, .140), (.50, .200), (.80, .240)), w=(.115, .155))
FUEL = -1.470, .745                  # middle of the filler flap (y, z)
RIM = 'cast'                         # cast wheels, the badge on their caps
# wheels
YF, YR = 1.205, -1.215               # axles
TRACK_F, TRACK_R = .688, .692        # half
WR, WZ = .289, .289                  # tire radius (185/60 R 14), height of the hub
TIRE_W, RIM_R = .185, .1790          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .328, .300, 2.60                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .352, .350                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .610, -.560                 # door gap, front and rear
PILLAR = .190                        # y where the A pillar meets the roof
HZ0 = .9090                          # hatch gap, lower edge, in the hatch chart: just under the lip of the tail
LAMPS = (.500, .588), (.640, .588)   # holes in the lamp panel: head lamp, cable to the repeater (x, z)
BUMP = .072, .058                    # how far the bumpers stand out, front and rear
# driver: low, legs forward
DX = -.350                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .205, .762), (0, -.935, .355)      # steering wheel, axis toward the driver
EYE = (-.350, -.285, 1.072)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .824, .836), (0, -.672, 1.238)
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=1.965, slam=1.790, axle_f=YF, fire=.705, heel=-.575, back=-.985, axle_r=YR, tail=-1.835,
    rail=.415, wall=.500, track=.690, floor_x=.640, side=.800,
    hub=WZ, shelf=.690, floor=.190, waist=.862, roof=1.268, slam_z=.632,
    door_f=YD, door_r=YE, sill=.250,
    cowl=.834, hood_x=.715,
    hatch_x=.600, hatch_lo=.700, hatch_hi=2.150,                                                          # hatch_*: only for shared pieces; the hatch of this car is drawn in sprint_hatch.py
    roof_f=.215, roof_r=-.630, roof_x=.520)
WELL = (-.115, -1.505)               # spare wheel
PLACE = {}
