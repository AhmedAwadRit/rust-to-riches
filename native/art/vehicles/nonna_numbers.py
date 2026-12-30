"""The Fazzari Nonna in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Engine and radiator in the tail, trunk in the nose.
Nothing from Blender in here: the picture and data scripts read it too."""
# wheels
YF, YR = .930, -.905                 # axles
TRACK_F, TRACK_R = .566, .572        # half
WR, WZ = .2620, .2620                # tire radius (135 R 12), height of the hub
TIRE_W, RIM_R = .137, .1530          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .299, .268, 2.0                       # wheel opening: a plain circle
RA, RA_R = .318, .318                # inner wheel housings
# openings
YD, YE = .475, -.425                 # door gap, front and rear
PILLAR = .28                         # y where the A pillar meets the roof
HZ0 = .405                           # engine lid gap, lower edge
LAMP_AT, LAMP_R = (.450, .584), .0850                         # middle of the head lamp (x, z), radius of its glass
LAMPS = LAMP_AT, (.500, .432)        # head lamp, indicator (x, z)
TAIL_AT = (.545, .640), (.545, .545)  # tail lamps: upper amber, lower red (x, z)
LID_X = .455                         # half width of the engine lid and of the panel under it
FLAP_AT, WELL = ('fender_r', .690, .712), (0, 1.085)              # filler flap; middle of the spare wheel well (rust gathers there)
# driver
DX = -.300                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .305, .765), (0, -.860, .510)      # steering wheel, axis toward the driver
EYE = (-.300, -.130, 1.085)          # driver's eyes
HINGE_HOOD, HINGE_ENGINE = (0, .700, .852), (0, -1.085, .868)
HINGE_HATCH = HINGE_ENGINE           # shared files ask for this one
ENGINE_AT = (0, -1.205, .350)        # middle of the crankshaft, halfway along the block
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=1.480, slam=1.330, axle_f=YF, fire=.615, heel=-.440, back=-.700, axle_r=YR, tail=-1.500,
    rail=.330, wall=.405, track=TRACK_F, floor_x=.560, side=.680,
    hub=WZ, shelf=.660, floor=.190, waist=.880, roof=1.340, slam_z=.640,
    door_f=YD, door_r=YE, sill=.250,
    cowl=.700, hood_x=.430,
    hatch_x=LID_X, hatch_lo=HZ0, hatch_hi=1.235,
    roof_f=.320, roof_r=-.900, roof_x=.490)
PLACE = {}
BUMP = (.052, .050)                  # how far the bumpers stand out, front and rear
