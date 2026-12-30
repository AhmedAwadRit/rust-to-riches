"""The Fazzari Cuneo in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. V8 lengthwise behind the seats, gearbox and final drive behind it, small trunk in the nose.
Nothing from Blender in here: the picture and data scripts read it too."""
# wheels
YF, YR = 1.150, -1.370               # axles
TRACK_F, TRACK_R = .752, .752        # half
WR, WZ = .3180, .3180                # tire radius, height of the hub
TIRE_W, RIM_R = .215, .2030          # tire width, radius of the bead seat
TIRE_WR = .262                       # the rear ones are wider
ARCH_R, ARCH_Z, ARCH_N = .340, .322, 2.25                      # wheel opening, a little squared
RA, RA_R = .356, .362                # inner wheel housings
# openings
YD, YE = .575, -.425                 # door gap, front and rear
PILLAR = -.02                        # y where the A pillar meets the roof
HZ0 = .872                           # height of the engine lid at its rear edge
LID_X = .470                         # half width of the engine lid
LAMP_AT = (.566, 1.700)              # middle of a lamp lid seen from above (x, y)
TAIL_AT = (.640, .690)               # middle of the tail lamps (x, z)
# driver
DX = -.375                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .330, .705), (0, -.915, .404)      # steering wheel, axis toward the driver
EYE = (-.375, -.105, .955)           # driver's eyes
HINGE_HOOD, HINGE_ENGINE = (0, .815, .722), (0, -.520, .886)
HINGE_HATCH = HINGE_ENGINE           # shared files ask for this one
ENGINE_AT = (0, -.905, .335)         # middle of the crankshaft, halfway along the block
FIT = dict(
    nose=2.060, slam=1.900, axle_f=YF, fire=.785, heel=-.440, back=-.450, axle_r=YR, tail=-2.090,
    rail=.420, wall=.500, track=TRACK_F, floor_x=.720, side=.900,
    hub=WZ, shelf=.700, floor=.165, waist=.770, roof=1.108, slam_z=.520,
    door_f=YD, door_r=YE, sill=.215,
    cowl=.815, hood_x=.430,
    hatch_x=LID_X, hatch_lo=.600, hatch_hi=1.060,
    roof_f=.000, roof_r=-.480, roof_x=.520)
PLACE = {}
BUMP = (.020, .024)
FLAP_AT = ('body_side_r', -1.060, .862)      # filler flap; rust gathers round it
