"""The Stallard Quarry in numbers. Meters; x right, y forward, z up, from the ground in the middle between nose and tail. Nothing from Blender in here."""
# wheels: the same steel wheel and tire as the Hauler
YF, YR = 1.200, -1.230               # axles
TRACK_F, TRACK_R = .705, .705        # half
WR, WZ = .366, .356                  # tire radius (235/75 R 15), height of the hub under load
TIRE_W, RIM_R = .235, .1915          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .425, .388, 3.0                       # wheel opening: radius, height of its middle, squareness
RA, RA_R = .466, .466                # radius of the inner wheel housings
# openings
YD, YE = .640, -.360                 # door gap, front and rear
PILLAR = .380                        # y where the A pillar meets the roof
SILL = .590                          # lower edge of the door gap
LOW = .548                           # lower edge of the body
HZ0 = .690                           # rear door gap, lower edge
LAMPS = (.560, .985), (.775, .985)   # head lamp, indicator (x, z)
LAMP_R = .089                        # seven inch round lamp
MASK = .690, .848, 1.122              # the dark opening in the nose: half width, lower and upper edge
# driver
DX = -.360                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .235, 1.195), (0, -.800, .600)     # steering wheel, axis toward the driver
EYE = (-.360, -.300, 1.600)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .795, 1.246), (-.640, -1.812, .965)      # the rear door turns about an upright pin outside on the left
BUMP = (.095, .085)                  # how far the bumpers stand out, front and rear
ENGINE, ENGINE_TURN = (.000, 1.195, .690), 90                  # middle of the crankshaft; quarter turn that brings the pulley end (+X of the engine) to the front
LEVER = (.026, .330, .860)           # where the gear lever leaves the gearbox
HOSE_TOP, HOSE_BOTTOM = .038, .036                             # outside diameter of the necks the radiator hoses go over
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=1.800, slam=1.600, axle_f=YF, fire=.830, heel=-.560, back=-1.000, axle_r=YR, tail=-1.800,
    rail=.390, wall=.560, track=.705, floor_x=.690, side=.830,
    hub=WZ, shelf=1.115, floor=.730, waist=1.235, roof=1.866, slam_z=1.120,
    door_f=YD, door_r=YE, sill=SILL,
    cowl=.790, hood_x=.700,
    hatch_x=.600, hatch_lo=HZ0, hatch_hi=1.735,
    roof_f=.440, roof_r=-1.520, roof_x=.640)
PLACE = {}
# frame: half distance of the rails; their line from front to rear as (y, middle height, height of the section); crossmembers; rubber mounts (y, top) of the body.
# front='axle': a second live axle. leaf: (x, width, number) of the springs; eyes: (length to the fixed end, to the shackle, height). tail: end of the gearbox, case: middle of the transfer case
FRAME = dict(x=.390, rail=[(1.750, .590, .100), (1.500, .585, .115), (.900, .585, .125), (-.600, .585, .125), (-.900, .630, .115), (-1.230, .668, .105), (-1.560, .640, .100), (-1.790, .636, .095)],
             cross=[(1.690, 'hat'), (-.780, 'tube'), (-1.760, 'hat')], bridge=None, mounts=[(1.560, .690), (.560, .700), (-.520, .700), (-1.640, .720)], holes=(.62, .35, .05, -.25, -.48), iron=.070,
             front='axle', steer=1, front_diff=.215, front_eye=(.440, .440, .505), leaf_f=(.468, .058, 5), tower=.850, rear_eye=(.500, .460, .560), leaf=(.500, .058, 5), shock_x=(.335, .300),
             link=(1.385, .325), box=(-.322, 1.515, .515), tail=(.026, .683, .667), case=(.026, .165, .650), case_front=.215, gearbox=(.86, .995), beam_z=.530, beam_x=.05,
             exhaust=-.215, outlet=(-.118, 1.195, .781), tank=((.225, -.330, .515), (.115, .310, .080)), filler=[(.45, -.520, .74), (.66, -.530, .98), (.785, -.535, 1.070)], fuel=(.166, 1.195, .60), spare=None)
WHEEL_BOLTS, BOLT_R = 5, .070        # bolts and the radius of their circle
