"""The Stallard Hauler in numbers. Meters; x right, y forward, z up, from the ground in the middle between nose and tail. Nothing from Blender in here."""
# wheels
YF, YR = 1.80, -1.50                 # axles
TRACK_F, TRACK_R = .826, .826        # half
WR, WZ = .366, .356                  # tire radius (235/75 R 15), height of the hub under load
TIRE_W, RIM_R = .235, .1915          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .424, .376, 2.7                       # wheel opening: radius, height of its middle, squareness
RA, RA_R = .462, .462                # radius of the inner wheel housings
# openings
YD, YE = .970, -.150                 # door gap, front and rear
PILLAR = .700                        # y where the A pillar meets the roof
SILL = .452                          # lower edge of the door gap
LOW = .415                           # lower edge of the cab
HZ0 = .728                           # tailgate gap, lower edge
LAMPS = (.684, .904), (.905, .904)   # head lamp, indicator (x, z)
LAMP_R = .089                        # seven inch round lamp
MASK = .822, .766, 1.042              # the dark opening in the nose: half width, lower and upper edge
# bed: outside front and rear, floor, top of the sides, inside half width, front and rear of the inside
BF, BB, BZ, BT, BX, BYF, BYR = -.452, -2.580, .742, 1.150, .800, -.500, -2.535
# driver
DX = -.400                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .545, 1.085), (0, -.751, .660)     # steering wheel, axis toward the driver
EYE = (-.400, .000, 1.485)           # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, 1.150, 1.168), (0, -2.545, .738)
BUMP = (.100, .100)                  # how far the bumpers stand out, front and rear
ENGINE, ENGINE_TURN = (0, 1.60, .580), 90                      # middle of the crankshaft; quarter turn that brings the pulley end (+X of the engine) to the front
LEVER = (0, ENGINE[1] - .68, ENGINE[2] + .10)                  # where the gear lever leaves the gearbox
HOSE_TOP, HOSE_BOTTOM = .038, .042                             # outside diameter of the necks the radiator hoses go over
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=2.530, slam=2.300, axle_f=YF, fire=1.160, heel=-.220, back=-.400, axle_r=YR, tail=-2.580,
    rail=.430, wall=.640, track=.826, floor_x=.800, side=.985,
    hub=WZ, shelf=1.075, floor=.620, waist=1.197, roof=1.757, slam_z=1.066,
    door_f=YD, door_r=YE, sill=SILL,
    cowl=1.165, hood_x=.845,
    hatch_x=.785, hatch_lo=HZ0, hatch_hi=1.300,
    roof_f=.700, roof_r=-.330, roof_x=.700)
PLACE = {}
# frame: half distance of the rails; their line from front to rear as (y, middle height, height of the section); crossmembers; rubber mounts (y, top) of cab and bed
FRAME = dict(x=.430, rail=[(2.480, .560, .105), (2.250, .548, .115), (1.980, .510, .135), (1.300, .500, .150), (-.650, .500, .150), (-1.000, .555, .135), (-1.300, .622, .120), (-1.720, .624, .115), (-2.020, .588, .110), (-2.520, .585, .105)],
             cross=[(2.405, 'hat'), (-1.690, 'tube'), (-2.490, 'hat')], bridge=(-.475, .672), mounts=[(2.330, .640), (.860, .606), (-.300, .606), (-.660, .716), (-1.980, .716)],
             front='arms', lower=(.330, .160, .318), upper=(.478, .125, .602), spring=(.532, .296, .560), rear_eye=(.620, .720, .500), leaf=(.522, .064, 5), shaft=(.500, -.500), gearbox=(.86, .70), link=(1.655, .335), box=(-.365, 1.530, .475),
             exhaust=-.250, tank=((.240, -.560, .5475), (.145, .440, .0925)), spare=(0, -2.100, .555))
WHEEL_BOLTS, BOLT_R = 5, .070        # bolts and the radius of their circle
