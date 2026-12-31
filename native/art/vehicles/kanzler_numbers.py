"""The Bremer Kanzler in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Nothing from Blender in here: the picture and data scripts read it too."""
LAYOUT = 'rwd'; RWD = dict(rear='arms', brake='disc', kind='v8')
TUNNEL = dict(h=((-.66, .155), (.10, .175), (.50, .290), (.80, .330)), w=(.125, .170))          # places in the Pico, heights above the floor
WELL = (.150, -2.020)                # middle of the spare wheel well
FUEL = (-1.900, .790)                # middle of the filler flap (y, z)
DOORS, LID = 4, 'trunk'
# wheels
YF, YR = 1.54, -1.40                 # axles
TRACK_F, TRACK_R = .772, .770        # half
WR, WZ = .3230, .3230                # tire radius (205/70 R 14), height of the hub
TIRE_W, RIM_R = .203, .1917          # tire width, radius of the bead seat
RIM, RIM_SLOTS, BUMPER_MAT = 'cast', 16, 'chrome'; COWL_CORNERS = (.797, .882); SLAM = .226          # the slam panel steps back behind the lamps from this x on
ARCH_R, ARCH_Z, ARCH_N = .368, .334, 2.35                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .396, .394                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .660, -.440                 # front door gap, front and rear; the rear door starts at YE
YR2 = -1.190                         # rear edge of the rear door at the window line
PILLAR = .24                         # y where the A pillar meets the roof
HZ0 = .537                           # hatch gap, not used here
HEIGHTS = dict(belt=.900, pillar_0=.900, pillar_1=1.376, pillar_bend=1.326)
LAMPS = (.560, .684), (.770, .684)   # holes in the lamp panel: head lamp, indicator (x, z)
# driver
DX = -.395                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .275, .806), (0, -.905, .425)      # steering wheel, axis toward the driver
EYE = (-.395, -.200, 1.135)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .842, .887), (0, -1.720, .905)   # the second one turns the trunk lid here
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=2.395, slam=2.200, axle_f=YF, fire=.800, heel=-.740, back=-1.190, axle_r=YR, tail=-2.470,       # y: nose, radiator, axle, bulkhead, front edge of the rear seat pan, rear seat back, axle, tail
    rail=.455, wall=.575, track=.772, floor_x=.750, side=.908,                                            # x: frame rail, inner fender, wheel middle, edge of the floor, widest point of the side
    hub=WZ, shelf=.775, floor=.205, waist=.922, roof=1.420, slam_z=.752,                                  # z: hub, shelf beside the strut tower, floor, window line, roof, top of the slam panel
    door_f=YD, door_r=YE, sill=.262,                                                                      # door gap: front, rear, lower edge
    cowl=.852, hood_x=.850,                                                                               # hood: rear edge in the middle, half width
    hatch_x=.620, hatch_lo=HZ0, hatch_hi=1.340,                                                           # hatch, not used here
    roof_f=.268, roof_r=-1.190, roof_x=.655)                                                              # headliner: front, rear, half width
PLACE = dict(part_radiator=(0, 2.200, .3395), part_battery=(.425, .935, .645), part_heater_core=(.02, .685, .634))
