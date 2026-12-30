"""The Stallard Brute in numbers. Meters; x right, y forward, z up, from the ground in the middle between nose and tail. Nothing from Blender in here."""
LID = 'trunk'
# wheels
YF, YR = 1.500, -1.340               # axles
TRACK_F, TRACK_R = .775, .787        # half
WR, WZ = .345, .337                  # tire radius (225/70 R 15), height of the hub under load
TIRE_W, RIM_R = .225, .1915          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .388, .350, 2.45                      # wheel opening: radius, height of its middle, squareness
RA, RA_R = .428, .430                # radius of the inner wheel housings
# openings
YD, YE = .820, -.540                 # door gap, front and rear
PILLAR = .330                        # y where the A pillar meets the roof
SILL = .310                          # lower edge of the door gap
LOW = .224                           # lower edge of the body
HZ0 = .600                           # hatch gap, not used here
LAMPS = (.612, .643), (.835, .643)   # head lamp, indicator (x, z)
LAMP_R = .089                        # seven inch round lamp
MASK = .734, .526, .760              # the dark opening in the nose: half width, lower and upper edge
# driver
DX = -.375                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .345, .850), (0, -.900, .436)      # steering wheel, axis toward the driver
EYE = (-.375, -.165, 1.115)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .880, .940), (0, -1.545, .885)   # the second one turns the trunk lid
BUMP = .085, .085                    # how far the bumpers stand out, front and rear
ENGINE, ENGINE_TURN = (0, 1.240, .430), 90                     # middle of the crankshaft; quarter turn that brings the pulley end (+X of the engine) to the front
LEVER = (0, ENGINE[1] - .68, ENGINE[2] + .10)                  # where the gear lever leaves the gearbox
HOSE_TOP, HOSE_BOTTOM = .038, .042                             # outside diameter of the necks the radiator hoses go over
FUEL = -1.880, .748                  # middle of the filler flap (y, z)
BUMPER_MAT = 'chrome'
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=2.300, slam=1.850, axle_f=YF, fire=.865, heel=-.640, back=-1.030, axle_r=YR, tail=-2.280,
    rail=.430, wall=.600, track=.775, floor_x=.720, side=.950,
    hub=WZ, shelf=.830, floor=.275, waist=.915, roof=1.325, slam_z=.800,
    door_f=YD, door_r=YE, sill=SILL,
    cowl=.890, hood_x=.700,
    hatch_x=.620, hatch_lo=HZ0, hatch_hi=1.280,
    roof_f=.360, roof_r=-.830, roof_x=.600)
TUNNEL = dict(h=((-.66, .130), (.10, .160), (.50, .255), (.80, .345)), w=(.125, .175))         # places in the Pico, heights above the floor
WELL = (-.275, -1.930)               # middle of the spare wheel, it lies on the trunk floor
PLACE = {}
# Frame, all the numbers common_frame.py needs. Its rails run low beside the tunnel and climb over the axle inside the rear seat.
FRAME = dict(x=.430, rail=[(2.170, .400, .100), (1.900, .400, .100), (1.500, .395, .120), (1.120, .365, .125), (.840, .245, .110), (.620, .213, .090), (-.440, .213, .090), (-.800, .390, .100), (-1.080, .512, .100), (-1.340, .530, .100), (-1.500, .500, .098), (-1.680, .435, .092), (-2.150, .420, .090)], holes=(1.70, 1.02, .44, .14, -.16, -1.18),
             cross=[(2.090, 'hat'), (-1.610, 'tube'), (-2.120, 'hat')], mounts=[(1.960, .474), (.620, .270), (-.340, .270), (-1.010, .553), (-2.040, .489)], iron=(.052, .045),
             front='arms', steer=1, lower=(.330, .125, .290), upper=(.478, .125, .582), spring=(.528, .268, .541), rear_eye=(.560, .660, .372), leaf=(.522, .064, 5), gearbox=(.86, .70), beam_in=(.225, .135), beam=(.060, .050),
             link=(1.685, .297), box=(-.365, 1.810, .405), box_dir=(-.02, -.90, .14), exhaust=.290, twin=True, pipe=.214, tank=((.001, -1.985, .372), (.350, .180, .082)),
             filler=[(.240, -1.930, .440), (.268, -1.930, .560), (.420, -1.915, .640), (.700, -1.890, .705), (.880, -1.880, .742), (.925, -1.880, .748)], hand=((.03, .02, .400), (.05, -.20, .395), (.09, -.50, .400), (.30, -.94, .455)))
WHEEL_BOLTS, BOLT_R = 5, .070        # bolts and the radius of their circle
