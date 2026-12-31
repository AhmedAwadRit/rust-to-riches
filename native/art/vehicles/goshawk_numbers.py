"""The Hobday Goshawk in numbers. Meters; x right, y forward, z up, from the ground in the middle between nose and tail. Nothing from Blender in here: the picture and data scripts read it too."""
LAYOUT = 'rwd'                       # engine lengthwise in front, rear wheels driven
RWD = dict(kind='i6', rear='axle', brake='disc', engine=(0, .960, .340), cross=1.345)          # the six stands behind the front axle, as low as its sump allows: the air cleaner needs the room under the hood; cross: y of the front crossmember, just ahead of the sump
TUNNEL = dict(h=((-.66, .165), (.10, .200), (.50, .260), (.80, .300)), w=(.110, .165))          # places in the Pico, heights above the floor
LID = 'trunk'
RIM, RIM_SLOTS, BUMPER_MAT = 'cast', 8, 'chrome'
# wheels
YF, YR = 1.560, -1.220               # axles
TRACK_F, TRACK_R = .684, .692        # half
WR, WZ = .322, .316                  # tire radius (185/70 R 15), height of the hub under load
TIRE_W, RIM_R = .185, .1915          # tire width, radius of the bead seat
ARCH_R, ARCH_Z, ARCH_N = .362, .328, 2.12                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .392, .392                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .260, -.700                 # door gap, front and rear
PILLAR = -.085                       # y where the A pillar meets the roof
SILL, LOW = .268, .176               # lower edge of the door gap, lower edge of the body
HZ0 = .600                           # hatch gap, not used here
LAMPS = (.585, .596), (.585, .455)   # head lamp, parking lamp under it (x, z)
LAMP_R = .0880                       # seven inch round lamp
BUMP = .070, .062                    # how far the bumpers stand out, front and rear
# driver: low, legs far forward beside the gearbox
DX = -.355                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, -.100, .735), (0, -.930, .368)      # steering wheel, axis toward the driver
EYE = (DX, -.605, 1.024)             # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .351, .879), (0, -1.408, .878)   # the hood turns in two small barrels on the cowl: any lower and its rear corners would go into the fenders. The second one turns the trunk lid, under the shelf
FUEL = -1.600, .735                  # middle of the filler flap (y, z)
WELL = (-.130, -1.652)               # middle of the spare wheel. It lies flat on the trunk floor: under it are the tank and the silencer
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=2.290, slam=2.030, axle_f=YF, fire=.375, heel=-.730, back=-1.020, axle_r=YR, tail=-2.050,
    rail=.375, wall=.512, track=.688, floor_x=.625, side=.800,
    hub=WZ, shelf=.708, floor=.190, waist=.830, roof=1.222, slam_z=.660,
    door_f=YD, door_r=YE, sill=SILL,
    cowl=.392, hood_x=.700,
    hatch_x=.560, hatch_lo=HZ0, hatch_hi=1.160,
    roof_f=-.060, roof_r=-.880, roof_x=.480)
PLACE = dict(part_battery=(.388, .522, .622),                    # right of the gearbox, against the bulkhead, behind the air cleaner
             part_heater_core=(.020, .276, .541),                # a finger over the gearbox
             part_coolant_tank=(.085, .575, .711))              # high enough that a screwdriver passes over the valve cover
