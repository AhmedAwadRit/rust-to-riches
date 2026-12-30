"""The Vollmer 240 Wagon in numbers. Meters; x right, y forward, z up, from the ground in the middle of the car. Nothing from Blender in here: the picture and data scripts read it too."""
LAYOUT = 'rwd'; RWD = dict(rear='axle', brake='drum')
TUNNEL = dict(h=((-.66, .150), (.10, .155), (.50, .215), (.80, .250)), w=(.115, .155))          # places in the Pico, heights above the floor
WELL = (.150, -1.985)                # middle of the spare wheel well
FUEL = (-1.760, .770)                # middle of the filler flap (y, z)
DOORS = 4                            # with the hatch of the Pico
LOAD = True                          # long lined load area behind the back seat, see wagon_dash.py
# wheels
YF, YR = 1.42, -1.24                 # axles
TRACK_F, TRACK_R = .730, .728        # half
WR, WZ = .3080, .3080                # tire radius (185/70 R 14), height of the hub
TIRE_W, RIM_R = .183, .1917          # tire width, radius of the bead seat
RIM, CAP_BADGE = 'steel', True; COWL_CORNERS = (.797, .899)          # pressed wheels with the badge on the cap; plastic pieces in the lower corners of the windshield
ARCH_R, ARCH_Z, ARCH_N = .352, .322, 2.15                      # wheel opening: radius, height of its middle, squareness (2 is a circle)
RA, RA_R = .380, .378                # radius of the inner wheel housings, front and rear
# openings
YD, YE = .660, -.410                 # front door gap, front and rear; the rear door starts at YE
YR2 = -1.075                         # rear edge of the rear door at the window line
PILLAR = .28                         # y where the A pillar meets the roof
HZ0 = .565                           # hatch gap, lower edge
HEIGHTS = dict(belt=.918, pillar_0=.915, pillar_1=1.402, pillar_bend=1.352, hatch_corner=1.335, hatch_foot=.655)          # what sits higher than on the Pico, see common_skin.py
LAMPS = (.545, .674), (.735, .674)   # holes in the lamp panel: head lamp, indicator (x, z)
# driver
DX = -.375                           # middle of the driver's place, minus is left
WHEEL_AT, WHEEL_AXIS = (DX, .275, .818), (0, -.905, .425)      # steering wheel, axis toward the driver
EYE = (-.375, -.190, 1.165)          # driver's eyes
HINGE_HOOD, HINGE_HATCH = (0, .842, .902), (0, -2.165, 1.398)
# Where this car has the lines that shared pieces are moved and stretched between. Same keys for every car, see fit.py.
FIT = dict(
    nose=2.262, slam=2.075, axle_f=YF, fire=.800, heel=-.630, back=-1.045, axle_r=YR, tail=-2.372,       # y: nose, radiator, axle, bulkhead, front edge of the rear seat pan, rear seat back, axle, tail
    rail=.430, wall=.545, track=.730, floor_x=.700, side=.858,                                            # x: frame rail, inner fender, wheel middle, edge of the floor, widest point of the side
    hub=WZ, shelf=.775, floor=.205, waist=.936, roof=1.438, slam_z=.752,                                  # z: hub, shelf beside the strut tower, floor, window line, roof, top of the slam panel
    door_f=YD, door_r=YE, sill=.262,                                                                      # door gap: front, rear, lower edge
    cowl=.852, hood_x=.800,                                                                               # hood: rear edge in the middle, half width
    hatch_x=.655, hatch_lo=HZ0, hatch_hi=1.400,                                                           # hatch: half width, lower and upper edge of the gap
    roof_f=.290, roof_r=-2.172, roof_x=.640)                                                              # headliner: front, rear, half width
PLACE = dict(part_radiator=(0, 2.075, .3245))
