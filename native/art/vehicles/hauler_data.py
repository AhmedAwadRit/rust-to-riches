"""The Hauler for the data file: what it is, how it drives, where its parts differ from the list in make_data.py."""
import hauler_parts
CAR = dict(name='Stallard Hauler', engine='v8', years=[1982, 1997], size=[1.99, 1.77, 5.34], colors=['#2e5f8a', '#a33a2c', '#e6e2d8', '#3e5a48', '#b48a4e'],
           mass=1840, com=[0, .64, -.40], drive='rwd', lock_turns=2.2,
           open=(62, 88, 66),
           needles={'speed': [0, -288], 'temp': [0, -240], 'fuel': [0, -240]})
PARTS = {}
def finish(D, part, fst):
    by = hauler_parts.change(D, part, fst, wheel='Five bolts, and heavier than it looks. Pressed steel, 15 inches, 235/75 tire. Roll it, do not carry it.')
    D['drive'].update(power_kw=112, peak_rpm=3900, torque_nm=348, torque_rpm=2000, idle=650, redline=4700, gears=[3.25, 1.85, 1.22, .86], reverse=3.3, final=3.42, drag_area=1.18, travel=.20, spring_hz=1.55, damping=.30, grip=.86, steer=35, brake_g=.80)
    D['hide_when']['far'].append('speaker_*')
    N = D['paint']['nodes']; N[:] = [n for n in N if 'hatch' not in n] + ['body_side_bed_l', 'body_side_bed_r', 'body_bed', 'hinge_tailgate', 'tailgate_inner', 'drip_rail_l', 'drip_rail_r']
    del D['hinges']['hatch']; D['hinges']['tailgate'] = {'node': 'hinge_tailgate', 'axis': [1, 0, 0], 'degrees': 88}
    for k, nm in (('l', "Driver's half of the bench"), ('r', "Passenger's half of the bench")): by('seat_' + k).update(name=nm, about='Four bolts in the floor. Three people, two of them comfortable.' if k == 'l' else 'Four bolts in the floor. The dog sat here.', kg=(24, 18)[k == 'r'], price=(110, 85)[k == 'r'], fasteners=[fst(f'seat_{k}_{i+1}', 'bolt', 17, 26, 1.5, 40) for i in range(4)])
